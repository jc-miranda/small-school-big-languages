import base64, json, subprocess, sys, gzip, pathlib, math
ROOT = pathlib.Path(__file__).resolve().parent
for _pkg in (ROOT / "blake3pkg", ROOT / "pypkg"):
    if _pkg.is_dir():
        sys.path.insert(0, str(_pkg))
try:
    from blake3 import blake3
except ModuleNotFoundError as exc:
    raise SystemExit("Falta o pacote blake3. Instale com: python3 -m pip install blake3") from exc
try:
    import brotli
    gzip_compress = lambda data: gzip.compress(data, 6)
    FMT = "gzip"
except Exception:
    try:
        from zopfli.gzip import compress as gzip_compress
    except Exception:
        gzip_compress = lambda data: gzip.compress(data, 9)
    FMT = "gzip"

_args = [a for a in sys.argv[1:] if a != "--check"]
CHECK_ONLY = "--check" in sys.argv[1:]
PROJECT = _args[0] if _args else "sb-idiomas"

# A página cresceu além do limite de um argumento do comando de envio.
# Na publicação, o script principal vai como /app.js separado (com a
# versão no endereço, para o navegador nunca misturar página nova com
# script velho); a fonte continua sendo um index.html só.
_html = (ROOT/"index.html").read_text(encoding="utf-8")
_start = _html.rfind('<script>\n"use strict";')
_end = _html.find("</script>", _start)  # primeiro fechamento: o idle-lock vem depois do script principal
assert _start > 0 and _end > _start, "script principal não encontrado"
_app_js = _html[_start + len("<script>"):_end].encode("utf-8")
_version = blake3(_app_js).hexdigest()[:12]
# app.js passou do limite de um argumento de envio: publica em 3 partes
# sequenciais (mesma ordem de execucao), cortando entre funcoes.
_text = _app_js.decode("utf-8")
_cuts = []
for _frac in (1/3, 2/3):
    _pos = _text.find("\nfunction ", int(len(_text) * _frac))
    assert _pos > 0
    _cuts.append(_pos + 1)
_parts = [_text[:_cuts[0]], _text[_cuts[0]:_cuts[1]], _text[_cuts[1]:]]
assert "".join(_parts) == _text
_scripts = "".join(f'<script src="/app{i+1}.js?v={_version}"></script>' for i in range(3))
_index_html = (
    _html[:_start] + _scripts + _html[_end + len("</script>"):]
).encode("utf-8")
print(f"index publicado: {len(_index_html)} bytes; app.js: {len(_app_js)} bytes (v={_version})")

ASSETS = [
    ("/index.html", _index_html, "text/html; charset=utf-8"),
    ("/app1.js", _parts[0].encode("utf-8"), "application/javascript; charset=utf-8"),
    ("/app2.js", _parts[1].encode("utf-8"), "application/javascript; charset=utf-8"),
    ("/app3.js", _parts[2].encode("utf-8"), "application/javascript; charset=utf-8"),
    ("/robots.txt", (ROOT/"robots.txt").read_bytes(), "text/plain; charset=utf-8"),
    ("/llms.txt", (ROOT/"llms.txt").read_bytes(), "text/plain; charset=utf-8"),
    ("/sitemap.xml", (ROOT/"sitemap.xml").read_bytes(), "application/xml; charset=utf-8"),
    ("/.well-known/ard.json", (ROOT/".well-known/ard.json").read_bytes(), "application/json; charset=utf-8"),
    ("/manifest.json", (ROOT/"pwa/manifest.json").read_bytes(), "application/manifest+json"),
    ("/sw.js", (ROOT/"pwa/sw.js").read_bytes(), "application/javascript"),
    ("/icon-192.png", (ROOT/"pwa/icon-192.png").read_bytes(), "image/png"),
    ("/icon-512.png", (ROOT/"pwa/icon-512.png").read_bytes(), "image/png"),
    ("/icon-maskable-512.png", (ROOT/"pwa/icon-maskable-512.png").read_bytes(), "image/png"),
    # Etapa 09.6 (PR A): ícone oficial novo — favicon, cabeçalho da landing, da
    # autenticação e das páginas jurídicas. Os icon-* acima seguem no manifesto (Etapa 12).
    ("/favicon.ico", (ROOT/"pwa/favicon.ico").read_bytes(), "image/x-icon"),
    ("/favicon-16.png", (ROOT/"pwa/favicon-16.png").read_bytes(), "image/png"),
    ("/favicon-32.png", (ROOT/"pwa/favicon-32.png").read_bytes(), "image/png"),
    ("/favicon-48.png", (ROOT/"pwa/favicon-48.png").read_bytes(), "image/png"),
    ("/marca-zuri-64.png", (ROOT/"pwa/marca-zuri-64.png").read_bytes(), "image/png"),
    ("/marca-zuri-128.png", (ROOT/"pwa/marca-zuri-128.png").read_bytes(), "image/png"),
    ("/marca-zuri-256.png", (ROOT/"pwa/marca-zuri-256.png").read_bytes(), "image/png"),
    ("/avatar-professor.webp", (ROOT/"pwa/avatar-professor.webp").read_bytes(), "image/webp"),
    ("/avatar-aluno.webp", (ROOT/"pwa/avatar-aluno.webp").read_bytes(), "image/webp"),
    ("/og-capa.jpg", (ROOT/"pwa/og-capa.jpg").read_bytes(), "image/jpeg"),  # capa antiga: mantida para compartilhamentos já feitos
    ("/og-capa-v2.jpg", (ROOT/"pwa/og-capa-v2.jpg").read_bytes(), "image/jpeg"),  # Etapa 08.1: capa oficial de compartilhamento
    ("/zuri-boas-vindas.webp", (ROOT/"pwa/zuri-boas-vindas.webp").read_bytes(), "image/webp"),
    ("/zuri-hero-final.webp", (ROOT/"pwa/zuri-hero-final.webp").read_bytes(), "image/webp"),  # Etapa 03 (Hero)
    ("/zuri-kids-final.webp", (ROOT/"pwa/zuri-kids-final.webp").read_bytes(), "image/webp"),  # Etapa 04 (públicos)
    ("/zuri-teens-final.webp", (ROOT/"pwa/zuri-teens-final.webp").read_bytes(), "image/webp"),  # Etapa 04 (públicos)
    ("/zuri-adults-final.webp", (ROOT/"pwa/zuri-adults-final.webp").read_bytes(), "image/webp"),  # Etapa 04 (públicos)
    ("/zuri-hero-nova.webp", (ROOT/"pwa/zuri-hero-nova.webp").read_bytes(), "image/webp"),
    ("/zuri-livro.webp", (ROOT/"pwa/zuri-livro.webp").read_bytes(), "image/webp"),
    ("/zuri-fone.webp", (ROOT/"pwa/zuri-fone.webp").read_bytes(), "image/webp"),
    ("/zuri-comemoracao.webp", (ROOT/"pwa/zuri-comemoracao.webp").read_bytes(), "image/webp"),
    ("/zuri-escrevendo.webp", (ROOT/"pwa/zuri-escrevendo.webp").read_bytes(), "image/webp"),
    ("/zuri-computador.webp", (ROOT/"pwa/zuri-computador.webp").read_bytes(), "image/webp"),
    ("/zuri-calendario.webp", (ROOT/"pwa/zuri-calendario.webp").read_bytes(), "image/webp"),
    ("/zuri-duvida.webp", (ROOT/"pwa/zuri-duvida.webp").read_bytes(), "image/webp"),
    ("/zuri-certificado.webp", (ROOT/"pwa/zuri-certificado.webp").read_bytes(), "image/webp"),
    ("/zuri-descanso.webp", (ROOT/"pwa/zuri-descanso.webp").read_bytes(), "image/webp"),
    # Etapa 09.6 (PR B): Zuri acenando definitiva do login (1313 = arquivo recebido; 656 = redução)
    ("/zuri-acenando-1313.webp", (ROOT/"pwa/zuri-acenando-1313.webp").read_bytes(), "image/webp"),
    ("/zuri-acenando-656.webp", (ROOT/"pwa/zuri-acenando-656.webp").read_bytes(), "image/webp"),
    # Etapa 09.6 (PR B, rodada final): Zuri acenando definitiva, pata do lado esquerdo (as duas acima ficam preservadas)
    ("/zuri-acenando-esquerda-656.webp", (ROOT/"pwa/zuri-acenando-esquerda-656.webp").read_bytes(), "image/webp"),
    ("/zuri-acenando-esquerda-984.webp", (ROOT/"pwa/zuri-acenando-esquerda-984.webp").read_bytes(), "image/webp"),
    ("/zuri-acenando-esquerda-1312.webp", (ROOT/"pwa/zuri-acenando-esquerda-1312.webp").read_bytes(), "image/webp"),
    # Entrega A (identidade visual atualizada da Zuri): derivados das matrizes em
    # docs/design/zuri/entrega-a. Os arquivos anteriores acima ficam publicados (contingência).
    ("/zuri-v2-login-646.webp", (ROOT/"pwa/zuri-v2-login-646.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-login-969.webp", (ROOT/"pwa/zuri-v2-login-969.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-login-1292.webp", (ROOT/"pwa/zuri-v2-login-1292.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-hero-1052.webp", (ROOT/"pwa/zuri-v2-hero-1052.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-kids-640.webp", (ROOT/"pwa/zuri-v2-kids-640.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-teens-640.webp", (ROOT/"pwa/zuri-v2-teens-640.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-adults-640.webp", (ROOT/"pwa/zuri-v2-adults-640.webp").read_bytes(), "image/webp"),
    ("/marca-zuri-v2-64.webp", (ROOT/"pwa/marca-zuri-v2-64.webp").read_bytes(), "image/webp"),
    ("/marca-zuri-v2-128.webp", (ROOT/"pwa/marca-zuri-v2-128.webp").read_bytes(), "image/webp"),
    ("/marca-zuri-v2-256.webp", (ROOT/"pwa/marca-zuri-v2-256.webp").read_bytes(), "image/webp"),
    ("/favicon-v2-16.png", (ROOT/"pwa/favicon-v2-16.png").read_bytes(), "image/png"),
    ("/favicon-v2-32.png", (ROOT/"pwa/favicon-v2-32.png").read_bytes(), "image/png"),
    ("/favicon-v2-48.png", (ROOT/"pwa/favicon-v2-48.png").read_bytes(), "image/png"),
    ("/favicon-v1.ico", (ROOT/"pwa/favicon-v1.ico").read_bytes(), "image/x-icon"),  # favicon.ico anterior (contingência)
    # Entrega B (formulário de inscrição): derivados das matrizes em
    # docs/design/zuri/entrega-b/ (Zuri do cadastro e da confirmação).
    ("/zuri-v2-cadastro-480.webp", (ROOT/"pwa/zuri-v2-cadastro-480.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-cadastro-720.webp", (ROOT/"pwa/zuri-v2-cadastro-720.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-cadastro-960.webp", (ROOT/"pwa/zuri-v2-cadastro-960.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-confirmacao-480.webp", (ROOT/"pwa/zuri-v2-confirmacao-480.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-confirmacao-720.webp", (ROOT/"pwa/zuri-v2-confirmacao-720.webp").read_bytes(), "image/webp"),
    ("/zuri-v2-confirmacao-960.webp", (ROOT/"pwa/zuri-v2-confirmacao-960.webp").read_bytes(), "image/webp"),
    ("/abertura-crianca.jpg", (ROOT/"kids-assets/abertura-crianca.jpg").read_bytes(), "image/jpeg"),
    ("/abertura-pais.jpg", (ROOT/"kids-assets/abertura-pais.jpg").read_bytes(), "image/jpeg"),
    ("/nivel-iniciante.jpg", (ROOT/"kids-assets/nivel-iniciante.jpg").read_bytes(), "image/jpeg"),
    ("/nivel-intermediario.jpg", (ROOT/"kids-assets/nivel-intermediario.jpg").read_bytes(), "image/jpeg"),
    ("/nivel-avancado.jpg", (ROOT/"kids-assets/nivel-avancado.jpg").read_bytes(), "image/jpeg"),
    ("/logo-hiena.svg", (ROOT/"kids-assets/logo-hiena.svg").read_bytes(), "image/svg+xml"),
    ("/sb-zuri.mp4", (ROOT/"kids-assets/sb-zuri.mp4").read_bytes(), "video/mp4"),
    ("/sb-cores.mp4", (ROOT/"kids-assets/sb-cores.mp4").read_bytes(), "video/mp4"),
    ("/sb-animais.mp4", (ROOT/"kids-assets/sb-animais.mp4").read_bytes(), "video/mp4"),
    ("/sb-historinha.mp4", (ROOT/"kids-assets/sb-historinha.mp4").read_bytes(), "video/mp4"),
]
if CHECK_ONLY:
    _sources = [ROOT / "index.html", ROOT / "_headers"] + [
        ROOT / ("pwa" + path if path in {"/manifest.json", "/sw.js"} or path.startswith(("/icon-", "/avatar-", "/og-", "/zuri-", "/favicon", "/marca-")) else "kids-assets" + path if path.startswith(("/abertura-", "/nivel-", "/logo-", "/sb-")) else path.lstrip("/"))
        for path, _data, _ctype in ASSETS[4:]
    ]
    _missing = [str(p.relative_to(ROOT)) for p in _sources if not p.is_file()]
    print(f"check: {len(_sources)} arquivos de origem; faltando: {_missing or 'nenhum'}")
    raise SystemExit(1 if _missing else 0)
FETCH = {}
items = []
for path, data, ctype in ASSETS:
    b64 = base64.b64encode(data).decode()
    ext = path.rsplit(".", 1)[-1]
    # icon-512 e videos kids: hash antigo ficou com JSON de erro no asset store; usar sal fix2
    _salt = "fix2" if path in ("/icon-512.png", "/sb-zuri.mp4", "/sb-cores.mp4") else ""
    h = blake3((b64 + ext + _salt).encode()).hexdigest()[:32]
    if path in FETCH:
        items.append({"path":path,"hash":h,"fetch":FETCH[path],"contentType":ctype}); continue
    ALPH=''.join(chr(c) for c in range(32,127) if chr(c) not in '"\\')
    gz=gzip_compress(data); parts=[]
    for i in range(0,len(gz),256):
        chunk=gz[i:i+256]; w=math.ceil(len(chunk)*8/math.log2(93)); v=int.from_bytes(chunk,'big'); t=''
        for _ in range(w): t=ALPH[v%93]+t; v//=93
        parts.append(t)
    gz85=''.join(parts)
    it={"path":path,"hash":h,"g":gz85,"l":len(gz),"f":FMT,"contentType":ctype}
    items.append(it)

import os
# check-missing-all: so envia o que ainda nao esta no Cloudflare
_code_check = """async()=>{const hashes=__HASHES__;const tok=await cloudflare.request({method:"GET",path:`/accounts/${accountId}/pages/projects/__PROJECT__/upload-token`});const H={Authorization:`Bearer ${tok.result.jwt}`,"Content-Type":"application/json"};let r=await fetch("https://api.cloudflare.com/client/v4/pages/assets/check-missing",{method:"POST",headers:H,body:JSON.stringify({hashes})});let j=await r.json();return j.result}""".replace("__HASHES__", json.dumps([i["hash"] for i in items])).replace("__PROJECT__", PROJECT)
_o = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps({"code": _code_check})], capture_output=True, text=True, timeout=300)
print("check-missing:", _o.stdout[-2000:], flush=True)
try:
    _missing = set(json.loads(json.loads(_o.stdout)["content"][0]["text"]))
except Exception:
    _missing = set(i["hash"] for i in items)
print("faltando:", [i["path"] for i in items if i["hash"] in _missing], flush=True)
for group in [[it] for it in items if it["hash"] in _missing]:
    c1 = """async()=>{const I=__ITEMS__;let A="";for(let c=32;c<127;c++){let h=String.fromCharCode(c);if(h!='"'&&h!="\\\\")A+=h}let M={};for(let q=0;q<93;q++)M[A[q]]=q;function D(s,t){let out=new Uint8Array(t),o=0;for(let q=0;q<s.length;){let n=Math.min(256,t-o),w=Math.ceil(n*8/Math.log2(93)),v=0n;for(let j=0;j<w;j++)v=v*93n+BigInt(M[s[q+j]]);q+=w;for(let j=n-1;j>=0;j--){out[o+j]=Number(v&255n);v>>=8n}o+=n}return out}const tok=await cloudflare.request({method:"GET",path:`/accounts/${accountId}/pages/projects/__PROJECT__/upload-token`});const H={Authorization:`Bearer ${tok.result.jwt}`,"Content-Type":"application/json"},B="https://api.cloudflare.com/client/v4/pages/assets",hashes=I.map(i=>i.hash);let r=await fetch(B+"/check-missing",{method:"POST",headers:H,body:JSON.stringify({hashes})}),j=await r.json();if(!j.success)return j;const miss=new Set(j.result),up=[];for(const i of I){if(!miss.has(i.hash))continue;const buf=i.fetch?await (await fetch(i.fetch)).arrayBuffer():await new Response(new Blob([D(i.g,i.l)]).stream().pipeThrough(new DecompressionStream(i.f))).arrayBuffer();const u=new Uint8Array(buf);let x="";for(let k=0;k<u.length;k+=32768)x+=String.fromCharCode.apply(null,u.subarray(k,k+32768));up.push({key:i.hash,value:btoa(x),metadata:{contentType:i.contentType},base64:true})}if(up.length){r=await fetch(B+"/upload",{method:"POST",headers:H,body:JSON.stringify(up)});j=await r.json();if(!j.success)return j}r=await fetch(B+"/upsert-hashes",{method:"POST",headers:H,body:JSON.stringify({hashes})});j=await r.json();return j.success}""".replace("__ITEMS__", json.dumps(group)).replace("__PROJECT__", PROJECT)
    o = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps({"code": c1})],
                       capture_output=True, text=True, timeout=300)
    print([i["path"] for i in group], o.stdout[-300:])
for it in items: it.pop("g",None);it.pop("l",None);it.pop("f",None);it.pop("fetch",None)
code = """async()=>{const items=__ITEMS__;const manifest={};for(const i of items)manifest[i.path]=i.hash;const form=new FormData();form.append("manifest",JSON.stringify(manifest));form.append("_headers",new Blob([__HEADERS__],{type:"text/plain"}),"_headers");form.append("branch","main");form.append("commit_message","SB Idiomas MVP SB Kids Mapa da Zuri");const dep=await cloudflare.request({method:"POST",path:`/accounts/${accountId}/pages/projects/__PROJECT__/deployments`,body:form});return{id:dep.result.id,url:dep.result.url,environment:dep.result.environment,stage:dep.result.latest_stage}}""".replace("__ITEMS__", json.dumps(items)).replace("__PROJECT__", PROJECT).replace("__HEADERS__", json.dumps((ROOT/"_headers").read_text()))
out = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps({"code": code})],
                     capture_output=True, text=True, timeout=300)
print(out.stdout[-4000:])
print(out.stderr[-2000:], file=sys.stderr)

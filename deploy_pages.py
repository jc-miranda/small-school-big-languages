import base64, json, subprocess, sys, gzip, pathlib, math
sys.path.insert(0, "/home/hatch/workspace/small-school-big-english/blake3pkg")
sys.path.insert(0, "/home/hatch/workspace/small-school-big-english/pypkg")
from blake3 import blake3
try:
    import brotli
    gzip_compress = lambda data: brotli.compress(data, quality=11)
    FMT = "brotli"
except Exception:
    try:
        from zopfli.gzip import compress as gzip_compress
    except Exception:
        gzip_compress = lambda data: gzip.compress(data, 9)
    FMT = "gzip"

ROOT = pathlib.Path("/home/hatch/workspace/small-school-big-english")
PROJECT = sys.argv[1] if len(sys.argv) > 1 else "small-school-big-english"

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
_index_html = (
    _html[:_start]
    + f'<script src="/app.js?v={_version}"></script>'
    + _html[_end + len("</script>"):]
).encode("utf-8")
print(f"index publicado: {len(_index_html)} bytes; app.js: {len(_app_js)} bytes (v={_version})")

ASSETS = [
    ("/index.html", _index_html, "text/html; charset=utf-8"),
    ("/app.js", _app_js, "application/javascript; charset=utf-8"),
    ("/manifest.json", (ROOT/"pwa/manifest.json").read_bytes(), "application/manifest+json"),
    ("/sw.js", (ROOT/"pwa/sw.js").read_bytes(), "application/javascript"),
    ("/icon-192.png", (ROOT/"pwa/icon-192.png").read_bytes(), "image/png"),
    ("/icon-512.png", (ROOT/"pwa/icon-512.png").read_bytes(), "image/png"),
    ("/avatar-professor.webp", (ROOT/"pwa/avatar-professor.webp").read_bytes(), "image/webp"),
    ("/avatar-aluno.webp", (ROOT/"pwa/avatar-aluno.webp").read_bytes(), "image/webp"),
]
items = []
for path, data, ctype in ASSETS:
    b64 = base64.b64encode(data).decode()
    ext = path.rsplit(".", 1)[-1]
    h = blake3((b64 + ext).encode()).hexdigest()[:32]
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
# app.js vai sozinho (é o arquivo grande); o restante cabe junto.
for group in [[it] for it in items]:
    c1 = """async()=>{const I=__ITEMS__;let A="";for(let c=32;c<127;c++){let h=String.fromCharCode(c);if(h!='"'&&h!="\\\\")A+=h}let M={};for(let q=0;q<93;q++)M[A[q]]=q;function D(s,t){let out=new Uint8Array(t),o=0;for(let q=0;q<s.length;){let n=Math.min(256,t-o),w=Math.ceil(n*8/Math.log2(93)),v=0n;for(let j=0;j<w;j++)v=v*93n+BigInt(M[s[q+j]]);q+=w;for(let j=n-1;j>=0;j--){out[o+j]=Number(v&255n);v>>=8n}o+=n}return out}const tok=await cloudflare.request({method:"GET",path:`/accounts/${accountId}/pages/projects/__PROJECT__/upload-token`});const H={Authorization:`Bearer ${tok.result.jwt}`,"Content-Type":"application/json"},B="https://api.cloudflare.com/client/v4/pages/assets",hashes=I.map(i=>i.hash);let r=await fetch(B+"/check-missing",{method:"POST",headers:H,body:JSON.stringify({hashes})}),j=await r.json();if(!j.success)return j;const miss=new Set(j.result),up=[];for(const i of I){if(!miss.has(i.hash))continue;const buf=await new Response(new Blob([D(i.g,i.l)]).stream().pipeThrough(new DecompressionStream(i.f))).arrayBuffer();const u=new Uint8Array(buf);let x="";for(let k=0;k<u.length;k+=32768)x+=String.fromCharCode.apply(null,u.subarray(k,k+32768));up.push({key:i.hash,value:btoa(x),metadata:{contentType:i.contentType},base64:true})}if(up.length){r=await fetch(B+"/upload",{method:"POST",headers:H,body:JSON.stringify(up)});j=await r.json();if(!j.success)return j}r=await fetch(B+"/upsert-hashes",{method:"POST",headers:H,body:JSON.stringify({hashes})});j=await r.json();return j.success}""".replace("__ITEMS__", json.dumps(group)).replace("__PROJECT__", PROJECT)
    o = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps({"code": c1})],
                       capture_output=True, text=True, timeout=300)
    print([i["path"] for i in group], o.stdout[-300:])
for it in items: it.pop("g",None);it.pop("l",None);it.pop("f",None)
code = """async()=>{const items=__ITEMS__;const manifest={};for(const i of items)manifest[i.path]=i.hash;const form=new FormData();form.append("manifest",JSON.stringify(manifest));form.append("_headers",new Blob([__HEADERS__],{type:"text/plain"}),"_headers");form.append("branch","main");form.append("commit_message","Small School, Big Languages");const dep=await cloudflare.request({method:"POST",path:`/accounts/${accountId}/pages/projects/__PROJECT__/deployments`,body:form});return{id:dep.result.id,url:dep.result.url,environment:dep.result.environment,stage:dep.result.latest_stage}}""".replace("__ITEMS__", json.dumps(items)).replace("__PROJECT__", PROJECT).replace("__HEADERS__", json.dumps((ROOT/"_headers").read_text()))
out = subprocess.run(["/opt/hatch/bin/cloudflare", "execute", "--arguments-json", json.dumps({"code": code})],
                     capture_output=True, text=True, timeout=300)
print(out.stdout[-4000:])
print(out.stderr[-2000:], file=sys.stderr)

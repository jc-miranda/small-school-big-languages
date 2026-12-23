#!/usr/bin/env python3
"""Testes do backup_escola.py criptografado.

Usa SÓ: conector falso, dados fictícios, chaves age descartáveis (geradas aqui
e apagadas no fim) e swap simulada. A simulação da swap troca, dentro deste
processo de teste, os caminhos do sistema que o script lê. O script de
produção não tem nenhuma opção para contornar a verificação da swap.

Requisitos: `age` e `age-keygen` (caminhos em AGE_BIN e AGE_KEYGEN, ou no PATH).
Uso: python3 testes_backup/testar_backup.py
"""
import hashlib, importlib.util, json, os, pathlib, re, shutil, signal, stat, subprocess, sys, tempfile, threading, time

AQUI = pathlib.Path(__file__).resolve().parent
SCRIPT = AQUI.parent / "backup_escola.py"
FAKE_ORIGINAL = AQUI / "conector_falso.py"
AGE = os.environ.get("AGE_BIN") or shutil.which("age")
KEYGEN = os.environ.get("AGE_KEYGEN") or shutil.which("age-keygen")
MARCADORES = ["Pessoa Ficticia", "aluno.exemplo", "token-FAKE-", "SEGREDO-123", "eyJfakeTOKEN", "AGE-SECRET-KEY"]
if not AGE or not KEYGEN:
    sys.exit("age e age-keygen são necessários para estes testes (defina AGE_BIN e AGE_KEYGEN)")
RAIZ = pathlib.Path(tempfile.mkdtemp(prefix="testes-backup-"))
TMPDIR = RAIZ / "tmp"; TMPDIR.mkdir()
# O backup exige que o conector esteja em pastas confiáveis: usa uma cópia numa pasta 700.
FAKE = RAIZ / "conector_falso.py"; shutil.copy(FAKE_ORIGINAL, FAKE); os.chmod(FAKE, 0o700)
LOGS, resultados, MEMORIA = [], [], {}
WRAPPER = r"""
import importlib.util, os, resource, signal, sys
spec = importlib.util.spec_from_file_location("bk", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.PROC_SWAPS, m.SYS_BLOCK, m.DMSETUP = sys.argv[2], sys.argv[3], sys.argv[4]
for nome, var in (("PROC_MEMINFO", "TESTE_MEMINFO"), ("PROC_PRESSAO", "TESTE_PRESSAO"),
                  ("PROC_SELF_CGROUP", "TESTE_SELF_CGROUP"), ("CGROUP_RAIZ", "TESTE_CGROUP_RAIZ")):
    if os.environ.get(var):
        setattr(m, nome, os.environ[var])
falha = os.environ.get("TESTE_FALHA")
if falha == "memoria":  # MemoryError na 4ª leitura de resposta do conector
    _orig, _n = m.json.loads, [0]
    def _loads(*a, **k):
        _n[0] += 1
        if _n[0] == 4:
            raise MemoryError()
        return _orig(*a, **k)
    m.json.loads = _loads
elif falha == "comprovante-erro":
    def _quebra(*a, **k):
        raise OSError("disco falhou ao gravar o comprovante")
    m.gravar_comprovante = _quebra
elif falha == "comprovante-morte":
    m.gravar_comprovante = lambda *a, **k: os._exit(137)
elif falha == "rotacao":
    def _rot(*a, **k):
        raise OSError("falha simulada na rotação")
    m.rotacionar = _rot
elif falha == "tmp-preso":
    _apagar = m.Pasta.apagar
    def _apagar_falha(self, nome):
        if nome.endswith(".tmp"):
            raise PermissionError("remoção bloqueada (simulado)")
        return _apagar(self, nome)
    m.Pasta.apagar = _apagar_falha
elif falha == "apagar-falha":
    _ap = m.Pasta.apagar
    def _ap_falha(self, nome):
        if nome.endswith(".json.age"):
            raise PermissionError("remoção bloqueada (simulado)")
        return _ap(self, nome)
    m.Pasta.apagar = _ap_falha
elif falha == "listagem-velha":
    # Simula um sistema de arquivos que devolve a listagem antiga: congela a 1ª enumeração.
    _lst = m.Pasta.listar; _cache = {}
    def _velha(self):
        if "v" not in _cache:
            _cache["v"] = _lst(self)
        return list(_cache["v"])
    m.Pasta.listar = _velha
elif falha == "lstat-falha":
    _lstat = m.Pasta.lstat
    def _lstat_falha(self, nome):
        nomes = sorted(n for n in self.listar() if n.endswith(".json.age"))
        if nomes and nome == nomes[-1]:
            raise OSError("stat falhou (simulado)")
        return _lstat(self, nome)
    m.Pasta.lstat = _lstat_falha
elif falha == "final-divergente":
    _inv = m.inventario; _n = [0]
    def _inv2(pasta, *a, **k):
        r = _inv(pasta, *a, **k); _n[0] += 1
        if _n[0] == 2:
            r[0].append(("9999", "backup-2099-01-01T00-00-00Z-ffffffffffff.json.age"))
        return r
    m.inventario = _inv2
elif falha in ("hash-negado-antigo", "desaparece-antigo"):
    _sha = m._sha256_nome
    def _sha_falha(fd, nome):
        nomes = sorted(x for x in os.listdir(fd) if x.endswith(".json.age"))
        if nomes and nome == nomes[0]:
            raise (PermissionError if falha == "hash-negado-antigo" else FileNotFoundError)("simulado")
        return _sha(fd, nome)
    m._sha256_nome = _sha_falha
elif falha == "final-erro":
    _inv = m.inventario; _n = [0]
    def _inv_f(pasta, *a, **k):
        _n[0] += 1
        r = _inv(pasta, *a, **k)
        if _n[0] == 2 and len(a) > 1 and a[1] is not None:
            a[1].append("backup-simulado-nao-consultavel.json.age")
        return r
    m.inventario = _inv_f
elif falha == "apaga-preservado":
    _ap2 = m.Pasta.apagar
    def _ap_extra(self, nome):
        _ap2(self, nome)
        if not nome.endswith(".json.age"):
            return  # só nas exclusões da rotação
        orfaos = [x for x in self.listar() if x.endswith("cccccccccccc.json.age")]
        for x in orfaos:
            _ap2(self, x)  # some um arquivo que devia ser preservado (simulado)
    m.Pasta.apagar = _ap_extra
elif falha == "contar-hash":
    _sha3 = m._sha256_nome; _c = [0]
    def _sha_c(fd, nome):
        _c[0] += 1
        return _sha3(fd, nome)
    m._sha256_nome = _sha_c
    import atexit
    atexit.register(lambda: print(f"[teste] cálculos de hash de backups: {_c[0]}", file=sys.stderr))
elif falha == "comprovante-novo-invalido":
    _g = m.gravar_comprovante
    def _g_inv(pasta, destino, dados):
        return _g(pasta, destino, dict(dados, sha256_cifrado="0" * 64))
    m.gravar_comprovante = _g_inv
elif falha == "troca-pasta":
    _desc = m.Exportador.descobrir_tabelas
    def _trocar(self):
        d = os.environ["SB_BACKUP_DIR"]; os.rename(d, d + ".movida"); os.mkdir(d, 0o700)
        return _desc(self)
    m.Exportador.descobrir_tabelas = _trocar
elif falha == "pdeathsig":
    _real = m._libc
    class _Libc:
        def __init__(self): self._l = _real()
        def prctl(self, op, *a):
            return -1 if op == 1 else self._l.prctl(op, *a)
    m._libc = lambda: _Libc()
import json as _json
for _nome, _valor in _json.loads(os.environ.get("TESTE_CONSTANTES", "{}")).items():
    setattr(m, _nome, _valor)
if os.environ.get("TESTE_FSIZE"):
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    resource.setrlimit(resource.RLIMIT_FSIZE, (int(os.environ["TESTE_FSIZE"]),) * 2)
sys.exit(m.main())
"""



RE_X25519 = re.compile(r"^age1[qpzry9x8gf2tvdw0s3jn54khce6mua7l]{58}$")


def keygen_tem_pq():
    """O age-keygen 1.4+ tem a opção -pq (e gera pós-quântico por padrão); o 1.2 não tem."""
    r = subprocess.run([KEYGEN, "--help"], capture_output=True, text=True)
    return re.search(r"(^|\s)--?pq\b", r.stdout + r.stderr) is not None


KEYGEN_PQ = keygen_tem_pq()
METODO_CHAVES = "age-keygen -pq=false" if KEYGEN_PQ else "age-keygen (padrão X25519 desta versão)"


def nova_chave(nome, classica=True):
    """Gera uma chave DESCARTÁVEL de teste. Clássica X25519 explicitamente, conforme a versão."""
    p = RAIZ / f"{nome}.chave"
    cmd = [KEYGEN] + (["-pq=false"] if classica and KEYGEN_PQ else []) + ["-o", str(p)]
    subprocess.run(cmd, check=True, capture_output=True)
    pub = subprocess.run([KEYGEN, "-y", str(p)], check=True, capture_output=True, text=True).stdout.strip()
    if classica and not RE_X25519.match(pub) and not KEYGEN_PQ:
        # Versão futura cujo padrão não é X25519 e cuja ajuda não cita -pq: tenta a opção explícita.
        p.unlink()
        subprocess.run([KEYGEN, "-pq=false", "-o", str(p)], check=True, capture_output=True)
        pub = subprocess.run([KEYGEN, "-y", str(p)], check=True, capture_output=True, text=True).stdout.strip()
    if classica and not RE_X25519.match(pub):
        sys.exit(f"o age-keygen não gerou uma chave X25519 clássica com '{METODO_CHAVES}'; os testes não continuam")
    return p, pub


K1, P1 = nova_chave("k1"); K2, P2 = nova_chave("k2"); K3, P3 = nova_chave("k3")


def arquivo_dest(linhas, nome="dest.txt", modo=0o600):
    p = RAIZ / nome
    p.write_text("\n".join(linhas) + "\n")
    os.chmod(p, modo)
    return p


DEST_OK = arquivo_dest(["# chaves públicas de TESTE", P1, P2])


def swap_simulada(tipo="zram"):
    base = pathlib.Path(tempfile.mkdtemp(prefix="swap-", dir=RAIZ))
    blk = base / "block"; blk.mkdir()
    linhas = ["Filename\t\t\t\tType\t\tSize\t\tUsed\t\tPriority"]
    dmsetup = base / "dmsetup"
    dmsetup.write_text("#!/bin/sh\necho 'dmsetup: permission denied' >&2\nexit 1\n"); os.chmod(dmsetup, 0o700)
    if tipo == "nenhuma":
        pass
    elif tipo.startswith("zram"):
        linhas.append("/dev/zram0                              partition\t3729876\t0\t100")
        (blk / "zram0").mkdir()
        if tipo == "zram":
            (blk / "zram0" / "backing_dev").write_text("none\n")
        elif tipo == "zram-apoio":
            (blk / "zram0" / "backing_dev").write_text("/dev/nvme0n1p7\n")
    elif tipo == "particao":
        linhas.append("/dev/nvme0n1p4                          partition\t7710716\t0\t-1")
    elif tipo == "arquivo":
        linhas.append("/swapfile                               file\t\t1048572\t0\t-2")
    elif tipo == "arquivo-externo":
        linhas.append("/var/lib/anfitriao/nao-existe.swap     file\t\t1048572\t355328\t-2")
    elif tipo == "muse":
        # Cenário do diagnóstico do Muse: swap de 1 GB num disco virtual do anfitrião,
        # com o /home em LUKS2 (dm-crypt legítimo), que NÃO protege a swap.
        linhas.append("/dev/vdb                                partition\t1048572\t355328\t-2")
        (blk / "dm-0" / "dm").mkdir(parents=True)
        (blk / "dm-0" / "dm" / "uuid").write_text("CRYPT-LUKS2-0123456789abcdef-home\n")
        (blk / "dm-0" / "dm" / "name").write_text("home\n")
        dmsetup.write_text("#!/bin/sh\necho '0 2097144 crypt aes-xts-plain64 :64:logon:cryptsetup:x 0 253:0 4096'\n")
    elif tipo.startswith("dm"):
        linhas.append("/dev/dm-0                               partition\t1048572\t0\t-2")
        (blk / "dm-0" / "dm").mkdir(parents=True)
        (blk / "dm-0" / "dm" / "uuid").write_text("CRYPT-PLAIN-cryptswap\n" if tipo != "dm-linear-uuid" else "LVM-abc\n")
        (blk / "dm-0" / "dm" / "name").write_text("cryptswap\n")
        tabelas = {"dm-crypt": "0 2097144 crypt aes-xts-plain64 :64:logon:cryptsetup:x 0 259:4 0",
                   "dm-null": "0 2097144 crypt cipher_null-ecb - 0 259:4 0",
                   "dm-linear": "0 2097144 linear 259:4 0"}
        if tipo in tabelas:
            dmsetup.write_text(f"#!/bin/sh\necho '{tabelas[tipo]}'\n")
    (base / "swaps").write_text("\n".join(linhas) + "\n")
    return str(base / "swaps"), str(blk), str(dmsetup)


SWAP_OK = swap_simulada("zram")


def memoria_simulada(disponivel_mb=4000, full_avg10=0.0, cg_max=None, cg_atual=0):
    base = pathlib.Path(tempfile.mkdtemp(prefix="mem-", dir=RAIZ))
    (base / "meminfo").write_text(f"MemTotal:  8000000 kB\nMemFree:  100000 kB\nMemAvailable:  {disponivel_mb * 1024} kB\n")
    (base / "pressure").write_text(f"some avg10=0.00 avg60=0.00 avg300=0.00 total=1\nfull avg10={full_avg10:.2f} avg60=0.00 avg300=0.00 total=1\n")
    (base / "self_cgroup").write_text("0::/maquina/servico\n")
    cg = base / "cg" / "maquina" / "servico"; cg.mkdir(parents=True)
    (cg / "memory.max").write_text("max\n"); (cg / "memory.current").write_text("1000\n")
    pai = base / "cg" / "maquina"
    (pai / "memory.max").write_text(("max" if cg_max is None else str(cg_max * 1024 * 1024)) + "\n")
    (pai / "memory.current").write_text(str(cg_atual * 1024 * 1024) + "\n")
    return {"TESTE_MEMINFO": str(base / "meminfo"), "TESTE_PRESSAO": str(base / "pressure"),
            "TESTE_SELF_CGROUP": str(base / "self_cgroup"), "TESTE_CGROUP_RAIZ": str(base / "cg")}


MEM_OK = memoria_simulada()


def db(extra=None, n_profiles=5):
    d = {"tabelas": {
        "profiles": {"pk": "id", "tipo": "bigint", "rows": [
            {"id": i, "display_name": f"Pessoa Ficticia {i}", "institutional_email": f"aluno.exemplo{i}@sbidiomas.edu.br",
             "nota": f"token-FAKE-{i}"} for i in range(1, n_profiles + 1)]},
        "kids_progress": {"pk": "user_id", "tipo": "text", "rows": [{"user_id": "u1", "data": {"v": 1, "obs": "Pessoa Ficticia criança"}}]},
        "push_subscriptions": {"pk": "id", "tipo": "bigint", "rows": []},
    }}
    if extra: d["tabelas"].update(extra)
    return d


def cenario(dados=None):
    base = pathlib.Path(tempfile.mkdtemp(prefix="c-", dir=RAIZ))
    (base / "db.json").write_text(json.dumps(dados or db()))
    return base


def rodar(base, modos="", swap=SWAP_OK, dest=None, destinatarios=DEST_OK, age=None, conector=None, delay=None,
          extra_env=None, direto=False, esperar=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("SB_")}
    env.update(SB_SUPABASE_API=str(conector or FAKE), SB_BACKUP_DIR=str(dest or base / "bk"),
               SB_AGE_BIN=str(age or AGE), SB_AGE_RECIPIENTS_FILE=str(destinatarios),
               SB_BACKUP_MIN_LIVRE_MB="1", FAKE_DB=str(base / "db.json"), FAKE_MODE=modos,
               FAKE_STATE=str(base / "state.json"), FAKE_LOG=str(base / "chamadas.log"), TMPDIR=str(TMPDIR))
    if delay: env["FAKE_DELAY"] = str(delay)
    env.update(MEM_OK)
    if extra_env:
        for k, v in extra_env.items():
            if v is None: env.pop(k, None)
            else: env[k] = v
    cmd = [sys.executable, str(SCRIPT)] if direto else [sys.executable, "-c", WRAPPER, str(SCRIPT), *swap]
    if not esperar:
        return subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=900)
    LOGS.append(p.stdout + p.stderr)
    return p


def chamadas(base):
    f = base / "chamadas.log"
    return len(f.read_text().splitlines()) if f.exists() else 0


def arquivos(d):
    d = pathlib.Path(d)
    return sorted(f.name for f in d.iterdir() if f.name.startswith("backup-")) if d.exists() else []


def completos(d):
    return [n for n in arquivos(d) if n.endswith(".json.age") and "INCOMPLETO" not in n
            and (pathlib.Path(d) / (n + ".verificado.json")).exists()]


def incompletos(d):
    return [n for n in arquivos(d) if n.endswith("-INCOMPLETO.json.age")]


def decifrar(caminho, chave):
    r = subprocess.run([AGE, "-d", "-i", str(chave), str(caminho)], capture_output=True)
    return r.returncode, r.stdout


def comprovante(d, nome):
    return json.loads((pathlib.Path(d) / (nome + ".verificado.json")).read_text())


def modo(p): return stat.S_IMODE(os.lstat(p).st_mode)


def subcasos(casos):
    """Roda cada subcaso independente; uma falha não impede os demais. Falha no fim, com todos os resultados."""
    res, falhas = [], []
    for nome, fn in casos:
        try:
            det = fn()
            res.append(f"{nome}: ok" + (f" ({det})" if det else ""))
        except AssertionError as e:
            falhas.append(f"{nome}: FALHOU {e}")
        except Exception as e:
            falhas.append(f"{nome}: ERRO {type(e).__name__}: {e}")
    assert not falhas, " | ".join(falhas + res)
    return " | ".join(res)


def diagnostico(d):
    """Para cada .age: o motivo que o próprio script dá ao avaliar o comprovante (sem conteúdo)."""
    spec = importlib.util.spec_from_file_location("bk", SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
    try:
        return {n[:40]: m._avaliar_em(fd, n)[1] for n in sorted(os.listdir(d)) if n.endswith(".json.age")}
    finally:
        os.close(fd)


def processos_com(texto):
    achados = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit(): continue
        try:
            cmd = pathlib.Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if texto in cmd and "testar_backup" not in cmd:
            achados.append(int(pid))
    return achados


def arvore_rss(pid):
    """Soma do RSS (KiB) do processo e de todos os descendentes."""
    filhos = {}
    for p in os.listdir("/proc"):
        if not p.isdigit(): continue
        try:
            st = pathlib.Path(f"/proc/{p}/stat").read_text()
            ppid = int(st.rsplit(")", 1)[1].split()[1])
            filhos.setdefault(ppid, []).append(int(p))
        except (OSError, IndexError, ValueError):
            continue
    total, pilha = 0, [pid]
    while pilha:
        x = pilha.pop()
        try:
            for ln in pathlib.Path(f"/proc/{x}/status").read_text().splitlines():
                if ln.startswith("VmRSS:"):
                    total += int(ln.split()[1])
        except OSError:
            pass
        pilha.extend(filhos.get(x, []))
    return total


def rodar_medindo(base, **kw):
    p = rodar(base, esperar=False, **kw)
    pico = [0]
    def amostrar():
        while p.poll() is None:
            pico[0] = max(pico[0], arvore_rss(p.pid)); time.sleep(0.01)
    th = threading.Thread(target=amostrar); th.start()
    out, err = p.communicate(); th.join()
    LOGS.append(out + err)
    return p.returncode, out, err, round(pico[0] / 1024, 1)


SOMENTE = [x.strip() for x in os.environ.get("TESTES_SOMENTE", "").split(",") if x.strip()]


def teste(nome):
    def deco(fn):
        if SOMENTE and nome.split(".")[0] not in SOMENTE:
            return fn
        try:
            resultados.append((nome, "PASSOU", fn() or ""))
        except AssertionError as e:
            resultados.append((nome, "FALHOU", str(e)))
        except Exception as e:
            resultados.append((nome, "ERRO", f"{type(e).__name__}: {e}"))
        return fn
    return deco


# ================= Grupos do relatório =================

@teste("G1. Dois destinatários")
def _():
    b = cenario(); p = rodar(b); d = b / "bk"
    assert p.returncode == 0, (p.returncode, p.stderr[-300:])
    c = completos(d); assert len(c) == 1, arquivos(d)
    cab = (d / c[0]).read_bytes()[:600]
    assert cab.startswith(b"age-encryption.org/v1\n") and cab.count(b"\n-> X25519 ") == 2
    comp = comprovante(d, c[0])
    assert comp["destinatarios_impressao"] == [hashlib.sha256(P1.encode()).hexdigest()[:12], hashlib.sha256(P2.encode()).hexdigest()[:12]]
    return "saída 0; arquivo .age com 2 estrofes X25519; comprovante com as 2 impressões"


@teste("G2. Descriptografia independente com cada chave + hashes distintos")
def _():
    b = cenario(); rodar(b); d = b / "bk"; nome = completos(d)[0]; comp = comprovante(d, nome)
    r1, t1 = decifrar(d / nome, K1); r2, t2 = decifrar(d / nome, K2)
    assert r1 == 0 and r2 == 0 and t1 == t2
    assert hashlib.sha256(t1).hexdigest() == comp["sha256_claro"] and len(t1) == comp["bytes_claro"]
    ini, fim = comp["conteudo_bytes"]
    assert hashlib.sha256(t1[ini:fim]).hexdigest() == comp["sha256_conteudo"]
    j = json.loads(t1)
    assert j["rodape"]["sha256_conteudo"] == comp["sha256_conteudo"] and j["rodape"]["contagens"] == comp["contagens"]
    assert "sha256_claro" not in j["rodape"] and "sha256_cifrado" not in j["rodape"], "dependência circular"
    assert len({comp["sha256_conteudo"], comp["sha256_claro"], comp["sha256_cifrado"]}) == 3
    fonte = json.loads((b / "db.json").read_text())["tabelas"]
    assert all(j["tabelas"][t] == fonte[t]["rows"] for t in fonte)
    return "cada chave abre sozinha; SHA-256 do conteúdo, do arquivo aberto e do cifrado conferem e são distintos; dados iguais à fonte"


@teste("G3. Arquivo adulterado")
def _():
    b = cenario(); rodar(b); d = b / "bk"; nome = completos(d)[0]
    for pos in ("meio", "fim"):
        x = bytearray((d / nome).read_bytes()); i = len(x) // 2 if pos == "meio" else len(x) - 1
        x[i] ^= 0x01; f = RAIZ / f"adulterado-{pos}.age"; f.write_bytes(bytes(x))
        assert decifrar(f, K1)[0] != 0
    spec = importlib.util.spec_from_file_location("bk", SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    assert m.comprovado(d / nome) is not None
    x = bytearray((d / nome).read_bytes()); x[-1] ^= 1; (d / nome).write_bytes(bytes(x))
    assert m.comprovado(d / nome) is None
    return "1 byte trocado (meio e fim): age recusa; a rotação deixa de reconhecer o arquivo como comprovado"


@teste("G4. Chave incorreta")
def _():
    b = cenario(); rodar(b); d = b / "bk"
    assert decifrar(d / completos(d)[0], K3)[0] != 0
    return "uma terceira chave não abre o arquivo"


@teste("G5. Destinatários inválidos (antes de consultar o conector)")
def _():
    bech = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
    ruim_checksum = P2[:-1] + (bech[(bech.index(P2[-1]) + 1) % 32])
    casos = {
        "duplicados": arquivo_dest([P1, P1], "d1"), "um só": arquivo_dest([P1], "d2"),
        "três": arquivo_dest([P1, P2, P3], "d3"), "formato inválido": arquivo_dest([P1, "age1xyz"], "d4"),
        "checksum inválido": arquivo_dest([P1, ruim_checksum], "d5"),
        "chave privada": arquivo_dest([P1, P2, K1.read_text().strip().splitlines()[-1]], "d6"),
        "permissão 666": arquivo_dest([P1, P2], "d7", 0o666),
    }
    lnk = RAIZ / "d8"; lnk.symlink_to(DEST_OK); casos["link simbólico"] = lnk
    msgs = {}
    for nome, arq in casos.items():
        b = cenario(); p = rodar(b, destinatarios=arq)
        assert p.returncode == 2, (nome, p.returncode, p.stderr)
        assert chamadas(b) == 0, (nome, "conector chamado")
        assert arquivos(b / "bk") == [], (nome, "gravou algo")
        assert "AGE-SECRET-KEY" not in p.stderr + p.stdout
        msgs[nome] = p.stderr.strip()[:60]
    b = cenario(); p = rodar(b, extra_env={"SB_AGE_RECIPIENTS_FILE": None})
    assert p.returncode == 2 and chamadas(b) == 0
    return f"{len(casos) + 1} casos: saída 2, conector nunca chamado, nada gravado, chave privada nunca ecoada"


@teste("G6. Interrupção (SIGTERM e SIGKILL) e encerramento dos subprocessos")
def _():
    b = cenario(); d = b / "bk"
    assert rodar(b).returncode == 0; valido = {n: (d / n).read_bytes() for n in arquivos(d)}
    p = rodar(b, delay=1.0, esperar=False); time.sleep(2.5)
    p.send_signal(signal.SIGTERM); out, err = p.communicate(timeout=30); LOGS.append(out + err)
    assert p.returncode == 1 and "interrompido" in err, (p.returncode, err[-200:])
    time.sleep(0.5)
    assert processos_com(str(FAKE)) == [] and processos_com(P1) == [], "subprocesso sobrou após SIGTERM"
    assert not [n for n in arquivos(d) if n.endswith(".tmp")]
    assert {n: (d / n).read_bytes() for n in arquivos(d)} == valido
    p = rodar(b, delay=1.0, esperar=False); time.sleep(2.5); p.kill(); p.communicate()
    time.sleep(1.5)
    assert processos_com(str(FAKE)) == [] and processos_com(P1) == [], "subprocesso sobrou após SIGKILL (PDEATHSIG)"
    sobras = [n for n in arquivos(d) if n.endswith(".tmp")]
    for n in sobras:
        assert (d / n).read_bytes()[:22] == b"age-encryption.org/v1\n" or (d / n).stat().st_size == 0, "temporário em texto aberto"
    p2 = rodar(b); assert p2.returncode == 0 and not [n for n in arquivos(d) if n.endswith(".tmp")]
    return f"SIGTERM: saída 1, temporário removido, subprocessos encerrados; SIGKILL: subprocessos mortos pelo PDEATHSIG, {len(sobras)} temporário(s) cifrado(s) descartado(s) na execução seguinte"


@teste("G7. Falha de criptografia (nada gravado, nada aberto)")
def _():
    fakes = {}
    def fake(nome, corpo):
        f = RAIZ / f"age-{nome}"; f.write_text("#!" + sys.executable + "\nimport sys\n" + corpo); os.chmod(f, 0o700); fakes[nome] = f
    fake("falha", "if '--version' in sys.argv: print('v1.4.0'); sys.exit(0)\nd=sys.stdin.buffer.read()\nsys.exit(0 if not d else 1)\n")
    fake("antigo", "print('v1.0.0')\n")
    fake("lixo", "if '--version' in sys.argv: print('v1.4.0'); sys.exit(0)\nd=sys.stdin.buffer.read()\nsys.stdout.buffer.write(b'nao e age'*10)\n")
    fake("um-dest", "if '--version' in sys.argv: print('v1.4.0'); sys.exit(0)\nd=sys.stdin.buffer.read()\nsys.stdout.buffer.write(b'age-encryption.org/v1\\n-> X25519 abc\\nzz\\n--- xyz\\n'+b'\\0'*100)\n")
    b = cenario(); d = b / "bk"; assert rodar(b).returncode == 0; valido = {n: (d / n).read_bytes() for n in arquivos(d)}
    for nome, esperado in (("falha", 1), ("lixo", 1), ("um-dest", 1), ("antigo", 2)):
        p = rodar(b, age=fakes[nome])
        assert p.returncode == esperado, (nome, p.returncode, p.stderr[-200:])
        assert {n: (d / n).read_bytes() for n in arquivos(d)} == valido, (nome, arquivos(d))
    p = rodar(b, age=RAIZ / "nao-existe"); assert p.returncode == 2 and chamadas(b) >= 0
    return "age que falha, que escreve lixo, com 1 destinatário: saída 1 sem gravar; versão antiga e age ausente: saída 2; backup válido intacto"


@teste("G8. Falta de espaço")
def _():
    grande = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "x" * 200} for i in range(1, 4001)]}}
    b = cenario(db(grande)); d = b / "bk"
    assert rodar(b, extra_env={"SB_BACKUP_MAX_RESPOSTA_MB": "8"}).returncode == 0; valido = {n: (d / n).read_bytes() for n in arquivos(d)}
    p = rodar(b, extra_env={"TESTE_FSIZE": str(64 * 1024)})
    assert p.returncode == 1, (p.returncode, p.stderr[-200:])
    assert {n: (d / n).read_bytes() for n in arquivos(d)} == valido and not [n for n in arquivos(d) if n.endswith(".tmp")]
    p = rodar(b, extra_env={"SB_BACKUP_MIN_LIVRE_MB": str(10 ** 9)})
    assert p.returncode == 2 and "espaço livre" in p.stderr
    return "limite de tamanho de arquivo no meio da escrita: saída 1, nada gravado, válido intacto; espaço mínimo: saída 2"


@teste("G9. Limite de memória (medido: processo + subprocessos + JSON)")
def _():
    grande = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "texto": "registro fictício " + "y" * 180} for i in range(1, 30001)]}}
    b = cenario(db(grande)); d = b / "bk"
    rc1, o1, e1, pico_padrao = rodar_medindo(b)
    assert rc1 == 0, e1[-300:]
    rc2, o2, e2, pico_1mb = rodar_medindo(b, extra_env={"SB_BACKUP_MAX_RESPOSTA_MB": "1"})
    assert rc2 == 0, e2[-300:]
    nome2 = o2.splitlines()[0].split(" | ")[0].strip()
    j = comprovante(d, nome2)
    assert j["contagens"]["audit_log"] == 30000 and j["consistencia"].startswith("consultas separadas"), j["consistencia"]
    MEMORIA.update({"dados de teste (MB, JSON)": round(len((b / "db.json").read_bytes()) / 1e6, 1),
                    "pico total com teto padrão 8 MB": pico_padrao, "pico total com teto de 1 MB": pico_1mb,
                    "linha do script (teto 1 MB)": [ln for ln in o2.splitlines() if ln.startswith("memória")][0]})
    assert pico_1mb < 150 and pico_padrao < 200, MEMORIA
    return f"~{MEMORIA['dados de teste (MB, JSON)']} MB de dados: pico {pico_padrao} MB (teto 8 MB) e {pico_1mb} MB (teto 1 MB, com páginas reduzidas)"


@teste("G10. Falha do conector")
def _():
    out = []
    for modos in ("crash_conn", "fail_all", "cut:profiles,snapfail", "fail_table:kids_progress"):
        b = cenario(); d = b / "bk"; p = rodar(b, modos)
        assert p.returncode == 1, (modos, p.returncode)
        inc = incompletos(d); assert len(inc) == 1 and completos(d) == [], (modos, arquivos(d))
        rc, txt = decifrar(d / inc[0], K1); assert rc == 0
        j = json.loads(txt); assert j["rodape"]["status"] == "incompleto" and j["rodape"]["erros"]
        out.append(modos.split(":")[0])
    return "conector quebrado, falha total, JSON cortado, falha parcial: saída 1, -INCOMPLETO cifrado (abre com a chave) e sem comprovante"


@teste("G11. Preservação dos backups anteriores (rotação desligada por padrão)")
def _():
    b = cenario(); d = b / "bk"; d.mkdir(mode=0o700)
    antigos = {"backup-2026-12-01.json": '{"tabelas":{"x":[{"nome":"Pessoa Ficticia antiga"}]}}',
               "backup-2026-12-02T00-00-00Z-aaaaaaaaaaaa.json": "{}",
               "backup-2026-12-03T00-00-00Z-bbbbbbbbbbbb.json.age": "age-encryption.org/v1\nsem comprovante",
               "notas.txt": "nao mexer"}
    for n, c in antigos.items(): (d / n).write_text(c); os.chmod(d / n, 0o600)
    for _ in range(4): assert rodar(b).returncode == 0; time.sleep(1.05)
    assert len(completos(d)) == 4 and all((d / n).read_text() == c for n, c in antigos.items())
    rot = []
    for _ in range(2):
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "2"}); assert p.returncode == 0, p.stderr[-300:]
        rot += [l for l in p.stdout.splitlines() if l.startswith("rotação")]; time.sleep(1.05)
    assert len(completos(d)) == 2, (completos(d), rot, diagnostico(d))
    assert all((d / n).read_text() == c for n, c in antigos.items())
    for _ in range(3): assert rodar(b, "fail_all", extra_env={"SB_BACKUP_ROTACAO": "2"}).returncode == 1
    assert len(completos(d)) == 2
    return "sem rotação: 4 completos + antigos intactos; com rotação 2: só os completos .age comprovados giram; falhas não apagam; .json antigos e arquivos sem comprovante nunca tocados"


@teste("G13. Consistência de contagens e hashes (instantâneo, por tabela e páginas)")
def _():
    grande = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "z"} for i in range(1, 6001)]}}
    res = []
    for modos, esperado in (("", "instantâneo"), ("snapfail", "consultas separadas"), ("snapfail,short", "consultas separadas")):
        b = cenario(db(grande)); d = b / "bk"; p = rodar(b, modos); assert p.returncode == 0, (modos, p.stderr[-200:])
        nome = completos(d)[0]; comp = comprovante(d, nome); rc, txt = decifrar(d / nome, K2)
        j = json.loads(txt); fonte = json.loads((b / "db.json").read_text())["tabelas"]
        assert comp["consistencia"].startswith(esperado), comp["consistencia"]
        assert all(j["tabelas"][t] == fonte[t]["rows"] for t in fonte) and comp["contagens"]["audit_log"] == 6000
        assert hashlib.sha256(txt).hexdigest() == comp["sha256_claro"]
        res.append(esperado)
    return "instantâneo único, por tabela e páginas curtas da API: dados idênticos à fonte e hashes conferidos"


@teste("G14. Swap: só protegida comprovadamente (simulada) + notebook real")
def _():
    esperados = {"nenhuma": 0, "zram": 0, "dm-crypt": 0, "zram-apoio": 2, "zram-sem-info": 2, "particao": 2,
                 "arquivo": 2, "dm-uuid-so": 2, "dm-null": 2, "dm-linear": 2, "dm-linear-uuid": 2}
    for tipo, cod in esperados.items():
        b = cenario(); p = rodar(b, swap=swap_simulada(tipo))
        assert p.returncode == cod, (tipo, p.returncode, p.stderr[-200:])
        if cod == 2: assert chamadas(b) == 0, (tipo, "conector chamado")
    ilegivel = (str(RAIZ / "nao-existe"), SWAP_OK[1], SWAP_OK[2])
    b = cenario(); p = rodar(b, swap=ilegivel); assert p.returncode == 2 and chamadas(b) == 0
    b = cenario(); p = rodar(b, direto=True)
    real = pathlib.Path("/proc/swaps").read_text()
    disco = any(ln.split()[0].startswith("/dev/") and not os.path.basename(ln.split()[0]).startswith("zram")
                for ln in real.splitlines()[1:] if ln.strip())
    if disco:
        assert p.returncode == 2 and "swap" in p.stderr and chamadas(b) == 0, (p.returncode, p.stderr)
    src = SCRIPT.read_text()
    corpo = src[src.index("def verificar_swap"):src.index("def dentro_de_repositorio")]
    assert "environ" not in corpo, "a verificação da swap não pode depender de variável de ambiente"
    return (f"{len(esperados) + 1} cenários simulados corretos (zram sem apoio, sem swap e dm-crypt com tabela ok; "
            f"zram com disco de apoio, partição, arquivo, dm só com uuid, cipher_null, linear e ilegível recusados antes do conector); "
            f"notebook real{' (swap em disco)' if disco else ''}: saída {p.returncode}, conector não chamado; nenhuma variável de ambiente na verificação")


@teste("G15. Core dump impedido (processo e subprocessos)")
def _():
    b = cenario(); p = rodar(b, delay=1.5, esperar=False); time.sleep(1.0)
    vistos = []
    for _ in range(30):
        pids = [p.pid] + processos_com(str(FAKE)) + processos_com(P1)  # script, conector e age
        for pid in pids:
            try:
                lim = pathlib.Path(f"/proc/{pid}/limits").read_text()
                linha = [l for l in lim.splitlines() if l.startswith("Max core file size")][0]
                vistos.append((pid, linha.split()[4:6]))
            except (OSError, IndexError):
                pass
        if len({v[0] for v in vistos}) >= 3: break
        time.sleep(0.1)
    # O processo do script é marcado como não "dumpable": /proc/<pid>/environ passa a pertencer ao root.
    try:
        dono = os.stat(f"/proc/{p.pid}/environ").st_uid
    except OSError:
        dono = None
    p.communicate()
    assert vistos and all(v[1] == ["0", "0"] for v in vistos), vistos
    assert dono == 0, dono
    return f"limite de core = 0 em {len({v[0] for v in vistos})} processos (script, conector e age); processo do script não 'dumpable'"


@teste("G16. Logs sanitizados")
def _():
    fake = RAIZ / "age-tagarela"
    fake.write_text("#!" + sys.executable + "\nimport sys,subprocess\nsys.stderr.write('vazamento SEGREDO-123\\n')\n"
                    f"r=subprocess.run([{AGE!r}]+sys.argv[1:],stdin=sys.stdin,stdout=sys.stdout)\nsys.exit(r.returncode)\n")
    os.chmod(fake, 0o700)
    b = cenario(); p = rodar(b, "fail_table:profiles", age=fake)
    texto = p.stdout + p.stderr
    assert not [m for m in MARCADORES if m in texto], texto[-300:]
    return "conector e age que escrevem segredos no stderr: nada aparece na saída do backup"


@teste("A10. Caminhos, dono, permissões e links antes de criar arquivos")
def _():
    out = []
    b = cenario(); alvo = RAIZ / "alvo-real"; alvo.mkdir(mode=0o700); lnk = RAIZ / "pasta-link"; lnk.symlink_to(alvo)
    p = rodar(b, dest=lnk); assert p.returncode == 2 and chamadas(b) == 0 and not list(alvo.iterdir())
    mae = RAIZ / "mae-aberta"; mae.mkdir(); os.chmod(mae, 0o777)
    p = rodar(b, dest=mae / "bk"); assert p.returncode == 2 and not (mae / "bk").exists()
    p = rodar(b, dest=RAIZ / "nao" / "existe" / "bk"); assert p.returncode == 2
    repo = RAIZ / "repo"; (repo / ".git").mkdir(parents=True)
    p = rodar(b, dest=repo / "bk"); assert p.returncode == 2 and not (repo / "bk").exists()
    p = rodar(b, extra_env={"SB_BACKUP_DIR": None}); assert p.returncode == 2
    d = RAIZ / "trava-link"; d.mkdir(mode=0o700); (d / ".backup.lock").symlink_to(RAIZ / "qualquer")
    p = rodar(b, dest=d); assert p.returncode == 2 and not (RAIZ / "qualquer").exists()
    return "pasta com link, mãe gravável por todos, mãe inexistente, dentro de repositório Git, sem SB_BACKUP_DIR e trava como link: saída 2 sem criar nada"


# ================= Regressão do PR #28 (adaptada) =================

@teste("R1. Backup completo")
def _():
    b = cenario(); p = rodar(b); d = b / "bk"
    assert p.returncode == 0 and len(completos(d)) == 1
    j = json.loads(decifrar(d / completos(d)[0], K1)[1])
    assert j["rodape"]["status"] == "completo" and j["rodape"]["contagens"] == {"kids_progress": 1, "profiles": 5, "push_subscriptions": 0}
    assert "não é backup integral" in j["tipo"] and len(j["nao_inclui"]) == 6
    return "saída 0; instantâneo único; 3 tabelas"


@teste("R2. Falha total")
def _():
    b = cenario(); d = b / "bk"; rodar(b); antes = completos(d)
    p = rodar(b, "fail_all"); assert p.returncode == 1 and completos(d) == antes and len(incompletos(d)) == 1
    return "saída 1; INCOMPLETO cifrado; válido anterior intacto"


@teste("R3. Falha parcial")
def _():
    b = cenario(); d = b / "bk"; p = rodar(b, "fail_table:kids_progress")
    j = json.loads(decifrar(d / incompletos(d)[0], K1)[1])
    assert p.returncode == 1 and set(j["tabelas"]) == {"profiles", "push_subscriptions"} and "kids_progress" in j["rodape"]["erros"]
    return "saída 1; tabelas boas exportadas; falha listada"


@teste("R4. Falha na descoberta")
def _():
    b = cenario(); d = b / "bk"; p = rodar(b, "fail_discovery")
    j = json.loads(decifrar(d / incompletos(d)[0], K1)[1])
    assert p.returncode == 1 and j["rodape"]["tabelas_descobertas"] is None
    return "saída 1; lista antiga só como tentativa, INCOMPLETO"


@teste("R5. Divergência de contagem")
def _():
    g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i} for i in range(1, 6001)]}}
    b = cenario(db(g)); d = b / "bk"; p = rodar(b, "grow:audit_log,snapfail")
    j = json.loads(decifrar(d / incompletos(d)[0], K1)[1])
    assert p.returncode == 1 and "mudou durante" in j["rodape"]["erros"]["audit_log"] and "audit_log" in j["rodape"]["tabelas_parciais"]
    return "tabela paginada que muda → INCOMPLETO (marcada como parcial)"


@teste("R6. Resultado truncado")
def _():
    b = cenario(); d = b / "bk"; p = rodar(b, "trunc:profiles")
    j = json.loads(decifrar(d / incompletos(d)[0], K1)[1])
    assert p.returncode == 1 and "contagem divergente" in j["rodape"]["erros"]["profiles"]
    return "lista cortada detectada; JSON cortado coberto em G10"


@teste("R7. Tabela vazia")
def _():
    b = cenario(); d = b / "bk"; p = rodar(b, "snapfail,asstring")
    j = json.loads(decifrar(d / completos(d)[0], K1)[1])
    assert p.returncode == 0 and j["tabelas"]["push_subscriptions"] == []
    return "[] com contagem 0; JSON como texto aceito"


@teste("R8. Muitos registros")
def _():
    g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "acao": "login"} for i in range(1, 60001)]}}
    b = cenario(db(g)); d = b / "bk"; p = rodar(b)
    j = json.loads(decifrar(d / completos(d)[0], K1)[1])
    assert p.returncode == 0 and [r["id"] for r in j["tabelas"]["audit_log"]] == list(range(1, 60001))
    nob = {"semchave": {"pk": None, "rows": [{"v": i} for i in range(6000)]}}
    b2 = cenario(db(dict(g, **nob))); p2 = rodar(b2); assert p2.returncode == 1
    return "60.000 em páginas, sem perda nem repetição; tabela grande sem chave primária → INCOMPLETO"


@teste("R9. Falhas consecutivas")
def _():
    b = cenario(); d = b / "bk"
    for _ in range(3): assert rodar(b).returncode == 0; time.sleep(1.05)
    v = {n: (d / n).read_bytes() for n in completos(d)}
    for _ in range(10): assert rodar(b, "fail_all").returncode == 1
    assert {n: (d / n).read_bytes() for n in completos(d)} == v and len(incompletos(d)) == 10
    return "válidos intactos; com rotação desligada, nenhum incompleto é apagado"


@teste("R10. Execuções simultâneas")
def _():
    b = cenario(); d = b / "bk"
    a = rodar(b, delay=0.6, esperar=False); time.sleep(0.4); c = rodar(b, delay=0.6, esperar=False)
    oa, ea = a.communicate(); oc, ec = c.communicate(); LOGS.extend([oa + ea, oc + ec])
    assert sorted([a.returncode, c.returncode]) == [0, 3] and len(completos(d)) == 1
    return "uma 0, a outra 3"


@teste("R13. Permissões")
def _():
    b = cenario(); d = b / "bk"; d.mkdir(); os.chmod(d, 0o775)
    viz = b / "outra"; viz.mkdir(); os.chmod(viz, 0o775)
    notas = d / "notas.txt"; notas.write_text("x"); os.chmod(notas, 0o664)
    p = rodar(b); assert p.returncode == 0 and modo(d) == 0o700
    for n in arquivos(d): assert modo(d / n) == 0o600, n
    assert modo(d / ".backup.lock") == 0o600 and modo(notas) == 0o664 and modo(viz) == 0o775
    return "pasta 700, arquivos 600; outros arquivos e pastas intocados"


@teste("R16. ard.json continua válido e sem e-mail")
def _():
    j = json.loads((SCRIPT.parent / ".well-known" / "ard.json").read_text(encoding="utf-8"))
    assert "email" not in json.dumps(j)
    return "inalterado por este PR"


@teste("S1. Swap do Muse (disco virtual do anfitrião + /home em LUKS2) e arquivo externo")
def _():
    msgs = {}
    for tipo, trecho in (("muse", "disco virtual"), ("arquivo-externo", "inacessível")):
        b = cenario(); p = rodar(b, swap=swap_simulada(tipo))
        assert p.returncode == 2 and chamadas(b) == 0 and arquivos(b / "bk") == [], (tipo, p.returncode, p.stderr)
        assert trecho in p.stderr, (tipo, p.stderr)
        msgs[tipo] = trecho
    return "swap gerenciada pelo anfitrião recusada como não verificável, mesmo com o /home em LUKS2; arquivo de apoio inacessível recusado; conector nunca chamado"


@teste("M1. Memória insuficiente, cgroup e pressão (antes do conector)")
def _():
    casos = {"pouca memória (120 MB)": memoria_simulada(120),
             "cgroup com folga de 100 MB": memoria_simulada(4000, cg_max=300, cg_atual=200),
             "pressão alta (full avg10 = 20%)": memoria_simulada(4000, full_avg10=20.0),
             "meminfo ilegível": dict(MEM_OK, TESTE_MEMINFO=str(RAIZ / "nao-existe"))}
    for nome, mem in casos.items():
        b = cenario(); p = rodar(b, extra_env=mem)
        assert p.returncode == 2 and chamadas(b) == 0 and arquivos(b / "bk") == [], (nome, p.returncode, p.stderr)
    b = cenario(); p = rodar(b, extra_env=memoria_simulada(4000, cg_max=2000, cg_atual=100)); assert p.returncode == 0
    b = cenario(); p = rodar(b, extra_env={"SB_BACKUP_MIN_MEMORIA_MB": "100"}); assert p.returncode == 2 and chamadas(b) == 0
    b = cenario(); p = rodar(b, extra_env=dict(memoria_simulada(300), SB_BACKUP_MIN_MEMORIA_MB="500")); assert p.returncode == 2
    b = cenario(); p = rodar(b, extra_env=memoria_simulada(235)); assert p.returncode == 0, p.stderr
    return "pouca memória, cgroup apertado, pressão alta e meminfo ilegível: saída 2 sem conector; mínimo não pode ser reduzido abaixo de 160 MB, só aumentado; 235 MB (valor do Muse) passa quando medidos no momento"


@teste("M2. Falta de memória no meio da exportação (MemoryError) e encerramento inesperado")
def _():
    b = cenario(); d = b / "bk"; assert rodar(b).returncode == 0; valido = {n: (d / n).read_bytes() for n in arquivos(d)}
    p = rodar(b, extra_env={"TESTE_FALHA": "memoria"})
    assert p.returncode == 1 and "MemoryError" in p.stderr, (p.returncode, p.stderr[-200:])
    assert {n: (d / n).read_bytes() for n in arquivos(d)} == valido and not [n for n in arquivos(d) if n.endswith(".tmp")]
    time.sleep(0.5); assert processos_com(str(FAKE)) == [] and processos_com(P1) == []
    return "MemoryError durante a exportação: saída 1, nada gravado, nenhum subprocesso sobrando, válido intacto (encerramento abrupto coberto em G6)"


@teste("I1. Falha entre o arquivo cifrado e o comprovante")
def _():
    out = []
    for falha in ("comprovante-erro", "comprovante-morte"):
        b = cenario(); d = b / "bk"
        p = rodar(b, extra_env={"TESTE_FALHA": falha})
        assert p.returncode in (1, 137), (falha, p.returncode)
        ages = [n for n in arquivos(d) if n.endswith(".json.age")]
        assert len(ages) == 1 and completos(d) == [], (falha, arquivos(d))
        spec = importlib.util.spec_from_file_location("bk", SCRIPT); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        assert m.comprovado(d / ages[0]) is None
        rot = []
        for _ in range(3):
            pr = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1"}); assert pr.returncode == 0, pr.stderr[-300:]
            rot += [l for l in pr.stdout.splitlines() if l.startswith("rotação")]; time.sleep(1.05)
        assert (d / ages[0]).exists() and len(completos(d)) == 1, (arquivos(d), rot, diagnostico(d))
        out.append(f"{falha}: saída {p.returncode}")
    return "; ".join(out) + " — o .age sem comprovante nunca conta como válido e nunca é apagado pela rotação"


@teste("I2. Comprovante não promete restauração")
def _():
    b = cenario(); d = b / "bk"; rodar(b); c = comprovante(d, completos(d)[0])
    assert "não garante que a restauração funcione" in c["observacao"] and c["limitacoes_consistencia"] is None
    b = cenario(); d = b / "bk"; rodar(b, "snapfail"); c = comprovante(d, completos(d)[0])
    assert "consultas separadas" in c["limitacoes_consistencia"] and c["tabelas_paginadas"] == []
    return "observação explícita no comprovante; limitação de consistência registrada quando não há instantâneo único"


@teste("K1. Geração explícita de chaves clássicas conforme a versão do age-keygen")
def _():
    for pub in (P1, P2, P3):
        assert RE_X25519.match(pub) and not pub.startswith("age1pq"), "chave de teste não é X25519 clássica"
    detalhe = f"método: {METODO_CHAVES}; 3 chaves descartáveis conferidas como X25519 (age1 + 58)"
    if KEYGEN_PQ:
        _, pq = nova_chave("k-pq-padrao", classica=False)
        detalhe += f"; padrão desta versão gera {'pós-quântica (age1pq1…)' if pq.startswith('age1pq1') else 'outro formato'}"
    else:
        detalhe += "; esta versão não tem -pq (não gera pós-quântico)"
    return detalhe


@teste("K2. Destinatário pós-quântico recusado com mensagem específica, sem eco e sem conector")
def _():
    bech = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
    sintetico = "age1pq1" + "".join(bech[(i * 7) % 32] for i in range(1950))
    casos = {"sintético (formato age1pq1)": sintetico}
    if KEYGEN_PQ:
        casos["real do age-keygen (padrão)"] = nova_chave("k-pq", classica=False)[1]
    for nome, pq in casos.items():
        for ordem in ([P1, pq], [pq, P2]):
            b = cenario(); p = rodar(b, destinatarios=arquivo_dest(ordem, f"pq-{len(LOGS)}"))
            texto = p.stdout + p.stderr
            assert p.returncode == 2 and chamadas(b) == 0 and arquivos(b / "bk") == [], (nome, p.returncode, p.stderr)
            assert "PÓS-QUÂNTICO" in p.stderr and "SOMENTE destinatários X25519" in p.stderr, p.stderr
            assert pq not in texto and pq[:30] not in texto, "a chave recebida foi impressa"
    falta = "" if KEYGEN_PQ else "; com chave pós-quântica REAL: só no age-keygen 1.4+ (validação no Muse)"
    return f"{len(casos)} variante(s) × 2 posições: saída 2, mensagem específica, chave não impressa, conector nunca chamado{falta}"


@teste("K3. Plugin e SSH recusados como formato não suportado")
def _():
    casos = {"plugin": "age1yubikey1" + "q" * 60, "ssh": "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFakeChaveDeTeste comentario"}
    for nome, rec in casos.items():
        b = cenario(); p = rodar(b, destinatarios=arquivo_dest([P1, rec], f"x-{nome}"))
        assert p.returncode == 2 and chamadas(b) == 0, (nome, p.returncode, p.stderr)
        assert "NÃO SUPORTADO" in p.stderr and rec not in p.stdout + p.stderr, p.stderr
    return "saída 2, mensagem de formato não suportado, sem eco, sem conector"


@teste("K4. Checksum continua validado pelo próprio age")
def _():
    bech = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
    ruim = P2[:-1] + bech[(bech.index(P2[-1]) + 1) % 32]
    assert RE_X25519.match(ruim)
    b = cenario(); p = rodar(b, destinatarios=arquivo_dest([P1, ruim], "chk"))
    assert p.returncode == 2 and chamadas(b) == 0 and "o age recusou o destinatário 2" in p.stderr, p.stderr
    return "formato X25519 válido com checksum errado: recusado pelo age, antes do conector"



def rodar_py(codigo, extra_env=None, timeout=120):
    """Executa um trecho de teste que importa o script (só no ambiente de teste)."""
    env = dict(os.environ, TMPDIR=str(TMPDIR), **(extra_env or {}))
    cab = ("import importlib.util, os, sys, json\n"
           f"spec = importlib.util.spec_from_file_location('bk', {str(SCRIPT)!r}); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n")
    p = subprocess.run([sys.executable, "-c", cab + codigo], env=env, capture_output=True, text=True, timeout=timeout)
    LOGS.append(p.stdout + p.stderr)
    return p


def vivo(pid):
    try:
        st = pathlib.Path(f"/proc/{pid}/stat").read_text()
        return st.rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


@teste("R27. Publicação atômica sem sobrescrever (sem os.replace)")
def _():
    assert "os.replace" not in SCRIPT.read_text(), "fallback com os.replace ainda existe"
    d = pathlib.Path(tempfile.mkdtemp(prefix="pub-", dir=RAIZ))
    codigo = f"""
d = {str(d)!r}
fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY); pasta = m.Pasta(m.pathlib.Path(d), fd)
def arq(n, c): open(os.path.join(d, n), 'w').write(c)
res = {{}}
arq('t1.tmp', 'novo'); arq('final1', 'ANTIGO')
try: m.publicar(pasta, 't1.tmp', 'final1'); res['colisao'] = 'publicou'
except m.FalhaCripto: res['colisao'] = open(os.path.join(d, 'final1')).read()
real = os.link
def sem_link(*a, **k): raise PermissionError('sem link')
os.link = sem_link
arq('t2.tmp', 'conteudo2')
m.publicar(pasta, 't2.tmp', 'final2'); res['renameat2'] = (open(os.path.join(d, 'final2')).read(), os.path.exists(os.path.join(d, 't2.tmp')))
arq('t3.tmp', 'x'); arq('final3', 'ANTIGO3')
try: m.publicar(pasta, 't3.tmp', 'final3'); res['renameat2_colisao'] = 'publicou'
except m.FalhaCripto: res['renameat2_colisao'] = open(os.path.join(d, 'final3')).read()
m._renomear_sem_sobrescrever = lambda *a: False
arq('t4.tmp', 'y')
try: m.publicar(pasta, 't4.tmp', 'final4'); res['sem_mecanismo'] = 'publicou'
except m.FalhaCripto: res['sem_mecanismo'] = os.path.exists(os.path.join(d, 'final4'))
os.link = real
print(json.dumps(res))
"""
    p = rodar_py(codigo); assert p.returncode == 0, p.stderr[-400:]
    r = json.loads(p.stdout.strip().splitlines()[-1])
    assert r == {"colisao": "ANTIGO", "renameat2": ["conteudo2", False], "renameat2_colisao": "ANTIGO3", "sem_mecanismo": False}, r
    return "colisão com link: recusada, destino intacto; sem link: renameat2 NOREPLACE publica; colisão no renameat2: recusada; sem nenhum mecanismo: falha sem publicar"


@teste("R28. Hierarquia de pastas, arquivos e executáveis confiáveis; troca de pasta")
def _():
    base = pathlib.Path(tempfile.mkdtemp(prefix="r28-", dir=RAIZ))  # 700, do próprio usuário
    def aberta_todos():
        a = base / "aberta-todos"; a.mkdir(); os.chmod(a, 0o777); (a / "bk").mkdir(mode=0o700)
        b = cenario(); p = rodar(b, dest=a / "bk")
        assert p.returncode == 2 and chamadas(b) == 0 and modo(a) == 0o777, (p.returncode, p.stderr[-200:])
        return a
    def sticky_terceiro():
        # Sticky 1777 que NÃO é do root: como root, entregue a um terceiro (nobody); como usuário
        # comum, é do próprio usuário. Nos dois casos, recusada (a exceção é só sticky do root).
        st = base / "sticky-nao-root"; st.mkdir(); os.chmod(st, 0o1777)
        if os.getuid() == 0:
            os.chown(st, 65534, 65534)
        p = rodar(cenario(), dest=st / "bk")
        assert p.returncode == 2 and not (st / "bk").exists(), p.stderr[-200:]
        return f"dono uid {os.stat(st).st_uid}"
    def sticky_root():
        # Exceção legítima: pasta sticky 1777 do root (como /tmp). Criada explicitamente quando o teste
        # roda como root; como usuário comum, usa o /tmp do sistema se ele for sticky do root.
        if os.getuid() == 0:
            st = base / "sticky-root"; st.mkdir(); os.chmod(st, 0o1777); alvo = st
        else:
            alvo = pathlib.Path("/tmp")
            sa = os.stat(alvo)
            if not (sa.st_uid == 0 and sa.st_mode & 0o1777 == 0o1777):
                return "não aplicável (sem pasta sticky do root disponível para usuário comum)"
        pasta = pathlib.Path(tempfile.mkdtemp(prefix="r28-sticky-root-", dir=alvo))
        try:
            b = cenario(); p = rodar(b, dest=pasta / "bk")
            assert p.returncode == 0, p.stderr[-300:]
        finally:
            shutil.rmtree(pasta, ignore_errors=True)
        return f"aceita em {'pasta criada pelo root' if os.getuid() == 0 else '/tmp do sistema'}"
    def inseguro(tipo):
        a = base / "aberta-todos"
        if not a.exists():
            a.mkdir(); os.chmod(a, 0o777)
        if tipo == "destinatarios":
            arq = a / "dest.txt"; shutil.copy(DEST_OK, arq); os.chmod(arq, 0o600); kw = {"destinatarios": arq}
        elif tipo == "age":
            arq = a / "age"; shutil.copy(AGE, arq); os.chmod(arq, 0o755); kw = {"age": arq}
        else:
            arq = a / "conector.py"; shutil.copy(FAKE, arq); os.chmod(arq, 0o700); kw = {"conector": arq}
        b = cenario(); p = rodar(b, **kw)
        assert p.returncode == 2 and chamadas(b) == 0, (tipo, p.returncode, p.stderr[-200:])
    def grupo_privado():
        g = base / "grupo-privado"; g.mkdir(); os.chmod(g, 0o770)
        b = cenario(); p = rodar(b, dest=g / "bk"); assert p.returncode == 0, p.stderr[-300:]
    def link():
        alvo = base / "alvo-real"; alvo.mkdir(mode=0o700); lnk = base / "link"; lnk.symlink_to(alvo)
        b = cenario(); p = rodar(b, dest=lnk); assert p.returncode == 2 and not list(alvo.iterdir())
    def troca():
        b = cenario(); d = b / "bk"; p = rodar(b, extra_env={"TESTE_FALHA": "troca-pasta"})
        assert p.returncode == 1 and "trocada" in p.stderr, (p.returncode, p.stderr[-300:])
        assert arquivos(d) == [] and arquivos(pathlib.Path(str(d) + ".movida")) == []
    return subcasos([("ancestral 777", aberta_todos), ("sticky de terceiro", sticky_terceiro),
                     ("sticky do root (legítima)", sticky_root),
                     ("destinatários em pasta insegura", lambda: inseguro("destinatarios")),
                     ("age em pasta insegura", lambda: inseguro("age")),
                     ("conector em pasta insegura", lambda: inseguro("conector")),
                     ("grupo privado", grupo_privado), ("link simbólico", link), ("troca de pasta", troca)])


@teste("R29. Paginação com memória limitada (volumes crescentes e orçamento)")
def _():
    picos = {}
    for n in (20000, 60000, 120000):
        g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "r"} for i in range(1, n + 1)]}}
        b = cenario(db(g)); rc, o, e, pico = rodar_medindo(b, modos="snapfail")
        assert rc == 0, e[-300:]
        proc = float(re.search(r"processo ([0-9.]+) MB", o).group(1))
        picos[n] = {"script": proc, "árvore (inclui o conector falso, que carrega a base inteira)": pico}
    MEMORIA["R29 picos por volume (MB)"] = picos
    assert picos[120000]["script"] - picos[20000]["script"] < 25, picos
    g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "r"} for i in range(1, 60001)]}}
    b = cenario(db(g)); p = rodar(b, "snapfail", extra_env={"TESTE_CONSTANTES": json.dumps({"MAX_CHAVES_PAGINACAO": 30000})})
    j = json.loads(decifrar(b / "bk" / incompletos(b / "bk")[0], K1)[1])
    assert p.returncode == 1 and "orçamento de memória" in j["rodape"]["erros"]["audit_log"]
    resumo = {n: v["script"] for n, v in picos.items()}
    return f"pico do script por volume (registros: MB) {resumo} — cresce só com os resumos de 8 bytes; acima do orçamento: tabela INCOMPLETA, nada em disco em texto aberto"


@teste("R30. Arquivo de destinatários: leitura limitada a 16.385 bytes")
def _():
    grande = RAIZ / "dest-grande"; grande.write_text("# " + "x" * 20000 + "\n" + P1 + "\n" + P2 + "\n"); os.chmod(grande, 0o600)
    b = cenario(); p = rodar(b, destinatarios=grande)
    assert p.returncode == 2 and "grande demais" in p.stderr and chamadas(b) == 0
    corpo = P1 + "\n" + P2 + "\n"; pad = 16384 - len(corpo) - 3
    limite = RAIZ / "dest-limite"; limite.write_text("# " + "y" * pad + "\n" + corpo); os.chmod(limite, 0o600)
    assert limite.stat().st_size == 16384
    b = cenario(); p = rodar(b, destinatarios=limite); assert p.returncode == 0, p.stderr[-300:]
    return "20 KB: recusado antes do conector; exatamente 16.384 bytes: aceito"


@teste("R31. age que deixa de consumir dados: prazo de escrita")
def _():
    travado = RAIZ / "age-travado"
    travado.write_text("#!" + sys.executable + "\nimport sys,time\nif '--version' in sys.argv: print('v1.4.0'); sys.exit(0)\n"
                       "d=sys.stdin.buffer.read(1)\nif not d: sys.exit(0)\ntime.sleep(300)\n")
    os.chmod(travado, 0o700)
    g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "z" * 100} for i in range(1, 3001)]}}
    b = cenario(db(g)); t0 = time.time()
    p = rodar(b, age=travado, extra_env={"TESTE_CONSTANTES": json.dumps({"TEMPO_SEM_PROGRESSO": 2})})
    dt = time.time() - t0
    assert p.returncode == 1 and "parou de consumir" in p.stderr, (p.returncode, p.stderr[-300:])
    assert arquivos(b / "bk") == [] and processos_com(str(travado)) == [], "sobrou arquivo ou processo"
    return f"saída 1 em {dt:.1f}s (prazo de 2s sem progresso), age encerrado, nada publicado"


@teste("R32. Proteção dos subprocessos: PDEATHSIG conferido e netos encerrados")
def _():
    b = cenario(); p = rodar(b, extra_env={"TESTE_FALHA": "pdeathsig"})
    assert p.returncode == 2 and chamadas(b) == 0 and "age" in p.stderr, (p.returncode, p.stderr[-300:])
    netos = RAIZ / "netos.txt"
    b = cenario(); p = rodar(b, "neto", extra_env={"FAKE_NETO": str(netos)}); assert p.returncode == 0
    time.sleep(0.3)
    pids = [int(x) for x in netos.read_text().split()]
    assert pids and not any(vivo(x) for x in pids), "neto sobreviveu ao fim normal"
    netos.write_text("")
    b = cenario(); pr = rodar(b, "neto", delay=1.0, extra_env={"FAKE_NETO": str(netos)}, esperar=False)
    time.sleep(2.5); pr.send_signal(signal.SIGTERM); pr.communicate(timeout=30); time.sleep(0.5)
    pids = [int(x) for x in netos.read_text().split()]
    assert pids and not any(vivo(x) for x in pids), "neto sobreviveu ao SIGTERM"
    netos.write_text("")
    b = cenario(); pr = rodar(b, "neto", delay=1.0, extra_env={"FAKE_NETO": str(netos)}, esperar=False)
    time.sleep(2.5); pr.kill(); pr.communicate(); time.sleep(1.0)
    pids = [int(x) for x in netos.read_text().split()]
    sobreviventes = [x for x in pids if vivo(x)]
    for x in sobreviventes:
        os.kill(x, signal.SIGKILL)
    assert processos_com(str(FAKE)) == [], "conector sobreviveu ao SIGKILL do pai"
    return (f"PDEATHSIG falhando: subprocesso não roda e o backup para (saída 2); netos encerrados no fim normal e no SIGTERM; "
            f"SIGKILL do principal: conector morre (PDEATHSIG), {len(sobreviventes)} neto(s) sobreviveu(ram) (limitação documentada)")


def cgroup_falso(tipo):
    base = pathlib.Path(tempfile.mkdtemp(prefix="cg-", dir=RAIZ))
    env = dict(MEM_OK, TESTE_SELF_CGROUP=str(base / "self"), TESTE_CGROUP_RAIZ=str(base / "fs"))
    fs = base / "fs"; fs.mkdir()
    def nivel(rel, maximo=None, atual="1000", controle=None):
        d = fs / rel; d.mkdir(parents=True, exist_ok=True)
        if maximo is not None:
            (d / "memory.max").write_text(maximo + "\n"); (d / "memory.current").write_text(atual + "\n")
        if controle is not None:
            (d / "cgroup.subtree_control").write_text(controle + "\n")
        return d
    if tipo == "v2-limite-baixo":
        (base / "self").write_text("0::/a/b\n"); nivel("", controle="memory"); nivel("a", str(100 * 2**20), str(10 * 2**20), "memory"); nivel("a/b", "max")
    elif tipo == "v2-sem-controlador":
        (base / "self").write_text("0::/a/b\n"); nivel("", controle="cpu"); nivel("a", controle="cpu"); nivel("a/b")
    elif tipo == "v2-controlador-sem-arquivo":
        (base / "self").write_text("0::/a/b\n"); nivel("", controle="memory"); nivel("a", controle="memory"); nivel("a/b")
    elif tipo == "v2-ilegivel":
        # memory.max existe mas não pode ser lido por NENHUM uid (é uma pasta): root também falha ao ler.
        (base / "self").write_text("0::/a\n"); nivel("", controle="memory"); d = nivel("a"); (d / "memory.max").mkdir(); (d / "memory.current").write_text("1000\n")
    elif tipo == "v2-hierarquia-ausente":
        (base / "self").write_text("0::/nao/existe\n"); nivel("", controle="memory")
    elif tipo == "v2-namespace":
        (base / "self").write_text("0::/\n"); (fs / "memory.max").write_text(str(120 * 2**20) + "\n"); (fs / "memory.current").write_text("0\n")
    elif tipo == "v1-limite-baixo":
        (base / "self").write_text("4:memory:/grupo\n3:cpu:/grupo\n"); nivel("memory")
        d = nivel("memory/grupo"); (d / "memory.limit_in_bytes").write_text(str(100 * 2**20)); (d / "memory.usage_in_bytes").write_text("0")
        (fs / "memory" / "memory.limit_in_bytes").write_text(str(1 << 62)); (fs / "memory" / "memory.usage_in_bytes").write_text("0")
    elif tipo == "v1-ilimitado":
        (base / "self").write_text("4:memory:/grupo\n"); d = nivel("memory/grupo")
        (d / "memory.limit_in_bytes").write_text(str(9223372036854771712)); (d / "memory.usage_in_bytes").write_text("0")
        (fs / "memory" / "memory.limit_in_bytes").write_text(str(9223372036854771712)); (fs / "memory" / "memory.usage_in_bytes").write_text("0")
    elif tipo == "v1-ilegivel":
        (base / "self").write_text("4:memory:/grupo\n"); nivel("memory/grupo")
    elif tipo == "formato-inesperado":
        (base / "self").write_text("isto nao e cgroup\n")
    elif tipo == "self-ilegivel":
        env["TESTE_SELF_CGROUP"] = str(base / "nao-existe")
    return env


@teste("R33. cgroups: sem limite legítimo vs restrição que não pode ser medida")
def _():
    esperado = {"v2-limite-baixo": 2, "v2-sem-controlador": 0, "v2-controlador-sem-arquivo": 2, "v2-ilegivel": 2,
                "v2-hierarquia-ausente": 2, "v2-namespace": 2, "v1-limite-baixo": 2, "v1-ilimitado": 0,
                "v1-ilegivel": 2, "formato-inesperado": 2, "self-ilegivel": 2}
    for tipo, cod in esperado.items():
        b = cenario(); p = rodar(b, extra_env=cgroup_falso(tipo))
        assert p.returncode == cod, (tipo, p.returncode, p.stderr[-300:])
        if cod == 2: assert chamadas(b) == 0, tipo
    return f"{len(esperado)} cenários: limite baixo (v1, v2, namespace), controlador ativo sem arquivo, ilegível, hierarquia ausente e formato inesperado recusados; sem controlador e v1 ilimitado aceitos"


@teste("R34. Memória vigiada durante a exportação (sem esgotar memória real)")
def _():
    mem = memoria_simulada(4000)
    g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "r"} for i in range(1, 6001)]}}
    b = cenario(db(g)); pr = rodar(b, "snapfail", delay=0.7, extra_env=mem, esperar=False)
    time.sleep(3.0)
    pathlib.Path(mem["TESTE_MEMINFO"]).write_text("MemTotal:  8000000 kB\nMemAvailable:  30720 kB\n")
    out, err = pr.communicate(timeout=120); LOGS.append(out + err)
    assert pr.returncode == 1 and "caiu para 30 MB" in err and "nenhum arquivo de backup foi produzido" in err, (pr.returncode, err[-300:])
    assert arquivos(b / "bk") == [] and processos_com(str(FAKE)) == []
    b = cenario(); p = rodar(b, extra_env={"TESTE_CONSTANTES": json.dumps({"ORCAMENTO_ARVORE_MB": 5})})
    assert p.returncode == 1 and "passaram de 5 MB" in p.stderr and arquivos(b / "bk") == [], p.stderr[-300:]
    return "memória disponível caindo para 30 MB no meio: interrupção segura, nada publicado, subprocessos encerrados; árvore acima do orçamento: interrupção antes de criar arquivo"


@teste("R35. Conector que não lê a consulta: prazo cobre a escrita")
def _():
    t0 = time.time()
    p = rodar_py("m.TEMPO_CONSULTA = 2; m.PID_PRINCIPAL = os.getpid()\n"
                 f"m.PROC_MEMINFO = {MEM_OK['TESTE_MEMINFO']!r}; m.PROC_SELF_CGROUP = {MEM_OK['TESTE_SELF_CGROUP']!r}; m.CGROUP_RAIZ = {MEM_OK['TESTE_CGROUP_RAIZ']!r}\n"
                 "try:\n    m.sql('select 1 /*' + 'x' * 400000 + '*/', 10**7); print('SEM ERRO')\n"
                 "except m.FalhaConsulta as e:\n    print('ERRO:', e)\n",
                 extra_env={"SB_SUPABASE_API": str(FAKE), "FAKE_MODE": "noread", "FAKE_DB": str(cenario() / "db.json")})
    dt = time.time() - t0
    assert "ERRO: tempo esgotado ao enviar a consulta" in p.stdout, (p.stdout, p.stderr[-300:])
    time.sleep(0.3); assert processos_com(str(FAKE)) == []
    return f"consulta de 400 KB para conector que não lê: tempo esgotado em {dt:.1f}s (prazo 2s), conector encerrado"


@teste("R36. Mensagens de falha conforme o que ficou no disco")
def _():
    falha_age = RAIZ / "age-falha-r36"
    falha_age.write_text("#!" + sys.executable + "\nimport sys\nif '--version' in sys.argv: print('v1.4.0'); sys.exit(0)\n"
                         "d=sys.stdin.buffer.read()\nsys.exit(0 if not d else 1)\n"); os.chmod(falha_age, 0o700)
    casos = []
    b = cenario(); p = rodar(b, age=falha_age)
    assert "nenhum arquivo de backup foi produzido (o temporário cifrado foi removido)" in p.stderr, p.stderr; casos.append("cripto")
    b = cenario(); p = rodar(b, age=falha_age, extra_env={"TESTE_FALHA": "tmp-preso"})
    assert "ficou um temporário CIFRADO" in p.stderr, p.stderr
    sobras = [n for n in arquivos(b / "bk") if n.endswith(".tmp")]
    assert len(sobras) == 1 and not (b / "bk" / sobras[0]).read_bytes().strip(b"\0"), "temporário com conteúdo aberto"; casos.append("tmp")
    b = cenario(); p = rodar(b, extra_env={"TESTE_FALHA": "comprovante-erro"})
    assert "SEM comprovante válido: não é um backup válido" in p.stderr, p.stderr; casos.append("sem comprovante")
    b = cenario(); p = rodar(b, "fail_table:profiles", extra_env={"TESTE_FALHA": "rotacao"})
    assert "INCOMPLETO" in p.stderr and "rotação falhou" in p.stderr, p.stderr; casos.append("incompleto + rotação")
    b = cenario(); p = rodar(b, extra_env={"TESTE_FALHA": "rotacao"})
    assert "foi gravado e comprovado, mas a rotação falhou; nenhum arquivo foi apagado" in p.stderr, p.stderr; casos.append("rotação")
    return "mensagens distintas e corretas: " + ", ".join(casos)


@teste("R37. Paginação: alterações compensatórias passam despercebidas (limitação registrada)")
def _():
    g = {"audit_log": {"pk": "id", "tipo": "bigint", "rows": [{"id": i, "a": "original"} for i in range(1, 6001)]}}
    b = cenario(db(g)); d = b / "bk"; p = rodar(b, "snapfail,compensa:audit_log")
    assert p.returncode == 0, p.stderr[-300:]
    nome = completos(d)[0]; c = comprovante(d, nome); j = json.loads(decifrar(d / nome, K1)[1])
    linhas = {r["id"]: r["a"] for r in j["tabelas"]["audit_log"]}
    misturado = linhas[1] == "original" and "INSERIDO-DURANTE" in linhas.values()
    assert misturado, "o cenário não reproduziu a mistura de instantes"
    for alvo in (c["limitacoes_consistencia"], j["rodape"]["limitacoes_consistencia"]):
        assert "compensatórias" in alvo and "atualizações de registros já lidos" in alvo
    assert c["tabelas_paginadas"] == ["audit_log"] and "sem instantâneo único" in c["consistencia"]
    return "contagem igual antes/depois e backup 'completo', mas com registro antigo de uma linha já lida e uma linha inserida durante: limitação declarada no rodapé e no comprovante"


@teste("T1. Rotação: inventário, timestamps iguais, falhas de remoção e de limpeza")
def _():
    def iguais():
        b = cenario(); d = b / "bk"
        for _ in range(4): assert rodar(b).returncode == 0
        for n in completos(d):
            c = d / (n + ".verificado.json"); j = json.loads(c.read_text()); j["gerado_em"] = "2026-12-23T20:26:30+00:00"; c.write_text(json.dumps(j))
        antes = completos(d)
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "2"}); assert p.returncode == 0, p.stderr[-300:]
        depois = completos(d)
        assert len(depois) == 2 and sorted(antes)[-1] in depois and len([n for n in depois if n not in antes]) == 1, (depois, diagnostico(d))
    def novo_reconhecido():
        b = cenario(); d = b / "bk"
        for _ in range(3): assert rodar(b).returncode == 0
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "2"}); assert p.returncode == 0, p.stderr[-300:]
        diag = json.loads([l for l in p.stdout.splitlines() if l.startswith("diagnóstico da rotação:")][0].split(":", 1)[1])
        assert diag["novo_presente_depois"] and diag["inventario_rotacao"]["novo_presente"], diag
        assert diag["novo_backup"] not in diag["antes_da_publicacao"] and diag["novo_backup"] in diag["inventario_final"]["comprovados"]
        assert diag["retencao_efetiva"] == 2 == len(completos(d)), diag
        return f"selecionados {len(diag['selecionados'])}, removidos {len(diag['removidos'])}, retenção 2/2"
    def listagem_velha():
        b = cenario(); d = b / "bk"
        for _ in range(3): assert rodar(b).returncode == 0
        antes = completos(d)
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "listagem-velha"})
        assert p.returncode == 1 and "não aparece no inventário" in p.stderr, (p.returncode, p.stderr[-300:])
        depois = completos(d)
        assert all(n in depois for n in antes) and len(depois) == len(antes) + 1, (antes, depois)
        assert "diagnóstico da rotação:" in p.stderr
    def lstat_falha():
        b = cenario(); d = b / "bk"
        for _ in range(2): assert rodar(b).returncode == 0
        antes = completos(d)
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "lstat-falha"})
        assert p.returncode == 1 and "inconfiável" in p.stderr and all(n in completos(d) for n in antes), p.stderr[-300:]
    def final_divergente():
        b = cenario(); d = b / "bk"
        for _ in range(2): assert rodar(b).returncode == 0
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "final-divergente"})
        assert p.returncode == 1 and "retenção não confirmada" in p.stderr, p.stderr[-300:]
    def tmp_preso():
        b = cenario(); d = b / "bk"
        for _ in range(3): assert rodar(b).returncode == 0
        p = rodar(b, extra_env={"TESTE_FALHA": "tmp-preso"})
        assert p.returncode == 0 and "não consegui remover um temporário cifrado após publicar" in p.stderr, p.stderr[-300:]
        sobra = [n for n in arquivos(d) if n.endswith(".tmp")]
        cifrados = [n for n in sobra if (d / n).read_bytes()[:22] == b"age-encryption.org/v1\n"]
        assert len(cifrados) == 1 and all(n in cifrados or ".verificado.json." in n for n in sobra), sobra
        assert len(completos(d)) == 4 and diagnostico(d)[sorted(completos(d))[-1][:40]] == "ok"
        p = rodar(b); assert p.returncode == 0 and not [n for n in arquivos(d) if n.endswith(".tmp")]
    def remocao_falha():
        b = cenario(); d = b / "bk"
        for _ in range(3): assert rodar(b).returncode == 0
        orfao = d / "backup-2026-12-01T00-00-00Z-cccccccccccc.json.age"; orfao.write_text("age-encryption.org/v1\nsem comprovante")
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "apagar-falha"})
        assert p.returncode == 1 and "rotação falhou" in p.stderr, (p.returncode, p.stderr[-300:])
        assert orfao.exists() and len(completos(d)) == 4
    return subcasos([("timestamps iguais", iguais), ("backup novo reconhecido e retenção conferida", novo_reconhecido),
                     ("listagem desatualizada (novo ausente)", listagem_velha), ("arquivo listado sem stat", lstat_falha),
                     ("enumeração final divergente", final_divergente), ("temporário preso após o link", tmp_preso),
                     ("falha de remoção na rotação", remocao_falha)])

@teste("R38. Inventário parcialmente ilegível impede exclusões; inválidos e adulterados preservados")
def _():
    def base(n=3):
        b = cenario(); d = b / "bk"
        for _ in range(n): assert rodar(b).returncode == 0; time.sleep(1.02)
        return b, d
    def acesso_negado():
        b, d = base(); antes = completos(d)
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "hash-negado-antigo"})
        assert p.returncode == 1 and "inconfiável antes das exclusões" in p.stderr, p.stderr[-300:]
        assert all(n in completos(d) for n in antes), "algo foi apagado"
    def desaparece():
        b, d = base(); antes = completos(d)
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "desaparece-antigo"})
        assert p.returncode == 1 and "inconfiável" in p.stderr and all(n in completos(d) for n in antes), p.stderr[-300:]
    def adulterado_e_invalidos():
        b, d = base(3); nomes = sorted(completos(d))
        c0 = d / (nomes[0] + ".verificado.json"); j = json.loads(c0.read_text()); j["bytes_cifrado"] += 1; c0.write_text(json.dumps(j))
        (d / (nomes[1] + ".verificado.json")).write_text("{ isto não é json")
        orfao = d / "backup-2026-12-01T00-00-00Z-dddddddddddd.json.age"; orfao.write_text("age-encryption.org/v1\nsem comprovante")
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1"}); assert p.returncode == 0, p.stderr[-300:]
        diag = diagnostico(d)
        assert (d / nomes[0]).exists() and diag[nomes[0][:40]] == "cifrado não corresponde (tamanho)", diag
        assert (d / nomes[1]).exists() and diag[nomes[1][:40]] == "comprovante inválido (JSON)", diag
        assert orfao.exists() and not (d / nomes[2]).exists(), "rotação não apagou o comprovado antigo ou apagou um não comprovado"
        return "adulterado e JSON inválido preservados e fora da conta; sem comprovante preservado; só o comprovado antigo foi apagado"
    return subcasos([("falha de acesso na leitura", acesso_negado), ("arquivo some durante a validação", desaparece),
                     ("adulterado, JSON inválido e sem comprovante", adulterado_e_invalidos)])


@teste("R39. Conferência final: erros, correspondência e preservação")
def _():
    def preparar():
        b = cenario(); d = b / "bk"
        for _ in range(2): assert rodar(b).returncode == 0; time.sleep(1.02)
        return b, d
    def erro_final():
        b, d = preparar()
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "final-erro"})
        assert p.returncode == 1 and "conferência final inconfiável depois das exclusões" in p.stderr, p.stderr[-300:]
    def preservado_some():
        b, d = preparar()
        (d / "backup-2026-12-01T00-00-00Z-cccccccccccc.json.age").write_text("age-encryption.org/v1\nsem comprovante")
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1", "TESTE_FALHA": "apaga-preservado"})
        assert p.returncode == 1 and "deveriam ser preservados" in p.stderr, p.stderr[-300:]
    def incompletos_e_sucesso():
        b, d = preparar()
        for _ in range(3): assert rodar(b, "fail_all").returncode == 1
        p = rodar(b, extra_env={"SB_BACKUP_ROTACAO": "1"}); assert p.returncode == 0, p.stderr[-300:]
        diag = json.loads([l for l in p.stdout.splitlines() if l.startswith("diagnóstico da rotação:")][0].split(":", 1)[1])
        assert diag["retencao_efetiva"] == 1 and len(diag["inventario_final"]["incompletos"]) == 1, diag
        assert set(diag["removidos"]) == set(diag["selecionados"]) and len(incompletos(d)) == 1 and len(completos(d)) == 1
        return f"selecionados = removidos ({len(diag['removidos'])}); 1 completo e 1 incompleto retidos"
    return subcasos([("erro de consulta na enumeração final", erro_final), ("arquivo preservado some", preservado_some),
                     ("completos, incompletos e correspondência", incompletos_e_sucesso)])


@teste("R40. Links: cada pasta da cadeia validada; caminho real é o executado")
def _():
    abertos = RAIZ / "links-777"; abertos.mkdir(); os.chmod(abertos, 0o777)
    def age_link_inseguro():
        lnk = abertos / "age"; lnk.symlink_to(AGE)
        b = cenario(); p = rodar(b, age=lnk); assert p.returncode == 2 and chamadas(b) == 0, (p.returncode, p.stderr[-200:])
    def conector_link_inseguro():
        lnk = abertos / "con.py"; lnk.symlink_to(FAKE)
        b = cenario(); p = rodar(b, conector=lnk); assert p.returncode == 2 and chamadas(b) == 0, (p.returncode, p.stderr[-200:])
    def link_confiavel_e_caminho_real():
        seguro = RAIZ / "links-700"; seguro.mkdir(mode=0o700)
        lnk = seguro / "con.py"; lnk.symlink_to(FAKE)
        argv = RAIZ / "argv.txt"
        b = cenario(); p = rodar(b, conector=lnk, extra_env={"FAKE_ARGV": str(argv)})
        assert p.returncode == 0, p.stderr[-300:]
        usados = set(argv.read_text().split())
        assert usados == {str(FAKE)}, usados  # executou o caminho real validado, não o link
    def link_do_sistema():
        if not (os.path.islink("/bin") and os.lstat("/bin").st_uid == 0 and os.path.exists("/bin/" + os.path.basename(AGE))):
            return "não aplicável (sem /bin como link do root)"
        b = cenario(); p = rodar(b, age="/bin/" + os.path.basename(AGE)); assert p.returncode == 0, p.stderr[-300:]
        return "/bin -> usr/bin aceito"
    def link_de_terceiro():
        if os.getuid() != 0:
            return "não aplicável (só root consegue criar link de outro dono)"
        seguro = RAIZ / "links-terceiro"; seguro.mkdir(mode=0o700)
        lnk = seguro / "age"; lnk.symlink_to(AGE); os.lchown(lnk, 65534, 65534)
        b = cenario(); p = rodar(b, age=lnk); assert p.returncode == 2 and chamadas(b) == 0, p.stderr[-200:]
    return subcasos([("age por link em pasta 777", age_link_inseguro), ("conector por link em pasta 777", conector_link_inseguro),
                     ("link em pasta confiável: executa o caminho real", link_confiavel_e_caminho_real),
                     ("link legítimo do sistema", link_do_sistema), ("link de outro dono", link_de_terceiro)])


@teste("R41. Rotação desligada: sem reverificar antigos; comprovante novo sempre conferido")
def _():
    def sem_recalcular():
        b = cenario(); d = b / "bk"
        for _ in range(5): assert rodar(b).returncode == 0
        p = rodar(b, extra_env={"TESTE_FALHA": "contar-hash"}); assert p.returncode == 0, p.stderr[-300:]
        n = int(re.search(r"cálculos de hash de backups: (\d+)", p.stderr).group(1))
        assert n == 1, n
        return "1 cálculo (só o novo) com 5 backups anteriores"
    def antigos_ilegiveis():
        b = cenario(); d = b / "bk"
        for _ in range(2): assert rodar(b).returncode == 0; time.sleep(1.02)
        p = rodar(b, extra_env={"TESTE_FALHA": "hash-negado-antigo"}); assert p.returncode == 0, p.stderr[-300:]
        assert len(completos(d)) == 3
    def novo_invalido():
        b = cenario(); d = b / "bk"
        p = rodar(b, extra_env={"TESTE_FALHA": "comprovante-novo-invalido"})
        assert p.returncode == 1 and "comprovante do backup novo não foi confirmado (cifrado não corresponde (hash))" in p.stderr, p.stderr[-300:]
    return subcasos([("sem recalcular hashes antigos", sem_recalcular), ("antigos ilegíveis não afetam", antigos_ilegiveis),
                     ("comprovante novo inválido", novo_invalido)])


@teste("G12. Nada aberto no disco nem nos logs")
def _():
    achados, n = [], 0
    pastas = [d for d in RAIZ.rglob("*") if d.is_dir() and (d.name == "bk" or d.name in ("alvo-real", "trava-link"))]
    for pasta in pastas + [TMPDIR]:
        for f in pasta.rglob("*"):
            if not f.is_file() or f.is_symlink():
                continue
            if f.name in ("backup-2026-12-01.json", "notas.txt"):
                continue  # arquivos "antigos" plantados pelo próprio teste G11
            n += 1
            dados = f.read_bytes()
            achados += [(str(f.relative_to(RAIZ)), m) for m in MARCADORES if m.encode() in dados]
    log = "\n".join(LOGS)
    achados += [("logs", m) for m in MARCADORES if m in log]
    assert not achados, achados[:5]
    return f"{n} arquivos produzidos (backups, temporários, comprovantes, travas) e {len(LOGS)} saídas verificados: nenhum marcador dos dados fictícios em texto aberto"


largura = max(len(n) for n, _, _ in resultados)
for n, r, det in resultados:
    print(f"{n.ljust(largura)}  {r}  {det}")
print(f"\n{sum(r == 'PASSOU' for _, r, _ in resultados)}/{len(resultados)} passaram")
if MEMORIA:
    print("memória:", json.dumps(MEMORIA, ensure_ascii=False))
shutil.rmtree(RAIZ, ignore_errors=True)
sys.exit(0 if all(r == "PASSOU" for _, r, _ in resultados) else 1)

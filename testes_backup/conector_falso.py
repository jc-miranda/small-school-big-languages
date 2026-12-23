#!/usr/bin/env python3
"""Conector FALSO para os testes do backup_escola.py. Sem rede; só dados fictícios."""
import json, os, re, sys, time

SEGREDO = "senha=SEGREDO-123 eyJfakeTOKENabcdefghijklmnopqrstuvwxyz"
modos = [m for m in os.environ.get("FAKE_MODE", "").split(",") if m]
def tem(m): return m in modos
def alvo(prefixo):
    return {m.split(":", 1)[1] for m in modos if m.startswith(prefixo + ":")}

if os.environ.get("FAKE_LOG"):
    with open(os.environ["FAKE_LOG"], "a") as _f:
        _f.write("chamada\n")
# Sempre emite um "segredo" no stderr: o backup nunca pode mostrá-lo.
print("aviso do conector: " + SEGREDO, file=sys.stderr)
if os.environ.get("FAKE_DELAY"):
    time.sleep(float(os.environ["FAKE_DELAY"]))
if tem("fail_all"):
    print("Traceback ... " + SEGREDO, file=sys.stderr); print('{"partial": "' + SEGREDO + '"}'); sys.exit(2)
if tem("crash_conn"):
    print("conector quebrou " + SEGREDO, file=sys.stderr); sys.exit(1)

req = json.loads(sys.stdin.read())
q = req["query"]
m = re.match(r"/\*sb:([^*]*)\*/", q)
campos = dict(p.split("=", 1) for p in m.group(1).split(";")) if m and m.group(1) else {}
op = campos.get("op")
db = json.load(open(os.environ["FAKE_DB"]))["tabelas"]
def dehex(h): return bytes.fromhex(h).decode("utf-8")
t = dehex(campos["t"]) if "t" in campos else None

def responder(obj):
    s = json.dumps(obj)
    if t and t in alvo("cut"):
        s = s[: len(s) // 2]
    print(s); sys.exit(0)
def erro():
    responder({"error": "permission denied for table x: " + SEGREDO})
def contador(chave):
    p = os.environ["FAKE_STATE"]
    st = json.load(open(p)) if os.path.exists(p) else {}
    st[chave] = st.get(chave, 0) + 1
    json.dump(st, open(p, "w"))
    return st[chave]
def bloco(nome):
    rows = db[nome]["rows"]
    b = {"n": len(rows), "rows": rows}
    if nome in alvo("trunc"):
        b = {"n": len(rows), "rows": rows[:-1]}
    return json.dumps(b) if tem("asstring") else b

if t and (t in alvo("fail_table")):
    erro()
if t is not None and t not in db:
    erro()
if op == "tabelas":
    if tem("fail_discovery"): erro()
    responder({"result": [{"table_name": n} for n in sorted(db)]})
if op == "contar":
    n = len(db[t]["rows"])
    if t in alvo("grow"):
        n += contador("grow-" + t)
    responder({"result": [{"n": n}]})
if op == "instantaneo":
    if tem("snapfail"): erro()
    ts = [dehex(h) for h in campos["ts"].split(",")]
    for x in ts:
        if x not in db or x in alvo("fail_table"): erro()
    responder({"result": [{f"c{i}": bloco(x) for i, x in enumerate(ts)}]})
if op == "tabela":
    responder({"result": [{"d": bloco(t)}]})
if op == "pk":
    pk = db[t].get("pk")
    responder({"result": [] if not pk else [{"col": pk, "tipo": db[t].get("tipo", "bigint")}]})
if op == "pagina":
    pk = db[t]["pk"]; lim = int(campos["lim"])
    rows = sorted(db[t]["rows"], key=lambda r: r[pk])
    if campos.get("apos"):
        apos = dehex(campos["apos"])
        apos = int(apos) if db[t].get("tipo", "bigint") in ("bigint", "integer") else apos
        rows = [r for r in rows if r[pk] > apos]
    if tem("short"):
        lim = max(1, lim // 3)
    responder({"result": [{"rows": rows[:lim]}]})
erro()

#!/usr/bin/env python3
# Backup semanal da SB Idiomas: exporta todas as tabelas do schema public para JSON fora do Supabase.
# Os arquivos do Storage (fotos, anexos, áudios) ainda NÃO entram neste backup.
import json, os, subprocess, sys, pathlib, datetime
SB = os.environ.get("SB_SUPABASE_API") or str(pathlib.Path.home()/"workspace/custom-connectors/custom.supabase/bin/supabase_api.py")
REF = "mfwekcqnntgdhrmlrvna"
# Lista antiga, usada só se a consulta ao banco falhar (reserva).
TABLES_RESERVA = ["profiles","classes","class_members","lessons","assignments","submissions",
          "class_diary","oral_tests","wall_posts","attachments","lesson_attendance","notifications","audit_log"]
# Tabelas que ficam de fora de propósito (vazia: hoje tudo entra no backup).
EXCLUIR = set()
def sql(q):
    p = subprocess.run([sys.executable, SB, "POST", f"/v1/projects/{REF}/database/query", "-"],
                       input=json.dumps({"query": q}), capture_output=True, text=True, timeout=120)
    return json.loads(p.stdout)["result"]
# A lista de tabelas vem do próprio banco: tabela nova entra no backup sem
# precisar editar este arquivo (antes ficavam de fora provas, dúvidas,
# pedidos de aula experimental, SB Kids, suporte e WhatsApp).
try:
    TABLES = [r["table_name"] for r in sql(
        "select table_name from information_schema.tables "
        "where table_schema = 'public' and table_type = 'BASE TABLE' order by table_name;")
        if r["table_name"] not in EXCLUIR]
    if not TABLES: raise ValueError("lista vazia")
except Exception as e:
    print("aviso: não consegui listar as tabelas no banco (", e, "); usando a lista de reserva", file=sys.stderr)
    TABLES = [t for t in TABLES_RESERVA if t not in EXCLUIR]
out = {"gerado_em": datetime.datetime.now(datetime.timezone.utc).isoformat(), "tabelas": {}}
for t in TABLES:
    try: out["tabelas"][t] = sql(f"select * from {t};")
    except Exception as e: out["tabelas"][t] = {"erro": str(e)}
dest = pathlib.Path(os.environ.get("SB_BACKUP_DIR") or (pathlib.Path(__file__).resolve().parent/"backups"))
dest.mkdir(exist_ok=True)
name = "backup-" + datetime.date.today().isoformat() + ".json"
(dest/name).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
for old in sorted(dest.glob("backup-*.json"))[:-8]:
    old.unlink()
print(name, {t: len(v) if isinstance(v, list) else v for t, v in out["tabelas"].items()})

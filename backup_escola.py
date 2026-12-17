#!/usr/bin/env python3
# Backup semanal da Small School: exporta todas as tabelas para JSON fora do Supabase.
import json, subprocess, sys, pathlib, datetime
SB = "/home/hatch/workspace/custom-connectors/custom.supabase/bin/supabase_api.py"
REF = "mfwekcqnntgdhrmlrvna"
TABLES = ["profiles","classes","class_members","lessons","assignments","submissions",
          "class_diary","oral_tests","wall_posts","attachments","lesson_attendance","notifications","audit_log"]
def sql(q):
    p = subprocess.run([sys.executable, SB, "POST", f"/v1/projects/{REF}/database/query", "-"],
                       input=json.dumps({"query": q}), capture_output=True, text=True, timeout=120)
    return json.loads(p.stdout)["result"]
out = {"gerado_em": datetime.datetime.now(datetime.timezone.utc).isoformat(), "tabelas": {}}
for t in TABLES:
    try: out["tabelas"][t] = sql(f"select * from {t};")
    except Exception as e: out["tabelas"][t] = {"erro": str(e)}
dest = pathlib.Path.home()/"workspace/small-school-big-english/backups"
dest.mkdir(exist_ok=True)
name = "backup-" + datetime.date.today().isoformat() + ".json"
(dest/name).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
for old in sorted(dest.glob("backup-*.json"))[:-8]:
    old.unlink()
print(name, {t: len(v) if isinstance(v, list) else v for t, v in out["tabelas"].items()})

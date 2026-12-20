#!/usr/bin/env python3
# Envia por e-mail (Resend) as notificações da escola ainda não enviadas.
import json, os, subprocess, sys, html, pathlib
SB = os.environ.get("SB_SUPABASE_API") or str(pathlib.Path.home()/"workspace/custom-connectors/custom.supabase/bin/supabase_api.py")
RS = os.environ.get("SB_RESEND_API") or str(pathlib.Path.home()/"workspace/custom-connectors/custom.resend/bin/resend_api.py")
REF = "mfwekcqnntgdhrmlrvna"
NOTIFY_EMAIL = os.environ.get("SB_NOTIFY_EMAIL", "").strip()
if not NOTIFY_EMAIL:
    sys.exit("Defina SB_NOTIFY_EMAIL com o e-mail que recebe os avisos da escola.")

def sql(q):
    p = subprocess.run([sys.executable, SB, "POST", f"/v1/projects/{REF}/database/query", "-"],
                       input=json.dumps({"query": q}), capture_output=True, text=True, timeout=60)
    return json.loads(p.stdout)["result"]


def template(title, body):
    t = html.escape(title or "Aviso da escola")
    b = html.escape(body or "")
    return f"""<!DOCTYPE html><html lang="pt-BR"><body style="margin:0;padding:24px;background:#14101f;font-family:Segoe UI,Arial,sans-serif">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table role="presentation" width="520" cellpadding="0" cellspacing="0" style="max-width:520px;width:100%;background:#1f1833;border:1px solid #352a55;border-radius:24px;overflow:hidden">
<tr><td style="padding:28px 32px 8px;text-align:center">
<img src="https://mfwekcqnntgdhrmlrvna.supabase.co/storage/v1/object/public/school-public/logo.png" width="96" height="96" alt="Ícone da Small School, Big English" style="border-radius:22px;display:block;margin:0 auto">
<div style="color:#f5f0ff;font-size:22px;font-weight:800;margin-top:10px">Small School, <span style="color:#f9a8d4">Big English</span></div>
<div style="color:#a99bc9;font-size:13px;margin-top:4px">🇺🇸 Inglês &nbsp;·&nbsp; 🇪🇸 Espanhol</div>
</td></tr>
<tr><td style="padding:20px 32px">
<div style="background:#2a2145;border:1px solid #3d2f66;border-radius:18px;padding:22px">
<div style="color:#c4b5fd;font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase">🔔 Novo aviso</div>
<div style="color:#ffffff;font-size:19px;font-weight:700;margin-top:8px">{t}</div>
<div style="color:#d8cff2;font-size:15px;line-height:1.6;margin-top:8px">{b}</div>
</div>
<div style="text-align:center;margin-top:24px">
<a href="https://small-school-big-english.pages.dev" style="display:inline-block;background:#8b5cf6;color:#ffffff;text-decoration:none;font-weight:700;font-size:15px;padding:14px 34px;border-radius:999px">Abrir a escola →</a>
</div>
</td></tr>
<tr><td style="padding:0 32px 26px;text-align:center;color:#7d6fa8;font-size:12px;line-height:1.6">
Você recebeu este aviso porque faz parte da Small School, Big English.<br>Escola privada do João e da Déborah 💜
</td></tr>
</table></td></tr></table></body></html>"""

sql("alter table notifications add column if not exists emailed_at timestamptz;")
_email_sql = NOTIFY_EMAIL.replace("'", "''")
rows = sql(f"""
select n.id, n.title, n.body, p.personal_email
from notifications n join profiles p on p.id = n.user_id
where n.emailed_at is null and p.personal_email = '{_email_sql}'
order by n.created_at limit 20;
""")
sent = 0
for r in rows:
    body = {"from": "Small School, Big English <onboarding@resend.dev>",
            "to": [r["personal_email"]],
            "subject": (r["title"] or "Aviso da escola") + " — Small School, Big English",
            "html": template(r["title"], r["body"])}
    p = subprocess.run([sys.executable, RS, "POST", "/emails", "-"],
                       input=json.dumps(body), capture_output=True, text=True, timeout=60)
    try:
        ok = json.loads(p.stdout)["status"] == 200
    except Exception:
        ok = False
    if ok:
        sql(f"update notifications set emailed_at = now() where id = '{r['id']}';")
        sent += 1
print(f"enviados: {sent} de {len(rows)}")

# --- Lembrete de aula + push no celular ---
try:
    sql("alter table notifications add column if not exists pushed_at timestamptz;")
    proximas = sql("""
    select l.id, l.class_id, l.title, l.scheduled_at from lessons l
    where l.reminded_at is null and l.scheduled_at between now() and now() + interval '30 minutes';
    """)
    for a in proximas:
        sql(f"""
        insert into notifications(user_id,class_id,kind,title,body,link)
        select user_id,'{a['class_id']}','lembrete','Aula começando em breve',
        'A aula "{a['title']}" começa em até 30 minutos. Entra na escola para participar.','reuniao'
        from class_members where class_id='{a['class_id']}';
        update lessons set reminded_at=now() where id='{a['id']}';
        """)
    pend = sql("""
    select n.id, n.title, n.body, s.subscription from notifications n
    join push_subscriptions s on s.user_id=n.user_id
    where n.pushed_at is null order by n.created_at limit 20;
    """)
    if pend:
        for _p in [*os.environ.get("SB_EXTRA_PKGS", "").split(os.pathsep),
                   str(pathlib.Path(__file__).resolve().parent / "pypkg")]:
            if _p and pathlib.Path(_p).is_dir() and _p not in sys.path:
                sys.path.insert(0, _p)
        from pywebpush import webpush, WebPushException
        priv = pathlib.Path(os.environ.get("SB_VAPID_PRIVATE_KEY") or (pathlib.Path(__file__).resolve().parent / "vapid_private.pem")).read_text()
        for n in pend:
            try:
                webpush(subscription_info=n["subscription"],
                        data=json.dumps({"title": n["title"] or "Small School, Big English",
                                         "body": n["body"] or "", "url": "/"}),
                        vapid_private_key=priv,
                        vapid_claims={"sub": "mailto:" + NOTIFY_EMAIL})
            except Exception:
                pass
            sql(f"update notifications set pushed_at=now() where id='{n['id']}';")
        print(f"push: {len(pend)}")
except Exception as e:
    print("lembrete/push erro:", e)

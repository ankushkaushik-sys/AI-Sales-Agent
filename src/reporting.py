import pandas as pd
from datetime import date
from src.database import connect
def dashboard_data():
    with connect() as c:
        leads=pd.read_sql_query("SELECT * FROM leads",c)
        runs=pd.read_sql_query("SELECT * FROM model_runs",c)
        events=pd.read_sql_query("SELECT * FROM events",c)
        followups=pd.read_sql_query("SELECT * FROM followups",c)
    total=len(leads); qualified=int((leads.status=="qualified").sum()) if total else 0
    converted=int((leads.status=="converted").sum()) if total else 0
    return {"leads":leads,"runs":runs,"events":events,"followups":followups,"total":total,
      "qualified":qualified,"converted":converted,"conversion":converted/total if total else 0,
      "avg_latency":float(runs.latency_ms.mean()) if len(runs) else 0,
      "cost":float(runs.cost_usd.sum()) if len(runs) else 0}
def report_text():
    d=dashboard_data()
    return f'''# Daily Sales Management Report – {date.today().isoformat()}

- Leads: {d["total"]}
- Qualified: {d["qualified"]}
- Verified converted: {d["converted"]}
- Lead-to-conversion rate: {d["conversion"]:.1%}
- AI interactions: {len(d["runs"])}
- Average latency: {d["avg_latency"]:.0f} ms
- Estimated AI cost: ${d["cost"]:.4f}

## Recommended actions
- Review qualified leads without a verified conversion.
- Audit opt-outs and follow-up consent before any outreach.
- Review failed or low-confidence answers and improve the approved knowledge base.
- Validate unit economics against current provider pricing and measured conversion attribution.
'''
def email_report(body):
    import os,smtplib
    from email.message import EmailMessage
    host=os.getenv("SMTP_HOST"); user=os.getenv("SMTP_USERNAME"); password=os.getenv("SMTP_PASSWORD")
    to=os.getenv("REPORT_TO_EMAIL"); sender=os.getenv("REPORT_FROM_EMAIL",user)
    if not all([host,user,password,to,sender]): return False,"SMTP not configured; report generated locally."
    msg=EmailMessage(); msg["Subject"]="Daily AI Sales Agent Report"; msg["From"]=sender; msg["To"]=to; msg.set_content(body)
    with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=20) as s:
        s.starttls(); s.login(user,password); s.send_message(msg)
    return True,"Report emailed."

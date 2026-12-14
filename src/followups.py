from datetime import datetime,timedelta,timezone
from src.database import connect
from src.crm import lead
def schedule(lid,days=2,channel="email",context="Check if more information is needed."):
    x=lead(lid)
    if not x: raise ValueError("Lead not found")
    if x["do_not_contact"] or not x["consent"]: raise PermissionError("Follow-up blocked: consent missing or opt-out recorded.")
    due=(datetime.now(timezone.utc)+timedelta(days=max(1,int(days)))).isoformat(timespec="seconds")
    with connect() as c:
        cur=c.execute("INSERT INTO followups(lead_id,due_at,channel,context) VALUES(?,?,?,?)",(lid,due,channel,context))
        c.execute("INSERT INTO events(lead_id,event_type,detail) VALUES(?,?,?)",(lid,"followup_scheduled",due))
        return cur.lastrowid

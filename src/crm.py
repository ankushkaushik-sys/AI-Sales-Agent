from src.database import connect
def create_lead(name,email,company="",business_type="",team_size=1,requirement="",consent=False):
    with connect() as c:
        cur=c.execute("INSERT INTO leads(name,email,company,business_type,team_size,requirement,consent) VALUES(?,?,?,?,?,?,?)",
          (name,email,company,business_type,team_size,requirement,int(consent)))
        lid=cur.lastrowid
        c.execute("INSERT INTO events(lead_id,event_type,detail) VALUES(?,?,?)",(lid,"lead_created","Lead captured"))
        return lid
def leads():
    with connect() as c: return [dict(x) for x in c.execute("SELECT * FROM leads ORDER BY id DESC")]
def lead(lid):
    with connect() as c:
        r=c.execute("SELECT * FROM leads WHERE id=?",(lid,)).fetchone()
        return dict(r) if r else None
def messages(lid,limit=20):
    with connect() as c: rows=c.execute("SELECT role,content FROM messages WHERE lead_id=? ORDER BY id DESC LIMIT ?",(lid,limit)).fetchall()
    return [dict(x) for x in reversed(rows)]
def add_message(lid,role,content):
    with connect() as c: c.execute("INSERT INTO messages(lead_id,role,content) VALUES(?,?,?)",(lid,role,content))
def update_lead(lid,**kw):
    allowed={"status","score","consent","do_not_contact","requirement"}
    fields={k:v for k,v in kw.items() if k in allowed}
    if fields:
        sql=", ".join(k+"=?" for k in fields)
        with connect() as c: c.execute("UPDATE leads SET "+sql+" WHERE id=?",(*fields.values(),lid))
def opt_out(lid):
    update_lead(lid,do_not_contact=1,consent=0)
    with connect() as c:
        c.execute("UPDATE followups SET status='cancelled' WHERE lead_id=? AND status='scheduled'",(lid,))
        c.execute("INSERT INTO events(lead_id,event_type,detail) VALUES(?,?,?)",(lid,"opt_out","Customer opted out"))

import sqlite3
from src.config import DB_PATH
def connect():
    c=sqlite3.connect(DB_PATH,timeout=20)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c
def init_db():
    with connect() as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS leads(
          id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,email TEXT,company TEXT,
          business_type TEXT,team_size INTEGER,requirement TEXT,status TEXT DEFAULT 'new',
          score INTEGER DEFAULT 0,consent INTEGER DEFAULT 0,do_not_contact INTEGER DEFAULT 0,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS messages(
          id INTEGER PRIMARY KEY AUTOINCREMENT,lead_id INTEGER,role TEXT,content TEXT,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(lead_id) REFERENCES leads(id));
        CREATE TABLE IF NOT EXISTS followups(
          id INTEGER PRIMARY KEY AUTOINCREMENT,lead_id INTEGER,due_at TEXT,channel TEXT,
          context TEXT,status TEXT DEFAULT 'scheduled',FOREIGN KEY(lead_id) REFERENCES leads(id));
        CREATE TABLE IF NOT EXISTS events(
          id INTEGER PRIMARY KEY AUTOINCREMENT,lead_id INTEGER,event_type TEXT,detail TEXT,
          value REAL DEFAULT 0,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS embeddings(
          doc_id TEXT PRIMARY KEY,text TEXT,vector TEXT);
        CREATE TABLE IF NOT EXISTS model_runs(
          id INTEGER PRIMARY KEY AUTOINCREMENT,model TEXT,latency_ms REAL,input_tokens INTEGER,
          output_tokens INTEGER,cost_usd REAL,success INTEGER,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        ''')

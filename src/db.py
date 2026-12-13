import sqlite3, re
from pathlib import Path
import pandas as pd
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "marketmind_demo.db"
SOURCES = ["Referral", "Website", "LinkedIn", "Email", "Social", "Cold outreach"]
STATUSES = ["New", "Contacted", "Qualified", "Won", "Lost"]
COLS = ["name", "email", "company", "source", "status", "budget", "interactions", "email_opens", "days_since_contact", "notes", "created", "last_activity"]

def run(sql, args=()):
    con = sqlite3.connect(DB)
    try:
        with con:
            con.execute(sql, args)
    finally:
        con.close()

def init():
    run("CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, company TEXT, source TEXT, status TEXT, budget REAL, interactions INT, email_opens INT, days_since_contact INT, notes TEXT)")
    run("CREATE TABLE IF NOT EXISTS outputs(id INTEGER PRIMARY KEY, kind TEXT, content TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")
    for col in ["created", "last_activity"]:
        try:
            run(f"ALTER TABLE leads ADD COLUMN {col} TEXT")
        except sqlite3.OperationalError:
            pass
        run(f"UPDATE leads SET {col}=date('now') WHERE {col} IS NULL")
    run("CREATE TABLE IF NOT EXISTS campaigns(id INTEGER PRIMARY KEY, name TEXT, channel TEXT, audience TEXT, status TEXT, started TEXT, spend REAL, revenue REAL)")
    run("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
    from . import seed
    if query("SELECT id FROM campaigns LIMIT 1").empty:
        for n, c, au, st_, age, sp, rv in seed.CAMPAIGNS:
            add_campaign(n, c, au, st_, sp, rv, date.today() - timedelta(age))
    if query("SELECT id FROM leads LIMIT 1").empty:
        con = sqlite3.connect(DB)
        with con:
            seed.leads().to_sql("leads", con, if_exists="append", index=False)
        con.close()

def add_lead(d):
    name, email = str(d["name"]).strip(), str(d["email"]).strip().lower()
    if not name:
        raise ValueError("Enter the lead's name.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Enter a valid email address.")
    if d["source"] not in SOURCES or d["status"] not in STATUSES:
        raise ValueError("Choose a listed source and status.")
    if any(float(d[k]) < 0 for k in ["budget", "interactions", "email_opens", "days_since_contact"]):
        raise ValueError("Numbers cannot be negative.")
    today = str(date.today())
    values = {"created": today, "last_activity": today, **d, "name": name, "email": email}
    try:
        run(f"INSERT INTO leads({','.join(COLS)}) VALUES({','.join('?' * len(COLS))})", [values.get(c, "") for c in COLS])
    except sqlite3.IntegrityError:
        raise ValueError("A lead with this email already exists.")

def leads():
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql("SELECT * FROM leads", con)
    finally:
        con.close()

def set_status(lead_id, status):
    run("UPDATE leads SET status=?, last_activity=? WHERE id=?", (status, str(date.today()), int(lead_id)))

def delete(lead_id):
    run("DELETE FROM leads WHERE id=?", (int(lead_id),))

def save(kind, content):
    run("INSERT INTO outputs(kind,content) VALUES(?,?)", (kind, content))

def history():
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql("SELECT created,kind,content FROM outputs ORDER BY id DESC LIMIT 20", con)
    finally:
        con.close()

def query(sql):
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql(sql, con)
    finally:
        con.close()

def add_campaign(name, channel, audience, status="Draft", spend=0, revenue=0, started=None):
    if not name.strip() or not audience.strip() or spend < 0 or revenue < 0:
        raise ValueError("Enter a name, audience and non-negative amounts.")
    run("INSERT INTO campaigns(name,channel,audience,status,started,spend,revenue) VALUES(?,?,?,?,?,?,?)", (name.strip(), channel, audience.strip(), status, str(started or date.today()), spend, revenue))

def update_campaign(cid, status, spend, revenue):
    run("UPDATE campaigns SET status=?, spend=?, revenue=? WHERE id=?", (status, spend, revenue, int(cid)))

def setting(key, default):
    d = dict(query("SELECT * FROM settings").values)
    return d.get(key, default)

def set_setting(key, value):
    run("INSERT OR REPLACE INTO settings VALUES(?,?)", (key, value))

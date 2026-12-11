import sqlite3, os, time
from contextlib import closing

DEFAULT_PATH = os.path.join(os.path.dirname(__file__), "calls.db")
PATH = os.getenv("VOICE_DB", DEFAULT_PATH)

def _db_path():
    return os.getenv("VOICE_DB", PATH)

def conn():
    c = sqlite3.connect(_db_path(), check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def init():
    with closing(conn()) as c:
        with c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS customers(phone TEXT PRIMARY KEY, name TEXT, requirement TEXT, budget INTEGER, interest TEXT,
                callback_time TEXT, language TEXT, last_call REAL, call_count INTEGER DEFAULT 0, do_not_call INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS calls(id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, direction TEXT, status TEXT, started REAL, ended REAL,
                duration REAL, language TEXT, outcome TEXT, qualification TEXT, score INTEGER, failure_reason TEXT, summary TEXT,
                slots TEXT, reasons TEXT, corrections TEXT, audio_path TEXT, state TEXT);
            CREATE TABLE IF NOT EXISTS turns(id INTEGER PRIMARY KEY AUTOINCREMENT, call_id INTEGER, ts REAL, role TEXT, text TEXT, lang TEXT, event TEXT);""")
            cols = {r["name"] for r in c.execute("PRAGMA table_info(customers)").fetchall()}
            if "do_not_call" not in cols:
                c.execute("ALTER TABLE customers ADD COLUMN do_not_call INTEGER DEFAULT 0")

def q(sql, args=(), one=False):
    with closing(conn()) as c:
        r = [dict(x) for x in c.execute(sql, args).fetchall()]
        return (r[0] if r else None) if one else r

def run(sql, args=()):
    with closing(conn()) as c:
        with c:
            return c.execute(sql, args).lastrowid

def get_customer(phone): return q("SELECT * FROM customers WHERE phone=?", (phone,), True)

def is_dnc(phone):
    c = get_customer(phone)
    return bool(c and c.get("do_not_call"))

def save_customer(phone, sl, lang, declined=False):
    old = get_customer(phone) or {}
    v = {k: sl.get(k) or old.get(k) for k in ("name", "requirement", "budget", "interest")}
    dnc = 1 if declined else int(old.get("do_not_call") or 0)
    run("""INSERT INTO customers(phone,name,requirement,budget,interest,callback_time,language,last_call,call_count,do_not_call) VALUES(?,?,?,?,?,?,?,?,1,?)
           ON CONFLICT(phone) DO UPDATE SET name=excluded.name,requirement=excluded.requirement,budget=excluded.budget,interest=excluded.interest,
           callback_time=excluded.callback_time,language=excluded.language,last_call=excluded.last_call,call_count=call_count+1,do_not_call=excluded.do_not_call""",
        (phone, v["name"], v["requirement"], v["budget"], v["interest"], sl.get("callback") or old.get("callback_time"), lang, time.time(), dnc))

def stats():
    c = q("SELECT * FROM calls")
    done = [x for x in c if x["status"] == "ended"]
    cnt = lambda key: {k: sum(1 for x in done if x[key] == k) for k in sorted({x[key] for x in done if x[key]})}
    return dict(total=len(c), active=len(c) - len(done), avg_duration=round(sum(x["duration"] or 0 for x in done) / len(done), 1) if done else 0,
                outcomes=cnt("outcome"), qualification=cnt("qualification"), failures=cnt("failure_reason"), languages=cnt("language"))

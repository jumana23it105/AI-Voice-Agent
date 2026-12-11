import json, os, time
from typing import Literal
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
import db, agent as A
db.init(); app = FastAPI(title="Voice agent")
HERE = os.path.dirname(__file__); REC = os.path.join(HERE, "recordings"); os.makedirs(REC, exist_ok=True)
LIVE = {}  # call_id -> state (also persisted in calls.state)

class Start(BaseModel):
    phone: str
    direction: Literal["inbound", "outbound"] = "inbound"
    language: Literal["en", "ta", "hi"] = "en"

class Turn(BaseModel):
    text: str = ""
    event: Literal["speech", "silence"] = "speech"
    confidence: float = 1.0
    interrupted: bool = False

class End(BaseModel):
    ended_by: str = "agent"

class RulesWeights(BaseModel):
    requirement: int
    budget_ok: int
    interest_high: int
    interest_medium: int
    name: int
    callback: int

class Rules(BaseModel):
    weights: RulesWeights
    min_budget: int
    hard_floor: int
    hot: int
    warm: int
    disqualify_on_not_interested: bool = True

def state(cid):
    r = db.q("SELECT state, status FROM calls WHERE id=?", (cid,), True)
    if not r: raise HTTPException(404, "call not found")
    if r["status"] == "ended":
        LIVE.pop(cid, None)
        raise HTTPException(409, "call already ended")
    if cid not in LIVE:
        LIVE[cid] = json.loads(r["state"])
    return LIVE[cid]

def turn(cid, role, text, lang, event="speech"):
    db.run("INSERT INTO turns(call_id,ts,role,text,lang,event) VALUES(?,?,?,?,?,?)", (cid, time.time(), role, text, lang, event))

@app.post("/api/calls")
def start(b: Start):
    if b.direction == "outbound" and db.is_dnc(b.phone):
        raise HTTPException(409, "Customer opted out (do-not-call)")
    mem = db.get_customer(b.phone) or {}
    s = A.new_state(b.language, b.direction, {k: mem.get(k) for k in ("name", "requirement", "budget", "interest")} if mem else {})
    g = A.open_call(s)
    cid = db.run("INSERT INTO calls(phone,direction,status,started,language,state) VALUES(?,?,?,?,?,?)",
                 (b.phone, b.direction, "active", time.time(), s["lang"], json.dumps(s, default=str)))
    LIVE[cid] = s; turn(cid, "agent", g, s["lang"])
    return dict(call_id=cid, greeting=g, lang=s["lang"], returning=bool(mem))

@app.post("/api/calls/{cid}/turn")
def do_turn(cid: int, b: Turn):
    s = state(cid); turn(cid, "user", b.text, s["lang"], "interrupt" if b.interrupted else b.event)
    r = A.step(s, b.text, b.event, b.confidence, b.interrupted); turn(cid, "agent", r["reply"], r["lang"])
    db.run("UPDATE calls SET state=?, language=? WHERE id=?", (json.dumps(s, default=str), s["lang"], cid)); return r

@app.post("/api/calls/{cid}/end")
def end(cid: int, b: End = End()):
    s = state(cid); f = A.finalize(s, b.ended_by); row = db.q("SELECT * FROM calls WHERE id=?", (cid,), True); now = time.time()
    db.run("""UPDATE calls SET status='ended',ended=?,duration=?,language=?,outcome=?,qualification=?,score=?,failure_reason=?,summary=?,slots=?,reasons=?,corrections=?,state=? WHERE id=?""",
           (now, now - row["started"], s["lang"], f["outcome"], f["qualification"], f["score"], f["failure_reason"], f["summary"],
            json.dumps(s["slots"], ensure_ascii=False), json.dumps(f["reasons"], ensure_ascii=False), json.dumps(s["corrections"], ensure_ascii=False), json.dumps(s, default=str), cid))
    db.save_customer(row["phone"], s["slots"], s["lang"], declined=s.get("declined", False)); LIVE.pop(cid, None); return f

@app.post("/api/calls/{cid}/audio")
async def audio(cid: int, file: UploadFile):
    if not db.q("SELECT id FROM calls WHERE id=?", (cid,), True):
        raise HTTPException(404, "call not found")
    p = os.path.join(REC, f"call_{cid}_{int(time.time())}.webm")
    with open(p, "wb") as f:
        f.write(await file.read())
    db.run("UPDATE calls SET audio_path=? WHERE id=?", (p, cid)); return dict(saved=p)

@app.get("/api/calls/{cid}/audio")
def get_audio(cid: int):
    row = db.q("SELECT audio_path FROM calls WHERE id=?", (cid,), True)
    if not row or not row["audio_path"]: raise HTTPException(404, "audio not found")
    p = os.path.abspath(row["audio_path"])
    if not p.startswith(os.path.abspath(REC)) or not os.path.isfile(p):
        raise HTTPException(404, "audio file missing")
    return FileResponse(p, media_type="audio/webm", filename=os.path.basename(p))

@app.get("/api/calls")
def calls(): return db.q("SELECT id,phone,direction,status,started,duration,language,outcome,qualification,score,failure_reason FROM calls ORDER BY id DESC LIMIT 200")
@app.get("/api/calls/{cid}")
def detail(cid: int):
    c = db.q("SELECT * FROM calls WHERE id=?", (cid,), True)
    if not c: raise HTTPException(404)
    c.pop("state"); c["turns"] = db.q("SELECT role,text,lang,event,ts FROM turns WHERE call_id=? ORDER BY id", (cid,))
    for k in ("slots", "reasons", "corrections"): c[k] = json.loads(c[k]) if c[k] else None
    return c
@app.get("/api/stats")
def stats(): return db.stats()
@app.get("/api/customers/{phone}")
def customer(phone: str): return db.get_customer(phone) or {}
@app.get("/api/rules")
def get_rules(): return A.load_rules()
@app.put("/api/rules")
def put_rules(r: Rules):
    data = r.model_dump()
    with open(A.RULES_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    return data
@app.get("/")
def index():
    p = os.path.join(HERE, "static", "index.html")
    if not os.path.isfile(p):
        p = os.path.join(HERE, "index.html")
    return FileResponse(p)

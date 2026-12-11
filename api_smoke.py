import os, sys, tempfile
_fd, _db_path = tempfile.mkstemp(suffix=".db"); os.close(_fd)
os.environ["VOICE_DB"] = _db_path
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient
import app as m
c = TestClient(m.app)
assert c.get("/").status_code == 200
for phone in ("+919876500001", "+919876500001"):
    r = c.post("/api/calls", json={"phone": phone}).json(); cid = r["call_id"]; print("greeting:", r["greeting"])
    for t in (["I need a 2BHK", "budget 60 lakhs", "my name is Ravi", "tomorrow 5 pm"] if not r["returning"] else ["yes", "tomorrow evening"]):
        print(" ->", c.post(f"/api/calls/{cid}/turn", json={"text": t}).json()["reply"])
    print(c.post(f"/api/calls/{cid}/end").json()["summary"])
assert c.post(f"/api/calls/{cid}/turn", json={"text": "hello"}).status_code == 409
up = c.post(f"/api/calls/{cid}/audio", files={"file": ("sample.webm", b"webm-test", "audio/webm")})
assert up.status_code == 200
saved_audio = up.json()["saved"]
assert c.get(f"/api/calls/{cid}/audio").status_code == 200
dnc_call = c.post("/api/calls", json={"phone": "+919876500002", "direction": "outbound"}).json()
c.post(f"/api/calls/{dnc_call['call_id']}/turn", json={"text": "not interested, stop calling"})
c.post(f"/api/calls/{dnc_call['call_id']}/end")
assert c.post("/api/calls", json={"phone": "+919876500002", "direction": "outbound"}).status_code == 409
assert c.put("/api/rules", json={}).status_code == 422
print(c.get("/api/stats").json()); print(len(c.get(f"/api/calls/{cid}").json()["turns"]), "turns stored")
for p in (saved_audio, _db_path):
    if os.path.exists(p):
        try: os.remove(p)
        except OSError: pass

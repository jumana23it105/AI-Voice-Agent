import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.pop("ANTHROPIC_API_KEY", None)
import agent as A
S = lambda t, **k: (t, k)
SIL = ("", dict(event="silence"))
MEM = dict(name="Ravi", requirement="2BHK", budget=5000000, interest="medium")
SC = [
 ("01 Happy path, hot lead (EN)", dict(), [S("Hi, I'm looking for a 3BHK"), S("around 80 lakhs"), S("my name is Ravi"), S("tomorrow at 5 pm")],
  dict(outcome="completed", qual="hot", slots=dict(requirement="3BHK", budget=8000000, name="Ravi", callback="tomorrow 5 pm"))),
 ("02 Warm lead, low budget", dict(), [S("I need a 2BHK"), S("budget is 15 lakhs"), S("Suresh"), S("tomorrow evening")],
  dict(outcome="completed", qual="warm", slots=dict(budget=1500000, name="Suresh"))),
 ("03 Cold lead, just browsing, leaves", dict(), [S("I'm just looking at plots"), S("thanks, bye")],
  dict(outcome="partial", qual="cold")),
 ("04 Not interested -> disqualified", dict(), [S("Not interested, please don't call again")], dict(outcome="declined", qual="disqualified")),
 ("05 Tamil full conversation", dict(lang="ta"), [S("எனக்கு 2BHK வேண்டும்"), S("50 லட்சம்"), S("என் பெயர் முருகன்"), S("நாளை மாலை")],
  dict(outcome="completed", lang="ta", slots=dict(requirement="2BHK", budget=5000000, name="முருகன்", callback="tomorrow evening"))),
 ("06 Hindi full conversation", dict(lang="hi"), [S("मुझे 3BHK चाहिए"), S("बजट 1 करोड़ है"), S("मेरा नाम अमित"), S("कल सुबह")],
  dict(outcome="completed", lang="hi", slots=dict(budget=10000000, name="अमित", callback="tomorrow morning"))),
 ("07 Language switch EN -> HI -> EN", dict(), [S("I need a 2BHK please"), S("बजट 50 लाख है"), S("my name is Priya here")],
  dict(min_switches=2, slots=dict(budget=5000000, name="Priya"))),
 ("08 Requirement changes midway (explicit)", dict(), [S("I want a 2BHK"), S("budget 70 lakhs"), S("actually I need a villa")],
  dict(slots=dict(requirement="villa", budget=7000000), corrections=1)),
 ("09 Contradiction -> clarify -> accept new", dict(), [S("2BHK, budget 30 lakhs"), S("my budget is 60 lakhs"), S("yes")],
  dict(slots=dict(budget=6000000), corrections=1, say=[(1, "Should I update")])),
 ("10 Contradiction -> clarify -> keep old", dict(), [S("2BHK, budget 30 lakhs"), S("my budget is 60 lakhs"), S("no, keep 30")],
  dict(slots=dict(budget=3000000), corrections=0)),
 ("11 Unrelated question, context kept", dict(), [S("I need a 3BHK"), S("who won the cricket match?"), S("budget 90 lakhs")],
  dict(slots=dict(requirement="3BHK", budget=9000000), say=[(1, "only assist"), (1, "budget")])),
 ("12 FAQ: price question mid-call", dict(), [S("I need a villa"), S("what is the price?")], dict(say=[(1, "45 lakh")], slots=dict(requirement="villa"))),
 ("13 Silence x3 -> failure", dict(), [SIL, SIL, SIL], dict(outcome="failed", failure="silence_timeout")),
 ("14 Silence then recovery", dict(), [SIL, S("sorry, I need a plot"), S("40 lakhs")], dict(slots=dict(requirement="plot", budget=4000000), failure=None)),
 ("15 Unintelligible speech x3 -> human handoff", dict(), [S("mmm", conf=0.2), S("", conf=0.0), S("xx", conf=0.3)],
  dict(outcome="failed", failure="speech_unrecognized")),
 ("16 Customer interrupts agent (barge-in)", dict(), [S("I need a 2BHK"), S("just tell me the price", interrupted=True)],
  dict(interruptions=1, say=[(1, "Sure,"), (1, "45 lakh")])),
 ("17 Asks for human", dict(), [S("I want to talk to a manager")], dict(outcome="escalated_to_human")),
 ("18 Returning customer memory", dict(memory=MEM), [S("yes"), S("my name is Ravi again")],
  dict(slots=dict(requirement="2BHK", budget=5000000), opening="Ravi")),
 ("19 Early callback request", dict(), [S("please call me tomorrow evening about a flat")], dict(slots=dict(callback="tomorrow evening", requirement="apartment"))),
 ("20 Self-correction in one sentence", dict(), [S("I need a 2BHK"), S("budget is 40 lakhs, no sorry 60 lakhs")], dict(slots=dict(budget=6000000), corrections=1)),
 ("21 Caller hangs up early", dict(ended_by="user_hangup"), [S("I need a 2BHK")], dict(outcome="abandoned", failure="dropped_early")),
 ("22 Asks to switch to Tamil", dict(), [S("Can we speak in Tamil please")], dict(lang="ta", say=[(0, "தமிழில் பேசலாம்")])),
 ("23 Budget below hard floor -> disqualified", dict(), [S("I need a plot"), S("only 3 lakhs")], dict(qual="disqualified")),
 ("24 Outbound call, user agrees", dict(direction="outbound"), [S("yes I have a minute, I need a house"), S("1.2 crore")], dict(slots=dict(budget=12000000), opening="calling about")),
 ("25 Returning customer confirms + updates slot", dict(memory=MEM), [S("yes, actually I need a villa"), S("tomorrow evening")],
  dict(outcome="completed", slots=dict(name="Ravi", requirement="villa", budget=5000000, callback="tomorrow evening"), corrections=1)),
 ("26 Bare budget with commas + two-word name", dict(), [S("I need a flat"), S("45,00,000"), S("my name is Ravi Kumar"), S("today evening")],
  dict(outcome="completed", slots=dict(requirement="apartment", budget=4500000, name="Ravi Kumar", callback="today evening"))),
]
def run():
    rows, log, ok_all = [], [], True
    for name, cfg, turns, exp in SC:
        s = A.new_state(cfg.get("lang", "en"), cfg.get("direction", "inbound"), cfg.get("memory")); op = A.open_call(s)
        tr = [("agent", op)]; replies = []
        for t, kw in turns:
            r = A.step(s, t, **kw); replies.append(r["reply"]); tr += [("user", t or f"<{kw.get('event','silence')}>"), ("agent", r["reply"])]
            if r["end"]: break
        f = A.finalize(s, cfg.get("ended_by", "agent")); errs = []
        for k, v in exp.get("slots", {}).items():
            if s["slots"].get(k) != v: errs.append(f"slot {k}={s['slots'].get(k)!r} want {v!r}")
        chk = lambda key, got: key in exp and exp[key] != got and errs.append(f"{key}={got!r} want {exp[key]!r}")
        chk("outcome", f["outcome"]); chk("qual", f["qualification"]); chk("failure", f["failure_reason"]); chk("lang", s["lang"])
        chk("corrections", len(s["corrections"])); chk("interruptions", s["interruptions"])
        if "min_switches" in exp and s["switches"] < exp["min_switches"]: errs.append(f"switches={s['switches']}")
        for i, sub in exp.get("say", []):
            if sub not in replies[i]: errs.append(f"reply {i} lacks {sub!r}")
        if "opening" in exp and exp["opening"] not in op: errs.append("opening")
        ok = not errs; ok_all &= ok
        rows.append(f"| {name} | {f['outcome']} | {f['qualification']} ({f['score']}) | {f['failure_reason'] or '-'} | {'PASS' if ok else 'FAIL: ' + '; '.join(errs)} |")
        log.append(f"### {name}\n" + "\n".join(f"- **{r}**: {t}" for r, t in tr) + f"\n\n_{f['summary']}_\n")
    md = "| Scenario | Outcome | Lead | Failure reason | Result |\n|---|---|---|---|---|\n" + "\n".join(rows)
    with open(os.path.join(os.path.dirname(__file__), "RESULTS.md"), "w", encoding="utf-8") as f:
        f.write("# Test results\n\n" + md + "\n\n# Transcripts\n\n" + "\n".join(log))
    print(md); print("\nALL PASS" if ok_all else "\nFAILURES"); return ok_all
if __name__ == "__main__": sys.exit(0 if run() else 1)

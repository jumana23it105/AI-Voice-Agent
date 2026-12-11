"""Conversation engine: language detection, extraction, correction handling,
interruption/silence/retry recovery, qualification. Rule-based by default;
if ANTHROPIC_API_KEY is set, Claude adds extraction + natural rephrasing."""
import re, os, json, urllib.request

HERE = os.path.dirname(__file__)
RULES_PATH = os.path.join(HERE, "rules.json")
SLOTS = ["requirement", "budget", "name", "callback"]  # question order
STOP = {"looking","interested","searching","planning","thinking","ok","okay","fine","not","a","the","in","from","here",
        "calling","just","very","also","want","need","sure","good","tomorrow","today","again","please","thanks","thank","later","tell","telling"}

def load_rules():
    try:
        with open(RULES_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"weights": {"requirement":20,"budget_ok":30,"interest_high":25,"interest_medium":10,"name":10,"callback":15},
                "min_budget":2000000,"hard_floor":500000,"hot":70,"warm":40,"disqualify_on_not_interested":True}

# ---------- localized text ----------
LABEL = {"en": dict(requirement="requirement", budget="budget", name="name", callback="callback time"),
         "ta": dict(requirement="தேவை", budget="பட்ஜெட்", name="பெயர்", callback="அழைப்பு நேரம்"),
         "hi": dict(requirement="ज़रूरत", budget="बजट", name="नाम", callback="कॉलबैक समय")}
TXT = {
"en": dict(
 greet_in="Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?",
 greet_out="Hello, this is Meena from Sri Meenakshi Homes, calling about your property enquiry. Do you have a minute?",
 greet_back="Welcome back{nm}! Last time you were looking for {requirement}. Is that still what you need?",
 ask_requirement="What kind of property are you looking for? For example a 2BHK, villa or plot.",
 ask_budget="What budget do you have in mind?", ask_name="May I have your name?",
 ask_callback="When would be a good time for our advisor to call you?",
 upd="Got it, I've updated your {label} to {value}.",
 conflict="Earlier you said your {label} was {old}, and now {new}. Should I update it to {new}?",
 kept="No problem, I'll keep {old}.",
 close="Thank you{nm}. Our advisor will call you {callback}. Have a great day!",
 silence1="Are you still there? Can you hear me?", silence2="I couldn't hear you clearly. Could you please say that again?",
 silence_end="I haven't heard back, so I'll try you again later. Thank you!",
 unclear="Sorry, I didn't catch that. Could you repeat?",
 human="Let me connect you to a team member. Please hold.",
 decline="Understood, sorry to disturb you. We won't call again. Thank you!",
 offtopic="I'm not able to help with that, I only assist with property enquiries.",
 back_to="Coming back to your enquiry:", faq_price="Our 2BHK homes start at 45 lakh.",
 faq_location="Our projects are in Madurai and nearby areas.", bye="Thank you, have a great day!", ack="Sure,",
 lang_switched="Sure, let's continue in English."),
"ta": dict(
 greet_in="வணக்கம், ஸ்ரீ மீனாட்சி ஹோம்ஸிலிருந்து மீனா பேசுகிறேன். உங்களுக்கு எப்படி உதவலாம்?",
 greet_out="வணக்கம், ஸ்ரீ மீனாட்சி ஹோம்ஸிலிருந்து மீனா பேசுகிறேன். உங்கள் சொத்து விசாரணை பற்றி அழைக்கிறேன். சற்று பேசலாமா?",
 greet_back="மீண்டும் வருக{nm}! கடந்த முறை நீங்கள் {requirement} தேடினீர்கள். இன்னும் அதே தேவையா?",
 ask_requirement="நீங்கள் எந்த வகை சொத்து தேடுகிறீர்கள்? உதாரணமாக 2BHK, வில்லா அல்லது மனை?",
 ask_budget="உங்கள் பட்ஜெட் எவ்வளவு?", ask_name="உங்கள் பெயரை சொல்ல முடியுமா?",
 ask_callback="எங்கள் ஆலோசகர் எப்போது உங்களை அழைக்கலாம்?",
 upd="சரி, உங்கள் {label} {value} என்று மாற்றிவிட்டேன்.",
 conflict="முன்பு உங்கள் {label} {old} என்றீர்கள், இப்போது {new} என்கிறீர்கள். {new} என்று மாற்றலாமா?",
 kept="சரி, {old} என்றே வைத்திருக்கிறேன்.",
 close="நன்றி{nm}. எங்கள் ஆலோசகர் {callback} உங்களை அழைப்பார். இனிய நாளாகட்டும்!",
 silence1="நீங்கள் இருக்கிறீர்களா? என் குரல் கேட்கிறதா?", silence2="குரல் தெளிவாக கேட்கவில்லை. மீண்டும் சொல்ல முடியுமா?",
 silence_end="உங்கள் பதில் கிடைக்கவில்லை. பிறகு மீண்டும் அழைக்கிறோம். நன்றி!",
 unclear="மன்னிக்கவும், புரியவில்லை. மீண்டும் சொல்ல முடியுமா?",
 human="சரி, எங்கள் குழு உறுப்பினரிடம் இணைக்கிறேன். சற்று காத்திருங்கள்.",
 decline="புரிகிறது, தொந்தரவுக்கு மன்னிக்கவும். இனி அழைக்க மாட்டோம். நன்றி!",
 offtopic="அது பற்றி எனக்குத் தெரியவில்லை, நான் சொத்து விசாரணைகளுக்கு மட்டுமே உதவுகிறேன்.",
 back_to="நம் விசாரணைக்கு வருவோம்:", faq_price="எங்கள் 2BHK வீடுகள் 45 லட்சத்தில் தொடங்கும்.",
 faq_location="எங்கள் திட்டங்கள் மதுரை மற்றும் சுற்றுவட்டாரத்தில் உள்ளன.", bye="நன்றி, நல்ல நாளாகட்டும்!", ack="சரி,",
 lang_switched="சரி, தமிழில் பேசலாம்."),
"hi": dict(
 greet_in="नमस्ते, मैं श्री मीनाक्षी होम्स से मीना बोल रही हूँ। मैं आपकी कैसे मदद कर सकती हूँ?",
 greet_out="नमस्ते, मैं श्री मीनाक्षी होम्स से मीना बोल रही हूँ, आपकी प्रॉपर्टी पूछताछ के बारे में। क्या अभी बात कर सकते हैं?",
 greet_back="फिर से स्वागत है{nm}! पिछली बार आप {requirement} देख रहे थे। क्या अब भी वही चाहिए?",
 ask_requirement="आप किस तरह की प्रॉपर्टी देख रहे हैं? जैसे 2BHK, विला या प्लॉट?",
 ask_budget="आपका बजट कितना है?", ask_name="क्या आप अपना नाम बता सकते हैं?",
 ask_callback="हमारे सलाहकार आपको कब कॉल करें?",
 upd="ठीक है, मैंने आपका {label} {value} कर दिया है।",
 conflict="पहले आपने {label} {old} बताया था, अब {new} कह रहे हैं। क्या मैं {new} कर दूँ?",
 kept="ठीक है, मैं {old} ही रखती हूँ।",
 close="धन्यवाद{nm}। हमारे सलाहकार {callback} आपको कॉल करेंगे। आपका दिन शुभ हो!",
 silence1="क्या आप लाइन पर हैं? मेरी आवाज़ आ रही है?", silence2="आवाज़ साफ़ नहीं आई। क्या आप दोबारा बोल सकते हैं?",
 silence_end="आपका जवाब नहीं मिला। हम बाद में दोबारा कॉल करेंगे। धन्यवाद!",
 unclear="माफ़ कीजिए, समझ नहीं आया। क्या आप दोहरा सकते हैं?",
 human="ठीक है, मैं आपको हमारी टीम के सदस्य से जोड़ती हूँ। कृपया प्रतीक्षा करें।",
 decline="समझ गई, परेशानी के लिए माफ़ी। हम दोबारा कॉल नहीं करेंगे। धन्यवाद!",
 offtopic="इसमें मैं मदद नहीं कर सकती, मैं सिर्फ़ प्रॉपर्टी पूछताछ में सहायता करती हूँ।",
 back_to="अपनी पूछताछ पर लौटते हैं:", faq_price="हमारे 2BHK घर 45 लाख से शुरू होते हैं।",
 faq_location="हमारे प्रोजेक्ट मदुरै और आसपास के इलाकों में हैं।", bye="धन्यवाद, आपका दिन शुभ हो!", ack="ठीक है,",
 lang_switched="ठीक है, हम हिंदी में बात करते हैं।"),
}
def T(lang, key, **kw):
    return TXT.get(lang, TXT["en"])[key].format(**kw)

# ---------- extraction ----------
UNIT = r"(crores?|cr|lakhs?|lacs?|lakh|lac|l|k|thousand|லட்சம்|லட்சத்தில்|கோடி|லாக்|लाख|करो)(?![a-z])"
def _mult(u):
    if u.startswith(("cr", "கோடி", "करो")): return 1e7
    if u[0] == "l" or u.startswith(("ல", "लाख")): return 1e5
    return 1e3
def parse_budgets(t, allow_bare=False):
    t = re.sub(r"(?<=\d),(?=\d)", "", t.lower())
    vals = [int(float(m.group(1)) * _mult(m.group(2))) for m in re.finditer(r"(\d+(?:\.\d+)?)\s*" + UNIT, t)]
    if not vals:
        vals = [int(m.group(1)) for m in re.finditer(r"(?:₹|rs\.?|rupees)\s*(\d{5,})", t)]
    if not vals and allow_bare:
        vals = [int(m.group(1)) for m in re.finditer(r"\b(\d{5,})\b", t)]
    return vals
def inr(n):
    n = int(n)
    if n >= 10**7: return f"{n/1e7:g} crore"
    if n >= 10**5: return f"{n/1e5:g} lakh"
    return f"₹{n}"
REQ = [(r"([1-4])\s*-?\s*bhk", lambda m: f"{m.group(1)}BHK"), (r"villa|வில்லா|विला", lambda m: "villa"),
       (r"plot|மனை|நிலம்|प्लॉट|जमीन|\bland\b", lambda m: "plot"),
       (r"apartment|flat|அபார்ட்மெண்ட்|ஃபிளாட்|फ्लैट", lambda m: "apartment"),
       (r"commercial|shop|கடை|दुकान", lambda m: "commercial"), (r"house|வீடு|घर|मकान", lambda m: "house")]
def parse_reqs(t):
    t = t.lower(); out = []
    for pat, f in REQ:
        for m in re.finditer(pat, t): out.append((m.start(), f(m)))
    return [v for _, v in sorted(out)]
MAP = {"நாளை": "tomorrow", "இன்று": "today", "कल": "tomorrow", "आज": "today", "காலை": "morning", "மதியம்": "afternoon",
       "மாலை": "evening", "இரவு": "night", "सुबह": "morning", "दोपहर": "afternoon", "शाम": "evening", "रात": "night"}
LOC_CB = {
    "ta": {"tomorrow": "நாளை", "today": "இன்று", "morning": "காலை", "afternoon": "மதியம்", "evening": "மாலை", "night": "இரவு"},
    "hi": {"tomorrow": "कल", "today": "आज", "morning": "सुबह", "afternoon": "दोपहर", "evening": "शाम", "night": "रात"},
}
def loc_callback(cb, lang):
    if not cb or lang not in LOC_CB: return cb
    m = LOC_CB[lang]
    return " ".join(m.get(w, w) for w in cb.split())
DAY = r"day after tomorrow|tomorrow|today|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday|next week|this weekend|நாளை|இன்று|कल|आज"
PART = r"morning|afternoon|evening|night|காலை|மதியம்|மாலை|இரவு|सुबह|दोपहर|शाम|रात"
TIME = r"\d{1,2}(?::\d{2})?\s*(?:am|pm)|\d{1,2}\s*(?:மணி|बजे)"
CALLW = r"call me|call back|callback|ring me|contact me|அழை|कॉल|फोन कर"
def parse_callback(t):
    t = t.lower(); bits = []
    for p in (DAY, PART, TIME):
        m = re.search(p, t)
        if m: bits.append(MAP.get(m.group(0), m.group(0)))
    return " ".join(bits) or None
NOTINT = r"not interested|no interest|don'?t call|do not call|stop calling|remove my number|வேண்டாம்|ஆர்வம் இல்லை|नहीं चाहिए|रुचि नहीं"
HUMAN = r"human|real person|talk to (a |an )?(agent|person|someone|manager)|manager|representative|மனிதர்|इंसान|अधिकारी"
BYE = r"\b(bye|goodbye|that'?s all)\b|நன்றி|धन्यवाद|शुक्रिया|thank you|thanks"
HIGH = r"very interested|really interested|urgent|immediately|asap|ready to (buy|book)|book|site visit|visit the site|serious|உடனே|तुरंत|जल्दी|बहुत रुचि"
LOW = r"just (looking|browsing|checking|exploring)|not sure|maybe later|no hurry|no rush|बस देख|सिर्फ़ देख"
MED = r"interested|looking for|need|want|searching|planning|வேண்டும்|தேடு|चाहिए|देख रहे"
CORR = r"actually|sorry|i meant|i mean|instead|correction|change (it|that)|wait|no no|rather|உண்மையில்|மாற்ற|दरअसल|नहीं नहीं|बदल|मेरा मतलब"
QRE = r"\?|^\s*(what|who|where|when|how|why|which|is|are|do|does|can|could|will|tell me|क्या|कौन|कहाँ|कब|कैसे|क्यों|என்ன|யார்|எங்கே|எப்போது|எப்படி|ஏன்)\b"
PRICE = r"price|cost|rate|how much|விலை|कीमत|दाम|कितना"
LOC = r"where|location|locat|address|எங்கே|இடம்|कहाँ|कहां|लोकेशन"
LANGREQ = {"ta": r"(speak|talk|switch|change).{0,20}tamil|tamil (please|la)|in tamil|தமிழில்",
           "hi": r"(speak|talk|switch|change).{0,20}hindi|hindi (please|mein)|in hindi|हिंदी में|हिन्दी में",
           "en": r"(speak|talk|switch|change).{0,20}english|in english|english please"}
YES = {"yes","yeah","yep","sure","correct","right","ok","okay","haan","ha","new","latest","updated","update","please","ஆம்","ஆமா","ஆமாம்","हाँ","हां","जी","नया"}
NO = {"no","nope","nahi","illa","old","earlier","previous","original","keep","இல்லை","இல்ல","பழைய","नहीं","पहले","पुराना"}
def yn(t):
    toks = set(re.findall(r"[\w\u0900-\u097f\u0b80-\u0bff]+", t.lower()))
    if toks & NO: return "n"
    if toks & YES: return "y"
    return None

def detect_lang(text, cur):
    for lg, pat in LANGREQ.items():
        if re.search(pat, text.lower()): return lg
    ta = len(re.findall(r"[\u0b80-\u0bff]", text)); hi = len(re.findall(r"[\u0900-\u097f]", text))
    if ta > hi and ta >= 2: return "ta"
    if hi > ta and hi >= 2: return "hi"
    if ta == 0 and hi == 0 and len(re.findall(r"[A-Za-z]{2,}", text)) >= 3: return "en"
    return cur

def extract(text, s):
    """returns (found_slots, self_corrected)"""
    f, corr = {}, False
    low = text.lower(); asked = s.get("asked")
    reqs = parse_reqs(text)
    if reqs: f["requirement"] = reqs[-1]; corr |= len(set(reqs)) > 1
    bs = parse_budgets(text, allow_bare=(asked == "budget"))
    if bs: f["budget"] = bs[-1]; corr |= len(set(bs)) > 1
    m = re.search(r"(?:my name is|name is|i am|i'm|this is)\s+([^\d.,!?]+)", text, re.I) or \
        re.search(r"(?:என் பெயர்|मेरा नाम)\s+([^\s.,।!?]+)", text)
    if m:
        words = []
        for w in re.findall(r"[\w\u0900-\u097f\u0b80-\u0bff]+", m.group(1)):
            if w.lower() in STOP: break
            words.append(w.capitalize() if w.isascii() else w)
            if len(words) == 2: break
        if words: f["name"] = " ".join(words)
    elif asked == "name" and not f and len(text.split()) <= 3 and not re.search(r"\d|\?", text) and yn(text) is None and not re.search(f"{NOTINT}|{HUMAN}|{BYE}|{QRE}|{CALLW}", low):
        cand = text.strip().split()[0].strip(".,!।")
        if cand and cand.lower() not in STOP:
            f["name"] = cand.capitalize() if cand.isascii() else cand
    if asked == "callback" or re.search(CALLW, low):
        cb = parse_callback(text)
        if cb: f["callback"] = cb
    if re.search(HIGH, low): f["interest"] = "high"
    elif re.search(LOW, low): f["interest"] = "low"
    elif re.search(MED, low) and not s["slots"].get("interest"): f["interest"] = "medium"
    return f, corr or bool(re.search(CORR, low))

def _claude(system, user, n=300):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key: return None
    try:
        body = json.dumps({"model": os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"), "max_tokens": n, "system": system,
                           "messages": [{"role": "user", "content": user}]}).encode()
        req = urllib.request.Request("https://api.anthropic.com/v1/messages", body,
              {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        return json.load(urllib.request.urlopen(req, timeout=8))["content"][0]["text"]
    except Exception: return None

def llm_extract(text, s):
    out = _claude("Extract from a property-sales call utterance (any language). Reply ONLY JSON with optional keys: "
                  "requirement (e.g. 2BHK/villa/plot), budget (integer rupees), name, callback (english phrase), "
                  "interest (high|medium|low).", text)
    try: return {k: v for k, v in json.loads(re.sub(r"```\w*", "", out)).items() if v}
    except Exception: return {}

def polish(reply, s, text):
    out = _claude("You are Meena, a warm phone sales agent. Rewrite the planned reply naturally in the SAME language, "
                  "keep every fact and the final question, max 2 short sentences. Output only the reply.",
                  f"Customer said: {text}\nPlanned reply: {reply}", 160)
    return out.strip() if out else reply

# ---------- state / flow ----------
def new_state(lang="en", direction="inbound", memory=None):
    return dict(lang=lang, direction=direction, memory=memory or {}, slots=dict(name=None, requirement=None, budget=None, interest=None, callback=None),
                asked=None, pending=None, silence=0, unclear=0, interruptions=0, switches=0, corrections=[], fail=None,
                declined=False, escalated=False, awaiting_memory=False, closed=False, turns=0, questions=0)

def nm(s): return f" {s['slots']['name']}" if s["slots"].get("name") else ""
def open_call(s):
    L, mem = s["lang"], s["memory"]
    if mem.get("requirement"):
        s["awaiting_memory"] = True
        return T(L, "greet_back", nm=f" {mem['name']}" if mem.get("name") else "", requirement=mem["requirement"])
    s["asked"] = None
    return T(L, "greet_out" if s["direction"] == "outbound" else "greet_in")

def next_prompt(s):
    for k in SLOTS:
        if not s["slots"].get(k):
            s["asked"] = k; return T(s["lang"], "ask_" + k)
    return None

def out(s, reply, end=False): return dict(reply=reply, end=end, lang=s["lang"], slots=s["slots"], stage="closed" if s["closed"] else "open")

def step(s, text="", event="speech", conf=1.0, interrupted=False):
    L = s["lang"]; s["turns"] += 1
    if event == "silence":
        s["silence"] += 1
        if s["silence"] >= 3: s["fail"] = "silence_timeout"; return out(s, T(L, "silence_end"), True)
        return out(s, T(L, "silence1" if s["silence"] == 1 else "silence2"))
    s["silence"] = 0
    if not text.strip() or conf < 0.45:
        s["unclear"] += 1
        if s["unclear"] >= 3: s["fail"] = "speech_unrecognized"; s["escalated"] = True; return out(s, T(L, "human"), True)
        return out(s, T(L, "unclear"))
    s["unclear"] = 0
    new = detect_lang(text, L)
    lang_req = any(re.search(pat, text.lower()) for pat in LANGREQ.values())
    if new != L: s["switches"] += 1; s["lang"] = L = new
    low = text.lower(); parts = []
    if interrupted: s["interruptions"] += 1; parts.append(T(L, "ack"))
    found, selfcorr = extract(text, s)
    if not any(k in found for k in ("requirement", "budget", "name", "callback")):
        for k, v in llm_extract(text, s).items(): found.setdefault(k, v)
    sl = s["slots"]
    # returning-customer confirmation
    if s["awaiting_memory"]:
        s["awaiting_memory"] = False
        mem_ans = yn(text)
        if mem_ans == "y":
            for k in ("name", "requirement", "budget", "interest"): sl[k] = sl[k] or s["memory"].get(k)
        elif mem_ans == "n" and s["memory"].get("name") and not sl.get("name"):
            sl["name"] = s["memory"]["name"]
    # pending clarification
    p = s["pending"]
    if p:
        ans = "y" if found.get(p["slot"]) == p["new"] else "n" if found.get(p["slot"]) == p["old"] else yn(text)
        if ans is None:
            return out(s, T(L, "conflict", label=LABEL[L][p["slot"]], old=p["oldd"], new=p["newd"]))
        if ans == "y":
            sl[p["slot"]] = p["new"]; s["corrections"].append(dict(slot=p["slot"], old=p["old"], new=p["new"], how="clarified"))
            parts.append(T(L, "upd", label=LABEL[L][p["slot"]], value=p["newd"]))
        else: parts.append(T(L, "kept", old=p["oldd"]))
        s["pending"] = None; found.pop(p["slot"], None)
    if re.search(NOTINT, low):
        s["declined"] = True; sl["interest"] = "none"; return out(s, T(L, "decline"), True)
    if re.search(HUMAN, low):
        s["escalated"] = True; return out(s, T(L, "human"), True)
    # apply slots, detect change/contradiction
    disp = lambda k, v: inr(v) if k == "budget" else v
    conflict_item = None
    for k, v in found.items():
        old = sl.get(k)
        vals = {"budget": parse_budgets(text, allow_bare=(s.get("asked") == "budget")), "requirement": parse_reqs(text)}.get(k, [])
        if old is None and len(set(vals)) > 1:
            s["corrections"].append(dict(slot=k, old=vals[0], new=v, how="self_correction"))
            parts.append(T(L, "upd", label=LABEL[L][k], value=disp(k, v)))
        if old in (None, v): sl[k] = v; continue
        if k in ("interest", "callback") or selfcorr:
            sl[k] = v
            if k in ("requirement", "budget", "name"):
                s["corrections"].append(dict(slot=k, old=old, new=v, how="explicit"))
                parts.append(T(L, "upd", label=LABEL[L][k], value=disp(k, v)))
        elif conflict_item is None:
            conflict_item = (k, old, v)
    if conflict_item is not None:
        k, old, v = conflict_item
        s["pending"] = dict(slot=k, old=old, new=v, oldd=disp(k, old), newd=disp(k, v))
        parts.append(T(L, "conflict", label=LABEL[L][k], old=disp(k, old), new=disp(k, v)))
        return out(s, " ".join(parts))
    # questions / off-topic
    answered = False
    if lang_req and not found and not re.search(PRICE, low) and not re.search(LOC, low):
        parts.append(T(L, "lang_switched"))
    elif re.search(QRE, low) or re.search(PRICE, low) and not found:
        if re.search(PRICE, low): parts.append(T(L, "faq_price")); answered = True
        elif re.search(LOC, low): parts.append(T(L, "faq_location")); answered = True
        elif not found: parts.append(T(L, "offtopic")); answered = True
        s["questions"] += answered
    if not found and not answered and not parts[-1:] and re.search(BYE, low):
        parts.append(T(L, "bye")); return out(s, " ".join(parts), True)
    prompt = next_prompt(s)
    if prompt:
        if answered: parts.append(T(L, "back_to"))
        parts.append(prompt); s["closed"] = False
        return out(s, " ".join(parts) if not os.getenv("ANTHROPIC_API_KEY") else polish(" ".join(parts), s, text))
    s["closed"] = True
    parts.append(T(L, "close", nm=nm(s), callback=loc_callback(sl["callback"], L)))
    return out(s, " ".join(parts), True)

# ---------- qualification & wrap-up ----------
def qualify(s, rules=None):
    r = rules or load_rules(); sl = s["slots"]; w = r["weights"]; score = 0; why = []
    if s["declined"] and r.get("disqualify_on_not_interested", True):
        return dict(status="disqualified", score=0, reasons=["customer not interested / do-not-call"])
    b = sl.get("budget")
    if b and b < r.get("hard_floor", 0):
        return dict(status="disqualified", score=0, reasons=[f"budget {inr(b)} below hard floor {inr(r['hard_floor'])}"])
    if sl.get("requirement"): score += w["requirement"]; why.append("requirement captured")
    if b:
        if b >= r["min_budget"]: score += w["budget_ok"]; why.append(f"budget {inr(b)} meets minimum")
        else: why.append(f"budget {inr(b)} below minimum {inr(r['min_budget'])}")
    i = sl.get("interest")
    if i: score += w.get("interest_" + i, 0); why.append(f"interest {i}")
    if sl.get("name"): score += w["name"]; why.append("name captured")
    if sl.get("callback"): score += w["callback"]; why.append("callback time agreed")
    st = "hot" if score >= r["hot"] else "warm" if score >= r["warm"] else "cold"
    return dict(status=st, score=score, reasons=why)

def finalize(s, ended_by="agent"):
    q = qualify(s); sl = s["slots"]; fail = s["fail"]
    missing = [k for k in SLOTS if not sl.get(k)]
    if s["declined"]: outcome = "declined"
    elif fail: outcome = "failed"
    elif s["escalated"]: outcome = "escalated_to_human"
    elif not missing: outcome = "completed"
    elif ended_by == "user_hangup": outcome, fail = "abandoned", "dropped_early"
    else: outcome = "partial"
    summary = (f"{s['direction'].title()} call in {s['lang']} ({s['switches']} language switches, {s['interruptions']} interruptions). "
               f"Customer {sl.get('name') or 'unknown'} wants {sl.get('requirement') or 'n/a'}, budget "
               f"{inr(sl['budget']) if sl.get('budget') else 'n/a'}, interest {sl.get('interest') or 'n/a'}, callback {sl.get('callback') or 'n/a'}. "
               f"{len(s['corrections'])} correction(s). Outcome {outcome}; lead {q['status']} ({q['score']}).")
    return dict(outcome=outcome, qualification=q["status"], score=q["score"], reasons=q["reasons"], failure_reason=fail, summary=summary)

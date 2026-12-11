# Meena: multilingual voice agent (English / தமிழ் / हिन्दी)

## Run
    pip install -r requirements.txt
    uvicorn app:app --reload          # dashboard + live call at http://localhost:8000
    python run_scenarios.py           # 26 scenarios -> RESULTS.md (with transcripts)
    python api_smoke.py               # end-to-end API + DB + cross-call memory + DNC + audio
Optional: copy `.env.example` to `.env` and set `ANTHROPIC_API_KEY=...` to turn on Claude for slot extraction (fallback when rules find nothing) and for natural rephrasing of replies.
Without a key the agent is fully rule-based and deterministic, which is how the tests run.

## Architecture
    Caller audio ─▶ STT (browser Web Speech here; swap Whisper / Sarvam / Google STT) ─▶ text + confidence
        │                                                                                    │
        │  barge-in: speech start while TTS plays ─▶ cancel TTS, send interrupted=true       ▼
        │  10 s quiet ─▶ event=silence                                          POST /api/calls/{id}/turn
        ▼                                                                                    │
    TTS (speechSynthesis; swap Azure / ElevenLabs / Sarvam) ◀── reply ◀── agent.step():
        1 silence / low-confidence retry ladder  (3 strikes -> fail: silence_timeout | speech_unrecognized + human handoff)
        2 language detect per turn (script + explicit request) -> reply in that language
        3 resolve pending clarification (yes/no or restated value)
        4 intent guards: do-not-call, human request
        5 extract slots (rules, +Claude optional) -> compare with call memory
              new slot            -> store
              explicit change     -> update + confirm ("actually a villa")
              silent contradiction-> ask "Earlier X, now Y. Update?"  (context kept, nothing lost)
        6 unrelated / FAQ question -> answer or deflect, then "Coming back to your enquiry:" + the pending question
        7 next missing slot (requirement, budget, name, callback) or closing
    End of call -> finalize(): configurable qualification (rules.json), outcome, failure reason, summary
    SQLite: customers (cross-call memory), calls, turns (transcripts), audio samples in recordings/

## API
POST /api/calls · POST /api/calls/{id}/turn · POST /api/calls/{id}/end · POST/GET /api/calls/{id}/audio
GET /api/calls · GET /api/calls/{id} · GET /api/stats · GET /api/customers/{phone} · GET/PUT /api/rules

## Production notes
Telephony (Twilio/Exotel) would stream audio to the same /turn contract through a media-stream bridge; recordings need caller consent; Tamil/Hindi romanized (Tanglish/Hinglish) input needs a stronger classifier than the keyword rules here.

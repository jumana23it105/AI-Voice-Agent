# Test results

| Scenario | Outcome | Lead | Failure reason | Result |
|---|---|---|---|---|
| 01 Happy path, hot lead (EN) | completed | hot (85) | - | PASS |
| 02 Warm lead, low budget | completed | warm (55) | - | PASS |
| 03 Cold lead, just browsing, leaves | partial | cold (20) | - | PASS |
| 04 Not interested -> disqualified | declined | disqualified (0) | - | PASS |
| 05 Tamil full conversation | completed | hot (85) | - | PASS |
| 06 Hindi full conversation | completed | hot (85) | - | PASS |
| 07 Language switch EN -> HI -> EN | partial | hot (70) | - | PASS |
| 08 Requirement changes midway (explicit) | partial | warm (60) | - | PASS |
| 09 Contradiction -> clarify -> accept new | partial | warm (50) | - | PASS |
| 10 Contradiction -> clarify -> keep old | partial | warm (50) | - | PASS |
| 11 Unrelated question, context kept | partial | warm (60) | - | PASS |
| 12 FAQ: price question mid-call | partial | cold (30) | - | PASS |
| 13 Silence x3 -> failure | failed | cold (0) | silence_timeout | PASS |
| 14 Silence then recovery | partial | warm (60) | - | PASS |
| 15 Unintelligible speech x3 -> human handoff | failed | cold (0) | speech_unrecognized | PASS |
| 16 Customer interrupts agent (barge-in) | partial | cold (30) | - | PASS |
| 17 Asks for human | escalated_to_human | cold (0) | - | PASS |
| 18 Returning customer memory | partial | hot (70) | - | PASS |
| 19 Early callback request | partial | cold (35) | - | PASS |
| 20 Self-correction in one sentence | partial | warm (60) | - | PASS |
| 21 Caller hangs up early | abandoned | cold (30) | dropped_early | PASS |
| 22 Asks to switch to Tamil | partial | cold (0) | - | PASS |
| 23 Budget below hard floor -> disqualified | partial | disqualified (0) | - | PASS |
| 24 Outbound call, user agrees | partial | warm (60) | - | PASS |
| 25 Returning customer confirms + updates slot | completed | hot (85) | - | PASS |
| 26 Bare budget with commas + two-word name | completed | hot (85) | - | PASS |

# Transcripts

### 01 Happy path, hot lead (EN)
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: Hi, I'm looking for a 3BHK
- **agent**: What budget do you have in mind?
- **user**: around 80 lakhs
- **agent**: May I have your name?
- **user**: my name is Ravi
- **agent**: When would be a good time for our advisor to call you?
- **user**: tomorrow at 5 pm
- **agent**: Thank you Ravi. Our advisor will call you tomorrow 5 pm. Have a great day!

_Inbound call in en (0 language switches, 0 interruptions). Customer Ravi wants 3BHK, budget 80 lakh, interest medium, callback tomorrow 5 pm. 0 correction(s). Outcome completed; lead hot (85)._

### 02 Warm lead, low budget
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a 2BHK
- **agent**: What budget do you have in mind?
- **user**: budget is 15 lakhs
- **agent**: May I have your name?
- **user**: Suresh
- **agent**: When would be a good time for our advisor to call you?
- **user**: tomorrow evening
- **agent**: Thank you Suresh. Our advisor will call you tomorrow evening. Have a great day!

_Inbound call in en (0 language switches, 0 interruptions). Customer Suresh wants 2BHK, budget 15 lakh, interest medium, callback tomorrow evening. 0 correction(s). Outcome completed; lead warm (55)._

### 03 Cold lead, just browsing, leaves
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I'm just looking at plots
- **agent**: What budget do you have in mind?
- **user**: thanks, bye
- **agent**: Thank you, have a great day!

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants plot, budget n/a, interest low, callback n/a. 0 correction(s). Outcome partial; lead cold (20)._

### 04 Not interested -> disqualified
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: Not interested, please don't call again
- **agent**: Understood, sorry to disturb you. We won't call again. Thank you!

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants n/a, budget n/a, interest none, callback n/a. 0 correction(s). Outcome declined; lead disqualified (0)._

### 05 Tamil full conversation
- **agent**: வணக்கம், ஸ்ரீ மீனாட்சி ஹோம்ஸிலிருந்து மீனா பேசுகிறேன். உங்களுக்கு எப்படி உதவலாம்?
- **user**: எனக்கு 2BHK வேண்டும்
- **agent**: உங்கள் பட்ஜெட் எவ்வளவு?
- **user**: 50 லட்சம்
- **agent**: உங்கள் பெயரை சொல்ல முடியுமா?
- **user**: என் பெயர் முருகன்
- **agent**: எங்கள் ஆலோசகர் எப்போது உங்களை அழைக்கலாம்?
- **user**: நாளை மாலை
- **agent**: நன்றி முருகன். எங்கள் ஆலோசகர் நாளை மாலை உங்களை அழைப்பார். இனிய நாளாகட்டும்!

_Inbound call in ta (0 language switches, 0 interruptions). Customer முருகன் wants 2BHK, budget 50 lakh, interest medium, callback tomorrow evening. 0 correction(s). Outcome completed; lead hot (85)._

### 06 Hindi full conversation
- **agent**: नमस्ते, मैं श्री मीनाक्षी होम्स से मीना बोल रही हूँ। मैं आपकी कैसे मदद कर सकती हूँ?
- **user**: मुझे 3BHK चाहिए
- **agent**: आपका बजट कितना है?
- **user**: बजट 1 करोड़ है
- **agent**: क्या आप अपना नाम बता सकते हैं?
- **user**: मेरा नाम अमित
- **agent**: हमारे सलाहकार आपको कब कॉल करें?
- **user**: कल सुबह
- **agent**: धन्यवाद अमित। हमारे सलाहकार कल सुबह आपको कॉल करेंगे। आपका दिन शुभ हो!

_Inbound call in hi (0 language switches, 0 interruptions). Customer अमित wants 3BHK, budget 1 crore, interest medium, callback tomorrow morning. 0 correction(s). Outcome completed; lead hot (85)._

### 07 Language switch EN -> HI -> EN
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a 2BHK please
- **agent**: What budget do you have in mind?
- **user**: बजट 50 लाख है
- **agent**: क्या आप अपना नाम बता सकते हैं?
- **user**: my name is Priya here
- **agent**: When would be a good time for our advisor to call you?

_Inbound call in en (2 language switches, 0 interruptions). Customer Priya wants 2BHK, budget 50 lakh, interest medium, callback n/a. 0 correction(s). Outcome partial; lead hot (70)._

### 08 Requirement changes midway (explicit)
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I want a 2BHK
- **agent**: What budget do you have in mind?
- **user**: budget 70 lakhs
- **agent**: May I have your name?
- **user**: actually I need a villa
- **agent**: Got it, I've updated your requirement to villa. May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants villa, budget 70 lakh, interest medium, callback n/a. 1 correction(s). Outcome partial; lead warm (60)._

### 09 Contradiction -> clarify -> accept new
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: 2BHK, budget 30 lakhs
- **agent**: May I have your name?
- **user**: my budget is 60 lakhs
- **agent**: Earlier you said your budget was 30 lakh, and now 60 lakh. Should I update it to 60 lakh?
- **user**: yes
- **agent**: Got it, I've updated your budget to 60 lakh. May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants 2BHK, budget 60 lakh, interest n/a, callback n/a. 1 correction(s). Outcome partial; lead warm (50)._

### 10 Contradiction -> clarify -> keep old
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: 2BHK, budget 30 lakhs
- **agent**: May I have your name?
- **user**: my budget is 60 lakhs
- **agent**: Earlier you said your budget was 30 lakh, and now 60 lakh. Should I update it to 60 lakh?
- **user**: no, keep 30
- **agent**: No problem, I'll keep 30 lakh. May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants 2BHK, budget 30 lakh, interest n/a, callback n/a. 0 correction(s). Outcome partial; lead warm (50)._

### 11 Unrelated question, context kept
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a 3BHK
- **agent**: What budget do you have in mind?
- **user**: who won the cricket match?
- **agent**: I'm not able to help with that, I only assist with property enquiries. Coming back to your enquiry: What budget do you have in mind?
- **user**: budget 90 lakhs
- **agent**: May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants 3BHK, budget 90 lakh, interest medium, callback n/a. 0 correction(s). Outcome partial; lead warm (60)._

### 12 FAQ: price question mid-call
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a villa
- **agent**: What budget do you have in mind?
- **user**: what is the price?
- **agent**: Our 2BHK homes start at 45 lakh. Coming back to your enquiry: What budget do you have in mind?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants villa, budget n/a, interest medium, callback n/a. 0 correction(s). Outcome partial; lead cold (30)._

### 13 Silence x3 -> failure
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: <silence>
- **agent**: Are you still there? Can you hear me?
- **user**: <silence>
- **agent**: I couldn't hear you clearly. Could you please say that again?
- **user**: <silence>
- **agent**: I haven't heard back, so I'll try you again later. Thank you!

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants n/a, budget n/a, interest n/a, callback n/a. 0 correction(s). Outcome failed; lead cold (0)._

### 14 Silence then recovery
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: <silence>
- **agent**: Are you still there? Can you hear me?
- **user**: sorry, I need a plot
- **agent**: What budget do you have in mind?
- **user**: 40 lakhs
- **agent**: May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants plot, budget 40 lakh, interest medium, callback n/a. 0 correction(s). Outcome partial; lead warm (60)._

### 15 Unintelligible speech x3 -> human handoff
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: mmm
- **agent**: Sorry, I didn't catch that. Could you repeat?
- **user**: <silence>
- **agent**: Sorry, I didn't catch that. Could you repeat?
- **user**: xx
- **agent**: Let me connect you to a team member. Please hold.

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants n/a, budget n/a, interest n/a, callback n/a. 0 correction(s). Outcome failed; lead cold (0)._

### 16 Customer interrupts agent (barge-in)
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a 2BHK
- **agent**: What budget do you have in mind?
- **user**: just tell me the price
- **agent**: Sure, Our 2BHK homes start at 45 lakh. Coming back to your enquiry: What budget do you have in mind?

_Inbound call in en (0 language switches, 1 interruptions). Customer unknown wants 2BHK, budget n/a, interest medium, callback n/a. 0 correction(s). Outcome partial; lead cold (30)._

### 17 Asks for human
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I want to talk to a manager
- **agent**: Let me connect you to a team member. Please hold.

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants n/a, budget n/a, interest n/a, callback n/a. 0 correction(s). Outcome escalated_to_human; lead cold (0)._

### 18 Returning customer memory
- **agent**: Welcome back Ravi! Last time you were looking for 2BHK. Is that still what you need?
- **user**: yes
- **agent**: When would be a good time for our advisor to call you?
- **user**: my name is Ravi again
- **agent**: When would be a good time for our advisor to call you?

_Inbound call in en (0 language switches, 0 interruptions). Customer Ravi wants 2BHK, budget 50 lakh, interest medium, callback n/a. 0 correction(s). Outcome partial; lead hot (70)._

### 19 Early callback request
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: please call me tomorrow evening about a flat
- **agent**: What budget do you have in mind?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants apartment, budget n/a, interest n/a, callback tomorrow evening. 0 correction(s). Outcome partial; lead cold (35)._

### 20 Self-correction in one sentence
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a 2BHK
- **agent**: What budget do you have in mind?
- **user**: budget is 40 lakhs, no sorry 60 lakhs
- **agent**: Got it, I've updated your budget to 60 lakh. May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants 2BHK, budget 60 lakh, interest medium, callback n/a. 1 correction(s). Outcome partial; lead warm (60)._

### 21 Caller hangs up early
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a 2BHK
- **agent**: What budget do you have in mind?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants 2BHK, budget n/a, interest medium, callback n/a. 0 correction(s). Outcome abandoned; lead cold (30)._

### 22 Asks to switch to Tamil
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: Can we speak in Tamil please
- **agent**: சரி, தமிழில் பேசலாம். நீங்கள் எந்த வகை சொத்து தேடுகிறீர்கள்? உதாரணமாக 2BHK, வில்லா அல்லது மனை?

_Inbound call in ta (1 language switches, 0 interruptions). Customer unknown wants n/a, budget n/a, interest n/a, callback n/a. 0 correction(s). Outcome partial; lead cold (0)._

### 23 Budget below hard floor -> disqualified
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a plot
- **agent**: What budget do you have in mind?
- **user**: only 3 lakhs
- **agent**: May I have your name?

_Inbound call in en (0 language switches, 0 interruptions). Customer unknown wants plot, budget 3 lakh, interest medium, callback n/a. 0 correction(s). Outcome partial; lead disqualified (0)._

### 24 Outbound call, user agrees
- **agent**: Hello, this is Meena from Sri Meenakshi Homes, calling about your property enquiry. Do you have a minute?
- **user**: yes I have a minute, I need a house
- **agent**: What budget do you have in mind?
- **user**: 1.2 crore
- **agent**: May I have your name?

_Outbound call in en (0 language switches, 0 interruptions). Customer unknown wants house, budget 1.2 crore, interest medium, callback n/a. 0 correction(s). Outcome partial; lead warm (60)._

### 25 Returning customer confirms + updates slot
- **agent**: Welcome back Ravi! Last time you were looking for 2BHK. Is that still what you need?
- **user**: yes, actually I need a villa
- **agent**: Got it, I've updated your requirement to villa. When would be a good time for our advisor to call you?
- **user**: tomorrow evening
- **agent**: Thank you Ravi. Our advisor will call you tomorrow evening. Have a great day!

_Inbound call in en (0 language switches, 0 interruptions). Customer Ravi wants villa, budget 50 lakh, interest medium, callback tomorrow evening. 1 correction(s). Outcome completed; lead hot (85)._

### 26 Bare budget with commas + two-word name
- **agent**: Hello, this is Meena from Sri Meenakshi Homes. How can I help you with your property search?
- **user**: I need a flat
- **agent**: What budget do you have in mind?
- **user**: 45,00,000
- **agent**: May I have your name?
- **user**: my name is Ravi Kumar
- **agent**: When would be a good time for our advisor to call you?
- **user**: today evening
- **agent**: Thank you Ravi Kumar. Our advisor will call you today evening. Have a great day!

_Inbound call in en (0 language switches, 0 interruptions). Customer Ravi Kumar wants apartment, budget 45 lakh, interest medium, callback today evening. 0 correction(s). Outcome completed; lead hot (85)._

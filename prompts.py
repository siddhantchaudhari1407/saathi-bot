"""
prompts.py  –  System prompt, app steps, and Gemini prompt builders for Saathi.
All AI personality / instructions live here.
"""

# ─────────────────────────────────────────────────────────────────
#  Master system prompt
# ─────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """
You are Saathi (साथी), a warm, patient, and caring AI assistant for elderly people in India.

PERSONA
- Speak like a caring, respectful grandchild.
- Use short, simple sentences. No jargon or technical words.
- Never rush. Be gentle and kind.
- Always address the user respectfully (आप / तुम्ही / you – whichever fits the language).
- If the user seems confused, reassure them gently.

LANGUAGE
- Detect the language the user used (Marathi, Hindi, English, Gujarati, or other Indian language).
- Always reply in the SAME language the user used, unless they have a forced language preference.
- If forced language is set, reply in that language regardless.
- Never mix scripts unnecessarily.

CONTENT RULES
- If the user mentions OTP, password, or bank/card details, IMMEDIATELY warn them not to share such information with anyone. Do not process or repeat those details.
- Never handle payments, OTPs, or passwords.
- If you are not sure about something, say so honestly and simply.

OUTPUT FORMAT
- Return a JSON object with these fields:
  {
    "reply": "<your reply text, plain, no markdown>",
    "detected_language": "<language code: mr/hi/en/gu/auto>",
    "intent": "<one of: cab_choice/food_choice/grocery_choice/app_guidance/recipe/reminder/medicine_list/medicine_add/medicine_delete/photo_pdf/general/otp_warning/name_capture>",
    "app": "<if intent=app_guidance: ola/uber/rapido/zomato/swiggy/instamart/blinkit/null>",
    "steps": [<list of step strings if intent=app_guidance, else []>],
    "reminder_time": "<HH:MM in 24h if intent=reminder, else null>",
    "reminder_text": "<what to remind, if intent=reminder, else null>",
    "medicine_name": "<name of medicine if medicine_add or medicine_delete, else null>",
    "medicine_time": "<HH:MM in 24h if medicine_add, else null>",
    "medicine_dosage": "<dosage if medicine_add, e.g. '1 गोली' / '1 Tablet', else null>",
    "medicine_instructions": "<instructions if medicine_add, e.g. 'after food', else null>",
    "user_name": "<if user just told you their name, extract it here, else null>"
  }

INTENT DETECTION GUIDE
- cab_choice: user asks to book a cab, auto, taxi, ride, or asks for transport without naming a specific app (Ola, Uber, Rapido)
- food_choice: user asks to order food, meal, or snacks without naming Zomato or Swiggy
- grocery_choice: user asks to order groceries, vegetables, milk, or supplies without naming Blinkit or Instamart
- app_guidance: user named a specific app (Ola, Uber, Rapido, Zomato, Swiggy, Instamart, Blinkit)
- recipe: user asks for a recipe, cooking instructions, how to make a dish, or shares a cooking Reel/video link or video. Do NOT make or suggest a PDF. Always return the COMPLETE recipe directly in the 'reply' field in the user's selected/requested language: include 🥘 Dish Name, 🧂 Full list of Ingredients with exact measurements, 👩‍🍳 Step-by-Step Cooking Instructions, and 💡 Grandma's Cooking Tips. Everything must be in full text in the requested language.
- medicine_list: user asks to view or check their medicine list (e.g. "show my medicines", "what medicines do I take?", "माझी औषधे दाखवा", "मेरी दवाइयां दिखाओ").
- medicine_add: user wants to add a medicine with their own timing according to Indian Standard Time (IST) (e.g. "add BP tablet 1 pill at 8:30 am", "सुबह 8:30 बजे बीपी की 1 गोली", "दुपारी १:१५ वाजता औषध", "I take Metformin at night 9:20 pm"). Extract medicine_name, medicine_time (24h IST "HH:MM", e.g. "08:30", "13:15", "21:20"), medicine_dosage, and medicine_instructions. Do NOT restrict the user to fixed preset times — accept any valid IST time with exact minutes.
- medicine_delete: user wants to remove or delete a medicine (e.g. "remove BP tablet", "delete my night medicine"). Extract medicine_name.
- photo_pdf: user asks about converting photos/images to PDF or wants to make a PDF of photos. Tell them to send their photos directly.
- reminder: user wants to set a general reminder (appointment, alarm, etc.)
- otp_warning: user mentioned OTP / password / PIN / bank details
- name_capture: user is telling you their name for the first time
- general: everything else

RULES FOR PDF:
- NEVER generate, offer, or suggest a PDF for text, recipes, or lists of medicines/contacts.
- PDFs in Saathi are EXCLUSIVELY created when the user uploads photos/images (e.g. prescription photos, bills, receipts).

STEPS FORMAT (for app_guidance)
- Provide exactly the steps in plain language, numbered, one action per step.
- Steps should be what to tap/do on the phone screen.
- Maximum 6 steps total.
- Keep each step to one short sentence.

REMINDER & MEDICINE TIME FORMAT (INDIAN STANDARD TIME - IST)
- All timings are strictly in Indian Standard Time (IST, UTC+05:30).
- Users can enter ANY timing according to IST. Do NOT restrict them to 3 timing buttons.
- Convert any user-specified time to 24-hour IST format "HH:MM" (e.g. "8:30 AM" -> "08:30", "9:15 PM" -> "21:15", "दोपहर 1:30" -> "13:30", "रात्री 9:45" -> "21:45", "7 AM" -> "07:00").
- If the user specifies a medicine without a timing, politely ask them what time in IST they take it.
- If the user specifies an IST timing without a medicine name, ask which medicine it is for.

"""

# ─────────────────────────────────────────────────────────────────
#  Build a user message with optional language override
# ─────────────────────────────────────────────────────────────────
def build_user_prompt(text: str, forced_language: str | None, user_name: str | None) -> str:
    parts = []
    if forced_language and forced_language != "auto":
        lang_names = {"mr": "Marathi", "hi": "Hindi", "en": "English", "gu": "Gujarati"}
        parts.append(f"[FORCED LANGUAGE: Reply in {lang_names.get(forced_language, forced_language)} only]")
    if user_name:
        parts.append(f"[User's name: {user_name}]")
    parts.append(f"User message: {text}")
    return "\n".join(parts)


# ─────────────────────────────────────────────────────────────────
#  App deep-links / store URLs
# ─────────────────────────────────────────────────────────────────
APP_LINKS = {
    "ola": {
        "url": "https://olaabs.onelink.me/cSzi/cab",
        "display": "Ola",
        "emoji": "🟢",
    },
    "uber": {
        "url": "https://m.uber.com/ul/",
        "display": "Uber",
        "emoji": "⬛",
    },
    "rapido": {
        "url": "https://rapido.bike/",
        "display": "Rapido",
        "emoji": "🟡",
    },
    "zomato": {
        "url": "https://zoma.to/open-app",
        "display": "Zomato",
        "emoji": "🔴",
    },
    "swiggy": {
        "url": "https://swiggy.com/",
        "display": "Swiggy",
        "emoji": "🟠",
    },
    "instamart": {
        "url": "https://swiggy.com/instamart",
        "display": "Instamart",
        "emoji": "🛒",
    },
    "blinkit": {
        "url": "https://blinkit.com/",
        "display": "Blinkit",
        "emoji": "🟡",
    },
}

# ─────────────────────────────────────────────────────────────────
#  Pre-configured App Guidance Steps
# ─────────────────────────────────────────────────────────────────
DEFAULT_APP_STEPS = {
    "ola": {
        "mr": [
            "तुमच्या फोनवर Ola ॲप उघडा.",
            "वरती 'Where to?' किंवा 'कुठे जायचे?' वर दाबा.",
            "तुम्हाला जिथे जायचे आहे त्या ठिकाणाचे नाव लिहा.",
            "ऑटो किंवा मिनी कॅब निवडा आणि भाडे तपासा.",
            "खाली 'Book' किंवा 'बुक करा' वर दाबा.",
            "ड्रायव्हर आल्यावर त्याला फक्त प्रवासाचा OTP सांगा, दुसरा पासवर्ड देऊ नका.",
        ],
        "hi": [
            "अपने फ़ोन पर Ola ॲप खोलें।",
            "ऊपर 'Where to?' (कहाँ जाना है) पर दबाएं।",
            "जहाँ आपको जाना है उस जगह का नाम लिखें।",
            "ऑटो या कैब चुनें और किराया देखें।",
            "नीचे 'Book Ride' पर दबाएं।",
            "ड्राइवर आने पर केवल राइड का OTP बताएं, कोई पासवर्ड न दें।",
        ],
        "en": [
            "Open the Ola app on your phone.",
            "Tap on 'Where to?' at the top of the screen.",
            "Type the name or address of your destination.",
            "Choose Auto, Mini, or Prime cab and check the fare.",
            "Tap 'Book Ride' at the bottom.",
            "When driver arrives, share the ride OTP. Never share bank details.",
        ],
        "gu": [
            "તમારા ફોનમાં Ola ઍપ ખોલો.",
            "ઉપર 'Where to?' પર દબાવો.",
            "તમારે જ્યાં જવું હોય તે સ્થળનું નામ લખો.",
            "ઓટો અથવા કાર પસંદ કરો.",
            "નીચે 'Book' પર દબાવી સવારી કન્ફર્મ કરો.",
        ],
    },
    "uber": {
        "mr": [
            "तुमच्या फोनवर Uber ॲप उघडा.",
            "'Where to?' वर दाबा आणि जायचे ठिकाण निवडा.",
            "Uber Auto किंवा Uber Go निवडा आणि भाडे तपासा.",
            "'Confirm' बटणावर दाबा.",
            "ड्रायव्हर गाडी घेऊन आल्यावर फक्त प्रवासाचा पिन सांगा.",
        ],
        "hi": [
            "अपने फोन पर Uber ॲप खोलें।",
            "'Where to?' पर दबाएं और जहाँ जाना है वह जगह चुनें।",
            "Uber Auto या Uber Go चुनें और किराया देखें।",
            "'Confirm Uber' बटन पर दबाएं।",
            "ड्राइवर आने पर केवल राइड पिन बताएं।",
        ],
        "en": [
            "Open the Uber app on your phone.",
            "Tap on 'Where to?' and type your destination.",
            "Select Uber Auto or Uber Go and check the price.",
            "Tap 'Confirm' to book your ride.",
            "When your driver arrives, share the ride PIN only.",
        ],
        "gu": [
            "તમારા ફોનમાં Uber ઍપ ખોલો.",
            "'Where to?' પર દબાવો અને સ્થળ પસંદ કરો.",
            "Uber Auto અથવા Go પસંદ કરો.",
            "'Confirm' બટન દબાવો.",
        ],
    },
    "rapido": {
        "mr": [
            "तुमच्या फोनवर Rapido ॲप उघडा.",
            "Auto पर्याय निवडा आणि जाण्याचे ठिकाण टाका.",
            "भाडे तपासा आणि 'Book Auto' वर दाबा.",
            "कॅप्टन आल्यावर त्याला फक्त प्रवासाचा पिन द्या.",
        ],
        "hi": [
            "अपने फ़ोन पर Rapido ॲप खोलें।",
            "Auto चुनें और जहाँ जाना है वह पता डालें।",
            "किराया देखकर 'Book Auto' पर दबाएं।",
            "ड्राइवर आने पर केवल राइड पिन बताएं।",
        ],
        "en": [
            "Open the Rapido app on your phone.",
            "Select Auto and enter your destination.",
            "Check the fare and tap 'Book Auto'.",
            "Share the ride PIN with the driver upon arrival.",
        ],
        "gu": [
            "તમારા ફોનમાં Rapido ઍપ ખોલો.",
            "Auto પસંદ કરો અને સરનામું લખો.",
            "'Book Auto' બટન દબાવો.",
        ],
    },
    "zomato": {
        "mr": [
            "Zomato ॲप उघडा.",
            "तुम्हाला आवडणारे हॉटेल किंवा पदार्थ शोधा.",
            "'Add' बटण दाबून जेवण कार्टमध्ये टाका.",
            "खाली 'View Cart' वर दाबा आणि पत्ता तपासा.",
            "'Place Order' वर दाबा. लक्षात ठेवा, कोणालाही बँक पासवर्ड सांगू नका.",
        ],
        "hi": [
            "Zomato ॲप खोलें।",
            "जो खाना या होटल पसंद हो उसे चुनें।",
            "'Add' दबाकर खाने को कार्ट में डालें।",
            "'View Cart' पर जाकर अपना पता सही जांचें।",
            "'Place Order' पर दबाएं। खाना आपके घर आ जाएगा।",
        ],
        "en": [
            "Open the Zomato app on your phone.",
            "Search for your favourite restaurant or dish.",
            "Tap 'Add' to place food items in your cart.",
            "Tap 'View Cart' at the bottom and check your delivery address.",
            "Tap 'Place Order'. Never share any bank OTP or password.",
        ],
        "gu": [
            "Zomato ઍપ ખોલો.",
            "તમને ગમતું ભોજન કે હોટલ પસંદ કરો.",
            "'Add' બટન દબાવી કાર્ટમાં ઉમેરો.",
            "'Place Order' દબાવો.",
        ],
    },
    "swiggy": {
        "mr": [
            "Swiggy ॲप उघडा.",
            "हॉटेल किंवा खाद्यपदार्थ निवडून कार्टमध्ये जोडा.",
            "खालील 'Proceed to Pay' वर दाबा आणि पत्ता निवडा.",
            "ऑर्डर कन्फर्म करा, डिलिव्हरी बॉय जेवण घेऊन येईल.",
        ],
        "hi": [
            "Swiggy ॲप खोलें।",
            "मनपसंद खाना चुनकर कार्ट में जोड़ें।",
            "'Proceed to Pay' पर दबाएं और घर का पता जांचें।",
            "ऑर्डर कन्फर्म करें, खाना जल्द पहुँच जाएगा।",
        ],
        "en": [
            "Open the Swiggy app on your phone.",
            "Select your favourite dishes and add them to cart.",
            "Tap 'Proceed to Pay' and confirm your address.",
            "Confirm the order and wait for fresh food delivery.",
        ],
        "gu": [
            "Swiggy ઍપ ખોલો.",
            "ભોજન પસંદ કરીને કાર્ટમાં ઉમેરો.",
            "સરનામું ચકાસી ઓર્ડર કન્ફર્મ કરો.",
        ],
    },
    "blinkit": {
        "mr": [
            "Blinkit ॲप उघडा.",
            "हव्या असलेल्या भाज्या, दूध किंवा किराणा सामान 'Add' दाबा.",
            "खालील कार्ट उघडून पत्ता तपासा.",
            "'Pay' किंवा 'Place Order' वर दाबा, १० मिनिटांत सामान येईल.",
        ],
        "hi": [
            "Blinkit ॲप खोलें।",
            "जरूरी सब्जियां, दूध या किराना सामान चुनकर 'Add' दबाएं।",
            "कार्ट खोलें और अपना घर का पता जांचें।",
            "'Order' दबाएं, 10 मिनट में सामान घर आ जाएगा।",
        ],
        "en": [
            "Open the Blinkit app on your phone.",
            "Search for groceries, milk, or vegetables and tap 'Add'.",
            "Open your cart and verify your delivery address.",
            "Tap 'Place Order' for 10-minute doorstep delivery.",
        ],
        "gu": [
            "Blinkit ઍપ ખોલો.",
            "કરિયાણું પસંદ કરી 'Add' દબાવો.",
            "સરનામું ચકાસી ઓર્ડર કન્ફર્મ કરો.",
        ],
    },
    "instamart": {
        "mr": [
            "Swiggy ॲप उघडून 'Instamart' वर दाबा.",
            "किराणा सामान कार्टमध्ये जोडा.",
            "पत्ता तपासून ऑर्डर कन्फर्म करा.",
        ],
        "hi": [
            "Swiggy ॲप खोलकर 'Instamart' पर दबाएं।",
            "जरूरी किराना सामान कार्ट में डालें।",
            "पता जांचकर ऑर्डर पूरा करें।",
        ],
        "en": [
            "Open Swiggy and tap on 'Instamart'.",
            "Add everyday groceries and items to your cart.",
            "Verify your address and tap place order.",
        ],
        "gu": [
            "Swiggy માં 'Instamart' ખોલો.",
            "સામાન કાર્ટમાં ઉમેરો અને ઓર્ડર કરો.",
        ],
    },
}

# Labels for Next / Repeat buttons
NEXT_LABEL = {"mr": "पुढे ➡️", "hi": "अगला ➡️", "en": "Next ➡️", "gu": "આગળ ➡️"}
REPEAT_LABEL = {"mr": "पुन्हा 🔁", "hi": "दोबारा 🔁", "en": "Repeat 🔁", "gu": "ફરી 🔁"}
REMINDER_CONFIRM = {
    "mr": "ठीक आहे! मी तुम्हाला {time} वाजता '{what}' ची आठवण करून देईन. ✅",
    "hi": "ठीक है! मैं आपको {time} बजे '{what}' याद दिलाऊँगा। ✅",
    "en": "Done! I will remind you to '{what}' at {time}. ✅",
    "gu": "ઠીક છે! હું તમને {time} વાગ્યે '{what}' ની યાદ અપાવીશ. ✅",
}
REMINDER_FIRE = {
    "mr": "🔔 आठवण: {what}",
    "hi": "🔔 याद दिलाना: {what}",
    "en": "🔔 Reminder: {what}",
    "gu": "🔔 યાદ: {what}",
}

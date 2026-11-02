"""
welcome.py  –  All welcome/greeting texts for Saathi bot.
Edit these dictionaries to change what the bot says. Keep sentences short.
"""

# ─────────────────────────────────────────────
#  New-user welcome (shown once on first /start)
#  Displayed in all three languages together.
# ─────────────────────────────────────────────
WELCOME_NEW = {
    "mr": (
        "नमस्कार! मी तुमचा साथी (Saathi). "
        "मी तुम्हाला कॅब बुक करण्यात, जेवण मागवण्यात, "
        "औषधांची आठवण ठेवण्यात आणि रोजच्या कामात मदत करू शकतो."
    ),
    "hi": (
        "नमस्ते! मैं आपका साथी (Saathi) हूँ। "
        "मैं कैब बुक करने, खाना मंगाने, "
        "दवाई की याद रखने और रोज़मर्रा के कामों में आपकी मदद कर सकता हूँ।"
    ),
    "en": (
        "Hello! I am your Saathi. "
        "I can help you book cabs, order food, "
        "remind you about medicines, and assist with your daily tasks."
    ),
    "gu": (
        "નમસ્તે! હું તમારો સાથી (Saathi) છું. "
        "હું કેબ બુક કરવામાં, ભોજન મંગાવવામાં, "
        "દવાની યાદ રાખવામાં અને રોજિંદા કામોમાં તમારી મદદ કરી શકું છું."
    ),
}

# Combined first-time greeting shown before language pick
WELCOME_NEW_COMBINED = (
    "🙏 *नमस्कार / नमस्ते / Welcome / નમસ્તે!*\n\n"
    f"🟠 *मराठी:*\n{WELCOME_NEW['mr']}\n\n"
    f"🔵 *हिंदी:*\n{WELCOME_NEW['hi']}\n\n"
    f"🟢 *English:*\n{WELCOME_NEW['en']}\n\n"
    f"🟡 *ગુજરાતી:*\n{WELCOME_NEW['gu']}\n\n"
    "👇 *कृपया तुमची भाषा निवडा / अपनी भाषा चुनें / Choose your language / તમારી ભાષા પસંદ કરો:*"
)

# ─────────────────────────────────────────────
#  What the bot can do  (shown after language pick)
# ─────────────────────────────────────────────
CAPABILITIES = {
    "mr": (
        "तुम्ही मला सांगू शकता:\n"
        "🚗 ऑटो किंवा टॅक्सी बुक करायला\n"
        "🍱 जेवण मागवायला\n"
        "💊 औषध घेण्याची आठवण करायला\n"
        "📄 PDF किंवा Excel बनवायला\n"
        "❓ कोणताही प्रश्न विचारायला\n\n"
        "बस बोला, मी ऐकतो!"
    ),
    "hi": (
        "आप मुझसे कह सकते हैं:\n"
        "🚗 ऑटो या टैक्सी बुक करने के लिए\n"
        "🍱 खाना मंगाने के लिए\n"
        "💊 दवाई याद दिलाने के लिए\n"
        "📄 PDF या Excel बनाने के लिए\n"
        "❓ कोई भी सवाल पूछने के लिए\n\n"
        "बस बोलिए, मैं सुन रहा हूँ!"
    ),
    "en": (
        "You can tell me to:\n"
        "🚗 Book an auto or taxi\n"
        "🍱 Order food\n"
        "💊 Remind you to take medicine\n"
        "📄 Make a PDF or Excel sheet\n"
        "❓ Answer any question\n\n"
        "Just speak or type, I am listening!"
    ),
    "gu": (
        "તમે મને કહી શકો:\n"
        "🚗 ઓટો અથવા ટેક્સી બુક કરવા\n"
        "🍱 ખોરાક મગાવવા\n"
        "💊 દવા લેવાની યાદ અપાવવા\n"
        "📄 PDF અથવા Excel બનાવવા\n"
        "❓ કોઈ પ્રશ્ન પૂછવા\n\n"
        "બસ બોલો, હું સાંભળું છું!"
    ),
}

# ─────────────────────────────────────────────
#  Ask for user's name
# ─────────────────────────────────────────────
ASK_NAME = {
    "mr": "तुम्हाला मी काय नावाने हाक मारू? 😊",
    "hi": "मैं आपको किस नाम से बुलाऊं? 😊",
    "en": "What name should I call you by? 😊",
    "gu": "હું તમને કયા નામથી બોલાવું? 😊",
}

# ─────────────────────────────────────────────
#  Returning-user welcome (after 24 h silence or /start again)
# ─────────────────────────────────────────────
WELCOME_BACK = {
    "mr": "पुन्हा स्वागत आहे{name_part}! आज काय मदत करू? 😊",
    "hi": "फिर से स्वागत है{name_part}! आज क्या मदद करूँ? 😊",
    "en": "Welcome back{name_part}! How can I help you today? 😊",
    "gu": "ફરી સ્વાગત છે{name_part}! આજે શું મદદ કરું? 😊",
}

# ─────────────────────────────────────────────
#  Language command UI labels
# ─────────────────────────────────────────────
LANGUAGE_PROMPT = {
    "mr": "तुम्हाला कोणती भाषा वापरायची आहे?",
    "hi": "आप कौनसी भाषा चाहते हैं?",
    "en": "Which language would you like to use?",
    "gu": "તમે કઈ ભાષા ઉપયોગ કરવા માગો છો?",
}

LANGUAGE_SET_CONFIRM = {
    "mr": "ठीक आहे! मी आता मराठीत बोलेन. 🙂",
    "hi": "ठीक है! मैं अब हिंदी में बात करूँगा। 🙂",
    "en": "Got it! I will now speak in English. 🙂",
    "gu": "ઠીક છે! હું હવે ગુજરાતીમાં વાત કરીશ. 🙂",
    "auto": {
        "mr": "ठीक आहे! मी तुम्ही बोलता त्या भाषेत उत्तर देईन. 🙂",
        "hi": "ठीक है! मैं उसी भाषा में जवाब दूँगा जिसमें आप बात करें। 🙂",
        "en": "Got it! I will reply in whichever language you use. 🙂",
        "gu": "ઠીક છે! તમે જે ભાષામાં વાત કરો, તેમાં જ જવાબ આપીશ. 🙂",
    },
}

VOICE_ON = {
    "mr": "ठीक आहे! मी आता आवाजात उत्तर देईन. 🔊",
    "hi": "ठीक है! अब मैं आवाज़ में जवाब दूँगा। 🔊",
    "en": "Done! I will now send voice replies. 🔊",
    "gu": "ઠીક છે! હવે હું અવાજ સ્વરૂપે જવાબ આપીશ. 🔊",
}

VOICE_OFF = {
    "mr": "ठीक आहे! मी फक्त लिखित उत्तर देईन. 📝",
    "hi": "ठीक है! मैं अब केवल लिखित में जवाब दूँगा। 📝",
    "en": "Done! I will now send text replies only. 📝",
    "gu": "ઠીક છે! હવે ફક્ત ટેક્સ્ટ સ્વરૂપે જવાબ આપીશ. 📝",
}

# ─────────────────────────────────────────────
#  Error / safety messages
# ─────────────────────────────────────────────
OTP_WARNING = {
    "mr": (
        "⚠️ थांबा! कृपया OTP, पासवर्ड किंवा बँकेची माहिती "
        "कोणाशीही शेअर करू नका. मला पण नाही. सुरक्षित राहा!"
    ),
    "hi": (
        "⚠️ रुकिए! कृपया OTP, पासवर्ड या बैंक की जानकारी "
        "किसी के साथ भी शेयर न करें। मुझसे भी नहीं। सुरक्षित रहें!"
    ),
    "en": (
        "⚠️ Wait! Please never share your OTP, password or bank details "
        "with anyone — not even with me. Stay safe!"
    ),
    "gu": (
        "⚠️ રોકો! કૃપા કરીને OTP, પાસવર્ડ અથવા બેંક વિગતો "
        "કોઈ સાથે પણ શેર ન કરો. મારી સાથે પણ નહીં. સુરક્ષિત રહો!"
    ),
}

GENERIC_ERROR = {
    "mr": "माफ करा, काहीतरी चूक झाली. थोड्या वेळाने पुन्हा प्रयत्न करा. 🙏",
    "hi": "माफ़ करें, कुछ गड़बड़ हो गई। थोड़ी देर बाद फिर कोशिश करें। 🙏",
    "en": "Sorry, something went wrong. Please try again in a moment. 🙏",
    "gu": "માફ કરો, કંઈક ભૂલ થઈ. થોડી વાર પછી ફરી પ્રયાસ કરો. 🙏",
}

# ─────────────────────────────────────────────
#  Service & App selection texts
# ─────────────────────────────────────────────
SERVICE_MENU_TEXT = {
    "mr": "खालीलपैकी तुम्हाला काय करायचे आहे ते निवडा, किंवा मला बोलून सांगा:",
    "hi": "नीचे दिए गए विकल्पों में से चुनें, या मुझे बोलकर बताएं:",
    "en": "Choose what you would like to do below, or simply speak to me:",
    "gu": "નીચેનામાંથી પસંદ કરો અથવા મને બોલીને કહો:",
}

CAB_CHOICE_TEXT = {
    "mr": "🚗 ऑटो किंवा टॅक्सी बुक करण्यासाठी ॲप निवडा:",
    "hi": "🚗 ऑटो या कैब बुक करने के लिए ॲप चुनें:",
    "en": "🚗 Choose an app to book your auto or cab:",
    "gu": "🚗 ઓટો કે કેબ બુક કરવા માટે ઍપ પસંદ કરો:",
}

FOOD_CHOICE_TEXT = {
    "mr": "🍱 जेवण मागवण्यासाठी ॲप निवडा:",
    "hi": "🍱 खाना मंगाने के लिए ॲप चुनें:",
    "en": "🍱 Choose an app to order food:",
    "gu": "🍱 ભોજન મંગાવવા માટે ઍપ પસંદ કરો:",
}

GROCERY_CHOICE_TEXT = {
    "mr": "🛒 किराणा किंवा घरचे सामान मागवण्यासाठी ॲप निवडा:",
    "hi": "🛒 किराना या घर का सामान मंगाने के लिए ॲप चुनें:",
    "en": "🛒 Choose an app to order groceries:",
    "gu": "🛒 કરિયાણું મંગાવવા માટે ઍપ પસંદ કરો:",
}

RECIPE_PROMPT_TEXT = {
    "mr": (
        "🍲 *पाककृती / Recipe मार्गदर्शक:*\n\n"
        "तुम्हाला कोणती रेसिपी हवी आहे? पदार्थाचे नाव सांगा किंवा कोणत्याही Reel / व्हिडिओची लिंक इथे पाठवा!\n"
        "मी तुम्हाला लागणारे साहित्य (Ingredients) आणि बनवण्याची सोपी कृती सांगेन."
    ),
    "hi": (
        "🍲 *रेसिपी गाइड / Cooking Recipes:*\n\n"
        "आप क्या बनाना चाहते हैं? डिश का नाम बताएं या किसी भी Reel/वीडियो का लिंक भेजें!\n"
        "मैं आपको सामग्री (Ingredients) और बनाने की आसान विधि समझाऊँगा।"
    ),
    "en": (
        "🍲 *Recipe & Reel Chef:*\n\n"
        "What dish would you like to make? Tell me the dish name or send any Instagram/YouTube Reel link!\n"
        "I will break down the ingredients list and easy step-by-step cooking instructions for you."
    ),
    "gu": (
        "🍲 *રેસિપી સહાયક:*\n\n"
        "તમે શું બનાવવા માંગો છો? વાનગીનું નામ કહો અથવા કોઈ Reel લિંક મોકલો!\n"
        "હું તમને જરૂરી સામગ્રી અને બનાવવાની સરળ રીત સમજાવીશ."
    ),
}

MEDICINE_PROMPT_TEXT = {
    "mr": (
        "💊 *औषधांची आठवण आणि यादी (IST वेळ):*\n\n"
        "कृपया तुमच्या औषधाचे नाव आणि भारतीय प्रमाणवेळेनुसार (IST) वेळ बोलून किंवा लिहून सांगा:\n"
        "• *'सकाळी ८:३० वाजता बीपीची १ गोळी'*\n"
        "• *'रात्री ९:१५ वाजता जेवणानंतर शुगरचे औषध'*\n"
        "• *'दुपारी १:३० वाजता व्हिटॅमिनची गोळी'*\n\n"
        "किंवा खालील बटणांचा वापर करा:"
    ),
    "hi": (
        "💊 *दवाई की याद और लिस्ट (IST समय):*\n\n"
        "कृपया अपनी दवाई का नाम और भारतीय समयानुसार (IST) समय बोलकर या लिखकर बताएं:\n"
        "• *'सुबह 8:30 बजे बीपी की 1 गोली'*\n"
        "• *'रात 9:15 बजे खाने के बाद शुगर की दवाई'*\n"
        "• *'दोपहर 1:30 बजे विटामिन की गोली'*\n\n"
        "या नीचे दिए गए बटनों का उपयोग करें:"
    ),
    "en": (
        "💊 *Medicine Reminder & Schedule (IST):*\n\n"
        "Please speak or type your medicine name and time according to Indian Standard Time (IST):\n"
        "• *'Take BP tablet 1 pill at 8:30 AM'*\n"
        "• *'Night medicine Metformin at 9:15 PM'*\n"
        "• *'Multivitamin at 1:30 PM after lunch'*\n\n"
        "Or use the buttons below:"
    ),
    "gu": (
        "💊 *દવાની યાદ અને સમયપત્રક (IST સમય):*\n\n"
        "કૃપા કરીને તમારી દવાનું નામ અને ભારતીય સમય (IST) મુજબ સમય બોલીને કે લખીને જણાવો:\n"
        "• *'સવારે ૮:૩૦ વાગ્યે બીપીની ૧ ગોળી'*\n"
        "• *'રાત્રે ૯:૧૫ વાગ્યે ડાયાબિટીસની દવા'*\n\n"
        "અથવા નીચે આપેલા બટનોનો ઉપયોગ કરો:"
    ),
}

PHOTO_PDF_PROMPT_TEXT = {
    "mr": (
        "📷 *फोटो ते PDF कन्व्हर्टर:*\n\n"
        "कृपया तुमचे फोटो (उदा. डॉक्टरांची औषध चिठ्ठी, हॉस्पिटल बिल, कागदपत्रे) इथे पाठवा.\n"
        "मी लगेच त्यांचे एका सुटसुटीत PDF फाईलमध्ये रूपांतर करून देईन!"
    ),
    "hi": (
        "📷 *फोटो से PDF कन्वर्टर:*\n\n"
        "कृपया अपने फोटो (जैसे डॉक्टर का पर्चा, अस्पताल बिल, रसीद या ज़रूरी कागज़) यहाँ भेजें।\n"
        "मैं तुरंत उनका एक साफ़-सुथरा PDF दस्तावेज़ बना दूँगा!"
    ),
    "en": (
        "📷 *Photo to PDF Converter:*\n\n"
        "Please send or upload your photos here (such as doctor's prescriptions, medical bills, receipts, or documents).\n"
        "I will convert them into a clean, easy-to-read PDF document for you!"
    ),
    "gu": (
        "📷 *ફોટો થી PDF કન્વર્ટર:*\n\n"
        "કૃપા કરીને તમારા ફોટા (જેમ કે ડૉક્ટરની ચિઠ્ઠી, હોસ્પિટલ બિલ કે દસ્તાવેજ) અહીં મોકલો.\n"
        "હું તરત જ તેની એક સરસ PDF ફાઈલ બનાવી આપીશ!"
    ),
}
DOCUMENT_PROMPT_TEXT = PHOTO_PDF_PROMPT_TEXT


# ─────────────────────────────────────────────
#  Help text
# ─────────────────────────────────────────────
HELP_TEXT = {
    "mr": (
        "🙏 *साथी - तुमची मदत कशी करू शकतो:*\n\n"
        "• *ऑटो/टॅक्सी बुक करायला:*\n"
        "  'मला दादरला जायचं आहे, ऑटो बुक कर'\n\n"
        "• *जेवण किंवा सामान मागवायला:*\n"
        "  'Swiggy वरून जेवण मागवायचं आहे'\n\n"
        "• *औषधाची आठवण:*\n"
        "  'रात्री ९ वाजता BP चं औषध आठवण कर'\n\n"
        "• *PDF / यादी बनवायला:*\n"
        "  'माझ्या औषधांची PDF बनवून दे'\n\n"
        "📌 *कमांड्स:*\n"
        "/language - भाषा बदला\n"
        "/voice on किंवा /voice off - आवाज चालू/बंद करा\n"
        "/reset - पुन्हा भाषा निवडा आणि चॅट रीसेट करा\n"
        "/help - ही मदत पुन्हा पहा"
    ),
    "hi": (
        "🙏 *साथी - आपकी मदद कैसे कर सकता हूँ:*\n\n"
        "• *ऑटो/कैब बुक करना:*\n"
        "  'मुझे कनाट प्लेस जाना है, ऑटो बुक करो'\n\n"
        "• *खाना या सामान मंगाना:*\n"
        "  'Zomato से खाना आर्डर करना है'\n\n"
        "• *दवाई की याद:*\n"
        "  'रात ८ बजे शुगर की दवाई याद दिलाना'\n\n"
        "• *PDF / लिस्ट बनाना:*\n"
        "  'मेरी दवाइयों की PDF लिस्ट बना दो'\n\n"
        "📌 *कमांड्स:*\n"
        "/language - भाषा बदलें\n"
        "/voice on या /voice off - आवाज़ चालू/बंद करें\n"
        "/reset - दोबारा भाषा चुनें और चैट रीसेट करें\n"
        "/help - यह मदद दोबारा देखें"
    ),
    "en": (
        "🙏 *Saathi - How I can help you:*\n\n"
        "• *Book a Cab or Auto:*\n"
        "  'Book an Uber auto for me'\n\n"
        "• *Order Food or Groceries:*\n"
        "  'Order medicine or food on Blinkit'\n\n"
        "• *Medicine Reminders:*\n"
        "  'Remind me to take my blood pressure medicine at 8 pm'\n\n"
        "• *Documents:*\n"
        "  'Make a PDF list of my daily medicines'\n\n"
        "📌 *Commands:*\n"
        "/language - Change language\n"
        "/voice on or /voice off - Toggle voice replies\n"
        "/reset - Reset language & clear chat history\n"
        "/help - View this help message"
    ),
    "gu": (
        "🙏 *સાથી - તમારી મદદ કેવી રીતે કરી શકું:*\n\n"
        "• *ઓટો અથવા કેબ બુક કરવા:*\n"
        "  'ઓટો બુક કરાવો'\n\n"
        "• *ખોરાક કે કરિયાણું મગાવવા:*\n"
        "  'ખાવાનું ઓર્ડર કરો'\n\n"
        "• *દવાની યાદ:*\n"
        "  'રાત્રે ૮ વાગ્યે દવા યાદ કરાવો'\n\n"
        "• *PDF બનાવવી:*\n"
        "  'દવાઓની યાદી PDF બનાવો'\n\n"
        "📌 *કમાન્ડ્સ:*\n"
        "/language - ભાષા બદલો\n"
        "/voice on અથવા /voice off - અવાજ ચાલુ/બંધ\n"
        "/reset - ફરીથી ભાષા પસંદ કરો અને ચેટ રીસેટ કરો\n"
        "/help - આ મદદ ફરી જુઓ"
    ),
}

# ─────────────────────────────────────────────
#  Multilingual Button Labels
# ─────────────────────────────────────────────
SERVICE_MENU_BUTTONS = {
    "en": [
        ("🚗 Auto / Cab", "cat_cab"),
        ("🍱 Food", "cat_food"),
        ("🛒 Groceries", "cat_grocery"),
        ("💊 Medicine Reminder", "cat_medicine"),
        ("🍲 Recipes", "cat_recipe"),
        ("📷 Photo to PDF", "cat_photo_pdf"),
    ],
    "hi": [
        ("🚗 ऑटो / कैब", "cat_cab"),
        ("🍱 खाना", "cat_food"),
        ("🛒 किराना", "cat_grocery"),
        ("💊 दवाई याद", "cat_medicine"),
        ("🍲 रेसिपी", "cat_recipe"),
        ("📷 फोटो से PDF", "cat_photo_pdf"),
    ],
    "mr": [
        ("🚗 ऑटो / टॅक्सी", "cat_cab"),
        ("🍱 जेवण", "cat_food"),
        ("🛒 किराणा", "cat_grocery"),
        ("💊 औषध आठवण", "cat_medicine"),
        ("🍲 पाककृती", "cat_recipe"),
        ("📷 फोटो ते PDF", "cat_photo_pdf"),
    ],
    "gu": [
        ("🚗 ઓટો / કેબ", "cat_cab"),
        ("🍱 ભોજન", "cat_food"),
        ("🛒 કરિયાણું", "cat_grocery"),
        ("💊 દવાની યાદ", "cat_medicine"),
        ("🍲 રેસિપી", "cat_recipe"),
        ("📷 ફોટો થી PDF", "cat_photo_pdf"),
    ],
}

RECIPE_MENU_BUTTONS = {
    "en": [
        ("☕ Masala Tea", "recipe_sample_tea"),
        ("🍚 Dal Khichdi", "recipe_sample_khichdi"),
        ("🥘 Paneer Butter Masala", "recipe_sample_paneer"),
    ],
    "hi": [
        ("☕ मसाला चाय", "recipe_sample_tea"),
        ("🍚 मूंग दाल खिचड़ी", "recipe_sample_khichdi"),
        ("🥘 पनीर बटर मसाला", "recipe_sample_paneer"),
    ],
    "mr": [
        ("☕ मसाला चहा", "recipe_sample_tea"),
        ("🍚 मूग डाळ खिचडी", "recipe_sample_khichdi"),
        ("🥘 पनीर बटर मसाला", "recipe_sample_paneer"),
    ],
    "gu": [
        ("☕ મસાલા ચા", "recipe_sample_tea"),
        ("🍚 મગ દાળ ખીચડી", "recipe_sample_khichdi"),
        ("🥘 પનીર શાક", "recipe_sample_paneer"),
    ],
}

MEDICINE_MENU_BUTTONS = {
    "en": [
        ("➕ Add Medicine & IST Time", "med_add_prompt"),
        ("📋 My Medicine List", "med_list"),
    ],
    "hi": [
        ("➕ दवाई और IST समय जोड़ें", "med_add_prompt"),
        ("📋 मेरी दवाई लिस्ट", "med_list"),
    ],
    "mr": [
        ("➕ औषध आणि IST वेळ जोडा", "med_add_prompt"),
        ("📋 माझी औषध यादी", "med_list"),
    ],
    "gu": [
        ("➕ દવા અને IST સમય ઉમેરો", "med_add_prompt"),
        ("📋 મારી દવાની યાદી", "med_list"),
    ],
}

MEDICINE_EDIT_BUTTONS = {
    "en": {
        "add": "➕ Add Medicine",
        "clear": "🗑️ Clear All",
    },
    "hi": {
        "add": "➕ नई दवाई जोड़ें",
        "clear": "🗑️ पूरी लिस्ट हटाएं",
    },
    "mr": {
        "add": "➕ नवीन औषध जोडा",
        "clear": "🗑️ सर्व यादी पुसा",
    },
    "gu": {
        "add": "➕ નવી દવા ઉમેરો",
        "clear": "🗑️ બધી દવા કાઢી નાખો",
    },
}

MEDICINE_ADD_PROMPT = {
    "en": (
        "💊 *Add Medicine with IST Timing:*\n\n"
        "Please speak or type:\n"
        "• Medicine Name & Dosage (e.g. 'BP tablet 1 pill')\n"
        "• Exact Time in Indian Standard Time (IST) (e.g. '8:30 AM', '1:15 PM', or '9:30 PM')\n"
        "• Instructions (e.g. 'after breakfast' or 'before sleep')\n\n"
        "*(Example: 'Add Metformin 1 tablet at 9:15 PM after dinner')*"
    ),
    "hi": (
        "💊 *दवाई और IST समय जोड़ें:*\n\n"
        "कृपया बोलकर या लिखकर बताएं:\n"
        "• दवाई का नाम और डोज़ (जैसे 'बीपी की 1 गोली')\n"
        "• भारतीय समयानुसार (IST) सही समय (जैसे 'सुबह 8:30 बजे', 'दोपहर 1:15 बजे' या 'रात 9:30 बजे')\n"
        "• निर्देश (जैसे 'नाश्ते के बाद' या 'रात को खाने से पहले')\n\n"
        "*(जैसे: 'रात 9:15 बजे खाने के बाद शुगर की 1 गोली जोड़ दो')*"
    ),
    "mr": (
        "💊 *औषध आणि IST वेळ जोडा:*\n\n"
        "कृपया बोलून किंवा लिहून सांगा:\n"
        "• औषधाचे नाव आणि डोस (उदा. 'बीपीची १ गोळी')\n"
        "• भारतीय प्रमाणवेळेनुसार (IST) वेळ (उदा. 'सकाळी ८:३०', 'दुपारी १:१५' किंवा 'रात्री ९:३०')\n"
        "• सूचना (उदा. 'नाश्त्यानंतर' किंवा 'जेवणापूर्वी')\n\n"
        "*(उदा. 'रात्री ९:१५ वाजता जेवणानंतर शुगरचे औषध जोडा')*"
    ),
    "gu": (
        "💊 *દવા અને IST સમય ઉમેરો:*\n\n"
        "કૃપા કરીને બોલીને કે લખીને જણાવો:\n"
        "• દવાનું નામ અને માત્રા (જેમ કે 'બીપીની ૧ ગોળી')\n"
        "• ભારતીય સમય (IST) મુજબ યોગ્ય સમય (જેમ કે 'સવારે ૮:૩૦', 'બપોરે ૧:૧૫' અથવા 'રાત્રે ૯:૩૦')\n"
        "• સૂચના (જેમ કે 'જમ્યા પછી' કે 'ખાલી પેટે')\n\n"
        "*(ઉદા: 'રાત્રે ૯:૧૫ વાગ્યે ડાયાબિટીસની ૧ ગોળી ઉમેરો')*"
    ),
}

PHOTO_PDF_DONE = {
    "en": "Here is the PDF created from your uploaded photo(s)! 📄",
    "hi": "आपके भेजे गए फोटो का PDF दस्तावेज़ तैयार है! 📄",
    "mr": "तुमच्या पाठवलेल्या फोटोची PDF फाईल तयार आहे! 📄",
    "gu": "તમારા મોકલેલા ફોટાની PDF તૈયાર છે! 📄",
}

OPEN_APP_LABEL = {
    "en": "{emoji} Open {app}",
    "hi": "{emoji} {app} खोलें",
    "mr": "{emoji} {app} उघडा",
    "gu": "{emoji} {app} ખોલો",
}

SET_ALARM_BUTTON_LABEL = {
    "mr": "⏰ फोनवर अलार्म सेट करा",
    "hi": "⏰ फोन पर अलार्म लगाएं",
    "en": "⏰ Set Alarm on Phone",
    "gu": "⏰ ફોન પર એલાર્મ સેટ કરો",
}



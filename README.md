# Saathi 🙏 – Voice-First AI Assistant for Elderly Grandparents

Saathi (साथी) is a warm, patient Telegram bot designed for elderly users in India.
It speaks Marathi, Hindi, English, and Gujarati, sends voice replies,
guides through apps step-by-step, sets medicine reminders, and generates documents.

---

## 📁 Project Structure

```
saathi-bot/
├── bot.py                  # Entry point
├── prompts.py              # System prompt, app links, button labels
├── welcome.py              # All welcome/greeting texts (edit here!)
├── db.py                   # SQLite async database layer
├── requirements.txt
├── .env.example
├── handlers/
│   ├── start.py            # /start command, new & returning user welcome
│   ├── language.py         # /language command + picker callback
│   ├── voice_toggle.py     # /voice on|off command
│   └── message.py          # Text + voice message routing
└── services/
    ├── gemini.py           # Gemini API (text + audio)
    ├── tts.py              # gTTS text-to-speech
    ├── documents.py        # PDF (reportlab) + Excel (openpyxl)
    └── reminders.py        # JobQueue reminder scheduling
```

---

## 🔑 Step 1 – Get Your Keys

### Telegram Bot Token
1. Open Telegram and search for **@BotFather**.
2. Send `/newbot` and follow the prompts (give it a name like "Saathi" and username like `saathi_helper_bot`).
3. BotFather will reply with a token like `7123456789:AAH...xyz`. **Copy it.**

### Gemini API Key
1. Go to [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey).
2. Click **"Create API key"**, select or create a project.
3. **Copy** the generated key.

---

## ⚙️ Step 2 – Configure `.env`

Create a file named `.env` in the `saathi-bot/` folder:

```env
TELEGRAM_TOKEN=7123456789:AAH...your_token_here
GEMINI_API_KEY=AIza...your_key_here
```

---

## 🐍 Step 3 – Install Python & Dependencies

Requires **Python 3.11+**.

```bash
# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Step 4 – Run the Bot

```bash
python bot.py
```

You should see:
```
✅ Saathi is running
```

Logs are also written to `logs/saathi.log`.

---

## 💬 Commands

| Command | What it does |
|---------|-------------|
| `/start` | Welcome screen + language picker |
| `/language` | Change language (Auto / मराठी / हिंदी / English / ગુજરાતી) |
| `/voice on` | Enable voice replies |
| `/voice off` | Disable voice replies (text only) |
| `/help` | View usage examples & command list |
| `/reset` | Clear recent messages & re-trigger initial onboarding / language picker |

---

## ✨ Features

### 🗣️ Voice Notes
Send a voice note in any Indian language. Gemini transcribes and understands it directly. No separate speech-to-text step needed.

### 🚗 App Guidance
Say "ऑटो बुक कर" or "order food on Zomato". The bot gives numbered steps **one at a time**, with **Next / Repeat** buttons and a direct link to open the app.

### 💊 Medicine Reminders & Schedule
- **One-Tap Presets**: Tap `[💊 औषध आठवण]` to immediately schedule common timings without typing:
  - `[🌅 सकाळी ८ (8 AM)]` Morning medicine
  - `[☀️ दुपारी २ (2 PM)]` Afternoon medicine
  - `[🌙 रात्री ९ (9 PM)]` Night medicine
- **Spoken Voice Reminders**: When the scheduled time arrives, Saathi sends a caring voice alert reminding Grandma to take her pills with water.
- **My Schedule & PDF**: Tap `[📋 माझी औषध यादी]` to view active reminders and download a printable **Medicine Schedule PDF**.
- **Voice / Natural Language**: Say *"रात्री ९ वाजता BP चे औषध आठवण कर"* or *"Remind me to take diabetes tablet at 8 pm"*.

### 🍲 Recipe & Reel Chef
- Send any Instagram Reel link, YouTube Shorts link, or video to Saathi.
- Saathi identifies the dish and provides:
  1. Complete List of Ingredients with measurements (साहित्य)
  2. Clear, Step-by-Step Cooking Instructions (कृती)
  3. Grandma's Secret Cooking Tips (सोप्या टिप्स)
  4. One-tap button to download a formatted **Recipe PDF Card**!
- Or simply tap `[🍲 पाककृती / Recipe]` and pick a dish.

### 📄 Documents
"मेरी दवाइयों की PDF बनाओ" → Describe the content, and the bot generates a styled PDF or Excel file and sends it in the chat.

### 🌍 Multi-Language
Automatically detects Marathi, Hindi, English, Gujarati. Force a language with `/language`. Each user's preference is stored in SQLite.

---

## 🔒 Privacy & Safety
- The bot **never** handles OTPs, passwords, or payment details.
- If the user mentions them, the bot immediately warns them not to share.
- No user data is sent anywhere except Telegram servers and Google Gemini API.

---

## ✏️ Customising Texts

All user-facing strings are in [`welcome.py`](welcome.py). Edit the dictionaries to change greetings, capability descriptions, warnings, etc. No code changes needed.

All AI behaviour and prompts are in [`prompts.py`](prompts.py).

---

## 🐛 Troubleshooting

| Problem | Fix |
|---------|-----|
| `TELEGRAM_TOKEN is not set` | Check your `.env` file is in the `saathi-bot/` folder |
| `GEMINI_API_KEY is not set` | Same as above |
| Voice notes not sending | Check gTTS internet access; some languages may not be available offline |
| Bot not responding | Check `logs/saathi.log` for errors |
| Reminders not firing | Check that the time format from Gemini is `HH:MM` |

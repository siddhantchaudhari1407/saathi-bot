# Saathi (साथी) 🙏 — Voice-First AI Companion for Seniors

**Saathi** is a warm, voice-first, multilingual Telegram assistant designed for elderly users and families in India. It understands natural speech and text in **Marathi (मराठी)**, **Hindi (हिंदी)**, **Gujarati (ગુજરાતી)**, and **English**, replies with both clear text and spoken voice notes, schedules medicine reminders with **1-tap phone alarms**, guides users step-by-step through everyday apps, converts prescription photos to PDF, and protects against OTP/password scams.

> **Live Bot on Telegram:** [@saathi12_bot](https://t.me/saathi12_bot)

---

## ✨ Key Features

- **🗣️ Voice-First & Multilingual (`मराठी`, `हिंदी`, `ગુજરાતી`, `English`)**
  - Send a voice note or text message in your preferred language.
  - Powered by Google Gemini (`google-genai`) for intent understanding and `gTTS` for natural spoken voice replies.
- **💊 Medicine Reminders & 1-Tap Phone Alarm**
  - Add medicines naturally (e.g., *"Add BP tablet 1 pill at 8:30 am"*) or via one-tap presets (`8:00 AM`, `2:00 PM`, `9:00 PM`).
  - All schedules run in **IST (UTC+05:30)** and include a **`⏰ Set Alarm on Phone`** button that opens your phone's native calendar/alarm app with daily recurrence pre-filled.
- **🚗 Step-by-Step App Guidance**
  - Ask to book a cab (`Ola`, `Uber`, `Rapido`), order food (`Zomato`, `Swiggy`), or order groceries (`Blinkit`, `Instamart`).
  - Saathi delivers one simple numbered step at a time with **Next**, **Repeat**, and **Open App** buttons.
- **📄 Instant Photo-to-PDF**
  - Send photos of prescriptions, bills, or documents and receive a clean, formatted PDF directly in chat.
- **🍲 Recipe & Reel Chef**
  - Ask for any dish or share a cooking Reel / YouTube Shorts / video link to get ingredients, step-by-step instructions, and cooking tips.
- **🛡️ Built-In OTP & Fraud Shield**
  - Automatically detects OTPs, passwords, CVVs, or PINs and immediately warns the user never to share sensitive credentials.
- **🔄 Auto-Reset & `/reset`**
  - Automatically resets inactive sessions after 15 minutes (while preserving saved medicines and reminders) and supports `/reset` at any time.

---

## 💬 Usage Examples

| Scenario | What the user says / sends | What Saathi does |
|---|---|---|
| **Medicine Reminder** | *"रात्री ९ वाजता BP ची १ गोळी आठवण कर"* | Saves medicine in SQLite, schedules an IST reminder, and attaches a `⏰ फोनवर अलार्म सेट करा` 1-tap phone alarm button |
| **Preset Medicine** | Tap `💊 औषध आठवण` → `🌅 सकाळी ८ (8 AM)` | Schedules morning medicine at `08:00 IST` with voice + text confirmation and daily alarm link |
| **Cab Booking** | *"मला दादरला जाण्यासाठी कॅब हवी आहे"* | Shows `[🟢 Ola] [⬛ Uber] [🟡 Rapido]` buttons, then walks through booking one step at a time |
| **Food / Groceries** | *"Order dinner on Zomato"* | Opens Zomato launcher + step-by-step voice & text guidance |
| **Photo to PDF** | Send a photo of a prescription | Converts the image into a clean PDF document and sends it back with a voice confirmation |
| **OTP Safety** | *"My OTP is 4829"* | Immediately sends a safety warning in the user's language advising never to share OTPs or passwords |

See [examples/sample_conversations.md](examples/sample_conversations.md) for full multi-turn conversation walkthroughs and [examples/alarm_link_demo.py](examples/alarm_link_demo.py) for a runnable phone-alarm URL example.

---

## 📁 Project Structure

```text
saathi-bot/
├── bot.py                  # Entry point, healthcheck server, keep-alive ping, handler registration
├── db.py                   # Async SQLite database layer (users, medicines, reminders)
├── prompts.py              # Gemini system prompt, intent schema, app links, button labels
├── welcome.py              # Localized welcome messages, menus, and UI strings (mr, hi, en, gu)
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container image for cloud deployment (Python 3.11-slim)
├── Procfile                # Process definition for PaaS hosts
├── runtime.txt             # Python runtime version
├── .env.example            # Environment variable template
├── handlers/
│   ├── start.py            # /start onboarding & 4-language welcome card
│   ├── language.py         # /language command & inline language picker
│   ├── voice_toggle.py     # /voice on|off preference toggle
│   ├── help.py             # /help command
│   ├── reset.py            # /reset command
│   └── message.py          # Text, voice, photo, video routing + medicine & alarm callbacks
├── services/
│   ├── gemini.py           # Google Gemini API integration (text, audio, video)
│   ├── tts.py              # gTTS text-to-speech voice note generator
│   ├── documents.py        # Photo-to-PDF generation (ReportLab + Pillow)
│   ├── reminders.py        # IST JobQueue reminder scheduler & DB restore
│   └── session.py          # Session timeout auto-reset & message cleanup
└── examples/
    ├── sample_conversations.md
    └── alarm_link_demo.py
```

---

## 🚀 Quick Start (Local)

### 1. Prerequisites
- **Python 3.11+**
- A **Telegram Bot Token** from [@BotFather](https://t.me/BotFather)
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/app/apikey)

### 2. Clone & Install

```bash
git clone https://github.com/siddhantchaudhari1407/saathi-bot.git
cd saathi-bot

python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and add your keys:

```env
TELEGRAM_TOKEN=your_telegram_bot_token_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### 4. Run the Bot

```bash
python bot.py
```

You should see:
```text
✅ Saathi is running as @your_bot_username
```

Logs are written to `logs/saathi.log`.

---

## ☁️ Cloud Deployment (Docker / Render)

Saathi includes a `Dockerfile` and a built-in HTTP server in `bot.py` (`start_healthcheck_server`) that binds to `$PORT` so cloud platforms like **Render** pass health checks while running Telegram polling.

- `GET /` → Returns `200 OK` (`Saathi Bot is running 24/7!`)
- `GET /logs` or `GET /status` → Returns recent in-memory diagnostic logs

Set `TELEGRAM_TOKEN` and `GEMINI_API_KEY` in your cloud provider's environment variables and deploy directly from GitHub.

---

## 🤖 Bot Commands

| Command | Description |
|---|---|
| `/start` | Show the 4-language welcome card and language buttons |
| `/language` | Switch between Marathi, Hindi, English, Gujarati, or Auto |
| `/voice on` / `/voice off` | Enable or disable spoken voice replies |
| `/help` | Show usage examples and command list |
| `/reset` | Clear recent chat messages and restart language selection (preserves medicines & reminders) |

---

## 🔒 Privacy & Safety

- Saathi never stores or processes OTPs, passwords, PINs, or payment details.
- Never commit `.env` or real API tokens—keep secrets in environment variables only.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

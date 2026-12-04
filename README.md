# Saathi (साथी) 🙏 — Voice-First AI Companion for Seniors

**Saathi** is a warm, voice-first, multilingual Telegram assistant designed for elderly users and families in India. It understands natural speech and text in **Marathi (मराठी)**, **Hindi (हिंदी)**, **Gujarati (ગુજરાતી)**, and **English**, replies with both clear text and spoken voice notes, helps schedule daily medicine reminders, guides users step-by-step through everyday apps, converts prescription photos to PDF, and warns against OTP/password scams.

> **Try Saathi on Telegram:** [@saathi12_bot](https://t.me/saathi12_bot)

---

## ✨ Key Features

- **🗣️ Voice-First & Multilingual (`मराठी`, `हिंदी`, `ગુજરાતી`, `English`)**
  - Send a voice note or text message in your preferred language and receive clear text plus spoken voice replies.
- **💊 Medicine Reminders & 1-Tap Phone Alarm**
  - Add medicines naturally (e.g., *"Add BP tablet 1 pill at 8:30 am"*) or via one-tap presets (`8:00 AM`, `2:00 PM`, `9:00 PM`).
  - Includes a **`⏰ Set Alarm on Phone`** button that opens your phone's calendar/alarm app with the reminder pre-filled.
- **🚗 Step-by-Step App Guidance**
  - Ask to book a cab (`Ola`, `Uber`, `Rapido`), order food (`Zomato`, `Swiggy`), or order groceries (`Blinkit`, `Instamart`).
  - Delivers one simple numbered step at a time with **Next**, **Repeat**, and **Open App** buttons.
- **📄 Instant Photo-to-PDF**
  - Send photos of prescriptions, bills, or documents and receive a clean PDF directly in chat.
- **🍲 Recipe & Reel Chef**
  - Ask for any dish or share a cooking video link to get ingredients, step-by-step instructions, and cooking tips.
- **🛡️ Built-In OTP & Fraud Shield**
  - Detects OTPs, passwords, CVVs, or PINs in messages and immediately warns the user never to share sensitive credentials.

---

## 💬 Usage Examples

| Scenario | What the user says / sends | What Saathi does |
|---|---|---|
| **Medicine Reminder** | *"रात्री ९ वाजता BP ची १ गोळी आठवण कर"* | Schedules the reminder in IST and provides a `⏰ फोनवर अलार्म सेट करा` button |
| **Preset Medicine** | Tap `💊 औषध आठवण` → `🌅 सकाळी ८ (8 AM)` | Schedules morning medicine at `08:00 IST` with voice + text confirmation and alarm button |
| **Cab Booking** | *"मला दादरला जाण्यासाठी कॅब हवी आहे"* | Shows `[🟢 Ola] [⬛ Uber] [🟡 Rapido]` buttons and walks through booking one step at a time |
| **Food / Groceries** | *"Order dinner on Zomato"* | Provides an app launcher and step-by-step voice & text guidance |
| **Photo to PDF** | Send a photo of a prescription | Converts the image into a clean PDF document and sends it back with voice confirmation |
| **OTP Safety** | *"My OTP is 4829"* | Immediately sends a safety warning in the user's language advising never to share OTPs or passwords |

See [examples/sample_conversations.md](examples/sample_conversations.md) for full multi-turn conversation walkthroughs.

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

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

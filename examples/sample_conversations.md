# Sample Conversations with Saathi

Below are real-world interaction examples across **Marathi**, **Hindi**, **Gujarati**, and **English**.

---

## 1. Onboarding & Language Selection

**User:** `/start`

**Saathi:**
> 🙏 **नमस्कार / नमस्ते / Welcome / નમસ્તે!**
>
> 🟠 **मराठी:** नमस्कार! मी तुमचा साथी (Saathi). मी तुम्हाला कॅब बुक करण्यात, जेवण मागवण्यात, औषधांची आठवण ठेवण्यात आणि रोजच्या कामात मदत करू शकतो.  
> 🔵 **हिंदी:** नमस्ते! मैं आपका साथी (Saathi) हूँ। ...  
> 🟢 **English:** Hello! I am your Saathi. ...  
> 🟡 **ગુજરાતી:** નમસ્તે! હું તમારો સાથી (Saathi) છું. ...
>
> Buttons: `[🟠 मराठी]` `[🔵 हिंदी]` `[🟢 English]` `[🟡 ગુજરાતી]`

---

## 2. Adding a Medicine Reminder + 1-Tap Phone Alarm (Marathi / English)

**User (Voice Note or Text):**
> *"Add BP tablet 1 pill at 8:30 am"*

**Saathi:**
> ✅ Added **BP tablet** at 08:30 IST! Here is your updated medicine list:
>
> 1. 💊 **BP tablet** (1 pill)  
>     ⏰ **08:30 IST**
>
> *(Plus a spoken voice note in the user's selected language)*
>
> Buttons:
> - `[⏰ Set Alarm on Phone]` *(opens Google Calendar / phone alarm pre-filled for 08:30 IST with daily recurrence)*
> - `[❌ 1. BP tablet]`
> - `[➕ Add Medicine]` `[🗑️ Clear All]`

---

## 3. Booking a Cab Step-by-Step (Marathi)

**User:**
> *"मला दादरला जाण्यासाठी कॅब हवी आहे"*

**Saathi:**
> Shows cab choices: `[🟢 Ola]` `[⬛ Uber]` `[🟡 Rapido]`

**User taps `[🟢 Ola]` → Saathi replies:**
> 1️⃣ पिवळ्या **Ola** अ‍ॅपवर टॅप करा (Tap the Ola app).
>
> Buttons: `[🟢 Ola उघडा]` `[Next ➡️]` `[Repeat 🔁]`

---

## 4. Prescription Photo to PDF (Hindi)

**User:** Sends a photo of a doctor's prescription slip.

**Saathi:**
> Generates a clean PDF (`saathi_document.pdf`) using ReportLab + Pillow and sends it back with a voice confirmation.

---

## 5. OTP & Fraud Protection

**User:**
> *"Somebody is asking for my OTP 482910"*

**Saathi:**
> Immediately triggers the `otp_warning` safety path and sends a clear warning (text + voice) reminding the user never to share OTPs, PINs, CVVs, or passwords with anyone.

"""
services/tts.py  –  gTTS text-to-speech helper for Saathi.
Returns a BytesIO MP3 ready to send as Telegram voice note.
"""

import io
import logging
from gtts import gTTS

logger = logging.getLogger(__name__)

# Map language codes used in the bot to gTTS lang codes
LANG_MAP = {
    "mr": "mr",   # Marathi
    "hi": "hi",   # Hindi
    "en": "en",   # English
    "gu": "gu",   # Gujarati
    "auto": "hi", # fallback
}


def text_to_voice(text: str, language: str = "hi") -> io.BytesIO | None:
    """
    Convert text to an MP3 voice note using gTTS.
    Returns BytesIO buffer or None on failure.
    """
    gtts_lang = LANG_MAP.get(language, "hi")
    try:
        tts = gTTS(text=text, lang=gtts_lang, slow=False)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)
        buf.name = "saathi_reply.mp3"
        return buf
    except Exception as exc:
        logger.error("gTTS failed (lang=%s): %s", gtts_lang, exc)
        return None

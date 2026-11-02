"""
services/gemini.py  –  Gemini API wrapper for Saathi.
Handles both text and audio input. Returns parsed intent dict.
Uses non-blocking asyncio.to_thread and native JSON schema output.
"""

import asyncio
import json
import logging
import os
import re
from pathlib import Path

from google import genai
from google.genai import types

from prompts import SYSTEM_PROMPT, build_user_prompt

logger = logging.getLogger(__name__)

_client: genai.Client | None = None

MODEL = "gemini-3.5-flash"


def get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY not set.")
        _client = genai.Client(api_key=api_key)
    return _client


def _extract_json(text: str) -> dict:
    """Pull JSON from the model response (handles markdown code fences or plain text)."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from ```json ... ```
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Fallback: extract the first {...} block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    logger.warning("Could not parse JSON from model output, returning fallback general intent.")
    return {
        "reply": text,
        "detected_language": "auto",
        "intent": "general",
        "app": None,
        "steps": [],
        "reminder_time": None,
        "reminder_text": None,
        "document_type": None,
        "document_content": None,
        "user_name": None,
    }


def _sync_generate_text(user_prompt: str) -> str:
    client = get_client()
    response = client.models.generate_content(
        model=MODEL,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
            max_output_tokens=1024,
            response_mime_type="application/json",
        ),
    )
    return response.text or ""


async def process_text(
    text: str,
    forced_language: str | None = None,
    user_name: str | None = None,
) -> dict:
    """
    Send a text message to Gemini non-blockingly. Returns parsed intent dict.
    """
    user_prompt = build_user_prompt(text, forced_language, user_name)
    raw = await asyncio.to_thread(_sync_generate_text, user_prompt)
    logger.debug("Gemini text response: %s", raw)
    return _extract_json(raw)


def _sync_generate_audio(audio_bytes: bytes, mime_type: str, prompt_text: str) -> str:
    client = get_client()
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
            prompt_text,
        ],
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
            max_output_tokens=1024,
            response_mime_type="application/json",
        ),
    )
    return response.text or ""


async def process_audio(
    audio_bytes: bytes,
    mime_type: str = "audio/ogg",
    forced_language: str | None = None,
    user_name: str | None = None,
) -> dict:
    """
    Send an audio file to Gemini (Telegram voice notes are OGG/Opus).
    Gemini transcribes and understands in one step. Returns parsed intent dict.
    """
    lang_instruction = ""
    if forced_language and forced_language != "auto":
        lang_names = {"mr": "Marathi", "hi": "Hindi", "en": "English", "gu": "Gujarati"}
        lang_instruction = (
            f"\n[FORCED LANGUAGE: Transcribe and reply in {lang_names.get(forced_language, forced_language)} only]"
        )
    name_instruction = f"\n[User's name: {user_name}]" if user_name else ""

    prompt_text = (
        "Listen to this voice message from an elderly user in India. "
        "Transcribe what they said, understand their intent, and reply as instructed in the system prompt."
        f"{lang_instruction}{name_instruction}"
    )

    raw = await asyncio.to_thread(_sync_generate_audio, audio_bytes, mime_type, prompt_text)
    logger.debug("Gemini audio response: %s", raw)
    return _extract_json(raw)

"""
test_local.py  –  Offline tests for Saathi's core services.
Run AFTER installing requirements and setting up .env.

Tests:
  1. Gemini text (English)
  2. Gemini text (Marathi)
  3. TTS voice generation
  4. PDF document generation
  5. Excel document generation
  6. DB user upsert / fetch
"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

# Make sure we can import from the project root
sys.path.insert(0, str(Path(__file__).parent))


async def test_gemini_english():
    print("\n── Test 1: Gemini – English text ──────────────────────────")
    from services.gemini import process_text
    result = await process_text("Book an Ola cab for me", forced_language="en")
    print("Intent   :", result.get("intent"))
    print("App      :", result.get("app"))
    print("Steps    :", result.get("steps"))
    print("Reply    :", result.get("reply", "")[:120])
    assert result.get("intent") == "app_guidance", "Expected app_guidance intent"
    print("✅ PASS")


async def test_gemini_marathi():
    print("\n── Test 2: Gemini – Marathi text ──────────────────────────")
    from services.gemini import process_text
    result = await process_text("मला रात्री 9 वाजता औषध घेण्याची आठवण करून दे")
    print("Intent        :", result.get("intent"))
    print("Reminder time :", result.get("reminder_time"))
    print("Reminder what :", result.get("reminder_text"))
    print("Detected lang :", result.get("detected_language"))
    print("Reply         :", result.get("reply", "")[:120])
    assert result.get("intent") == "reminder", "Expected reminder intent"
    print("✅ PASS")


def test_tts():
    print("\n── Test 3: TTS (gTTS) ─────────────────────────────────────")
    from services.tts import text_to_voice
    buf = text_to_voice("नमस्कार! मी साथी आहे.", "mr")
    assert buf is not None, "TTS returned None"
    data = buf.read()
    assert len(data) > 1000, f"TTS output too small: {len(data)} bytes"
    # Save for manual listening
    Path("test_voice.mp3").write_bytes(data)
    print(f"✅ PASS – voice saved to test_voice.mp3 ({len(data)} bytes)")


def test_pdf():
    print("\n── Test 4: PDF generation ─────────────────────────────────")
    from services.documents import make_pdf
    content = (
        "औषध | डोस | वेळ\n"
        "Metformin | 500mg | सकाळी\n"
        "Amlodipine | 5mg | रात्री\n"
        "Vitamin D | 1 tablet | रविवारी"
    )
    buf = make_pdf("माझ्या औषधांची यादी", content)
    data = buf.read()
    assert len(data) > 500, f"PDF too small: {len(data)} bytes"
    Path("test_output.pdf").write_bytes(data)
    print(f"✅ PASS – PDF saved to test_output.pdf ({len(data)} bytes)")


def test_excel():
    print("\n── Test 5: Excel generation ───────────────────────────────")
    from services.documents import make_excel
    content = (
        "नाव | फोन | संबंध\n"
        "Dr. Sharma | 9876543210 | Doctor\n"
        "Raju | 9123456789 | Son\n"
        "Priya | 9001234567 | Daughter"
    )
    buf = make_excel("Contact List", content)
    data = buf.read()
    assert len(data) > 500, f"Excel too small: {len(data)} bytes"
    Path("test_output.xlsx").write_bytes(data)
    print(f"✅ PASS – Excel saved to test_output.xlsx ({len(data)} bytes)")


async def test_db():
    print("\n── Test 6: Database ───────────────────────────────────────")
    from db import init_db, upsert_user, get_user
    await init_db()
    await upsert_user(
        99999999,
        username="test_user",
        first_name="Aaiji",
        user_name="Aaiji",
        language="mr",
        voice_on=1,
    )
    user = await get_user(99999999)
    assert user is not None, "User not found after upsert"
    assert user["language"] == "mr", f"Language mismatch: {user['language']}"
    assert user["user_name"] == "Aaiji", f"Name mismatch: {user['user_name']}"
    print(f"✅ PASS – User stored: {user}")


async def main():
    print("=" * 60)
    print("  Saathi Bot – Local Tests")
    print("=" * 60)

    errors = []

    for test_fn in [
        test_gemini_english,
        test_gemini_marathi,
    ]:
        try:
            await test_fn()
        except Exception as e:
            print(f"❌ FAIL: {e}")
            errors.append(str(e))

    for test_fn in [test_tts, test_pdf, test_excel]:
        try:
            test_fn()
        except Exception as e:
            print(f"❌ FAIL: {e}")
            errors.append(str(e))

    try:
        await test_db()
    except Exception as e:
        print(f"❌ FAIL: {e}")
        errors.append(str(e))

    print("\n" + "=" * 60)
    if errors:
        print(f"  {len(errors)} test(s) FAILED:")
        for e in errors:
            print(f"   • {e}")
    else:
        print("  All tests PASSED ✅")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

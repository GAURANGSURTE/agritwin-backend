"""
LLM layer, powers two things:
  1. Free-form translation for any SMS text that isn't covered by the
     static templates in translations.py.
  2. The "LLM on SMS" additional feature from the docx: a farmer can text
     a question back and get a short, practical answer in their language.

Uses Anthropic's Messages API directly over HTTPS so no extra SDK
dependency is required beyond `requests`.
"""
import requests
from flask import current_app

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-4-6"

from .translations import LANGUAGE_NAMES


def _call_claude(system_prompt, user_prompt, max_tokens=300):
    api_key = current_app.config["ANTHROPIC_API_KEY"]
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not configured")

    resp = requests.post(
        API_URL,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": MODEL,
            "max_tokens": max_tokens,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        },
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    return "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")


def translate_text(text, target_lang_code):
    """Fallback translator for text outside the static template set."""
    if target_lang_code == "en":
        return text

    api_key = current_app.config.get("ANTHROPIC_API_KEY")
    if api_key and not api_key.startswith("your_"):
        try:
            lang_name = LANGUAGE_NAMES.get(target_lang_code, target_lang_code)
            system = (
                f"You are a translation engine for farmer SMS alerts. Translate the given English "
                f"agricultural message into {lang_name}, written in Latin/Roman script if that is more "
                f"commonly SMS-readable for that language, otherwise native script. Keep it short, "
                f"plain, and farmer-friendly. Reply with ONLY the translated text, nothing else."
            )
            return _call_claude(system, text, max_tokens=200).strip()
        except Exception as e:
            current_app.logger.warning(f"[llm_service] Claude translation failed: {e}")

    # Free fallback via Google Translate API
    try:
        url = "https://translate.googleapis.com/translate_a/single"
        params = {"client": "gtx", "sl": "en", "tl": target_lang_code, "dt": "t", "q": text}
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            result = resp.json()
            if result and isinstance(result, list) and len(result) > 0 and result[0]:
                translated_chunks = [chunk[0] for chunk in result[0] if chunk and chunk[0]]
                if translated_chunks:
                    return "".join(translated_chunks)
    except Exception as e:
        current_app.logger.warning(f"[llm_service] Free translation fallback failed: {e}")

    return text


def chatbot_reply(farmer, incoming_text):
    """
    Answers an inbound SMS question from a farmer, grounded in their
    profile (crop, state) and kept short enough for one SMS (~300 chars).
    """
    lang_name = LANGUAGE_NAMES.get(farmer.native_language, "English")
    system = (
        "You are AgriTwin's SMS farming assistant for Indian smallholder farmers. "
        "Answer in under 300 characters, in simple practical language, no markdown, "
        "no emojis, suitable to send as a single SMS. "
        f"Reply in {lang_name} (Roman script is fine if more readable over SMS). "
        f"Farmer context: crop = {farmer.crop or 'unspecified'}, state = {farmer.state}, "
        f"farm size = {farmer.farm_size_acres or 'unspecified'} acres."
    )
    try:
        return _call_claude(system, incoming_text, max_tokens=180).strip()
    except Exception as e:
        current_app.logger.warning(f"[llm_service] chatbot reply failed: {e}")
        return "Sorry, our assistant is temporarily unavailable. Please try again later."

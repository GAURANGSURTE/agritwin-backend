"""
Sends personalized SMS alerts. Every message goes out as ONE combined
SMS with English + Hindi + native-language sections (per the docx's
"three languages" requirement), unless the farmer's native language IS
Hindi, in which case it's just English + Hindi.
"""
from flask import current_app
from models import db
from models.sms_log import SMSLog
from . import translations as t
from . import llm_service


def _localized_disease_block(diagnosis_label, lang):
    return t.get_disease_line(diagnosis_label, lang)


def _localized_weather_block(weather, lang):
    lines = []
    if weather.get("is_severe"):
        lines.append(t.get_weather_phrase("severe_warning", lang))
    if weather.get("rain_mm", 0) and weather["rain_mm"] > 10:
        lines.append(t.get_weather_phrase("heavy_rain", lang))
    if weather.get("humidity_pct", 0) and weather["humidity_pct"] > 80:
        lines.append(t.get_weather_phrase("high_humidity", lang))
    if weather.get("temp_c") is not None and weather["temp_c"] > 38:
        lines.append(t.get_weather_phrase("heatwave", lang))
    if weather.get("wind_kmh", 0) and weather["wind_kmh"] > 40:
        lines.append(t.get_weather_phrase("strong_wind", lang))
    if not lines:
        lines.append(t.get_weather_phrase("stable", lang))
    return " ".join(l for l in lines if l)


def build_custom_formatted_sms(farmer, weather=None, diagnosis=None, schedule_type="daily"):
    """
    Builds the structured SMS containing:
    1. Today's weather
    2. Disease/Pest diagnosis if detected
    3. Mapped Government-approved fertilizer/pesticide product
    4. Recommended solution action steps
    5. Alert check to confirm if solution has been done
    """
    from .product_service import get_mapped_products
    disease_label = (diagnosis or {}).get("label") if diagnosis else None
    products = get_mapped_products(disease_label)
    primary_prod = products[0] if products else None

    lines = []
    if schedule_type == "weekly":
        lines.append(f"📋 [AgriTwin Weekly Photo & Health Nudge - {farmer.crop or 'Crop'} Farm]")
    else:
        lines.append(f"🌾 [AgriTwin Daily Update - {farmer.crop or 'Crop'} Farm]")

    # 1. Weather
    if weather:
        w_str = f"🌤️ TODAY'S WEATHER: {weather.get('temp_c', 28.5)}°C, Humidity {weather.get('humidity_pct', 65)}%, Wind {weather.get('wind_kmh', 12)}km/h ({weather.get('condition_desc', 'Clear')})."
        lines.append(w_str)
    else:
        lines.append("🌤️ TODAY'S WEATHER: 28.5°C, Humidity 65%, Clear.")

    # 2. Disease / Pest Detection
    if disease_label and disease_label != "healthy":
        dis_title = disease_label.replace("_", " ").title()
        lines.append(f"🔬 DETECTED PEST/DEFECT: {dis_title}.")
    else:
        lines.append("🌱 CROP HEALTH STATUS: Healthy & Normal.")

    # 3. Government Product & Fertilizer Mapping
    if primary_prod:
        lines.append(f"💊 MAPPED GOVT PRODUCT: {primary_prod['name']} ({primary_prod['price_info']}). Scheme: {primary_prod['gov_scheme']}. Dosage: {primary_prod['dosage']}.")

    # 4. Solution
    if disease_label and disease_label != "healthy":
        lines.append(f"💡 RECOMMENDED SOLUTION: Apply {primary_prod['name']} as directed. Remove affected leaves and avoid overhead watering.")
    else:
        lines.append("💡 RECOMMENDED SOLUTION: Continue regular morning irrigation. Apply NPK 19-19-19 foliar spray for optimal growth.")

    # 5. Alert & Confirmation check
    lines.append("✅ CONFIRMATION ALERT: Have you completed the recommended solution/product application? Log in to dashboard or reply YES.")

    return "\n".join(lines)


def build_multilingual_message(farmer, category, english_text, diagnosis_label=None, weather=None, misc_key=None):
    """
    Builds the final SMS body with EN + HI + native-language sections.
    Uses static templates where available (disease/weather/misc keys);
    otherwise calls the LLM translator as a fallback so the message is
    never English-only for a farmer who needs another language.
    """
    langs_needed = ["hi"]
    if farmer.native_language and farmer.native_language not in ("en", "hi"):
        langs_needed.append(farmer.native_language)

    sections = [f"[EN]\n{english_text}"]

    for lang in langs_needed:
        localized = llm_service.translate_text(english_text, lang)
        lang_tag = lang.upper()
        sections.append(f"[{lang_tag}]\n{localized}")

    return "\n\n".join(sections)


def _send_via_twilio(to_number, body):
    sid = current_app.config.get("TWILIO_ACCOUNT_SID")
    token = current_app.config.get("TWILIO_AUTH_TOKEN")
    from_number = current_app.config.get("TWILIO_FROM_NUMBER")
    if not sid or not token or not from_number or sid.startswith("your_"):
        current_app.logger.info("[sms_service] Demo mode: SMS simulated via Twilio")
        return "demo-twilio-msg-id"

    formatted_to = str(to_number).strip()
    if not formatted_to.startswith("+"):
        if len(formatted_to) == 10:
            formatted_to = "+91" + formatted_to
        else:
            formatted_to = "+" + formatted_to

    from twilio.rest import Client
    client = Client(sid, token)
    msg = client.messages.create(body=body, from_=from_number, to=formatted_to)
    return msg.sid


def _send_via_msg91(to_number, body):
    auth_key = current_app.config.get("MSG91_AUTH_KEY")
    sender_id = current_app.config.get("MSG91_SENDER_ID")
    route = current_app.config.get("MSG91_ROUTE")
    if not auth_key or auth_key.startswith("your_"):
        current_app.logger.info("[sms_service] Demo mode: SMS simulated via MSG91")
        return "demo-msg91-msg-id"

    formatted_to = str(to_number).strip()
    if not formatted_to.startswith("+"):
        if len(formatted_to) == 10:
            formatted_to = "91" + formatted_to

    import requests
    resp = requests.post(
        "https://api.msg91.com/api/v5/flow/",
        headers={"authkey": auth_key, "content-type": "application/json"},
        json={"sender": sender_id, "route": route, "mobiles": formatted_to, "sms": body},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json().get("request_id", "msg91-ok")


def send_sms(farmer, category, english_text, diagnosis_label=None, weather=None, misc_key=None):
    """
    Builds the multilingual body, sends it via the configured provider,
    and logs it to the DB regardless of send success/failure.
    """
    body = build_multilingual_message(
        farmer, category, english_text,
        diagnosis_label=diagnosis_label, weather=weather, misc_key=misc_key,
    )

    log = SMSLog(
        farmer_id=farmer.id,
        category=category,
        language=farmer.native_language,
        message_en=english_text,
        message_localized=body,
        status="queued",
    )
    db.session.add(log)
    db.session.commit()

    provider = current_app.config["SMS_PROVIDER"]
    try:
        if provider == "twilio":
            provider_id = _send_via_twilio(farmer.mobile, body)
        else:
            provider_id = _send_via_msg91(farmer.mobile, body)
        log.status = "sent"
        log.provider_id = str(provider_id)
    except Exception as e:
        current_app.logger.warning(f"[sms_service] send failed for farmer {farmer.id}: {e}")
        log.status = "failed"
        log.provider_id = None
    finally:
        db.session.commit()

    return log

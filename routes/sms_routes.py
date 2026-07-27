from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db
from models.farmer import Farmer
from models.sms_log import SMSLog
from models.chat_log import ChatLog
from services import sms_service, llm_service

sms_bp = Blueprint("sms", __name__, url_prefix="/api/sms")


@sms_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404
    items = farmer.sms_logs.order_by(SMSLog.created_at.desc()).limit(50).all()
    return jsonify([s.to_dict() for s in items])


@sms_bp.route("/test", methods=["POST"])
@jwt_required()
def send_test():
    """Lets the farmer trigger a sample SMS from the dashboard, useful for demos."""
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    from services import weather_service
    from models.diagnosis import Diagnosis
    latest_diag = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()
    diag_dict = {"label": latest_diag.disease_label, "severity": latest_diag.severity} if latest_diag else None

    weather = None
    if farmer.latitude and farmer.longitude:
        try:
            weather = weather_service.get_current_weather(farmer.latitude, farmer.longitude)
        except Exception:
            pass

    fmt_text = sms_service.build_custom_formatted_sms(farmer, weather=weather, diagnosis=diag_dict, schedule_type="daily")
    log = sms_service.send_sms(farmer, "daily_update", fmt_text)
    return jsonify(log.to_dict())


@sms_bp.route("/trigger-daily", methods=["POST"])
@jwt_required()
def trigger_daily():
    """Triggers the Daily Weather + Gov Product + Solution SMS."""
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    from services import weather_service
    from models.diagnosis import Diagnosis
    latest_diag = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()
    diag_dict = {"label": latest_diag.disease_label, "severity": latest_diag.severity} if latest_diag else None

    weather = None
    if farmer.latitude and farmer.longitude:
        try:
            weather = weather_service.get_current_weather(farmer.latitude, farmer.longitude)
        except Exception:
            pass

    fmt_text = sms_service.build_custom_formatted_sms(farmer, weather=weather, diagnosis=diag_dict, schedule_type="daily")
    log = sms_service.send_sms(farmer, "daily_weather", fmt_text)
    return jsonify({"status": "sent", "log": log.to_dict()})


@sms_bp.route("/trigger-weekly", methods=["POST"])
@jwt_required()
def trigger_weekly():
    """Triggers the Weekly Photo Nudge + Solution Check SMS."""
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    from services import weather_service
    from models.diagnosis import Diagnosis
    latest_diag = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()
    diag_dict = {"label": latest_diag.disease_label, "severity": latest_diag.severity} if latest_diag else None

    weather = None
    if farmer.latitude and farmer.longitude:
        try:
            weather = weather_service.get_current_weather(farmer.latitude, farmer.longitude)
        except Exception:
            pass

    fmt_text = sms_service.build_custom_formatted_sms(farmer, weather=weather, diagnosis=diag_dict, schedule_type="weekly")
    log = sms_service.send_sms(farmer, "weekly_reminder", fmt_text)
    return jsonify({"status": "sent", "log": log.to_dict()})


@sms_bp.route("/inbound", methods=["POST"])
def inbound_webhook():
    """
    Webhook target for the SMS provider (Twilio 'A message comes in' /
    MSG91 two-way SMS callback). Implements the "LLM on SMS" additional
    feature: the farmer texts a question, Claude answers in their
    language, and we text back.

    Expected form fields (Twilio-style): From, Body
    """
    from_number = request.form.get("From") or request.form.get("from") or request.json.get("from") if request.is_json else request.form.get("From")
    body = request.form.get("Body") or request.form.get("text") or (request.json.get("text") if request.is_json else None)

    if not from_number or not body:
        return jsonify({"error": "Missing From/Body"}), 400

    # normalize +91XXXXXXXXXX vs XXXXXXXXXX lookup
    farmer = Farmer.query.filter(
        (Farmer.mobile == from_number) | (Farmer.mobile == from_number.replace("+91", ""))
    ).first()
    if not farmer:
        return jsonify({"error": "Unknown number"}), 404

    reply = llm_service.chatbot_reply(farmer, body)

    chat = ChatLog(farmer_id=farmer.id, incoming_text=body, reply_text=reply, language=farmer.native_language)
    db.session.add(chat)
    db.session.commit()

    sms_service.send_sms(farmer, "chatbot_reply", reply)

    return jsonify({"reply": reply}), 200

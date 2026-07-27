from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db
from models.farmer import Farmer
from models.diagnosis import Diagnosis
from services import ai_disease_detector, weather_service, recommendation_engine, sms_service
from utils.file_utils import save_upload

diagnosis_bp = Blueprint("diagnosis", __name__, url_prefix="/api/diagnosis")


@diagnosis_bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_and_diagnose():
    """
    Core AI feature: farmer uploads a crop/leaf photo -> AI classifies
    disease -> combined with live weather + growth stage -> recommendation
    -> multilingual SMS alert is sent automatically.
    """
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    if "photo" not in request.files:
        return jsonify({"error": "No photo file provided"}), 400

    try:
        path = save_upload(
            request.files["photo"], current_app.config["UPLOAD_FOLDER"],
            current_app.config["ALLOWED_EXTENSIONS"], subfolder="diagnoses",
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    try:
        result = ai_disease_detector.detect(path)
    except Exception as e:
        return jsonify({"error": f"AI detection failed: {e}"}), 500

    weather = None
    if farmer.latitude is not None and farmer.longitude is not None and current_app.config["OPENWEATHER_API_KEY"]:
        try:
            weather = weather_service.get_full_weather_snapshot(
                farmer.latitude, farmer.longitude,
                lookahead_days=current_app.config["SEVERE_WEATHER_LOOKAHEAD_DAYS"],
            )
        except Exception as e:
            current_app.logger.warning(f"[diagnosis] weather fetch failed: {e}")

    rec = recommendation_engine.build_recommendation(
        diagnosis=result, weather=weather or {}, growth_days=farmer.growth_stage_days(),
        crop=farmer.crop, has_recent_photo=True,
    )

    diagnosis = Diagnosis(
        farmer_id=farmer.id, image_path=path, disease_label=result["label"],
        confidence=result["confidence"], severity=result["severity"],
        recommendation_text=rec["summary"],
    )
    db.session.add(diagnosis)

    farmer.last_photo_upload_at = datetime.utcnow()
    farmer.weekly_reminder_pending = False
    db.session.commit()

    sms_log = sms_service.send_sms(
        farmer, "disease_alert", rec["summary"],
        diagnosis_label=result["label"], weather=weather,
    )

    return jsonify({
        "diagnosis": diagnosis.to_dict(),
        "ai_mode": result["mode"],
        "recommendation": rec,
        "sms": sms_log.to_dict(),
    }), 201


@diagnosis_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404
    items = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).limit(50).all()
    return jsonify([d.to_dict() for d in items])

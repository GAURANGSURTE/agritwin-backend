from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import Blueprint, jsonify, current_app
from datetime import datetime, timedelta

from models.farmer import Farmer
from models.diagnosis import Diagnosis
from services import weather_service, recommendation_engine

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/summary", methods=["GET"])
@jwt_required()
def summary():
    """One-call payload for the dashboard's Overview tab."""
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    latest_diagnosis = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()
    has_recent_photo = bool(
        farmer.last_photo_upload_at
        and farmer.last_photo_upload_at >= datetime.utcnow() - timedelta(days=7)
    )

    weather = None
    if farmer.latitude is not None and farmer.longitude is not None and current_app.config["OPENWEATHER_API_KEY"]:
        try:
            weather = weather_service.get_full_weather_snapshot(
                farmer.latitude, farmer.longitude,
                lookahead_days=current_app.config["SEVERE_WEATHER_LOOKAHEAD_DAYS"],
            )
        except Exception as e:
            current_app.logger.warning(f"[dashboard] weather fetch failed: {e}")

    rec = recommendation_engine.build_recommendation(
        diagnosis={"label": latest_diagnosis.disease_label, "severity": latest_diagnosis.severity}
        if latest_diagnosis else None,
        weather=weather or {},
        growth_days=farmer.growth_stage_days(),
        crop=farmer.crop,
        has_recent_photo=has_recent_photo,
    )

    return jsonify({
        "farmer": farmer.to_dict(),
        "latest_diagnosis": latest_diagnosis.to_dict() if latest_diagnosis else None,
        "weather": weather,
        "recommendation": rec,
        "has_recent_photo": has_recent_photo,
    })

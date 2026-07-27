from flask import Blueprint, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db
from models.farmer import Farmer
from models.weather_log import WeatherLog
from services import weather_service, recommendation_engine

weather_bp = Blueprint("weather", __name__, url_prefix="/api/weather")


@weather_bp.route("/current", methods=["GET"])
@jwt_required()
def current():
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404
    if farmer.latitude is None or farmer.longitude is None:
        return jsonify({"error": "Farmer location not set"}), 400

    weather = weather_service.get_full_weather_snapshot(
        farmer.latitude, farmer.longitude,
        lookahead_days=current_app.config["SEVERE_WEATHER_LOOKAHEAD_DAYS"],
    )

    log = WeatherLog(
        farmer_id=farmer.id, temp_c=weather["temp_c"], humidity_pct=weather["humidity_pct"],
        rain_mm=weather["rain_mm"], wind_kmh=weather["wind_kmh"], condition=weather["condition"],
        is_severe=weather["is_severe"], severe_reason=weather["severe_reason"],
    )
    db.session.add(log)
    db.session.commit()

    tips = recommendation_engine.weather_advice(weather)
    return jsonify({"weather": weather, "tips": tips})


@weather_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404
    items = farmer.weather_logs.order_by(WeatherLog.fetched_at.desc()).limit(30).all()
    return jsonify([w.to_dict() for w in items])

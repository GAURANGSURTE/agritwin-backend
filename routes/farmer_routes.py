from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db
from models.farmer import Farmer
from utils.file_utils import save_upload

farmer_bp = Blueprint("farmer", __name__, url_prefix="/api/farmer")


def _current_farmer():
    return Farmer.query.get(int(get_jwt_identity()))


@farmer_bp.route("/me", methods=["GET"])
@jwt_required()
def get_profile():
    farmer = _current_farmer()
    if not farmer:
        return jsonify({"error": "Not found"}), 404
    return jsonify(farmer.to_dict())


@farmer_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_profile():
    farmer = _current_farmer()
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    data = request.get_json(silent=True) or {}
    for field in ["name", "district", "crop", "state", "native_language"]:
        if field in data:
            setattr(farmer, field, data[field])
    if "farm_size_acres" in data:
        farmer.farm_size_acres = float(data["farm_size_acres"])
    if "planting_date" in data:
        farmer.planting_date = datetime.strptime(data["planting_date"], "%Y-%m-%d").date()
    if "latitude" in data:
        farmer.latitude = float(data["latitude"])
    if "longitude" in data:
        farmer.longitude = float(data["longitude"])

    db.session.commit()
    return jsonify(farmer.to_dict())


@farmer_bp.route("/me/photo", methods=["POST"])
@jwt_required()
def upload_profile_photo():
    """Weekly / ad-hoc farm photo upload, resets the reminder flag."""
    farmer = _current_farmer()
    if not farmer:
        return jsonify({"error": "Not found"}), 404
    if "photo" not in request.files:
        return jsonify({"error": "No photo file provided"}), 400
    try:
        path = save_upload(
            request.files["photo"], current_app.config["UPLOAD_FOLDER"],
            current_app.config["ALLOWED_EXTENSIONS"], subfolder="profiles",
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    farmer.profile_image_path = path
    farmer.last_photo_upload_at = datetime.utcnow()
    farmer.weekly_reminder_pending = False
    db.session.commit()
    return jsonify(farmer.to_dict())

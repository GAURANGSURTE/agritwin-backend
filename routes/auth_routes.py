from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token

from models import db
from models.farmer import Farmer, STATE_LANGUAGE_MAP
from utils.file_utils import save_upload

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    multipart/form-data:
      name, mobile, password, state, district, crop, farm_size_acres,
      planting_date (YYYY-MM-DD), latitude, longitude, photo (file, optional but recommended)
    """
    form = request.form
    required = ["name", "mobile", "password", "state"]
    missing = [f for f in required if not form.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    if Farmer.query.filter_by(mobile=form["mobile"]).first():
        return jsonify({"error": "Mobile number already registered"}), 409

    farmer = Farmer(
        name=form["name"],
        mobile=form["mobile"],
        state=form["state"],
        district=form.get("district"),
        native_language=STATE_LANGUAGE_MAP.get(form["state"], "hi"),
        crop=form.get("crop"),
        farm_size_acres=float(form["farm_size_acres"]) if form.get("farm_size_acres") else None,
        planting_date=datetime.strptime(form["planting_date"], "%Y-%m-%d").date()
        if form.get("planting_date") else None,
        latitude=float(form["latitude"]) if form.get("latitude") else None,
        longitude=float(form["longitude"]) if form.get("longitude") else None,
    )
    farmer.set_password(form["password"])

    if "photo" in request.files:
        try:
            path = save_upload(
                request.files["photo"], current_app.config["UPLOAD_FOLDER"],
                current_app.config["ALLOWED_EXTENSIONS"], subfolder="profiles",
            )
            farmer.profile_image_path = path
            farmer.last_photo_upload_at = datetime.utcnow()
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

    db.session.add(farmer)
    db.session.commit()

    token = create_access_token(identity=str(farmer.id))
    return jsonify({"token": token, "farmer": farmer.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or request.form
    mobile = data.get("mobile")
    password = data.get("password")
    if not mobile or not password:
        return jsonify({"error": "mobile and password are required"}), 400

    farmer = Farmer.query.filter_by(mobile=mobile).first()
    if not farmer or not farmer.check_password(password):
        return jsonify({"error": "Invalid mobile number or password"}), 401

    token = create_access_token(identity=str(farmer.id))
    return jsonify({"token": token, "farmer": farmer.to_dict()}), 200

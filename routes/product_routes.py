from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db
from models.farmer import Farmer
from models.diagnosis import Diagnosis
from services import product_service

product_bp = Blueprint("product", __name__, url_prefix="/api/products")


@product_bp.route("/catalog", methods=["GET"])
def catalog():
    """Returns the full catalog of Government-approved fertilizers, pesticides & bio-inputs."""
    return jsonify(product_service.get_all_products())


@product_bp.route("/mapped", methods=["GET"])
@jwt_required()
def mapped_products():
    """Returns products mapped to the farmer's latest disease/pest diagnosis."""
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    latest_diag = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()
    label = latest_diag.disease_label if latest_diag else "healthy"

    mapped = product_service.get_mapped_products(label)
    return jsonify({
        "disease_label": label,
        "disease_title": label.replace("_", " ").title(),
        "products": mapped,
    })


@product_bp.route("/confirm-solution", methods=["POST"])
@jwt_required()
def confirm_solution():
    """Farmer logs that they have applied the recommended solution/fertilizer/pesticide."""
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer:
        return jsonify({"error": "Not found"}), 404

    data = request.get_json() or {}
    product_name = data.get("product_name", "Recommended Solution")
    notes = data.get("notes", "Farmer confirmed solution applied.")

    latest_diag = farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()
    if latest_diag:
        latest_diag.notes = f"{latest_diag.notes or ''} [SOLUTION APPLIED: {product_name}]"

    db.session.commit()

    return jsonify({
        "status": "success",
        "message": f"Confirmed! Application of {product_name} logged to your Digital Twin.",
        "farmer_id": farmer.id,
    })

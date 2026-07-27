from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from models import db
from models.farmer import Farmer
from models.diagnosis import Diagnosis
from models.sms_log import SMSLog

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _require_admin():
    farmer = Farmer.query.get(int(get_jwt_identity()))
    if not farmer or not farmer.is_admin:
        return None
    return farmer


@admin_bp.route("/farmers", methods=["GET"])
@jwt_required()
def list_farmers():
    if not _require_admin():
        return jsonify({"error": "Admin access required"}), 403
    farmers = Farmer.query.filter_by(is_admin=False).all()
    return jsonify([f.to_dict() for f in farmers])


@admin_bp.route("/stats/disease-distribution", methods=["GET"])
@jwt_required()
def disease_distribution():
    if not _require_admin():
        return jsonify({"error": "Admin access required"}), 403
    rows = (
        db.session.query(Diagnosis.disease_label, func.count(Diagnosis.id))
        .group_by(Diagnosis.disease_label)
        .all()
    )
    return jsonify([{"label": label, "count": count} for label, count in rows])


@admin_bp.route("/stats/sms-summary", methods=["GET"])
@jwt_required()
def sms_summary():
    if not _require_admin():
        return jsonify({"error": "Admin access required"}), 403
    rows = (
        db.session.query(SMSLog.status, func.count(SMSLog.id))
        .group_by(SMSLog.status)
        .all()
    )
    return jsonify([{"status": status, "count": count} for status, count in rows])

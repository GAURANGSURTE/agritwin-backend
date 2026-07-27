from datetime import datetime
from . import db


class Diagnosis(db.Model):
    __tablename__ = "diagnoses"

    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmers.id"), nullable=False)

    image_path = db.Column(db.String(255), nullable=False)
    disease_label = db.Column(db.String(80), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    severity = db.Column(db.String(20))  # low / medium / high
    recommendation_text = db.Column(db.Text)  # in English, generated at diagnosis time

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "disease_label": self.disease_label,
            "confidence": round(self.confidence, 3),
            "severity": self.severity,
            "recommendation_text": self.recommendation_text,
            "created_at": self.created_at.isoformat(),
        }

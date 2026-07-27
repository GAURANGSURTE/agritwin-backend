from datetime import datetime
from . import db


class SMSLog(db.Model):
    __tablename__ = "sms_logs"

    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmers.id"), nullable=False)

    category = db.Column(db.String(30))  # daily_weather | disease_alert | severe_warning | reminder | chatbot_reply
    language = db.Column(db.String(5))
    message_en = db.Column(db.Text)
    message_localized = db.Column(db.Text)
    status = db.Column(db.String(20), default="queued")  # queued | sent | failed
    provider_id = db.Column(db.String(120))  # provider's message SID / id

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "category": self.category,
            "language": self.language,
            "message_en": self.message_en,
            "message_localized": self.message_localized,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
        }

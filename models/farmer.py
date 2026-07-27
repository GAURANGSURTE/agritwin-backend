from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from . import db

# Maps Indian states to the "native language" the docx spec asks for,
# on top of the always-sent English + Hindi.
STATE_LANGUAGE_MAP = {
    "Maharashtra": "mr",
    "Punjab": "pa",
    "Tamil Nadu": "ta",
    "Andhra Pradesh": "te",
    "Telangana": "te",
    "Karnataka": "kn",
    "Gujarat": "gu",
    "West Bengal": "bn",
    "Kerala": "ml",
    "Rajasthan": "hi",
    "Uttar Pradesh": "hi",
    "Madhya Pradesh": "hi",
    "Bihar": "hi",
    "Haryana": "hi",
}


class Farmer(db.Model):
    __tablename__ = "farmers"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    state = db.Column(db.String(80), nullable=False)
    district = db.Column(db.String(80))
    native_language = db.Column(db.String(5), default="hi")  # ISO-ish code: hi, mr, pa...

    crop = db.Column(db.String(80))
    farm_size_acres = db.Column(db.Float)
    planting_date = db.Column(db.Date)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)

    profile_image_path = db.Column(db.String(255))  # photo uploaded at registration
    last_photo_upload_at = db.Column(db.DateTime)
    weekly_reminder_pending = db.Column(db.Boolean, default=False)

    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    diagnoses = db.relationship("Diagnosis", backref="farmer", lazy="dynamic",
                                 cascade="all, delete-orphan")
    weather_logs = db.relationship("WeatherLog", backref="farmer", lazy="dynamic",
                                    cascade="all, delete-orphan")
    sms_logs = db.relationship("SMSLog", backref="farmer", lazy="dynamic",
                                cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def growth_stage_days(self):
        if not self.planting_date:
            return None
        return (datetime.utcnow().date() - self.planting_date).days

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "mobile": self.mobile,
            "state": self.state,
            "district": self.district,
            "native_language": self.native_language,
            "crop": self.crop,
            "farm_size_acres": self.farm_size_acres,
            "planting_date": self.planting_date.isoformat() if self.planting_date else None,
            "growth_stage_days": self.growth_stage_days(),
            "has_profile_photo": bool(self.profile_image_path),
            "last_photo_upload_at": self.last_photo_upload_at.isoformat()
            if self.last_photo_upload_at else None,
            "weekly_reminder_pending": self.weekly_reminder_pending,
        }

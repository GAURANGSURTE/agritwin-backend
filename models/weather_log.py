from datetime import datetime
from . import db


class WeatherLog(db.Model):
    __tablename__ = "weather_logs"

    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmers.id"), nullable=False)

    temp_c = db.Column(db.Float)
    humidity_pct = db.Column(db.Float)
    rain_mm = db.Column(db.Float)
    wind_kmh = db.Column(db.Float)
    condition = db.Column(db.String(80))
    is_severe = db.Column(db.Boolean, default=False)
    severe_reason = db.Column(db.String(255))

    fetched_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "temp_c": self.temp_c,
            "humidity_pct": self.humidity_pct,
            "rain_mm": self.rain_mm,
            "wind_kmh": self.wind_kmh,
            "condition": self.condition,
            "is_severe": self.is_severe,
            "severe_reason": self.severe_reason,
            "fetched_at": self.fetched_at.isoformat(),
        }

"""
Background jobs implementing the docx "Working" section:
  - Daily weather + farming condition update SMS (or weather-only if no
    recent photo).
  - Severe/disaster early warning, 2-3 days ahead.
  - Weekly reminder to re-upload a farm photo.
"""
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

from models import db
from models.farmer import Farmer
from models.diagnosis import Diagnosis
from models.weather_log import WeatherLog
from services import weather_service, recommendation_engine, sms_service


def _latest_diagnosis(farmer):
    return farmer.diagnoses.order_by(Diagnosis.created_at.desc()).first()


def daily_update_job(app):
    with app.app_context():
        farmers = Farmer.query.filter(Farmer.is_admin.is_(False)).all()
        for farmer in farmers:
            if farmer.latitude is None or farmer.longitude is None:
                continue
            try:
                weather = weather_service.get_full_weather_snapshot(
                    farmer.latitude, farmer.longitude,
                    lookahead_days=app.config["SEVERE_WEATHER_LOOKAHEAD_DAYS"],
                )
            except Exception as e:
                app.logger.warning(f"[scheduler] weather fetch failed for farmer {farmer.id}: {e}")
                continue

            db.session.add(WeatherLog(
                farmer_id=farmer.id, temp_c=weather["temp_c"], humidity_pct=weather["humidity_pct"],
                rain_mm=weather["rain_mm"], wind_kmh=weather["wind_kmh"], condition=weather["condition"],
                is_severe=weather["is_severe"], severe_reason=weather["severe_reason"],
            ))
            db.session.commit()

            has_recent_photo = bool(
                farmer.last_photo_upload_at
                and farmer.last_photo_upload_at >= datetime.utcnow() - timedelta(days=7)
            )
            diagnosis = _latest_diagnosis(farmer)
            rec = recommendation_engine.build_recommendation(
                diagnosis={"label": diagnosis.disease_label, "severity": diagnosis.severity} if diagnosis else None,
                weather=weather,
                growth_days=farmer.growth_stage_days(),
                crop=farmer.crop,
                has_recent_photo=has_recent_photo,
            )

            category = "severe_warning" if weather["is_severe"] else "daily_weather"
            sms_service.send_sms(
                farmer, category, rec["summary"],
                diagnosis_label=diagnosis.disease_label if (diagnosis and has_recent_photo) else None,
                weather=weather,
            )


def weekly_photo_reminder_job(app):
    with app.app_context():
        cutoff = datetime.utcnow() - timedelta(days=7)
        farmers = Farmer.query.filter(
            Farmer.is_admin.is_(False),
            db.or_(Farmer.last_photo_upload_at.is_(None), Farmer.last_photo_upload_at < cutoff),
        ).all()
        for farmer in farmers:
            farmer.weekly_reminder_pending = True
            db.session.commit()
            sms_service.send_sms(
                farmer, "reminder",
                "Reminder: please upload a fresh photo of your current farming situation so we can check crop health.",
                misc_key="reminder_upload_photo",
            )


def init_scheduler(app):
    scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(lambda: daily_update_job(app), "cron", hour=7, minute=0, id="daily_update")
    scheduler.add_job(lambda: weekly_photo_reminder_job(app), "cron", day_of_week="mon", hour=8, minute=0,
                       id="weekly_reminder")
    scheduler.start()
    return scheduler

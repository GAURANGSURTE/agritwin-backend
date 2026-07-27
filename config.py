import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


is_vercel = os.getenv("VERCEL") == "1" or "VERCEL" in os.environ


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")

    default_db = "sqlite:////tmp/agritwin.db" if is_vercel else "mysql+pymysql://root:password@localhost:3306/agritwin"
    db_uri = os.getenv("DATABASE_URL", default_db)
    if db_uri.startswith("postgres://"):
        db_uri = db_uri.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_DATABASE_URI = db_uri
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)

    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "/tmp/uploads" if is_vercel else "uploads")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH_MB", 10)) * 1024 * 1024
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")

    SMS_PROVIDER = os.getenv("SMS_PROVIDER", "twilio")
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "")

    MSG91_AUTH_KEY = os.getenv("MSG91_AUTH_KEY", "")
    MSG91_SENDER_ID = os.getenv("MSG91_SENDER_ID", "AGRTWN")
    MSG91_ROUTE = os.getenv("MSG91_ROUTE", "4")

    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

    SEVERE_WEATHER_LOOKAHEAD_DAYS = int(os.getenv("SEVERE_WEATHER_LOOKAHEAD_DAYS", 3))

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/agritwin"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)

    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "uploads")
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

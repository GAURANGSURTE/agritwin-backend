from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .farmer import Farmer          # noqa
from .diagnosis import Diagnosis    # noqa
from .weather_log import WeatherLog # noqa
from .sms_log import SMSLog         # noqa
from .chat_log import ChatLog       # noqa

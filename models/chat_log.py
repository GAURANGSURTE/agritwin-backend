from datetime import datetime
from . import db


class ChatLog(db.Model):
    """Stores the SMS chatbot conversation (ADDITIONAL FEATURE: LLM on SMS)."""
    __tablename__ = "chat_logs"

    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey("farmers.id"), nullable=False)

    incoming_text = db.Column(db.Text)
    reply_text = db.Column(db.Text)
    language = db.Column(db.String(5))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "incoming_text": self.incoming_text,
            "reply_text": self.reply_text,
            "language": self.language,
            "created_at": self.created_at.isoformat(),
        }

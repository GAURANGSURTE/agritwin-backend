import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config import Config
from models import db


def create_app(config_class=Config):
    app = Flask(__name__, static_folder="frontend", static_url_path="")
    app.config.from_object(config_class)

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    JWTManager(app)
    CORS(app)  # allow the React frontend (any origin) to call this API

    from routes.auth_routes import auth_bp
    from routes.farmer_routes import farmer_bp
    from routes.diagnosis_routes import diagnosis_bp
    from routes.weather_routes import weather_bp
    from routes.sms_routes import sms_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.admin_routes import admin_bp
    from routes.product_routes import product_bp

    for bp in (auth_bp, farmer_bp, diagnosis_bp, weather_bp, sms_bp, dashboard_bp, admin_bp, product_bp):
        app.register_blueprint(bp)

    @app.route("/")
    def index():
        return app.send_static_file("index.html")

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "service": "AgriTwin backend"})

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(413)
    def too_large(e):
        return jsonify({"error": "File too large"}), 413

    with app.app_context():
        db.create_all()

    # Background jobs (daily weather+advice SMS, weekly photo reminder).
    # Disabled by default in dev/testing; set RUN_SCHEDULER=1 to enable,
    # and always enable it in your production web process.
    if os.getenv("RUN_SCHEDULER") == "1":
        from services.scheduler import init_scheduler
        init_scheduler(app)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.getenv("PORT", 5000)))

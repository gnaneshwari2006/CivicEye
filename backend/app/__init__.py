from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from .extensions import db, jwt, migrate

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["UPLOAD_DIR"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})

    from . import models
    from .ai.detector import load_detector
    app.extensions["civic_detector"] = load_detector(app.config["YOLO_MODEL_PATH"])

    from .routes.auth import auth_bp
    from .routes.complaints import complaints_bp
    from .routes.analytics import analytics_bp
    from .routes.health import health_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(complaints_bp, url_prefix="/api/complaints")
    app.register_blueprint(analytics_bp, url_prefix="/api/analytics")
    app.register_blueprint(health_bp, url_prefix="/api")

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error="Image exceeds the configured upload limit."), 413

    with app.app_context():
        db.create_all()
    return app

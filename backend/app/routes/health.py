from flask import Blueprint, jsonify, current_app
health_bp = Blueprint("health", __name__)

@health_bp.get("/health")
def health():
    detector = current_app.extensions.get("civic_detector")
    return jsonify(status="ok", service="CivicEye API",
                   ai_available=bool(detector and detector.available),
                   ai_message=(detector.message if detector and not detector.available else "Model loaded."))

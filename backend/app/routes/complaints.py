from flask import Blueprint, request, jsonify, current_app, send_from_directory
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename
from uuid import uuid4
from datetime import datetime, timezone, timedelta
from pathlib import Path
from app.extensions import db
from app.models import Complaint, ComplaintEvent
from app.utils.security import roles_required, current_user
from app.services.civic import haversine_m, recommend_severity

complaints_bp = Blueprint("complaints", __name__)
ALLOWED = {"jpg", "jpeg", "png", "webp"}
CATEGORIES = {"pothole", "garbage", "drainage", "water_leak", "streetlight", "road_damage", "other"}
STATUSES = {"submitted", "under_review", "assigned", "in_progress", "resolved", "rejected"}
SEVERITIES = {"low", "medium", "high", "critical"}

def save_image(file):
    if not file or not file.filename:
        return None, None
    filename = secure_filename(file.filename)
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED:
        return None, "Only JPG, PNG and WEBP images are accepted."
    stored = f"{uuid4().hex}.jpg"
    target = current_app.config["UPLOAD_DIR"] / stored
    try:
        image = Image.open(file.stream)
        image.verify()
        file.stream.seek(0)
        image = Image.open(file.stream)
        image.load()
        if image.width > 6000 or image.height > 6000:
            return None, "Image dimensions must not exceed 6000 × 6000 pixels."
        image.convert("RGB").save(target, format="JPEG", quality=92)
    except (UnidentifiedImageError, OSError, ValueError):
        return None, "The uploaded file is not a valid image."
    return stored, None

@complaints_bp.post("")
@roles_required("citizen", "admin")
def create_complaint():
    user = current_user()
    title = (request.form.get("title") or "").strip()
    description = (request.form.get("description") or "").strip()
    category = (request.form.get("category") or "other").strip().lower()
    try:
        lat, lon = float(request.form.get("latitude")), float(request.form.get("longitude"))
    except (TypeError, ValueError):
        return jsonify(error="Valid latitude and longitude are required."), 400
    if not title or not description or category not in CATEGORIES:
        return jsonify(error="Title, description and a supported category are required."), 400
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify(error="Coordinates are outside valid ranges."), 400

    image_name, image_error = save_image(request.files.get("image"))
    if image_error:
        return jsonify(error=image_error), 400

    ai_result = {"available": False, "message": "No image supplied.", "detections": []}
    if image_name:
        detector = current_app.extensions.get("civic_detector")
        ai_result = detector.predict(current_app.config["UPLOAD_DIR"] / image_name) if detector else ai_result

    detections = ai_result.get("detections", [])
    recommended = recommend_severity(detections) if ai_result.get("available") else None

    radius = current_app.config["DUPLICATE_RADIUS_METERS"]
    since = datetime.now(timezone.utc) - timedelta(days=30)
    candidates = Complaint.query.filter(
        Complaint.category == category,
        Complaint.created_at >= since
    ).order_by(Complaint.created_at.desc()).limit(300).all()
    duplicate = next((c for c in candidates if haversine_m(lat, lon, c.latitude, c.longitude) <= radius), None)

    complaint = Complaint(
        complaint_code=f"CE-{datetime.now(timezone.utc):%y%m%d}-{uuid4().hex[:6].upper()}",
        title=title, description=description, category=category,
        latitude=lat, longitude=lon, image_path=image_name, ai_result=ai_result,
        ai_recommended_severity=recommended,
        duplicate_of_id=duplicate.id if duplicate else None,
        reporter_id=user.id
    )
    db.session.add(complaint)
    db.session.flush()
    event_note = "Complaint submitted."
    if duplicate:
        event_note += f" Potential nearby duplicate of {duplicate.complaint_code}; manual review required."
    db.session.add(ComplaintEvent(complaint_id=complaint.id, actor_id=user.id, event_type="submitted", note=event_note))
    db.session.commit()
    return jsonify(complaint=complaint.public(include_history=True),
                   potential_duplicate=duplicate.complaint_code if duplicate else None), 201

@complaints_bp.get("")
@roles_required("citizen", "admin")
def list_complaints():
    user = current_user()
    query = Complaint.query
    if user.role != "admin":
        query = query.filter_by(reporter_id=user.id)
    status = request.args.get("status")
    category = request.args.get("category")
    if status in STATUSES:
        query = query.filter_by(status=status)
    if category in CATEGORIES:
        query = query.filter_by(category=category)
    items = query.order_by(Complaint.created_at.desc()).limit(300).all()
    return jsonify(complaints=[c.public() for c in items])

@complaints_bp.get("/<int:complaint_id>")
@roles_required("citizen", "admin")
def get_complaint(complaint_id):
    user = current_user()
    complaint = Complaint.query.get_or_404(complaint_id)
    if user.role != "admin" and complaint.reporter_id != user.id:
        return jsonify(error="Complaint not found."), 404
    return jsonify(complaint=complaint.public(include_history=True))

@complaints_bp.patch("/<int:complaint_id>/manage")
@roles_required("admin")
def manage_complaint(complaint_id):
    data = request.get_json(silent=True) or {}
    complaint = Complaint.query.get_or_404(complaint_id)
    if "status" in data:
        if data["status"] not in STATUSES:
            return jsonify(error="Unsupported complaint status."), 400
        complaint.status = data["status"]
    if "severity" in data:
        if data["severity"] not in SEVERITIES:
            return jsonify(error="Unsupported priority level."), 400
        complaint.severity = data["severity"]
    if "department" in data:
        complaint.department = (data.get("department") or "").strip()[:100] or None
    if "assigned_to" in data:
        complaint.assigned_to = (data.get("assigned_to") or "").strip()[:120] or None
    note = (data.get("note") or "").strip()[:500]
    if not note:
        note = "Administrative update: " + ", ".join([
            f"status={complaint.status}", f"priority={complaint.severity}",
            f"department={complaint.department or 'unassigned'}",
            f"officer={complaint.assigned_to or 'unassigned'}"
        ])
    db.session.add(ComplaintEvent(complaint_id=complaint.id, actor_id=current_user().id,
                                  event_type=complaint.status, note=note))
    db.session.commit()
    return jsonify(complaint=complaint.public(include_history=True))

@complaints_bp.get("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(current_app.config["UPLOAD_DIR"], filename)

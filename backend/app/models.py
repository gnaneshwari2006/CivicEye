from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db

def utcnow():
    return datetime.now(timezone.utc)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="citizen")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    complaints = db.relationship("Complaint", back_populates="reporter", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def public(self):
        return {"id": self.id, "name": self.name, "email": self.email, "role": self.role}

class Complaint(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    complaint_code = db.Column(db.String(32), unique=True, nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    severity = db.Column(db.String(20), nullable=False, default="medium")
    status = db.Column(db.String(30), nullable=False, default="submitted", index=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    image_path = db.Column(db.String(500))
    ai_result = db.Column(db.JSON)
    ai_recommended_severity = db.Column(db.String(20))
    duplicate_of_id = db.Column(db.Integer, db.ForeignKey("complaint.id"))
    department = db.Column(db.String(100))
    assigned_to = db.Column(db.String(120))
    reporter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    reporter = db.relationship("User", back_populates="complaints")
    duplicate_of = db.relationship("Complaint", remote_side=[id], foreign_keys=[duplicate_of_id])
    events = db.relationship("ComplaintEvent", back_populates="complaint", cascade="all, delete-orphan", order_by="ComplaintEvent.created_at")

    def public(self, include_history=False):
        data = {
            "id": self.id, "complaint_code": self.complaint_code, "title": self.title,
            "description": self.description, "category": self.category, "severity": self.severity,
            "status": self.status, "latitude": self.latitude, "longitude": self.longitude,
            "image_url": f"/api/complaints/uploads/{self.image_path}" if self.image_path else None,
            "ai_result": self.ai_result, "ai_recommended_severity": self.ai_recommended_severity,
            "duplicate_of_id": self.duplicate_of_id,
            "department": self.department, "assigned_to": self.assigned_to,
            "reporter": self.reporter.name if self.reporter else None,
            "created_at": self.created_at.isoformat(), "updated_at": self.updated_at.isoformat()
        }
        if include_history:
            data["history"] = [e.public() for e in self.events]
        return data

class ComplaintEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey("complaint.id"), nullable=False)
    actor_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    note = db.Column(db.String(500))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    complaint = db.relationship("Complaint", back_populates="events")

    def public(self):
        return {"event_type": self.event_type, "note": self.note, "created_at": self.created_at.isoformat()}

from flask import Blueprint, jsonify
from sqlalchemy import func
from app.extensions import db
from app.models import Complaint
from app.utils.security import roles_required

analytics_bp = Blueprint("analytics", __name__)

@analytics_bp.get("/summary")
@roles_required("admin")
def summary():
    total = Complaint.query.count()
    statuses = db.session.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()
    categories = db.session.query(Complaint.category, func.count(Complaint.id)).group_by(Complaint.category).all()
    severities = db.session.query(Complaint.severity, func.count(Complaint.id)).group_by(Complaint.severity).all()
    return jsonify(
        total=total,
        resolved=Complaint.query.filter_by(status="resolved").count(),
        pending=Complaint.query.filter(Complaint.status.in_(["submitted", "under_review", "assigned", "in_progress"])).count(),
        potential_duplicates=Complaint.query.filter(Complaint.duplicate_of_id.isnot(None)).count(),
        by_status={k:v for k,v in statuses},
        by_category={k:v for k,v in categories},
        by_severity={k:v for k,v in severities}
    )

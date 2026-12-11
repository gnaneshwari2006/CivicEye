from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required
from app.extensions import db
from app.models import User
from app.utils.security import current_user

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not name or len(name) > 120 or "@" not in email or len(email) > 255 or len(password) < 10:
        return jsonify(error="Provide a name, valid email and password of at least 10 characters."), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="An account with this email already exists."), 409
    user = User(name=name, email=email, role="citizen")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify(user=user.public()), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify(error="Invalid email or password."), 401
    return jsonify(access_token=create_access_token(identity=str(user.id)), user=user.public())

@auth_bp.get("/me")
@jwt_required()
def me():
    user = current_user()
    if not user:
        return jsonify(error="User account not found."), 404
    return jsonify(user=user.public())

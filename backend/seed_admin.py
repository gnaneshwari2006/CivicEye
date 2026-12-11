from app import create_app
from app.extensions import db
from app.models import User
import os

app = create_app()
with app.app_context():
    email = os.getenv("ADMIN_EMAIL", "admin@civiceye.local").lower()
    password = os.getenv("ADMIN_PASSWORD", "ChangeThisAdminPassword123!")
    if len(password) < 12:
        raise SystemExit("ADMIN_PASSWORD must be at least 12 characters.")
    user = User.query.filter_by(email=email).first()
    if user:
        user.role = "admin"
        user.set_password(password)
    else:
        user = User(name="CivicEye Administrator", email=email, role="admin")
        user.set_password(password)
        db.session.add(user)
    db.session.commit()
    print(f"Administrator account ready: {email}")

"""Add columns introduced in CivicEye Complete without deleting existing complaint data.

Run from backend:
    python migrate_existing_db.py
"""
from app import create_app
from sqlalchemy import inspect, text

app = create_app()
with app.app_context():
    engine = app.extensions["sqlalchemy"].engine
    inspector = inspect(engine)
    if "complaint" not in inspector.get_table_names():
        print("No existing complaint table; current schema will be created by the app.")
    else:
        columns = {c["name"] for c in inspector.get_columns("complaint")}
        additions = {
            "ai_recommended_severity": "VARCHAR(20)",
            "duplicate_of_id": "INTEGER"
        }
        with engine.begin() as conn:
            for name, sql_type in additions.items():
                if name not in columns:
                    conn.execute(text(f"ALTER TABLE complaint ADD COLUMN {name} {sql_type}"))
                    print(f"Added complaint.{name}")
                else:
                    print(f"Already present: complaint.{name}")
    print("Schema compatibility check complete. Back up your database before upgrades.")

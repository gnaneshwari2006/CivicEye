# CivicEye Architecture

React browser client -> Flask REST API -> PostgreSQL/SQLite
                                  -> image storage
                                  -> YOLOv8 inference service (optional until weights configured)

## Trust boundaries
- JWT identifies a user; server enforces citizen/admin role.
- Citizens can list and view only their own complaints.
- Admins can list, view, assign and update all complaints.
- Uploaded image is validated and re-encoded with Pillow.
- YOLO output is stored as a suggestion; it does not autonomously reject a complaint.
- Duplicate detection is a proximity heuristic (same category and within configured radius), not proof of duplicate.
- Severity recommendation currently uses a transparent bounding-box-area heuristic, not a trained severity classifier.

## Data entities
User, Complaint, ComplaintEvent.
Complaint stores location, category, image, AI detections, suggested severity, duplicate reference, assignment and status.
ComplaintEvent stores timestamped administrative/status history.

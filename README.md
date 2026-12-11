# CivicEye — Complete Project

AI-powered geospatial public grievance and civic issue management platform.

## Included
- React + Vite citizen and administrator portals
- Flask REST API with JWT authentication and role-based access
- SQLite development mode and PostgreSQL configuration
- Complaint submission, image upload, assignment, priority, status and audit history
- YOLOv8 six-class training/evaluation/inference scripts plus Google Colab notebook and dataset validator
- Explicit AI-unavailable state until trained civic-specific weights are configured; citizen UI does not expose local filesystem paths
- Duplicate-report flagging using category + geographic proximity
- Rule-based severity recommendation (clearly distinguished from AI model output)
- Leaflet/OpenStreetMap complaint map and admin analytics
- Basic API tests and setup/deployment guidance

## Six target classes
Class IDs must remain consistent:
0 pothole
1 garbage
2 road_damage
3 drainage
4 water_leak
5 damaged_streetlight

The model is an object detector. Each training image needs YOLO bounding-box labels.

## Requirements
- Windows 10/11
- Python 3.10–3.12 (Python 3.11 recommended)
- Node.js 20+
- PostgreSQL 15+ for production; SQLite works for local development

## A. Start the backend (Anaconda Prompt)
```powershell
cd CivicEye_Complete\backend
conda create -n civiceye python=3.11 -y
conda activate civiceye
pip install -r requirements.txt
copy .env.example .env
python seed_admin.py
python run.py
```
API: http://127.0.0.1:5000/api/health

The default `.env.example` uses SQLite for easy first run. Change `SECRET_KEY` and `ADMIN_PASSWORD` immediately. Never deploy with example credentials.

## B. Start the frontend (second terminal)
```powershell
cd CivicEye_Complete\frontend
npm install
copy .env.example .env
npm run dev
```
Frontend: http://localhost:5173

## Existing CivicEye database upgrade
If you are replacing an earlier CivicEye version, back up `backend/civiceye_dev.db` and the `uploads/` folder first. After installing requirements and copying your old `.env`, run `python migrate_existing_db.py` from `backend/` before launching the updated app. This adds the new complaint columns without intentionally deleting existing complaint rows. Verify the backup and test the data before relying on it.

## C. PostgreSQL configuration
Create a database and user, then set in `backend/.env`:
```env
DATABASE_URL=postgresql+psycopg://civiceye_user:YOUR_PASSWORD@localhost:5432/civiceye_db
```
Restart Flask. For an existing SQLite demo database, data is not automatically migrated to PostgreSQL. Use a fresh database or perform a deliberate migration.

## D. Train the custom YOLOv8 model
1. The ZIP does not contain third-party images or a trained model. Obtain images with reuse-compatible licenses; see `ml_models/civic_detection/dataset/README.md` and `ml_models/civic_detection/dataset/sources.csv`.
   For the laptop in this setup, use `ml_models/civic_detection/CivicEye_YOLOv8_Training.ipynb` in Google Colab rather than CPU training.
2. Annotate bounding boxes in a tool such as CVAT or Roboflow.
3. Export in YOLO detection format.
4. Merge datasets only after mapping labels to the six CivicEye class IDs.
5. Split by source/location/video sequence to reduce leakage; keep train/val/test separate.
6. Copy the exported folders into `ml_models/civic_detection/dataset/` following `dataset/README.md`.
7. Install training dependencies:
```powershell
cd CivicEye_Complete
pip install -r ml_models/civic_detection/requirements-train.txt
```
8. Train:
```powershell
cd ml_models/civic_detection
python train.py --data dataset/data.yaml --model yolov8n.pt --epochs 100 --imgsz 640 --batch 8
```
9. Evaluate:
```powershell
python evaluate.py --weights runs/civiceye_yolov8n/weights/best.pt --data dataset/data.yaml
```
10. Evaluate on the held-out test split and review per-class results.
11. Copy the evaluated `best.pt` to `backend/models/best.pt`.
12. Set `YOLO_MODEL_PATH=models/best.pt` in `backend/.env`.
13. Install Ultralytics in the backend environment and restart Flask:
```powershell
pip install ultralytics
```

If no trained weights exist, CivicEye explicitly returns `available: false`. It does not fabricate detections. The generic COCO `yolov8n.pt` is not a substitute for a civic-specific six-class model.

## E. Dataset quality and evaluation
- Suggested initial target: 500–800 annotated object instances per class, then expand based on error analysis. This is a planning target, not a guarantee of performance.
- Include hard negatives (normal roads, empty drains, intact streetlights, clean streets).
- Avoid near-duplicate images across train/validation/test.
- Track precision, recall, mAP50 and mAP50-95 per class.
- Review confusion matrix and false positives manually.
- Do not claim a performance number until evaluation on a held-out test set is complete.

## F. Demo accounts
The admin account is created from `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env` by `python seed_admin.py`. Citizen accounts are created through registration. Change all demo credentials before public deployment.

## G. API endpoints
- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/complaints`
- `GET /api/complaints`
- `GET /api/complaints/<id>`
- `PATCH /api/complaints/<id>/manage` (admin)
- `GET /api/analytics/summary` (admin)
- `GET /api/complaints/uploads/<filename>` (uploaded image)

## Security and production checklist
- Strong secrets, HTTPS, exact CORS origins, secure database credentials
- Rate limiting and email verification
- Private object storage instead of local uploads
- Malware scanning and stricter image-size/dimension limits
- PostgreSQL backups and schema migrations (Flask-Migrate)
- Audit logs and retention policy
- Production WSGI server (Gunicorn on Linux; Waitress on Windows)
- Model card, dataset license records, held-out evaluation report
- Review all AI outputs; AI suggestions must not automatically reject complaints or determine access to public services

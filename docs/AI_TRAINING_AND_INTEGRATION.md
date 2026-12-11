# CivicEye AI training and integration checklist

## What is included
- Fixed six-class YAML class map.
- YOLO dataset folder layout and source-license tracking CSV.
- Dataset structure/label validator.
- Local training/evaluation/inference scripts.
- Google Colab notebook for upload → validation → training → held-out test evaluation → `best.pt` download.
- Backend model destination: `backend/models/best.pt`.

## What is not included
- No third-party image dataset is redistributed in this ZIP.
- No trained `best.pt` weights are included. A real six-class model must be trained from licensed, annotated data.
- No accuracy or mAP values are claimed.

## After Colab training
1. Review test metrics, confusion matrix, and per-class sample predictions.
2. Copy `best.pt` into `backend/models/best.pt`.
3. In `backend/.env`, set `YOLO_MODEL_PATH=models/best.pt`.
4. Ensure `ultralytics` is installed in the backend's active Conda environment.
5. Stop and restart Flask so the model is loaded at application startup.
6. Submit test images for each class and inspect the results. Keep human review in the complaint workflow.

AI predictions are assistive only. They must not automatically reject a citizen report or determine access to public services.

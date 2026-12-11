# CivicEye YOLOv8 training package

## Local CPU/GPU training
Install `pip install -r requirements-train.txt`, then from this folder run:
```bash
python validate_dataset.py --data dataset/data.yaml
python train.py --data dataset/data.yaml --model yolov8n.pt --epochs 100 --imgsz 640 --batch 4
python evaluate.py --weights runs/civiceye_yolov8n/weights/best.pt --data dataset/data.yaml
```
CPU training is supported but can be slow. For this laptop, use the Colab notebook below.

## Google Colab
Upload `CivicEye_YOLOv8_Training.ipynb` to Google Colab, select Runtime > Change runtime type > T4 GPU (if available), run the cells in order, and upload a ZIP containing `dataset/data.yaml`, `dataset/images/...`, and `dataset/labels/...`. The notebook validates, trains, evaluates and downloads `best.pt`.

## Install weights into the app
Copy the evaluated `best.pt` to `backend/models/best.pt` and set in `backend/.env`:
```env
YOLO_MODEL_PATH=models/best.pt
```
Restart Flask. The backend should then load the six-class model. Keep the dataset version and evaluation results with your project. Never use a generic COCO model as if it were the CivicEye model.

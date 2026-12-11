from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class CivicIssueDetector:
    def __init__(self, model=None, message=None):
        self.model = model
        self.message = message

    @property
    def available(self):
        return self.model is not None

    def predict(self, image_path):
        if not self.available:
            return {"available": False, "message": self.message or "Trained CivicEye weights are not configured.", "detections": []}
        try:
            results = self.model.predict(str(image_path), verbose=False, conf=0.25)
            detections = []
            for result in results:
                names = result.names
                for box in result.boxes:
                    cls_id = int(box.cls.item())
                    detections.append({
                        "class_id": cls_id,
                        "class_name": str(names.get(cls_id, cls_id)),
                        "confidence": round(float(box.conf.item()), 4),
                        "xyxy": [round(float(v), 2) for v in box.xyxy[0].tolist()]
                    })
            return {"available": True, "message": "Inference completed.", "detections": detections}
        except Exception as exc:
            return {"available": False, "message": f"Inference failed: {type(exc).__name__}", "detections": []}

def load_detector(model_path):
    if not model_path:
        return CivicIssueDetector(message="YOLO_MODEL_PATH is not configured.")
    path = Path(model_path)
    if not path.is_absolute():
        path = (Path(__file__).resolve().parents[2] / path).resolve()
    if not path.exists():
        logger.warning("CivicEye model weights are missing at configured path: %s", path)
        return CivicIssueDetector(message="AI analysis is temporarily unavailable. Your report has been recorded successfully.")
    try:
        from ultralytics import YOLO
        return CivicIssueDetector(model=YOLO(str(path)))
    except ImportError:
        return CivicIssueDetector(message="Ultralytics is not installed in the backend environment.")
    except Exception as exc:
        logger.exception("Could not load CivicEye YOLO model (%s)", type(exc).__name__)
        return CivicIssueDetector(message="AI analysis is temporarily unavailable. Your report has been recorded successfully.")

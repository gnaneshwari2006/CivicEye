import argparse
from pathlib import Path
from ultralytics import YOLO

def main():
    parser = argparse.ArgumentParser(description="Train CivicEye's six-class YOLOv8 detector.")
    parser.add_argument("--data", default="dataset/data.yaml")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", default=None, help="0 for CUDA GPU, cpu for CPU, omit for auto")
    parser.add_argument("--patience", type=int, default=20)
    args = parser.parse_args()

    data_path = Path(args.data)
    if not data_path.exists():
        raise SystemExit(f"Dataset YAML not found: {data_path}. See dataset/README.md.")

    model = YOLO(args.model)
    train_args = dict(
        data=str(data_path), epochs=args.epochs, imgsz=args.imgsz,
        batch=args.batch, patience=args.patience, project="runs",
        name="civiceye_yolov8n", plots=True, seed=42, workers=2,
        pretrained=True, verbose=True
    )
    if args.device:
        train_args["device"] = args.device
    model.train(**train_args)
    print("\nTraining finished. Inspect runs/civiceye_yolov8n/weights/best.pt")
    print("Do not deploy until evaluation on a held-out test set is reviewed.")

if __name__ == "__main__":
    main()

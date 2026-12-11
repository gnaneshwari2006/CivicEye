import argparse
from ultralytics import YOLO

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--weights", required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--conf", type=float, default=0.25)
    p.add_argument("--imgsz", type=int, default=640)
    a = p.parse_args()
    model = YOLO(a.weights)
    model.predict(source=a.source, conf=a.conf, imgsz=a.imgsz, save=True, save_txt=True,
                  project="runs", name="civiceye_predictions")

if __name__ == "__main__":
    main()

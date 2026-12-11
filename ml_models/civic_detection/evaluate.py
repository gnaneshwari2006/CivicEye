import argparse
from ultralytics import YOLO

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--weights", required=True)
    p.add_argument("--data", default="dataset/data.yaml")
    p.add_argument("--split", default="test", choices=["val", "test"])
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--device", default=None)
    a = p.parse_args()
    model = YOLO(a.weights)
    kwargs = dict(data=a.data, split=a.split, imgsz=a.imgsz, plots=True, verbose=True)
    if a.device:
        kwargs["device"] = a.device
    metrics = model.val(**kwargs)
    print("mAP50:", float(metrics.box.map50))
    print("mAP50-95:", float(metrics.box.map))
    print("Per-class mAP50:", metrics.box.maps.tolist())

if __name__ == "__main__":
    main()

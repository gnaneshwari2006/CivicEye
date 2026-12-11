"""Validate CivicEye YOLO detection dataset layout and labels."""
from pathlib import Path
import argparse
import sys
import yaml

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
EXPECTED = ["pothole", "garbage", "road_damage", "drainage", "water_leak", "damaged_streetlight"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="dataset/data.yaml")
    args = ap.parse_args()
    yaml_path = Path(args.data).resolve()
    if not yaml_path.exists():
        sys.exit(f"Missing dataset YAML: {yaml_path}")
    cfg = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    names = cfg.get("names", [])
    if isinstance(names, dict):
        names = [names[k] for k in sorted(names, key=lambda x: int(x))]
    if names != EXPECTED:
        print("ERROR: class names/order must be exactly:", EXPECTED)
        print("Found:", names)
        sys.exit(2)
    base = Path(cfg.get("path", yaml_path.parent))
    if not base.is_absolute():
        base = (yaml_path.parent / base).resolve()
    errors, total_images, counts = [], 0, [0] * 6
    for split in ("train", "val", "test"):
        image_dir, label_dir = base / "images" / split, base / "labels" / split
        if not image_dir.is_dir() or not label_dir.is_dir():
            errors.append(f"{split}: missing images/{split} or labels/{split}")
            continue
        images = [x for x in image_dir.rglob("*") if x.suffix.lower() in IMAGE_EXTS]
        if not images:
            errors.append(f"{split}: no images found")
        total_images += len(images)
        for image in images:
            label = label_dir / (image.stem + ".txt")
            if not label.exists():
                errors.append(f"Missing label file: {label}")
                continue
            for line_no, line in enumerate(label.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip():
                    continue
                parts = line.split()
                if len(parts) != 5:
                    errors.append(f"{label}:{line_no}: expected 5 values")
                    continue
                try:
                    cls, x, y, w, h = int(parts[0]), *map(float, parts[1:])
                except ValueError:
                    errors.append(f"{label}:{line_no}: non-numeric label")
                    continue
                if cls < 0 or cls > 5 or any(v < 0 or v > 1 for v in (x, y, w, h)) or w <= 0 or h <= 0:
                    errors.append(f"{label}:{line_no}: class must be 0..5; normalized box values 0..1; width/height > 0")
                else:
                    counts[cls] += 1
    print(f"Images checked: {total_images}")
    print("Object instances by class:")
    for name, count in zip(EXPECTED, counts): print(f"  {name}: {count}")
    if errors:
        print(f"\nFound {len(errors)} issue(s):")
        for e in errors[:100]: print(" -", e)
        if len(errors) > 100: print(f" ... and {len(errors)-100} more")
        sys.exit(1)
    if total_images == 0: sys.exit("No images found.")
    print("\nDataset structure and labels look valid. This does not guarantee annotation quality.")

if __name__ == "__main__": main()

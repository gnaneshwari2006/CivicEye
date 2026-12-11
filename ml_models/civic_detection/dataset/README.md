# CivicEye six-class detection dataset

This project ships with the folder structure and class map, **not image data or trained weights**. You must obtain images you are allowed to use and annotate them before training.

## Fixed class IDs (do not reorder)
| ID | Class |
|---:|---|
| 0 | pothole |
| 1 | garbage |
| 2 | road_damage |
| 3 | drainage |
| 4 | water_leak |
| 5 | damaged_streetlight |

## Required structure
```text
dataset/
  data.yaml
  images/{train,val,test}/
  labels/{train,val,test}/
```
Each image needs a same-stem `.txt` file in its matching labels split. A valid empty label file is allowed for a deliberate negative/background image.

## YOLO detection annotation format
One object per line: `class_id x_center y_center width height`. Coordinates must be normalized from 0 to 1. Class IDs are integers 0 through 5. Use bounding boxes, not segmentation polygons.

## Data sourcing and licensing
- Start with public road/civic-infrastructure datasets from Roboflow Universe, Kaggle or research repositories.
- Check the exact dataset version's license, attribution, commercial-use terms and redistribution restrictions before downloading or combining it.
- Keep a `sources.csv` record with dataset name, URL, version, license, download date and classes used. Do not redistribute datasets whose terms prohibit it.
- Dataset labels will differ. Map each source label to the six CivicEye classes; do not assume similarly named labels are equivalent. For example, standing water is not automatically a water leak.
- For missing categories, collect permitted images and annotate them with CVAT or Roboflow. Obtain consent/permission where required and avoid personal data in images.

## Quality and split guidance
- Split by location, camera, capture session or video sequence to reduce leakage; don't randomly scatter near-identical video frames across splits.
- Ensure every target class appears in train and validation. Keep test data untouched until final evaluation.
- Include hard negatives: normal roads, clean streets, intact drains and functioning streetlights.
- Inspect boxes manually; boxes should tightly cover the visible object and not include unrelated objects.
- Suggested initial planning target: 500–800 labelled instances per class, then expand based on per-class errors. This is a planning target, not a performance guarantee.

Run `python validate_dataset.py --data dataset/data.yaml` before training. It checks file structure and label syntax, not whether the labels are visually correct.

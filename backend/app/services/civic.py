import math

def haversine_m(lat1, lon1, lat2, lon2):
    radius = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2-lat1)
    dl = math.radians(lon2-lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * radius * math.asin(math.sqrt(a))

def recommend_severity(detections):
    # Transparent heuristic, not a learned severity model.
    if not detections:
        return "medium"
    best = 0.0
    for item in detections:
        x1, y1, x2, y2 = item.get("xyxy", [0,0,0,0])
        area = max(0, x2-x1) * max(0, y2-y1)
        best = max(best, area)
    if best > 180000:
        return "high"
    if best > 50000:
        return "medium"
    return "low"

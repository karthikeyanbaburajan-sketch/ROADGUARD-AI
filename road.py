"""Road geometry: synthetic ghat road builder, CSV GPS loader, curve-radius estimation."""
import csv
import math


def build_road(segs, step=5.0):
    """segs: ('S', length_m) or ('C', radius_m, signed_angle_deg). Returns [(x, y)] every `step` m."""
    x = y = h = 0.0
    pts = [(x, y)]
    for seg in segs:
        if seg[0] == "S":
            n = max(1, round(seg[1] / step))
            for _ in range(n):
                x += step * math.cos(h); y += step * math.sin(h); pts.append((x, y))
        else:
            R, ang = seg[1], math.radians(seg[2])
            n = max(1, round(abs(ang) * R / step))
            dh = ang / n
            chord = 2 * R * math.sin(abs(dh) / 2)
            for _ in range(n):
                h += dh / 2
                x += chord * math.cos(h); y += chord * math.sin(h)
                h += dh / 2
                pts.append((x, y))
    return pts


# Synthetic ghat-style stretch (NOT a real surveyed road): hairpins R=15-18 m, bends R=60-120 m.
GHAT = [("S", 200), ("C", 120, 40), ("S", 150), ("C", 18, 170), ("S", 100), ("C", 60, -60),
        ("S", 80), ("C", 15, -160), ("S", 200), ("C", 200, 25), ("S", 120), ("C", 25, 120),
        ("S", 150), ("C", 40, -90), ("S", 250)]


def load_csv(path, step=5.0):
    """CSV with lat,lon columns -> local metres, resampled every `step` m."""
    rows = [(float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(path))]
    lat0, lon0 = rows[0]
    kx = 111320 * math.cos(math.radians(lat0))
    raw = [((lo - lon0) * kx, (la - lat0) * 110540) for la, lo in rows]
    out, acc = [raw[0]], 0.0
    for a, b in zip(raw, raw[1:]):
        d = math.dist(a, b)
        while acc + d >= step and d > 0:
            f = (step - acc) / d
            a = (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
            out.append(a); d = math.dist(a, b); acc = 0.0
        acc += d
    return out


def circum_radius(p1, p2, p3):
    a, b, c = math.dist(p2, p3), math.dist(p1, p3), math.dist(p1, p2)
    area2 = abs((p2[0] - p1[0]) * (p3[1] - p1[1]) - (p3[0] - p1[0]) * (p2[1] - p1[1]))
    return 1000.0 if area2 < 1e-9 else min(1000.0, a * b * c / (2 * area2))


def radii(pts, k=4):
    """Curve radius at each point from 3 points k samples apart (k*step metres), median-smoothed."""
    n = len(pts)
    raw = [circum_radius(pts[max(0, i - k)], pts[i], pts[min(n - 1, i + k)]) for i in range(n)]
    return [sorted(raw[max(0, i - 1):i + 2])[len(raw[max(0, i - 1):i + 2]) // 2] for i in range(n)]

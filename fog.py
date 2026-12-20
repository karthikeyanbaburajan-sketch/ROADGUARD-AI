"""Very simple fog-level estimate from image contrast (single frame, grayscale 0..1).
Fog model: I = J*t + A*(1-t) => RMS contrast scales by t. We assume a clear-road reference contrast.
THRESHOLDS AND REFERENCE ARE UNCALIBRATED ASSUMPTIONS: needs real fog data before any real use."""
import math
import random

REF_CONTRAST = 0.25
LEVELS = [(0.70, "clear", None), (0.40, "light fog", 100.0), (0.20, "moderate fog", 50.0), (0.0, "dense fog", 25.0)]


def rms_contrast(img):
    px = [p for row in img for p in row]
    m = sum(px) / len(px)
    return math.sqrt(sum((p - m) ** 2 for p in px) / len(px))


def fog_level(img):
    t = min(1.0, rms_contrast(img) / REF_CONTRAST)
    for thr, name, vis in LEVELS:
        if t >= thr:
            return name, vis, t


def synthetic_scene(seed, n=64):
    r = random.Random(seed)
    img = [[0.5] * n for _ in range(n)]
    for _ in range(25):
        x, y, w, h, v = r.randrange(n), r.randrange(n), r.randint(6, 20), r.randint(6, 20), r.uniform(0.05, 0.95)
        for j in range(y, min(n, y + h)):
            for i in range(x, min(n, x + w)):
                img[j][i] = v
    c = rms_contrast(img)
    k = REF_CONTRAST / c            # normalise so clear scenes match the reference contrast
    return [[min(1, max(0, 0.5 + (p - 0.5) * k)) for p in row] for row in img]


def add_fog(img, t, A=0.9):
    return [[p * t + A * (1 - t) for p in row] for row in img]

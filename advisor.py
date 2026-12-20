"""Safe-speed physics. All friction values are ASSUMPTIONS (conservative two-wheeler values), not measured."""
import math

G = 9.81
COND = {"dry": dict(mu_lat=0.40, mu_brake=0.60), "wet": dict(mu_lat=0.25, mu_brake=0.35)}
REACTION_S = 1.5
COMFORT_DECEL = 2.0          # m/s^2, how early we tell the rider to start slowing
HAZARD_CAP_KMH = 25.0
KMH = 3.6


def curve_speed(R, mu_lat):
    """Max speed so lateral grip is enough: v = sqrt(mu * g * R)  (m/s)."""
    return math.sqrt(mu_lat * G * R)


def visibility_speed(d, mu_brake, t_r=REACTION_S):
    """Max speed so reaction + braking distance fits the visible distance d:
    v*t_r + v^2/(2*mu*g) <= d   (m/s)."""
    a = mu_brake * G
    return a * (-t_r + math.sqrt(t_r ** 2 + 2 * d / a))


def sight_distance(R):
    """Assumption: tight bends (R<40 m) are blind beyond ~2R."""
    return 2 * R if R < 40 else math.inf


def raw_profile(radii, limit_kmh, cond="dry", vis_m=None):
    c = COND[cond]
    out = []
    for R in radii:
        d = min(vis_m if vis_m else math.inf, sight_distance(R))
        v = min(limit_kmh / KMH, curve_speed(R, c["mu_lat"]))
        if d != math.inf:
            v = min(v, visibility_speed(d, c["mu_brake"]))
        out.append(v * KMH)
    return out


def advised_profile(radii, limit_kmh, cond="dry", vis_m=None, hazards=(), step=5.0, decel=COMFORT_DECEL):
    """Per-point advised speed (km/h). Backward pass makes it brake-feasible: the rider is told to
    slow early enough to reach the next restriction at comfortable deceleration."""
    v = raw_profile(radii, limit_kmh, cond, vis_m)
    for h in hazards:                       # h = distance along road (m)
        for i in range(len(v)):
            if abs(i * step - h) <= 10:
                v[i] = min(v[i], HAZARD_CAP_KMH)
    for i in range(len(v) - 2, -1, -1):
        v[i] = min(v[i], math.sqrt((v[i + 1] / KMH) ** 2 + 2 * decel * step) * KMH)
    return v


def events(raw, radii, limit_kmh, step=5.0, margin=10.0):
    """Contiguous regions where the raw safe speed is more than `margin` km/h below the limit."""
    ev, i = [], 0
    while i < len(raw):
        if raw[i] < limit_kmh - margin:
            j = i
            while j + 1 < len(raw) and raw[j + 1] < limit_kmh - margin:
                j += 1
            k = min(range(i, j + 1), key=lambda q: raw[q])
            ev.append(dict(s=i * step, s_min=k * step, v=raw[k], R=radii[k]))
            i = j + 1
        else:
            i += 1
    return ev

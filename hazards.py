"""Crowd-sourced hazard memory. A hazard becomes active only after >=2 independent reports
within 20 m (reduces false reports from a single phone)."""
import time

SPIKE_G, MIN_SPEED, CONFIRM_N, RADIUS_M, TTL_S = 2.0, 15.0, 2, 20.0, 7 * 86400


def is_pothole_spike(peak_g, speed_kmh, speed_drop_pct):
    """Phone-side test: sharp vertical spike while riding that does NOT slow the bike (else it may be a crash)."""
    return peak_g >= SPIKE_G and speed_kmh >= MIN_SPEED and speed_drop_pct < 30


class HazardMap:
    def __init__(self):
        self.reports = []   # (s_m, device_id, ts)

    def report(self, s_m, device_id, ts=None):
        self.reports.append((s_m, device_id, ts if ts is not None else time.time()))

    def active(self, now=None):
        now = now if now is not None else time.time()
        live = [r for r in self.reports if now - r[2] <= TTL_S]
        out = []
        for s, dev, _ in live:
            near = {d for s2, d, _ in live if abs(s2 - s) <= RADIUS_M}
            if len(near) >= CONFIRM_N and not any(abs(s - o) <= RADIUS_M for o in out):
                out.append(s)
        return out

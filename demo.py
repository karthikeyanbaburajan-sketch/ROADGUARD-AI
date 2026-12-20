"""python demo.py [--cond dry|wet] [--vis METRES] [--csv trace.csv] [--limit 60]"""
import argparse
from advisor import advised_profile, events, raw_profile, COMFORT_DECEL
from road import GHAT, build_road, load_csv, radii

ap = argparse.ArgumentParser()
ap.add_argument("--cond", default="dry", choices=["dry", "wet"])
ap.add_argument("--vis", type=float, default=None, help="visibility in metres (fog)")
ap.add_argument("--limit", type=float, default=60)
ap.add_argument("--csv")
a = ap.parse_args()

pts = load_csv(a.csv) if a.csv else build_road(GHAT)
R = radii(pts)
raw = raw_profile(R, a.limit, a.cond, a.vis)
adv = advised_profile(R, a.limit, a.cond, a.vis)
print(f"Road length {len(pts) * 5} m | condition={a.cond} | visibility={a.vis or 'clear'} | sign limit={a.limit:.0f} km/h\n")
for e in events(raw, R, a.limit):
    d = max(0, (a.limit ** 2 - e["v"] ** 2) / 3.6 ** 2 / (2 * COMFORT_DECEL))
    kind = "HAIRPIN" if e["R"] < 30 else "SHARP BEND" if e["R"] < 70 else "BEND/LOW VISIBILITY"
    print(f"@{e['s_min']:5.0f} m  {kind:20s} R={e['R']:5.0f} m  -> safe {e['v']:4.0f} km/h "
          f"(sign says {a.limit:.0f}); start slowing ~{d:3.0f} m before")
print(f"\nAdvised speed range on this stretch: {min(adv):.0f}-{max(adv):.0f} km/h (sign: {a.limit:.0f} fixed)")

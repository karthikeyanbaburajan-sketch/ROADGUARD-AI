"""Measures (a) curve-radius estimation error under GPS noise, (b) how often the static sign is unsafe,
(c) fog-level estimation on synthetic fogged images. All SYNTHETIC; see README."""
import random
import statistics as st
from advisor import advised_profile, raw_profile
from fog import add_fog, fog_level, synthetic_scene
from road import GHAT, build_road, radii

out = []
true_pts = build_road(GHAT)
true_R = radii(true_pts)
out.append("### A. Curve-radius estimation error vs GPS noise (median / 90th pct, only points with true R < 100 m)")
out.append("| GPS noise (1 sigma) | median error | 90th pct error |\n|---|---|---|")
for sigma in (0, 1, 2, 3):
    errs = []
    for seed in range(30):
        r = random.Random(seed)
        noisy = [(x + r.gauss(0, sigma), y + r.gauss(0, sigma)) for x, y in true_pts]
        est = radii(noisy)
        errs += [abs(e - t) / t * 100 for e, t in zip(est, true_R) if t < 100]
    errs.sort()
    out.append(f"| {sigma} m | {st.median(errs):.0f}% | {errs[int(.9 * len(errs))]:.0f}% |")

out.append("\n### B. Fixed 60 km/h sign vs physics-based safe speed (synthetic ghat road, 5 m points)")
out.append("| Condition | % of road where sign speed is unsafe | lowest advised speed |\n|---|---|---|")
for name, cond, vis in [("Dry, clear", "dry", None), ("Wet, clear", "wet", None),
                        ("Wet, fog 100 m", "wet", 100), ("Wet, fog 50 m", "wet", 50), ("Wet, fog 25 m", "wet", 25)]:
    raw = raw_profile(true_R, 60, cond, vis)
    adv = advised_profile(true_R, 60, cond, vis)
    unsafe = sum(v < 60 - 5 for v in raw) / len(raw) * 100
    out.append(f"| {name} | {unsafe:.0f}% | {min(adv):.0f} km/h |")

out.append("\n### C. Fog-level estimate on synthetic fogged images (60 scenes per true transmission t)")
out.append("| true t | correct level | most common answer |\n|---|---|---|")
exp = lambda t: "clear" if t >= .7 else "light fog" if t >= .4 else "moderate fog" if t >= .2 else "dense fog"
for t in (1.0, 0.8, 0.6, 0.3, 0.12):
    ans = [fog_level(add_fog(synthetic_scene(s), t))[0] for s in range(60)]
    ok = sum(a == exp(t) for a in ans) / 60 * 100
    out.append(f"| {t} | {ok:.0f}% | {max(set(ans), key=ans.count)} |")
text = "\n".join(out)
print(text)
open("results.md", "w").write(text + "\n")

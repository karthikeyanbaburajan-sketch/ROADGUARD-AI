# RoadGuard SafePace: Live Safe-Speed Advisor (Proof of Concept)

Theme: Safer Speeds on Rural Roads and Highways. Road users: two-wheeler riders and drivers on ghat and rural roads.
Team: Safe.

SafePace replaces the fixed speed sign with a live answer to "what is the safest speed right here, right now?",
using bend radius, grip (dry/wet), night, fog, hazards reported by other phones, and brake-aware early warning.

## Open the demo (no install)
Open `demo.html` in any browser. Press Run, then try: Wet road, Night, Fog patch, Fog relay on/off,
Oncoming rider B has the app on/off, hazard reports from Phone 1 and Phone 2, Simulate crash, Voice.

## Run the engine and tests (Python 3.8+, standard library only)
    python demo.py --cond wet --vis 50           # advice along the road (use --vis 40 for night)
    python demo.py --csv my_trace.csv            # your own GPS trace (columns: lat,lon)
    python evaluate.py                           # writes results.md
    python -m unittest discover -s tests         # 8 tests
    python tests/check_demo_parity.py            # checks demo.html physics equals advisor.py (needs Node.js)

## What is real and what is simulated
| Feature | Status |
|---|---|
| Live safe speed (bend + sight physics), early warning, Speed Guard, dry/wet/night/fog | Real logic, tested. Same maths in Python and in demo.html (parity check) |
| Hazard memory (needs 2 different phones, pothole/wildlife/landslide types) | Real logic. 7-day expiry exists in hazards.py, not shown in the demo |
| Road audit (top stretches, suggested fix, missing warning sign) | Real ranking on the synthetic road. Fix text is a rule-of-thumb list |
| Fog level from image contrast (fog.py) | Tested on synthetic images only. Not wired into the demo |
| Sign Reader, blind-curve handshake, fog relay, other riders | Simulated in the demo. Not real sensing or networking |
| Crash alert link | Simulated 30 s check and SMS. Real detector is the separate RakshaAlert prototype |
| Voice prompts (English, Malayalam, Hindi, Tamil) | Uses browser text-to-speech. Voices may be missing on some devices; wording not reviewed by native speakers |
| Trip safety score | Real calculation in the demo: share of time within 2 km/h of the advised speed |

## Assumptions (not measured)
Bend grip dry 0.40 / wet 0.25. Braking grip dry 0.60 / wet 0.35. Reaction time 1.5 s. Comfortable braking 2 m/s^2.
Bends under 40 m radius are blind beyond 2R. Night headlight reach 40 m. Fog patch visibility 40 m.

## Honest limitations
- All data is synthetic: the road, GPS noise and fog images. No real road, crash or dashcam data was used.
- Bend radius from raw GPS degrades with noise (median error 10% at 1 m, 25% at 3 m). Real use needs map matching.
- Fog thresholds and grip values are uncalibrated.
- The handshake and fog relay only help when other riders also run the app. Bluetooth range around hills is untested.
- The demo road is a synthetic ghat-style stretch, not a surveyed road. The crash location in the SMS is a fixed demo value.
See results.md for the numbers.

## Files
`demo.html` interactive prototype | `advisor.py` physics | `road.py` geometry and GPS loader | `hazards.py` hazard memory |
`fog.py` fog estimate | `evaluate.py` evaluation | `demo.py` command-line demo | `tests/` unit tests and parity check

## Credits
Standard library Python and plain JavaScript, no third-party code. Theme statistics from the Road Safety Hackathon 2027 brief.

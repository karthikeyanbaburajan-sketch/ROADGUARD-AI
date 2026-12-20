### A. Curve-radius estimation error vs GPS noise (median / 90th pct, only points with true R < 100 m)
| GPS noise (1 sigma) | median error | 90th pct error |
|---|---|---|
| 0 m | 0% | 0% |
| 1 m | 10% | 36% |
| 2 m | 18% | 74% |
| 3 m | 25% | 100% |

### B. Fixed 60 km/h sign vs physics-based safe speed (synthetic ghat road, 5 m points)
| Condition | % of road where sign speed is unsafe | lowest advised speed |
|---|---|---|
| Dry, clear | 14% | 28 km/h |
| Wet, clear | 19% | 22 km/h |
| Wet, fog 100 m | 19% | 22 km/h |
| Wet, fog 50 m | 100% | 22 km/h |
| Wet, fog 25 m | 100% | 22 km/h |

### C. Fog-level estimate on synthetic fogged images (60 scenes per true transmission t)
| true t | correct level | most common answer |
|---|---|---|
| 1.0 | 100% | clear |
| 0.8 | 97% | clear |
| 0.6 | 100% | light fog |
| 0.3 | 100% | moderate fog |
| 0.12 | 100% | dense fog |

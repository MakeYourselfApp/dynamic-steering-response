# Steering Feel and Self-Centering

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept. All values are hypotheses.*

## Two different things

DSR separates **what the road wheels do** from **what the driver feels**:

1. **Control law (what the road wheels do).** The DSR law adds no automatic return of its own: if the driver holds or stops moving the steering wheel, the road wheels keep the commanded angle. This is the *hold property* ([MATHEMATICAL_MODEL.md](MATHEMATICAL_MODEL.md)). It prevents the road wheels from snapping back merely because angular velocity dropped to zero.
2. **Steering feel (what the driver feels).** In a steer-by-wire system the feedback actuator must *simulate* the self-aligning torque that a conventional car provides. DSR keeps this **gentle and conventional**: when the driver lets go, the steering wheel returns towards centre like in a normal car, and the road wheels follow because the law is centre-consistent.

So DSR does **not** forbid self-centering. It requires that self-centering be (a) minimal and car-like, (b) mode-dependent, and (c) **reduced while the driver is deliberately holding the wheel** — in a roundabout or a drift — so it does not push back hard against the hand.

## Model **[Hypothesis]**

```
τ_fb = − k_c · c(v) · tanh(θ / θ_c) · (1 − r · h) · (1 + a · u)

c(v) = 0.4 + 0.6 · min(1, v / 20 m/s)      centering grows with speed, then plateaus
h ∈ [0, 1]                                  hold detector
r                                           maximum hold relief in the active mode
u ∈ [0, 1]                                  "returning" detector: wheel moving towards centre
a                                           maximum extra centering while returning (Drift only)
```

**Hold detector `h`:** engages (slowly, ≈ 0.5 s) when the wheel is moving slowly (|ω| < 10 °/s), the driver applies a sustained torque (> 0.3 N·m) and the angle is non-trivial (> 10°); it uses hysteresis (disengages below 0.1 N·m or when the wheel moves) and disengages quickly (≈ 0.15 s). When the driver lets go, `h` falls and full, gentle centering returns. The feedback loop includes damping so the wheel returns without overshooting.

| Mode | Centering `k_c` | Max hold relief `r` | Return assist `a` | Intent |
|---|---|---|---|---|
| Street | 3.0 N·m | 0.50 | 0 | Natural feel; less effort when holding a roundabout |
| Sport | 3.5 N·m | 0.40 | 0 | Firmer feel, moderate relief |
| Drift | 4.0 N·m | 0.30 | 0.30 | **Realistic, car-like centering**, intent-aware: eased when you hold the angle, boosted when you move towards centre |

### Intent-aware, but never autonomous (Drift)

In a drift a real steering wheel is pulled towards the countersteer direction by the self-aligning torque. DSR reproduces this physical feel with realistic strength, and adds a small *intent* layer: it reads the driver's torque and the direction of wheel motion. If you hold the angle, the pull eases; if you move towards centre (e.g. to exit the drift), the pull is slightly boosted so the return feels natural.

Boundaries of this feature:

* It only shapes a **force on the steering wheel**; the driver can always overpower it and the road wheels still follow the steering wheel.
* It never commands a target road-wheel angle and does not use yaw rate or slip to decide a countersteer. A feature that steers by itself from vehicle state would be **automatic countersteer** — a separate, explicitly enabled and independently validated assistance function that is **not** part of DSR.
* Intent detection can be wrong (bumps, unusual driving); it needs fault analysis and driver studies.

## Illustrative result

`python simulation/feedback_model.py` (60° held on a roundabout at 15 m/s, hands off at 6 s):

| Profile | Torque the driver needs to hold 60° | Angle 2 s after release |
|---|---|---|
| Conventional-like (no relief) | 1.89 N·m | 0.0° |
| Street | 0.96 N·m | 0.0° |
| Sport | 1.34 N·m | 0.0° |
| Drift | 1.77 N·m | 0.0° |

![Steering feel simulation](../simulation/figures/fig6_steering_feel.png)

Drift scenario (`python simulation/feedback_model.py`, second table): driver holds 45° at 15 m/s, then relaxes the grip over 1 s.

| Profile | Torque to hold 45° | Time to return below 5° after relaxing |
|---|---|---|
| Drift, earlier light version (relief 0.7) | 0.32 N·m | 1.24 s |
| Realistic centering, no intent logic | 2.06 N·m | 0.79 s |
| Drift, realistic + intent-aware | 1.46 N·m | 0.61 s |

Reading: realistic centering costs more holding effort than the earlier light version, intent-awareness recovers part of that effort (1.46 vs 2.06 N·m) and gives the quickest natural return (0.61 s). All values are illustrative.

![Drift steering-feel animation](../simulation/figures/dsr_feel_en.gif)

*Animation (`python simulation/animate_feel.py`): same driver, three feedback profiles — the bars show the driver's torque and the centering torque. Vertical 9:16 version: `simulation/figures/dsr_feel_vertical_en.mp4`.*

## Open questions

* The torque numbers are plausible orders of magnitude only, not measured.
* Hold detection can be fooled (e.g. by bumps or very slow turning); it needs fault analysis and driver studies.
* Interaction with the DSR `τ` input: the driver torque is part of the law, so the feedback loop must be analysed for stability (see [LIMITATIONS.md](LIMITATIONS.md)).
* Safety: a feedback actuator failure must never leave the driver unable to steer ([SAFETY_ENGINEERING.md](SAFETY_ENGINEERING.md)).

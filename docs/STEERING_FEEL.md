# Steering Feel and Self-Centering

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept. All values are hypotheses.*

## Two different things

DSR separates **what the road wheels do** from **what the driver feels**:

1. **Control law (what the road wheels do).** The DSR law adds no automatic return of its own: if the driver holds or stops moving the steering wheel, the road wheels keep the commanded angle. This is the *hold property* ([MATHEMATICAL_MODEL.md](MATHEMATICAL_MODEL.md)). It prevents the road wheels from snapping back merely because angular velocity dropped to zero.
2. **Steering feel (what the driver feels).** In a steer-by-wire system the feedback actuator must *simulate* the self-aligning torque that a conventional car provides. DSR keeps this **gentle and conventional**: when the driver lets go, the steering wheel returns towards centre like in a normal car, and the road wheels follow because the law is centre-consistent.

So DSR does **not** forbid self-centering. It requires that self-centering be (a) minimal and car-like, (b) mode-dependent, and (c) **reduced while the driver is deliberately holding the wheel** — in a roundabout or a drift — so it does not push back hard against the hand.

## Model **[Hypothesis]**

```
τ_fb = − k_c · c(v) · tanh(θ / θ_c) · (1 − r · h)

c(v) = 0.4 + 0.6 · min(1, v / 20 m/s)      centering grows with speed, then plateaus
h ∈ [0, 1]                                  hold detector
r                                           maximum relief in the active mode
```

**Hold detector `h`:** engages (slowly, ≈ 0.5 s) when the wheel is moving slowly (|ω| < 10 °/s), the driver applies a sustained torque (> 0.3 N·m) and the angle is non-trivial (> 10°); it uses hysteresis (disengages below 0.1 N·m or when the wheel moves) and disengages quickly (≈ 0.15 s). When the driver lets go, `h` falls and full, gentle centering returns. The feedback loop includes damping so the wheel returns without overshooting.

| Mode | Centering `k_c` | Max hold relief `r` | Intent |
|---|---|---|---|
| Street | 3.0 N·m | 0.50 | Natural feel; less effort when holding a roundabout |
| Sport | 3.5 N·m | 0.40 | Firmer feel, moderate relief |
| Drift | 2.0 N·m | 0.70 | Lighter wheel; the hand is not pushed while holding a drift angle |

## Illustrative result

`python simulation/feedback_model.py` (60° held on a roundabout at 15 m/s, hands off at 6 s):

| Profile | Torque the driver needs to hold 60° | Angle 2 s after release |
|---|---|---|
| Conventional-like (no relief) | 1.89 N·m | 0.0° |
| Street | 0.96 N·m | 0.0° |
| Sport | 1.34 N·m | 0.0° |
| Drift | 0.39 N·m | 0.5° (slower, gentler return) |

![Steering feel simulation](../simulation/figures/fig6_steering_feel.png)

## Open questions

* The torque numbers are plausible orders of magnitude only, not measured.
* Hold detection can be fooled (e.g. by bumps or very slow turning); it needs fault analysis and driver studies.
* Interaction with the DSR `τ` input: the driver torque is part of the law, so the feedback loop must be analysed for stability (see [LIMITATIONS.md](LIMITATIONS.md)).
* Safety: a feedback actuator failure must never leave the driver unable to steer ([SAFETY_ENGINEERING.md](SAFETY_ENGINEERING.md)).

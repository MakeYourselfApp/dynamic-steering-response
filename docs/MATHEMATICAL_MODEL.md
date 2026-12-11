# Mathematical Model

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept.*

This document defines a **theoretical** model. Items marked **[Established]** are standard engineering practice; items marked **[Hypothesis]** are proposals of DSR requiring validation.

## 1. Variables

| Symbol | Meaning | Unit | Notes |
|---|---|---|---|
| `θ` | Steering-wheel angle | rad | 0 = straight ahead |
| `ω = dθ/dt` | Steering-wheel angular velocity | rad/s | Estimated, low-pass filtered |
| `τ` | Driver steering torque | N·m | Measured by torque sensor |
| `v` | Vehicle speed | m/s | |
| `δ_base` | Base road-wheel angle | rad | Variable-ratio mapping |
| `Δ` | Dynamic increment | rad | DSR addition to base |
| `δ_cmd` | Desired (commanded) road-wheel angle | rad | Sent to actuator |
| `i(v)` | Base steering ratio | – | wheel angle : road-wheel angle |
| `g` | Dynamic gain | – | Rapid / forceful input raises it |
| `ρ = dδ_cmd/dθ` | Dynamic steering ratio (inverse) | – | Effective response per unit wheel travel |
| `i_dyn = 1/ρ` | Dynamic steering ratio | – | |
| `δ̇_cmd` | Steering response rate | rad/s | Limited by `rate_max` |

`ω` and `τ` are separate signals and must not be conflated: `ω` is kinematic (how fast the wheel moves), `τ` is kinetic (how hard the driver pushes).

## 2. Conventional baseline **[Established]**

```
δ = θ / i₀       (fixed ratio, e.g. i₀ = 14)
```

Speed-dependent variable ratio — `δ = θ / i(v)` — is also established (see references).

## 3. DSR law **[Hypothesis]**

```
(1) δ_base = θ / i(v) · (1 + a_θ · |θ| / θ_max)

(2) i(v)  = i₀ + k_i · v

(3) s(v)  = 1 / (1 + (v / v₀)²)                           speed attenuation, 0 < s ≤ 1

(4) g     = s(v) · [ a_ω · tanh(|ω| / ω_ref) + a_τ · tanh(|τ| / τ_ref) ]

(5) dΔ    = g · dθ / i(v)

(6) |Δ| ≤ κ · s(v) · |δ_base|

(7) δ_cmd = sat_{±δ_max}( δ_base + Δ ),  |δ̇_cmd| ≤ rate_max
```

* `tanh` saturates the velocity and torque contributions so extreme inputs cannot produce unbounded gain.
* `a_ω`, `a_τ`, `a_θ` are mode-dependent weights; `ω_ref`, `τ_ref` normalise the signals.
* The effective ratio during motion is `i_dyn ≈ i(v) / (1 + g)`, bounded below by `i(v) / (1 + κ s(v))`.

### Properties by construction

1. **Hold:** (5) is zero when `dθ = 0`, so `Δ` and `δ_base` are constant and `δ_cmd` holds. There is no auto-centring.
2. **Centre consistency:** at `θ = 0`, (6) forces `Δ = 0`, so the wheel at centre always maps to straight road wheels, even after rapid inputs.
3. **Bounded authority:** `δ_cmd ∈ [(1−κ s)δ_base, (1+κ s)δ_base]` before saturation and rate limiting.
4. **Speed safety:** authority shrinks with `s(v)` as speed rises.
5. **Direction-sensitive:** `dΔ` carries the sign of `dθ`, so quick motion towards centre also reduces `Δ`, keeping behaviour symmetric.

### Why incremental, not instantaneous?

A naive `δ = θ/i · (1 + k|ω|)` would make the road wheels *snap back* the moment the driver stops turning (`ω → 0`) — violating the requirement that the front wheels maintain their commanded angle. The incremental form avoids this.

## 4. Mode parameters used in the simulation **[Hypothesis]**

| Parameter | Street | Sport | Drift |
|---|---|---|---|
| `i₀` | 14 | 12 | 10 |
| `k_i` [1/(m/s)] | 0.10 | 0.08 | 0.05 |
| `a_θ` | 0.00 | 0.10 | 0.15 |
| `a_ω` | 0.15 | 0.35 | 0.60 |
| `ω_ref` [°/s] | 400 | 350 | 300 |
| `a_τ` | 0.10 | 0.20 | 0.30 |
| `τ_ref` [N·m] | 6 | 6 | 6 |
| `κ` | 0.10 | 0.25 | 0.45 |
| `v₀` [m/s] | 30 | 40 | 60 |
| `δ_max` | 35° | 38° | 45° |
| `rate_max` | 150 °/s | 250 °/s | 400 °/s |

## 5. Example calculation

Take Sport, `v = 15 m/s`: `i = 12 + 0.08·15 = 13.2`, `s = 1/(1+(15/40)²) = 0.877`.

Driver turns the wheel to `θ = 90°` (1.571 rad) and holds it.

* `δ_base = 1.571/13.2 · (1 + 0.10 · 90/450) = 0.1190 · 1.02 = 0.1214 rad = 6.95°`
* Authority bound: `κ s δ_base = 0.25·0.877·6.95° = 1.52°`
* Slow input (2 s, peak ω ≈ 68 °/s): small `g` → `Δ` ≈ 1.1° in the simulation, below the bound (includes a torque-proxy contribution).
* Fast input (0.2 s, peak ω ≈ 700 °/s): `tanh(700/350) = 0.96`, `g ≈ 0.877·(0.35·0.96 + torque term)` ≈ 0.4 → `Δ` hits the 1.52° bound.

Result from the simulation (`python simulation/conceptual_model.py`, includes a crude torque proxy):

| Ramp time | Fixed 14:1 | Street | Sport | Drift |
|---|---|---|---|---|
| 2.0 s | 6.43° | 6.20° | 8.06° | 11.01° |
| 0.5 s | 6.43° | 6.27° | 8.47° | 12.26° |
| 0.2 s | 6.43° | 6.27° | 8.48° | 12.28° |
| 0.1 s | 6.43° | 6.27° | 8.48° | 12.28° |

Observations: the fixed ratio gives 6.43° regardless of speed of input; DSR gives a larger angle for faster input and saturates at the authority bound; the more aggressive the mode, the larger the difference. (The Street base ratio at 15 m/s is 15.5, so its baseline is below the 14:1 reference.)

## 6. Comparison with fixed-ratio steering

| Aspect | Fixed ratio | DSR (concept) |
|---|---|---|
| Mapping | `θ → δ` single gain | `θ, ω, τ, v → δ` |
| Same angle, different speed | Same output | Faster input → larger output (bounded) |
| Predictability | Highest | Lower; requires driver learning |
| Hold when input stops | Yes | Yes (by construction) |
| Complexity / failure modes | Low | High; needs steer-by-wire and redundancy |

## 7. Assumptions

* Steer-by-wire with a sufficiently fast, accurate road-wheel actuator.
* Clean low-latency measurement of `θ`, `τ`, `v`; `ω` estimated by filtering `θ`.
* Road-wheel angle is the controlled variable; tyre/vehicle response is not modelled here.
* Driver adapts to the mapping (human-in-the-loop effects not modelled).

## 8. Limitations and open questions

* No vehicle model: stability (e.g. yaw-rate and sideslip behaviour) is **not** analysed.
* The torque proxy in the simulation is crude; real torque depends on feedback-actuator design, driver arm impedance and tyre self-aligning moment.
* Parameter values are illustrative, not tuned or measured.
* Possible phase lag from the velocity filter; high-frequency noise amplification.
* Interaction with the force-feedback actuator (loop coupling through `τ`) — potential instability.
* Whether bounded, history-dependent mapping is acceptable to drivers and regulators is unknown.
* Path dependence: the same `θ` can map to different `δ` depending on how it was reached (inside the authority band). This is intentional but must be studied for predictability.
* Regulatory acceptance of steering response dependent on input rate is unknown.

See also [LIMITATIONS.md](LIMITATIONS.md).

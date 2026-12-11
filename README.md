# Dynamic Steering Response (DSR)

**An open-source experimental concept exploring adaptive steering response based on steering angle, angular velocity, and driver-applied torque.**

> **Created by: Szalony i Nie Pokonany**
> **Status: Experimental Concept** — theoretical model and illustrative simulation only. Not validated, not tested on a vehicle, not production-ready.

![Status](https://img.shields.io/badge/status-experimental%20concept-orange)
![License](https://img.shields.io/badge/license-MIT-blue)
![Simulation](https://img.shields.io/badge/simulation-illustrative%20only-lightgrey)

![DSR animation: same steering input, three road-wheel responses](simulation/figures/dsr_animation_en.gif)

*Illustrative animation: a steering wheel turned 90° (0.25 turn) gives 6.4° of road-wheel angle with a fixed 14:1 ratio; DSR gives more when the input is fast (8.5° Sport, 12.3° Drift). Polish version: [dsr_animation_pl.gif](simulation/figures/dsr_animation_pl.gif). Not a validated controller.*

**Join the discussion:** [prior-art review wanted](https://github.com/MakeYourselfApp/dynamic-steering-response/discussions/1) · [Documentation](docs/) · [Cite this project](CITATION.cff)

---

## ⚠️ Safety disclaimer

DSR is a **research concept**. Nothing in this repository is a validated vehicle controller, and nothing here may be installed in or used to control a road-going vehicle. Steering is a safety-critical system; any real implementation requires professional engineering, functional-safety analysis (ISO 26262), extensive validation and regulatory approval. See [docs/SAFETY_ENGINEERING.md](docs/SAFETY_ENGINEERING.md). This repository contains no instructions for bypassing existing vehicle safety systems and never will.

---

## Vision

Conventional steering maps steering-wheel angle to road-wheel angle with a fixed (or at best speed-dependent) ratio. In dynamic driving — motorsport, drifting, emergency manoeuvres — drivers often need *faster and larger* road-wheel response than a calm input would justify, while in everyday driving they need calm, predictable behaviour.

**DSR explores one idea:** let the *way* the driver turns the wheel — not only *where* it ends up — shape the steering response. A rapid input may yield a quicker and somewhat larger road-wheel response than a slow input at the same steering-wheel angle, within hard, bounded limits.

Intended context (all hypothetical): track and drift cars, and — in a heavily constrained "Street" mode — high-performance road cars such as a BMW M3-class sports sedan. See [docs/PROJECT_VISION.md](docs/PROJECT_VISION.md).

## Why DSR?

Steering is a compromise between calm and direct. DSR explores whether *how* the driver turns the wheel — not only *where* it ends up — can add useful response, while the wheel keeps behaving like a normal steering wheel.

| Hypothesis (not yet validated) | Where it could help |
|---|---|
| Faster input → quicker, somewhat larger road-wheel response | Drifting, slalom, chicanes, track driving |
| Calm input → calm, predictable response | Everyday driving in Street mode |
| Partial boost for sudden input, capped by grip | Evasive input at highway speed |
| Selectable Street / Sport / Drift modes | One car, several characters (e.g. a sports-sedan class vehicle) |
| Open, documented, bounded law | Simulators, research, education |

Would it make life easier? **Possibly, in specific situations** — and only if it proves predictable to drivers. That is exactly what this project wants to find out. Full discussion: [docs/WHY_DSR.md](docs/WHY_DSR.md).

**What makes the formulation distinctive:** hold-preserving (the law adds no automatic return; steering feel stays car-like and eases while you hold the wheel), centre-consistent, bounded authority, three distinct inputs (angle, velocity, torque), explicit modes, and safety documentation built in. Related ideas exist — see [prior art](research/REFERENCES.md).

## How DSR works

DSR is a conceptual **steer-by-wire** law that uses three driver inputs plus vehicle speed:

| Parameter | Symbol | Meaning |
|---|---|---|
| Steering-wheel angle | `θ` | How far the wheel is turned |
| Steering-wheel angular velocity | `ω = dθ/dt` | How *fast* the wheel is turned |
| Steering input torque | `τ` | How *hard* the driver pushes on the wheel |
| Vehicle speed | `v` | Scales ratio and limits authority |

Velocity and torque are **distinct signals**: a driver can turn quickly with little force, or push hard against a resisting wheel with little motion.

Core principles preserved from conventional steering:

* While the driver holds or stops moving the wheel, the road wheels **hold their commanded angle** — the control law adds no automatic return.
* **Steering feel stays car-like:** a gentle, mode-dependent self-centering torque from the feedback actuator returns the wheel when you let go, and it is **eased while you deliberately hold the wheel** (roundabout, drift). See [docs/STEERING_FEEL.md](docs/STEERING_FEEL.md).
* **The driver remains responsible for steering.** DSR never countersteers on its own.
* A rapid input can yield a faster and larger road-wheel response than a slow one at the same wheel angle.

### The conceptual law (summary)

```
δ_base  = θ / i(v) · (1 + a_θ · |θ| / θ_max)               base angle (variable ratio)
g       = s(v) · [ a_ω·tanh(|ω|/ω_ref) + a_τ·tanh(|τ|/τ_ref) ]   dynamic gain
dΔ      = g · dθ / i(v)                                    accumulates only while the wheel moves
Δ       ∈ [ -κ·s(v)·|δ_base| , +κ·s(v)·|δ_base| ]         bounded authority
δ_cmd   = sat( δ_base + Δ ),  rate-limited                 commanded road-wheel angle
```

Because `Δ` changes only when `θ` changes, the commanded angle holds when the driver stops. Because `Δ` is bounded by `|δ_base|`, `θ = 0` always maps to `δ = 0`. Full derivation, worked examples and the list of hypotheses: [docs/MATHEMATICAL_MODEL.md](docs/MATHEMATICAL_MODEL.md).

## Driving modes

| Mode | Character | Authority κ | Rate limit (road wheel) |
|---|---|---|---|
| **Street** | Smooth, predictable, stability first | 0.10 | 150 °/s |
| **Sport** | More direct, faster dynamics | 0.25 | 250 °/s |
| **Drift** | Rapid reversals, responsive countersteer by the *driver* | 0.45 | 400 °/s |

All values are hypotheses. Drift mode does **not** countersteer automatically. Details: [docs/DRIVING_MODES.md](docs/DRIVING_MODES.md).

### High-speed behaviour (150 km/h example)

Gentle input stays gentle; a sudden evasive input is answered a little faster and stronger, but the road-wheel angle is always capped by a speed-dependent, grip-based limit. In the model a fast 20° wheel input at 150 km/h gives about +10 % (Sport) and +21 % (Drift) more road-wheel angle than a slow one — a modest effect by design, and Street/Sport can still give less than a fixed ratio at that speed. Wheels never return by themselves. Details and numbers: [docs/MATHEMATICAL_MODEL.md](docs/MATHEMATICAL_MODEL.md#3b-high-speed-evasive-input-hypothesis).

![Evasive input animation at 150 km/h](simulation/figures/dsr_evasive_en.gif)

### Steering feel (Drift example)

The road wheels hold their angle while you hold the wheel, but the *feel* stays car-like: realistic self-centering that eases while you hold a drift angle and is boosted slightly when you move back towards centre. It is a force on the wheel only — never automatic countersteer. See [docs/STEERING_FEEL.md](docs/STEERING_FEEL.md).

![Drift steering feel](simulation/figures/dsr_feel_en.gif)

## Architecture

```mermaid
flowchart LR
  subgraph DRIVER["Driver interface"]
    SW["Steering wheel"] --> PS["Angle sensors (x2-3)"]
    SW --> TS["Torque sensors (x2)"]
    FB["Feedback actuator<br/>(road feel)"] --> SW
  end
  PS --> ECU
  TS --> ECU
  VS["Vehicle speed / IMU / ESC state"] --> ECU
  subgraph ECU["Redundant ECU pair + safety monitor"]
    EST["Velocity estimator"] --> LAW["DSR law"]
    LAW --> LIM["Limiter + plausibility checks"]
    MON["Independent safety monitor"] -. supervises .-> LAW
  end
  LIM --> ACT["Redundant steering actuator"]
  ACT --> RW["Front wheels"]
  RW --> WS["Road-wheel angle sensors"]
  WS --> ECU
  ECU --> FB
  ACT -. fallback .-> MECH["Mechanical / hydraulic fallback (concept)"]
```

More detail: [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md).

## Simulation

An illustrative Python simulation compares fixed-ratio steering with DSR (angle, velocity and torque terms separately, plus Street/Sport/Drift modes). **It is not a validated vehicle controller and must never be connected to real hardware.**

```bash
pip install -r simulation/requirements.txt
python simulation/conceptual_model.py            # checks, numeric examples, figures
python simulation/conceptual_model.py --show     # also open plot windows
python simulation/animate.py                     # regenerate the animations (English and Polish) (GIF; MP4 if ffmpeg is installed)
```

Example output (90° wheel angle held, 15 m/s) — road-wheel angle in degrees:

| Input ramp time | Fixed 14:1 | Street | Sport | Drift |
|---|---|---|---|---|
| 2.0 s (slow) | 6.43 | 6.20 | 8.06 | 11.01 |
| 0.2 s (fast) | 6.43 | 6.27 | 8.48 | 12.28 |

![Modes on a rapid reversal](simulation/figures/fig3_modes_reversal.png)

More figures and notes: [simulation/README.md](simulation/README.md).

## Roadmap

| Stage | Goal | Status |
|---|---|---|
| 0. Concept | Vision, architecture, mathematical model, driving modes, safety discussion | ✅ Done (v0.3) |
| 1. Illustrative simulation | Law, high-speed evasive input, steering feel, animations | ✅ Done |
| 2. Prior-art review | Systematic literature and patent review; position DSR relative to existing work | 🔲 Open — help wanted ([discussion](https://github.com/MakeYourselfApp/dynamic-steering-response/discussions/1)) |
| 3. Vehicle model | Couple the law to a bicycle model with tyre saturation; analyse yaw stability and sensitivity | 🔲 Planned |
| 4. Stability analysis | Gain bounds and passivity analysis including the force-feedback loop | 🔲 Planned |
| 5. Driver-in-the-loop study | Simulator study of predictability, learning and workload vs. fixed/variable ratio | 🔲 Planned |
| 6. Functional-safety concept | HARA, ASIL allocation, FMEA/FTA, fault-injection simulation (paper level) | 🔲 Planned |
| 7. Test-bench discussion | Only by qualified parties, only after stages 2–6; never on public roads without approval | ⏸ Not started |

Details: [docs/FUTURE_RESEARCH.md](docs/FUTURE_RESEARCH.md). Want to help? Pick a stage, open an issue or discussion, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Research objectives

1. Complete a proper **prior-art review** (literature and patents) — DSR is *not* claimed to be unprecedented.
2. Formalise the model and analyse stability and passivity (e.g. with a simple bicycle model).
3. Explore driver-in-the-loop simulation of Street/Sport/Drift behaviour.
4. Study human–machine interaction: predictability, learnability, force-feedback coupling.
5. Develop a functional-safety concept (HARA, ASIL decomposition) at paper level.

See [docs/FUTURE_RESEARCH.md](docs/FUTURE_RESEARCH.md) and [docs/LIMITATIONS.md](docs/LIMITATIONS.md).

## Relation to existing technology

Variable-ratio steering, active steering, and steer-by-wire **already exist** in production and research (see [research/REFERENCES.md](research/REFERENCES.md)). DSR's specific contribution as proposed by its author is the *formulation*: combining steering-wheel angle, angular velocity and applied torque as distinct inputs in an incremental, bounded, hold-preserving law with explicit driving modes. An initial search found related prior art — including patents that make the steering ratio depend on steering-wheel angular speed and on driver torque (see [research/REFERENCES.md](research/REFERENCES.md)) — so the underlying ideas are **not** claimed as new. Whether DSR's specific formulation adds anything is **open** and needs a professional prior-art review.

## FAQ

**Is DSR already built?** As a documented concept and illustrative simulation, yes — this repository. As a validated or production steering system, no. Related technologies (variable-ratio, active, steer-by-wire steering) exist; this specific DSR formulation, model and simulation were created and published here by **Szalony i Nie Pokonany**.

**Who created DSR?** Szalony i Nie Pokonany. Please attribute — see [CITATION.cff](CITATION.cff).

**Can I install it in my car?** No. See the safety disclaimer above.

## Repository layout

```
docs/          vision, architecture, mathematical model, modes, safety, limitations, future research
diagrams/      Mermaid system diagrams
simulation/    illustrative Python model and figures
research/      references and prior-art starting points
.github/       issue templates and PR template
```

## Contributing

Contributions of analysis, literature, simulation, critique and documentation are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security and safety concerns: [SECURITY.md](SECURITY.md).

## License and attribution

Released under the [MIT License](LICENSE). Copyright © 2026 Szalony i Nie Pokonany. When reusing or citing the concept, please credit **Szalony i Nie Pokonany** and link to this repository (see [CITATION.cff](CITATION.cff)). The MIT License grants no patent rights and no warranty.

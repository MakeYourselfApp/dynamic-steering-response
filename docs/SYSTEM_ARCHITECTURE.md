# System Architecture

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept.*

DSR is conceived on an **electronic steer-by-wire** platform: the steering wheel and the road wheels are coupled through sensors, controllers and actuators (with an optional mechanical fallback, see [SAFETY_ENGINEERING.md](SAFETY_ENGINEERING.md)).

## Components

| Component | Role |
|---|---|
| Steering-wheel angle sensors | Measure `θ` (redundant, ≥2) |
| Steering-wheel torque sensors | Measure driver torque `τ` (redundant, 2) |
| Velocity estimator | Derives filtered `ω` from `θ` (not a separate sensor) |
| Vehicle speed input | `v` from wheel-speed / ESC network |
| ECU (redundant pair) | Evaluates the DSR law, limiters, plausibility checks |
| Safety monitor | Independent supervisor of limits and the command envelope |
| Steering actuator | Moves the road wheels to `δ_cmd` |
| Road-wheel angle sensors | Closed-loop position feedback |
| Feedback actuator | Provides road feel to the driver (also source of the `τ` loop interaction) |
| Stability / safety monitoring | ESC/vehicle-state data to limit authority |

## Diagram

```mermaid
flowchart LR
  subgraph DRIVER["Driver interface"]
    SW["Steering wheel"] --> PS["Angle sensors (x2-3)"]
    SW --> TS["Torque sensors (x2)"]
    FB["Feedback actuator<br/>(road feel)"] --> SW
  end
  PS -->|"θ"| ECU
  TS -->|"τ"| ECU
  VS["Vehicle speed / IMU / ESC state"] -->|"v, stability flags"| ECU
  subgraph ECU["Redundant ECU pair + safety monitor"]
    EST["Velocity estimator ω"] --> LAW["DSR law (mode params)"]
    LAW --> LIM["Limiter + plausibility checks"]
    MON["Independent safety monitor"] -. supervises .-> LAW
    MON -. can force safe state .-> LIM
  end
  LIM -->|"δ_cmd"| ACT["Redundant steering actuator"]
  ACT --> RW["Front wheels"]
  RW --> WS["Road-wheel angle sensors"]
  WS -->|"δ_meas"| ECU
  ECU -->|"feedback torque cmd"| FB
  ACT -. fallback .-> MECH["Mechanical / hydraulic fallback (concept)"]
```

The same diagram is kept in [diagrams/SYSTEM_ARCHITECTURE.md](../diagrams/SYSTEM_ARCHITECTURE.md) together with a control-loop sequence.

## Communication and control flow

1. **Sensing (≈ 1 kHz, hypothetical):** angle and torque sensors report `θ` and `τ` over redundant links; vehicle speed and stability flags arrive from the vehicle network.
2. **Estimation:** the ECU filters `θ` to obtain `ω` and cross-checks redundant channels.
3. **DSR law:** the active mode's parameters feed equations (1)–(7) of [MATHEMATICAL_MODEL.md](MATHEMATICAL_MODEL.md) to produce `δ_cmd`.
4. **Limiting:** angle, rate and envelope limits are applied; the independent monitor verifies the result and can force a degraded state.
5. **Actuation:** a position loop drives the actuator; road-wheel angle sensors close the loop.
6. **Feedback:** the ECU commands the feedback actuator so the driver feels a plausible, bounded steering torque.
7. **Supervision:** timeouts, message counters and plausibility checks run continuously; any failure moves the system down the degradation ladder.

## Sequence

```mermaid
sequenceDiagram
  participant D as Driver
  participant S as Sensors
  participant E as ECU (DSR law)
  participant M as Safety monitor
  participant A as Steering actuator
  D->>S: turns wheel (θ, ω, τ)
  S->>E: θ, τ (redundant)
  E->>E: estimate ω, compute δ_cmd
  E->>M: δ_cmd, inputs
  M-->>E: OK / force safe state
  E->>A: δ_cmd (limited)
  A->>A: position loop
  A-->>E: δ_meas
  E-->>D: feedback torque
```

## What is *not* in the architecture

* No automatic countersteer or autonomous steering.
* No bypass of ESC, ABS or other safety functions; DSR is designed to *consume* stability information to limit its own authority.

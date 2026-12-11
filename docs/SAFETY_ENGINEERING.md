# Safety Engineering

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept.*

> **DSR must never be installed in a road-going vehicle without professional engineering, validation and regulatory approval.** This document is a conceptual hazard discussion, not a safety case.

## Why a road-vehicle installation is out of scope for this project

1. **Steering is safety-critical.** Loss of or erroneous steering can cause a loss of vehicle control at any speed. Steer-by-wire removes the direct mechanical link, so correctness depends entirely on electronics and software.
2. **Functional safety is a process, not a feature.** Automotive steering is typically developed under ISO 26262 (hazard analysis and risk assessment, ASIL allocation, verification and validation, safety case). A repository of equations and a Python script is not any of these.
3. **A rate-dependent mapping creates novel hazards**: unexpected sensitivity, surprising behaviour under noise or contact shocks (kerb strikes, road bumps), and unpredictability for other drivers of the vehicle.
4. **Regulation applies.** Steering equipment is regulated (e.g. UN Regulation No. 79 in UNECE markets); modifications can invalidate type approval, insurance and legal operation.
5. **Validation needs infrastructure** — hardware-in-the-loop, driving simulators, proving grounds, fault injection, tyre and vehicle models — beyond hobby setups.
6. **Nothing here has been validated.** No test, no vehicle data, no results are claimed.

This project gives **no instructions for modifying vehicles or for bypassing, disabling or weakening existing safety systems**, and contributions containing such content will be rejected.

## Hazard analysis (conceptual)

| Failure / hazard | Potential effect | Conceptual mitigation (to be validated) |
|---|---|---|
| **Sensor failure** — angle sensor stuck, offset or drift | Wrong `θ` → wrong command | Redundant sensors (≥2–3), cross-comparison, plausibility vs. road-wheel angle, rate-of-change checks |
| **Torque sensor failure** | Spurious gain or loss of torque term | Dual sensors; on disagreement set torque term to zero (graceful degradation to angle/velocity only or fixed ratio) |
| **Velocity estimate corruption** (noise, quantisation) | Spurious `ω` → sudden extra angle | Filtering, saturation (`tanh`), slew limits, plausibility vs. wheel/actuator motion |
| **Vehicle-speed signal loss** | Wrong `s(v)`, wrong ratio | Assume a conservative speed (high-speed, low authority); fall back to fixed ratio |
| **Actuator failure** — stall, runaway, partial loss | Inability to steer or uncommanded steering | Redundant windings / dual motors, current/position monitoring, independent shut-off |
| **ECU failure** — hardware fault, software hang or wrong output | Loss or wrong command | Lock-step or dual-channel ECU, independent monitor, watchdog, diverse implementation |
| **Communication interruption** | Stale commands | Timeouts, message counters/CRC, redundant buses, defined safe state |
| **Unexpected steering command** | Uncommanded road-wheel angle | Hard angle/rate limits independent of the DSR law; command-versus-driver-intent monitor |
| **Excessive sensitivity** | Over-steer reaction, oscillation (PIO) | Authority cap `κ`, `tanh` saturation, driver-in-the-loop testing, mode-dependent limits |
| **High-speed instability** | Yaw instability at speed | `s(v)` authority attenuation, speed-dependent grip-based angle limit `δ_lim(v)` (also bounds evasive-input response), ESC integration, lateral-acceleration-based limits |
| **Evasive over-reaction** — a sudden input at 150 km/h producing a strong road-wheel response | Spin-out, rollover risk | Evasive boost only partial and capped by `δ_lim(v)`; amplitude limited by physics-based envelope; driver-in-the-loop validation required |
| **Mode misuse** — Drift mode selected on public road at speed | Dangerous behaviour | Mode gating (stationary selection, closed-course lock), clear indication, default to Street on every ignition cycle |
| **Force-feedback loop interaction** | Torque-driven instability | Passivity analysis, separate bandwidths, bounded `τ` contribution |
| **Cybersecurity** | Remote or physical tampering | Authenticated messaging, secure boot, ISO/SAE 21434 process (see [SECURITY.md](../SECURITY.md)) |

## Redundant control architecture (concept)

* Two or three independent sensor channels for `θ`, `τ` and road-wheel angle.
* Two ECU channels computing the DSR law, with an **independent safety monitor** that checks only simple invariants (limits, rate, command vs. base-law envelope) and can force a safe state.
* **Command envelope monitor:** at all times `|δ_cmd − δ_base| ≤ κ s(v) |δ_base|`. A command outside this envelope is by definition a fault.
* Dual-winding actuator, dual power supplies, separate communication paths.

## Fail-operational vs. fail-safe

* **Fail-operational:** after a single fault, steering continues (possibly degraded). Steer-by-wire without mechanical linkage generally needs this at the system level, because "switch off" is not a safe state for steering at speed.
* **Degradation ladder (concept):** full DSR → DSR without torque term → DSR without dynamic terms (fixed/variable ratio) → limp-home with reduced angle/rate limits → controlled stop.
* **Fail-safe** applies to the *DSR function*: any doubt means the dynamic term is removed, leaving a plain, predictable ratio.

## Mechanical fallback considerations

Whether a mechanical or hydraulic backup column is retained is a major architectural and regulatory decision. A backup link (clutch-engaged column) is a conservative option for early development; fully decoupled steer-by-wire needs full electronic fail-operational capability. Neither option is validated here.

## Disclaimer

This document is informational and does not constitute engineering, legal or safety advice. The author makes no warranty (see [LICENSE](../LICENSE)).

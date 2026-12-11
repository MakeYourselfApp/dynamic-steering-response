# Limitations

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany.*

* **Concept only.** No hardware, no vehicle tests, no measured data.
* **Simulation is illustrative.** It models the DSR law on prescribed inputs; it contains no tyre, vehicle, actuator, driver or force-feedback model. A crude torque proxy is used.
* **Parameters are hypotheses.** None were tuned or measured.
* **Stability not proven.** No yaw/sideslip analysis, no closed-loop stability or passivity proof.
* **Driver acceptance unknown.** A rate-dependent, history-dependent mapping may feel unpredictable.
* **Path dependence.** Within the authority band the same wheel angle can give different road-wheel angles.
* **Torque coupling.** Use of `τ` in the law couples with force feedback and may cause loops.
* **Prior art not reviewed.** Similar ideas may exist, including patents; novelty is not claimed.
* **Regulatory status unknown.** Steering-system regulations may restrict such behaviour.
* **Not safe for road use.** See [SAFETY_ENGINEERING.md](SAFETY_ENGINEERING.md).
* **Grip limit is a crude assumption.** `δ_lim(v)` uses a kinematic estimate with an assumed lateral capability and understeer allowance; real limits depend on tyres, surface, load and vehicle state.
* **High-speed benefit is unproven and modest in the model**; Street/Sport may give less angle than a fixed ratio at speed.

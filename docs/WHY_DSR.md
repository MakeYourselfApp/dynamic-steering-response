# Why DSR? Potential Benefits and Use Cases

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept.*

> All benefits below are **hypotheses** drawn from the model and from general engineering reasoning. None has been validated on a vehicle or with drivers. They describe what DSR is *designed to explore*, not what it has been shown to deliver.

## The problem DSR looks at

Steering is a compromise. A direct ratio feels sporty but is nervous on the motorway and tiring in town; a slow ratio is calm but needs a lot of hand movement in tight corners, quick transitions and emergency manoeuvres. Speed-dependent and active steering already improve this. DSR asks whether the **driver's own input dynamics** — how fast and how hard the wheel is turned — can additionally shape the response, without losing the familiar feel of "the wheel stays where I leave it".

## What DSR is meant to give the driver

| Situation | Conventional steering | DSR concept (hypothesis) |
|---|---|---|
| Calm everyday driving | Fixed or speed-dependent response | Street mode: smooth, predictable, close to conventional behaviour |
| Quick transitions (slalom, chicane, drift) | Large hand movement for a fast road-wheel change | A faster input is answered by a somewhat quicker and larger road-wheel response, so less wheel travel may be needed |
| Parking and tight manoeuvres | High ratio means many turns lock to lock | Possible future variant: quicker response to quick input at low speed (not modelled yet) |
| Evasive input at motorway speed | Slow base ratio, small angle | Partial boost to a sudden input, capped by a grip-based limit, with gentle input staying gentle |
| Different drivers / purposes | One compromise for everybody | Selectable modes: Street, Sport, Drift |

## Where it might be useful

* **Drifting and motorsport.** Rapid reversals and countersteer are the core skill. A response that scales with input speed could reduce the arm movement needed. (The driver still does all steering; DSR never countersteers automatically.)
* **High-performance road cars** (a BMW M3-class sports sedan is the kind of segment imagined). A conservative Street mode for daily use plus a sportier mode for spirited or track driving. The project is **not affiliated with or endorsed by BMW or any manufacturer**.
* **Driving simulators and research.** A clean, open, documented law is a convenient object for driver-acceptance studies and for comparison with other ratio strategies.
* **Education.** A small, readable model for teaching steer-by-wire, variable ratio, safety limits and functional-safety thinking.
* **Accessibility (speculative).** Drivers with limited arm strength or range of motion might benefit from responses that scale with input dynamics. This needs dedicated human-factors research.

## Would it make life easier?

Possibly — in specific situations, and only if it proves predictable to drivers. The honest answer today is: **unknown**. What can be said is:

* **Potential upside:** less wheel travel in dynamic driving, a modes concept that separates calm and sporty behaviour, bounded behaviour at speed.
* **Potential downside:** a rate- and history-dependent mapping is *less* predictable than a fixed ratio; drivers may need time to adapt; failures in a steer-by-wire system are serious.
* **Deciding evidence:** driver-in-the-loop studies, vehicle-dynamics analysis and functional-safety work (see [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md)).

## What makes the DSR formulation distinctive (as proposed)

Related ideas exist (see [prior art](../research/REFERENCES.md)). The DSR design choices are:

1. **Hold-preserving:** the control law adds no automatic return, so the road wheels keep their angle while the driver holds the wheel. Gentle, car-like self-centering is added separately as steering feel, eased while you hold the wheel (roundabout, drift) — [STEERING_FEEL.md](STEERING_FEEL.md).
2. **Centre-consistent:** wheel straight always means road wheels straight.
3. **Bounded authority:** the dynamic contribution is a limited band around the base mapping.
4. **Three distinct inputs:** angle, angular velocity and torque are not conflated.
5. **Explicit modes** with documented parameter sets and honest limits.
6. **Safety-first documentation:** hazards, degradation ladder and an envelope monitor are part of the concept.
7. **Open and reproducible:** equations, simulation and animations are all in this repository.

## How to help turn the idea into evidence

* Review the model and challenge it ([model discussion](https://github.com/MakeYourselfApp/dynamic-steering-response/issues/new?template=model_discussion.md)).
* Add prior art ([discussion](https://github.com/MakeYourselfApp/dynamic-steering-response/discussions/1)).
* Extend the simulation with a vehicle model or driver model (see [CONTRIBUTING.md](../CONTRIBUTING.md)).

Safety reminder: DSR is a concept and must not be installed in a road vehicle without professional engineering, validation and regulatory approval ([SAFETY_ENGINEERING.md](SAFETY_ENGINEERING.md)).

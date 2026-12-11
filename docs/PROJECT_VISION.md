# Project Vision

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept.*

## Motivation
Fixed-ratio steering is a compromise: a direct ratio is nervous at speed and in daily driving, a slow ratio is too sluggish for transitions. Speed-dependent and active-steering systems already improve this. DSR asks a further question: **can the driver's own input dynamics — how fast and how hard the wheel is turned — usefully shape the response, while the steering still behaves like a steering?**

## Core idea
Use three driver inputs — steering-wheel angle, angular velocity and applied torque — plus vehicle speed to compute the commanded road-wheel angle. A rapid input can produce a faster, somewhat larger response than a slow one at the same wheel angle, within hard bounds.

## Principles
1. The wheel and road wheels **hold position** when the driver stops.
2. **No automatic return added by the control law** (the road wheels hold their angle while the driver holds the wheel) and no autonomous countersteer. Car-like, gentle self-centering is provided by the feedback actuator and eased while the driver deliberately holds the wheel — see [STEERING_FEEL.md](STEERING_FEEL.md).
3. **The driver stays responsible.**
4. **Bounded authority**, reduced with speed.
5. **Honesty about status:** concept, not a validated product.

## Where it could be useful (hypothetical)
* **Drifting and motorsport:** rapid transitions and countersteer where drivers frequently turn the wheel quickly and by large angles; a faster-responding road-wheel could reduce the hand-over-hand effort or wheel travel needed.
* **Performance road cars** (e.g. a BMW M3-class sports sedan): a selectable mode set — a conservative *Street* mode for daily use and a sportier mode for spirited or track driving. This is only an illustration of a market segment; the project is **not affiliated with or endorsed by BMW or any manufacturer**, and nothing here is suitable for installation in a road car without professional development and approval.
* **Simulators and research platforms:** a controlled environment to study driver acceptance of rate-dependent steering.

## Non-goals
* Retrofit kits or instructions for road vehicles.
* Bypassing or modifying existing safety systems.
* Autonomous or assisted steering.

## Roadmap
See [FUTURE_RESEARCH.md](FUTURE_RESEARCH.md): prior-art review → vehicle-model stability analysis → driver-in-the-loop simulation → functional-safety concept → (only then) hardware discussion on a test bench by qualified parties.

# References and Prior Art

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany.*

This list separates **existing technologies** from the **DSR concept**. DSR is **not** claimed to be unprecedented: a proper prior-art review (literature and patents) has **not** been done and is an open task (see [FUTURE_RESEARCH](../docs/FUTURE_RESEARCH.md)). Links were checked on 2026-12-11; sites marked ⚠ block automated checks but are the official publishers' pages.

## Existing technologies (not DSR)

| Area | What exists | Source |
|---|---|---|
| Variable-ratio steering | Ratio varying with rack position or speed is established | [Steering ratio (Wikipedia)](https://en.wikipedia.org/wiki/Steering_ratio) |
| Steer-by-wire | Production and research systems without a mechanical column link | [Steer-by-wire (Wikipedia)](https://en.wikipedia.org/wiki/Steer-by-wire) |
| Active steering | Production systems that modify ratio electronically (speed-dependent) | [Active steering (Wikipedia)](https://en.wikipedia.org/wiki/Active_steering) |
| Electric power steering | Torque-sensing assist; torque sensing is established | [Electric power steering (Wikipedia)](https://en.wikipedia.org/wiki/Electric_power_steering), [Power steering](https://en.wikipedia.org/wiki/Power_steering) |
| Vehicle dynamics | Bicycle models, tyre models, stability | [Vehicle dynamics (Wikipedia)](https://en.wikipedia.org/wiki/Vehicle_dynamics), R. Rajamani, [*Vehicle Dynamics and Control*, Springer](https://link.springer.com/book/10.1007/978-1-4614-1433-9) |
| Drift | Sustained oversteer technique; academic work on drift equilibria and control | [Drifting (Wikipedia)](https://en.wikipedia.org/wiki/Drifting_(motorsport)), [Oversteer](https://en.wikipedia.org/wiki/Oversteer) |
| Human–machine interaction | Driver-in-the-loop effects, oscillation risks | [Human–computer interaction](https://en.wikipedia.org/wiki/Human%E2%80%93computer_interaction), [Pilot-induced oscillation](https://en.wikipedia.org/wiki/Pilot-induced_oscillation) |
| Functional safety | ISO 26262 process, ASIL levels | [ISO 26262 (Wikipedia)](https://en.wikipedia.org/wiki/ISO_26262), [Functional safety](https://en.wikipedia.org/wiki/Functional_safety), ⚠ [ISO 26262-1:2018](https://www.iso.org/standard/68383.html) |
| Automotive cybersecurity | ISO/SAE 21434 | ⚠ [ISO/SAE 21434:2021](https://www.iso.org/standard/70918.html) |
| Regulation | UN Regulation No. 79 (steering equipment) and other UNECE regulations | ⚠ [UNECE vehicle regulations](https://unece.org/transport/vehicle-regulations) |

## Prior-art findings (initial web search, 2026-12-11)

A first, **non-exhaustive** search already found related work. It is a starting point, **not** a legal freedom-to-operate or patentability opinion. Entries summarise titles/abstracts seen in search results; read the originals before relying on them.

| Source | Relevance to DSR |
|---|---|
| [US 10,696,321 B2 – System for modification of the steering ratio …](https://patents.google.com/patent/US10696321B2/en) | Steering ratio computed as a function of **steering-wheel angular speed** (mechanical variable-ratio system, not steer-by-wire). Directly related to DSR's velocity term. |
| [US 11,407,446 B2 – Method and device for operating a steering system …](https://patents.google.com/patent/US11407446B2/en) | Steer-by-wire; relates a desired transmission ratio to steering speed and takes the driver's steering torque into account. Related to DSR's velocity and torque terms. |
| [US 12,391,306 B2 – Steer-by-wire type steering device](https://patents.google.com/patent/US12391306B2/en) | Links steering gear ratio and operation angular velocity (mainly for reaction-force behaviour). |
| [US 6,799,105 B2 – Variable steering ratio control system and method](https://patents.google.com/patent/US6799105B2/en) | Steer-by-wire variable ratio from steering angle and vehicle speed. |
| Sterthoff, Henze, Küçükay, ["Vehicle handling improvements through Steer-by-Wire"](https://link.springer.com/article/10.1007/s41104-021-00079-0), Automotive and Engine Technology, 2021 | Speed-dependent variable ratio in steer-by-wire; evaluates handling benefits. |
| Klomp et al., ["Steer-by-wire – The challenge of angles and torque"](https://research.chalmers.se/publication/543606), Chalmers/Volvo Cars, 2023 | Variable steering ratio and haptic torque feedback in steer-by-wire. |

**Consequence for DSR:** making the steering ratio depend on steering-wheel angular velocity, and taking driver torque into account, **has prior art**. DSR therefore does **not** claim novelty for those ideas in themselves. What remains to be examined is whether DSR's specific *formulation* adds anything: an **incremental, bounded, hold-preserving, centre-consistent law** with **explicit Street/Sport/Drift parameter sets** and a command-envelope safety monitor. That question is open and needs a professional patent/literature review.

## Bibliographic references (search by title)

* J. Y. Hindiyeh and J. C. Gerdes, "Equilibrium Analysis of Drifting Vehicles for Control Design", ASME Dynamic Systems and Control Conference, 2009 — [search](https://scholar.google.com/scholar?q=Equilibrium+Analysis+of+Drifting+Vehicles+for+Control+Design).
* H. B. Pacejka, *Tire and Vehicle Dynamics*, Elsevier — [search](https://scholar.google.com/scholar?q=Pacejka+Tire+and+Vehicle+Dynamics).
* Studies on steer-by-wire fault tolerance and variable steering ratio design — [search](https://scholar.google.com/scholar?q=steer-by-wire+fault+tolerant+variable+steering+ratio).

## DSR-specific (this repository)

The DSR formulation — an incremental, bounded, hold-preserving law combining steering angle, angular velocity and driver torque, with Street/Sport/Drift modes — is the concept of **Szalony i Nie Pokonany**. Its novelty relative to the literature and patents is **unverified**. Contributors are invited to submit prior-art findings via the issue tracker.

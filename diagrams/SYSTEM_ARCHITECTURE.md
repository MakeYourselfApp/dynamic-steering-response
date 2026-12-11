# DSR System Architecture Diagrams

*Created by Szalony i Nie Pokonany — conceptual diagrams, not a validated design.*

## Block diagram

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

## Degradation ladder

```mermaid
stateDiagram-v2
  [*] --> FullDSR
  FullDSR --> NoTorqueTerm: torque sensor fault
  FullDSR --> NoDynamicTerms: velocity estimate implausible
  NoTorqueTerm --> NoDynamicTerms: further fault
  NoDynamicTerms --> LimpHome: sensor/actuator channel lost
  LimpHome --> ControlledStop: second fault
  ControlledStop --> [*]
```

## DSR law signal flow

```mermaid
flowchart TD
  TH["θ (angle)"] --> BASE["δ_base = θ/i(v)·(1+aθ|θ|/θmax)"]
  TH --> OM["ω filter"]
  TAU["τ (torque)"] --> G
  OM --> G["g = s(v)·(aω·tanh + aτ·tanh)"]
  V["v"] --> BASE
  V --> G
  G --> INT["Δ += g·dθ/i(v)"]
  INT --> CLP["clip |Δ| ≤ κ·s(v)·|δ_base|"]
  BASE --> SUM(("+"))
  CLP --> SUM
  SUM --> SAT["angle + rate limits"]
  SAT --> OUT["δ_cmd"]
```

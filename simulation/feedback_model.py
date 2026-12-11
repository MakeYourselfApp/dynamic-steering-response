#!/usr/bin/env python3
"""
DSR - illustrative steering-FEEL (force-feedback) model.  Created by Szalony i Nie Pokonany.

ILLUSTRATIVE ONLY - not a validated controller; do not connect to real hardware.

Two separate things in DSR:
  1. Control law: road wheels hold their angle when the driver stops moving (conceptual_model.py).
  2. Steering feel (this file): a gentle, conventional-car-like self-centering torque produced by the
     feedback actuator, with a "hold relief" that lowers it while the driver deliberately holds the
     wheel (roundabout, drift), so the wheel does not fight the hand.

Usage: python feedback_model.py   (prints a table, writes figures/fig6_steering_feel.png)
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

DEG = math.pi / 180.0
FIG_DIR = Path(__file__).resolve().parent / "figures"


@dataclass(frozen=True)
class Feel:
    name: str
    k_c: float       # centering torque scale at full speed [N m]      (hypothesis)
    relief: float    # max reduction of centering while holding, 0..1  (hypothesis)


STREET = Feel("Street", 3.0, 0.50)
SPORT = Feel("Sport", 3.5, 0.40)
DRIFT = Feel("Drift", 2.0, 0.70)
NO_RELIEF = Feel("Conventional-like (no hold relief)", 3.0, 0.0)

THETA_C = 60 * DEG      # saturation angle of centering torque
J, B = 0.04, 0.70       # wheel inertia [kg m^2], damping incl. feedback-motor damping [N m s/rad] (~critical)


def speed_factor(v: float) -> float:
    """Centering grows with speed and plateaus (self-aligning torque idea)."""
    return 0.4 + 0.6 * min(1.0, v / 20.0)


def simulate(feel: Feel, v: float = 15.0, hold_deg: float = 60.0, t_release: float = 6.0, t_end: float = 9.0):
    dt = 0.001
    t = np.arange(0.0, t_end, dt)
    th = np.zeros_like(t); om = np.zeros_like(t); tfb = np.zeros_like(t)
    td = np.zeros_like(t); gate = np.zeros_like(t)
    g = 0.0
    holding = False
    for k in range(1, len(t)):
        tt = t[k]
        target = hold_deg * DEG * min(1.0, tt / 1.5)                      # driver steers into the corner, then holds
        # driver: stiff arm (PD) until release, then hands off
        if tt < t_release:
            td[k] = 40.0 * (target - th[k - 1]) - 3.0 * om[k - 1]
            td[k] = max(-12.0, min(12.0, td[k]))
        # hold detector with hysteresis: slow motion + sustained torque + non-trivial angle
        slow = abs(om[k - 1]) < 10 * DEG
        if not holding and slow and abs(td[k]) > 0.3 and abs(th[k - 1]) > 10 * DEG:
            holding = True
        if holding and (not slow or abs(td[k]) < 0.1):
            holding = False
        g += ((1.0 if holding else 0.0) - g) * dt / (0.5 if holding else 0.15)   # slow engage, fast disengage
        gate[k] = g
        tfb[k] = -feel.k_c * speed_factor(v) * math.tanh(th[k - 1] / THETA_C) * (1.0 - feel.relief * g)
        acc = (td[k] + tfb[k] - B * om[k - 1]) / J
        om[k] = om[k - 1] + acc * dt
        th[k] = th[k - 1] + om[k] * dt
    return t, th, td, tfb, gate


def main() -> None:
    print("DSR steering-feel model - ILLUSTRATIVE ONLY")
    print(f"{'profile':<36} {'hold torque [N m]':>18} {'angle 2 s after release [deg]':>30}")
    runs = {}
    for f in (NO_RELIEF, STREET, SPORT, DRIFT):
        t, th, td, tfb, gate = simulate(f)
        i_hold = int(5.5 / 0.001)
        i_rel = int(8.0 / 0.001)
        runs[f.name] = (t, th, td, tfb, gate)
        print(f"{f.name:<36} {abs(td[i_hold]):>18.2f} {th[i_rel] / DEG:>30.1f}")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIG_DIR.mkdir(exist_ok=True)
    fig, ax = plt.subplots(3, 1, figsize=(9, 8.5), sharex=True)
    for name, (t, th, td, tfb, gate) in runs.items():
        ax[0].plot(t, th / DEG, label=name)
        ax[1].plot(t, np.abs(td), label=name)
        ax[2].plot(t, gate, label=name)
    ax[0].set_ylabel("steering wheel angle [deg]")
    ax[1].set_ylabel("driver torque |τ| [N m]")
    ax[2].set_ylabel("hold detector (0-1)")
    ax[2].set_xlabel("time [s]")
    ax[0].set_title("Roundabout: driver holds 60° at 15 m/s, hands off at 6 s\nILLUSTRATIVE - not a validated controller")
    ax[0].axvline(6.0, color="gray", ls=":"); ax[1].axvline(6.0, color="gray", ls=":")
    for a in ax:
        a.grid(alpha=0.3)
    ax[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig6_steering_feel.png", dpi=130)
    print(f"[ok] figure written to {FIG_DIR}")


if __name__ == "__main__":
    main()

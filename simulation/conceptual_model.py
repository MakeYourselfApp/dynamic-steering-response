#!/usr/bin/env python3
"""
Dynamic Steering Response (DSR) - illustrative conceptual simulation.

Created by: Szalony i Nie Pokonany

!! ILLUSTRATIVE ONLY !!
This script is NOT a validated vehicle controller, NOT production code and NOT
intended to control any real vehicle, actuator or ECU. All parameter values are
hypotheses chosen so that the plots are readable. See docs/MATHEMATICAL_MODEL.md.

Usage:
    python conceptual_model.py            # run checks, print examples, write figures
    python conceptual_model.py --no-plot  # checks and numeric examples only
    python conceptual_model.py --show     # also open interactive plot windows
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np

DEG = math.pi / 180.0
FIG_DIR = Path(__file__).resolve().parent / "figures"


# --------------------------------------------------------------------------- #
# Parameters (all values are HYPOTHESES requiring validation)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Params:
    name: str
    i0: float            # base steering ratio at v = 0   [-]  (wheel deg : road-wheel deg)
    i_slope: float       # ratio growth with speed          [-/(m/s)]
    theta_max: float     # max steering-wheel angle         [rad]
    a_theta: float       # progressive angle gain           [-]
    a_omega: float       # velocity gain                    [-]
    omega_ref: float     # velocity reference               [rad/s]
    a_tau: float         # torque gain                      [-]
    tau_ref: float       # torque reference                 [N m]
    kappa: float         # authority: max |Delta| / |delta_base|  [-]
    v0: float            # speed at which authority halves  [m/s]
    delta_max: float     # road-wheel angle limit           [rad]
    rate_max: float      # road-wheel rate limit            [rad/s]
    omega_tc: float = 0.02  # velocity filter time constant [s]
    evasive: float = 0.0    # high-speed evasive boost of the velocity term, 0..1 [-]
    ay_grip: float = 6.0    # assumed lateral-acceleration capability for the angle limit [m/s^2]


STREET = Params("Street", 14.0, 0.10, 450 * DEG, 0.00, 0.15, 400 * DEG, 0.10, 6.0, 0.10, 30.0, 35 * DEG, 150 * DEG, evasive=0.0, ay_grip=6.0)
SPORT = Params("Sport", 12.0, 0.08, 450 * DEG, 0.10, 0.35, 350 * DEG, 0.20, 6.0, 0.25, 40.0, 38 * DEG, 250 * DEG, evasive=0.5, ay_grip=8.0)
DRIFT = Params("Drift", 10.0, 0.05, 450 * DEG, 0.15, 0.60, 300 * DEG, 0.30, 6.0, 0.45, 60.0, 45 * DEG, 400 * DEG, evasive=0.5, ay_grip=10.0)
MODES = (STREET, SPORT, DRIFT)

# "Component" variants used to isolate the three DSR inputs (Sport baseline)
ANGLE_ONLY = replace(SPORT, name="DSR angle term only", a_omega=0.0, a_tau=0.0, kappa=1.0)
VELOCITY_ONLY = replace(SPORT, name="DSR velocity term only", a_theta=0.0, a_tau=0.0)
TORQUE_ONLY = replace(SPORT, name="DSR torque term only", a_theta=0.0, a_omega=0.0)


# --------------------------------------------------------------------------- #
# Model
# --------------------------------------------------------------------------- #
def ratio(p: Params, v: float) -> float:
    """Speed-dependent base steering ratio i(v)."""
    return p.i0 + p.i_slope * v


def authority(p: Params, v: float) -> float:
    """Speed attenuation s(v) in (0, 1]; reduces DSR authority at high speed."""
    return 1.0 / (1.0 + (v / p.v0) ** 2)


def evasive_authority(p: Params, v: float) -> float:
    """Authority of the velocity term: s(v) blended towards 1 above ~20 m/s (72 km/h) by `evasive`."""
    h = min(1.0, max(0.0, (v - 20.0) / 15.0))
    s = authority(p, v)
    return s + p.evasive * h * (1.0 - s)


WHEELBASE = 2.8     # m (assumed)
UNDERSTEER = 2.5    # allowance factor on the kinematic angle (assumed)


def grip_limit(p: Params, v: float) -> float:
    """Speed-dependent road-wheel angle limit from an assumed lateral-acceleration capability."""
    if v < 1.0:
        return p.delta_max
    return min(p.delta_max, UNDERSTEER * p.ay_grip * WHEELBASE / (v * v))


def fixed_ratio(theta: np.ndarray, ratio_fixed: float = 14.0) -> np.ndarray:
    """Conventional fixed-ratio steering: delta = theta / i."""
    return theta / ratio_fixed


def dsr(t: np.ndarray, theta: np.ndarray, tau: np.ndarray, v: float, p: Params) -> np.ndarray:
    """
    Incremental DSR law (conceptual).

        delta_b   = theta / i(v) * (1 + a_theta * |theta| / theta_max)
        g         = s(v) * ( a_omega*tanh(|omega|/omega_ref) + a_tau*tanh(|tau|/tau_ref) )
        dDelta    = g * dtheta / i(v)                      (integrates only while theta moves)
        Delta     = clip(Delta, -kappa*|delta_b|, +kappa*|delta_b|)
        delta_cmd = clip(delta_b + Delta, +-min(delta_max, grip_limit(v))), then rate-limited

    Properties by construction:
      * theta constant  ->  Delta, delta_b constant  ->  delta_cmd holds (the law adds no automatic return; steering feel is in feedback_model.py).
      * theta == 0      ->  |Delta| <= 0              ->  delta_cmd = 0  (centre consistency).
      * |delta_cmd - delta_b| <= kappa*|delta_b|      ->  bounded authority.
    """
    n = len(t)
    delta = np.zeros(n)
    big_delta = 0.0
    omega_f = 0.0
    i_v = ratio(p, v)
    s_v = authority(p, v)
    s_w = evasive_authority(p, v)
    d_lim = grip_limit(p, v)
    for k in range(1, n):
        dt = t[k] - t[k - 1]
        dtheta = theta[k] - theta[k - 1]
        alpha = dt / (p.omega_tc + dt)
        omega_f += alpha * (dtheta / dt - omega_f)          # low-pass velocity estimate

        g = (s_w * p.a_omega * math.tanh(abs(omega_f) / p.omega_ref)
             + s_v * p.a_tau * math.tanh(abs(tau[k]) / p.tau_ref))
        delta_b = theta[k] / i_v * (1.0 + p.a_theta * abs(theta[k]) / p.theta_max)

        big_delta += g * dtheta / i_v
        bound = p.kappa * s_w * abs(delta_b)
        big_delta = max(-bound, min(bound, big_delta))

        target = max(-d_lim, min(d_lim, delta_b + big_delta))
        step = max(-p.rate_max * dt, min(p.rate_max * dt, target - delta[k - 1]))
        delta[k] = delta[k - 1] + step
    return delta


# --------------------------------------------------------------------------- #
# Scenarios
# --------------------------------------------------------------------------- #
T_END, DT = 3.0, 0.001
T = np.arange(0.0, T_END + DT, DT)


def ramp_hold(peak_deg: float, t_start: float, t_ramp: float) -> np.ndarray:
    """Smooth (smoothstep) ramp from 0 to peak_deg, then hold."""
    x = np.clip((T - t_start) / t_ramp, 0.0, 1.0)
    return peak_deg * DEG * (x * x * (3.0 - 2.0 * x))


def reversal(amp_deg: float, t_start: float, t_swing: float) -> np.ndarray:
    """Left-to-right transition: 0 -> +amp -> -amp, each swing taking t_swing."""
    a = ramp_hold(amp_deg, t_start, t_swing)
    b = ramp_hold(2 * amp_deg, t_start + 0.8, t_swing)
    return a - b


def torque_from_motion(theta: np.ndarray, level: float) -> np.ndarray:
    """Crude driver-torque proxy: inertia/damping term + `level` * smoothed sign of velocity."""
    w = np.gradient(theta, T)
    return 0.4 * np.gradient(w, T) * 0.01 + 0.8 * w + level * np.tanh(w / 0.2)


# --------------------------------------------------------------------------- #
# Checks and numeric examples
# --------------------------------------------------------------------------- #
def run_checks() -> None:
    v = 15.0
    # 1. Hold property: after motion stops the commanded angle must not move.
    theta = ramp_hold(120, 0.3, 0.3)
    tau = torque_from_motion(theta, 4.0)
    out = dsr(T, theta, tau, v, SPORT)
    tail = out[int(2.0 / DT):]
    assert np.ptp(tail) < 1e-9, "hold property violated"
    # 2. Centre consistency: returning wheel to zero returns road wheels to zero.
    theta = reversal(90, 0.2, 0.2)
    theta[int(2.4 / DT):] = 0.0
    out = dsr(T, theta, torque_from_motion(theta, 4.0), v, DRIFT)
    assert abs(out[-1]) < 1e-9, "centre consistency violated"
    # 3. Hard limits: road-wheel angle and rate never exceed the mode limits.
    theta = ramp_hold(180, 0.2, 0.15)
    out = dsr(T, theta, torque_from_motion(theta, 6.0), v, DRIFT)
    assert np.max(np.abs(out)) <= DRIFT.delta_max + 1e-9, "angle limit violated"
    assert np.max(np.abs(np.diff(out))) / DT <= DRIFT.rate_max + 1e-6, "rate limit violated"
    print("[ok] hold property, centre consistency, angle/rate limits checked")


def print_examples() -> None:
    v = 15.0
    print("\nExample: wheel turned to 90 deg and held, v = 15 m/s (54 km/h), driver torque proxy included")
    print(f"{'ramp time':>10} {'fixed 14:1':>11} {'Street':>8} {'Sport':>8} {'Drift':>8}   (road-wheel angle, deg)")
    for t_ramp in (2.0, 0.5, 0.2, 0.1):
        theta = ramp_hold(90, 0.2, t_ramp)
        tau = torque_from_motion(theta, 4.0)
        row = [fixed_ratio(theta)[-1] / DEG] + [dsr(T, theta, tau, v, p)[-1] / DEG for p in MODES]
        print(f"{t_ramp:>9.1f}s {row[0]:>11.2f} {row[1]:>8.2f} {row[2]:>8.2f} {row[3]:>8.2f}")


V_HIGH = 150 / 3.6   # 41.7 m/s


def print_evasive() -> None:
    print(f"\nExample: 20 deg wheel input held, v = {V_HIGH * 3.6:.0f} km/h (road-wheel angle, deg)")
    print(f"{'ramp time':>10} {'fixed 14:1':>11} {'Street':>8} {'Sport':>8} {'Drift':>8}")
    print(f"{'limit':>10} {'-':>11} " + " ".join(f"{grip_limit(p, V_HIGH) / DEG:>8.2f}" for p in MODES))
    for t_ramp in (1.5, 0.15):
        theta = ramp_hold(20, 0.2, t_ramp)
        tau = torque_from_motion(theta, 4.0)
        row = [fixed_ratio(theta)[-1] / DEG] + [dsr(T, theta, tau, V_HIGH, p)[-1] / DEG for p in MODES]
        print(f"{t_ramp:>9.2f}s {row[0]:>11.2f} {row[1]:>8.2f} {row[2]:>8.2f} {row[3]:>8.2f}")


# --------------------------------------------------------------------------- #
# Plots
# --------------------------------------------------------------------------- #
def make_plots(show: bool) -> None:
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIG_DIR.mkdir(exist_ok=True)
    v = 15.0
    note = "ILLUSTRATIVE - not a validated controller"

    # Figure 1: speed of input (slow vs fast) at identical final angle
    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    for label, t_ramp, ls in (("slow input (1.5 s)", 1.5, "--"), ("fast input (0.15 s)", 0.15, "-")):
        theta = ramp_hold(90, 0.3, t_ramp)
        tau = torque_from_motion(theta, 4.0)
        ax[0].plot(T, theta / DEG, ls, label=label)
        ax[1].plot(T, fixed_ratio(theta) / DEG, ls, color="gray", alpha=0.6, label=f"fixed 14:1, {label}")
        ax[1].plot(T, dsr(T, theta, tau, v, SPORT) / DEG, ls, label=f"DSR Sport, {label}")
    ax[0].set_ylabel("steering wheel angle [deg]")
    ax[1].set_ylabel("road-wheel angle [deg]")
    ax[1].set_xlabel("time [s]")
    ax[0].set_title(f"Same final wheel angle, different input speed (v = {v:.0f} m/s)\n{note}")
    for a in ax:
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig1_input_speed_hold.png", dpi=130)

    # Figure 2: isolate angle / velocity / torque terms
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.5), sharey=True)
    theta = ramp_hold(120, 0.3, 0.25)
    cases = (
        ("Angle term", ANGLE_ONLY, 0.0),
        ("Velocity term", VELOCITY_ONLY, 0.0),
        ("Torque term (low vs high)", TORQUE_ONLY, None),
    )
    for a, (title, p, level) in zip(ax, cases):
        a.plot(T, fixed_ratio(theta) / DEG, color="gray", label="fixed 14:1")
        if level is None:
            for lv, ls in ((0.0, "--"), (8.0, "-")):
                a.plot(T, dsr(T, theta, torque_from_motion(theta, lv), v, p) / DEG, ls, label=f"DSR, torque level {lv:g} N m")
        else:
            a.plot(T, dsr(T, theta, torque_from_motion(theta, 4.0), v, p) / DEG, label="DSR")
        a.set_title(title)
        a.set_xlabel("time [s]")
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    ax[0].set_ylabel("road-wheel angle [deg]")
    fig.suptitle(f"Contribution of each DSR input (Sport parameters, v = {v:.0f} m/s) - {note}")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig2_term_isolation.png", dpi=130)

    # Figure 3: modes on a rapid steering reversal
    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    theta = reversal(100, 0.3, 0.18)
    tau = torque_from_motion(theta, 5.0)
    ax[0].plot(T, theta / DEG, color="k")
    ax[0].set_ylabel("steering wheel angle [deg]")
    ax[1].plot(T, fixed_ratio(theta) / DEG, color="gray", label="fixed 14:1")
    for p in MODES:
        ax[1].plot(T, dsr(T, theta, tau, v, p) / DEG, label=f"DSR {p.name}")
    ax[1].set_ylabel("road-wheel angle [deg]")
    ax[1].set_xlabel("time [s]")
    ax[0].set_title(f"Rapid steering reversal: Street vs Sport vs Drift (v = {v:.0f} m/s)\n{note}")
    for a in ax:
        a.grid(alpha=0.3)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig3_modes_reversal.png", dpi=130)

    # Figure 4: effective ratio map vs speed
    fig, ax = plt.subplots(figsize=(8, 4.5))
    vs = np.linspace(0, 70, 200)
    for p in MODES:
        ax.plot(vs * 3.6, [ratio(p, x) / (1 + p.kappa * authority(p, x)) for x in vs],
                label=f"{p.name}: minimum effective ratio (full authority)")
        ax.plot(vs * 3.6, [ratio(p, x) for x in vs], ":", color=ax.lines[-1].get_color())
    ax.set_xlabel("vehicle speed [km/h]")
    ax.set_ylabel("steering ratio [-]")
    ax.set_title(f"Base ratio (dotted) and quickest effective ratio (solid)\n{note}")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig4_ratio_vs_speed.png", dpi=130)

    # Figure 5: evasive input at 150 km/h - faster response, angle limited by assumed grip
    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    theta = ramp_hold(20, 0.3, 0.15) - ramp_hold(20, 1.5, 0.3)
    tau = torque_from_motion(theta, 4.0)
    ax[0].plot(T, theta / DEG, color="k")
    ax[0].set_ylabel("steering wheel angle [deg]")
    ax[1].plot(T, fixed_ratio(theta) / DEG, color="gray", label="fixed 14:1")
    for p in (SPORT, DRIFT):
        l, = ax[1].plot(T, dsr(T, theta, tau, V_HIGH, p) / DEG, label=f"DSR {p.name}")
        ax[1].axhline(grip_limit(p, V_HIGH) / DEG, color=l.get_color(), ls=":", lw=1)
    ax[1].set_ylabel("road-wheel angle [deg]")
    ax[1].set_xlabel("time [s]")
    ax[0].set_title(f"Evasive input at {V_HIGH * 3.6:.0f} km/h: faster response, angle capped by assumed grip (dotted)\n{note}")
    for a in ax:
        a.grid(alpha=0.3)
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig5_evasive_high_speed.png", dpi=130)

    print(f"[ok] figures written to {FIG_DIR}")
    if show:
        plt.show()


def main() -> None:
    ap = argparse.ArgumentParser(description="DSR illustrative simulation (not a vehicle controller)")
    ap.add_argument("--no-plot", action="store_true")
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()
    print("DSR conceptual simulation - ILLUSTRATIVE ONLY, not a validated vehicle controller.")
    run_checks()
    print_examples()
    print_evasive()
    if not args.no_plot:
        make_plots(args.show)


if __name__ == "__main__":
    main()

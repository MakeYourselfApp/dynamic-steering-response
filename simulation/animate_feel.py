#!/usr/bin/env python3
"""
DSR steering-feel animation (Drift scenario).  Created by Szalony i Nie Pokonany.
ILLUSTRATIVE ONLY - not a validated controller.

Three steering wheels, same driver: holds a 45 deg drift angle, relaxes the grip, wheel returns.
  1) earlier light version   2) realistic centering, no intent logic   3) realistic + intent-aware (DSR Drift)
Bars show the torque the driver must apply and the centering torque of the feedback actuator.

Usage: python animate_feel.py        -> figures/dsr_feel_en.(gif|mp4), figures/dsr_feel_vertical_en.(gif|mp4)
"""
import math
import shutil
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, Rectangle
from PIL import Image

import feedback_model as fm

DEG = fm.DEG
OUT = Path(__file__).resolve().parent / "figures"
FPS, T_END = 20, 9.0

PROFILES = [
    ("Earlier light version", fm.Feel("light", 2.0, 0.70, 0.0), "#6b6b6b"),
    ("Realistic, no intent logic", fm.Feel("plain", 4.0, 0.0, 0.0), "#e8710a"),
    ("DSR Drift: realistic + intent-aware", fm.DRIFT, "#1a9850"),
]
RUNS = [fm.simulate(f, hold_deg=45.0, t_release=5.0, t_end=T_END, taper=1.0) for _, f, _ in PROFILES]


def phase(tt):
    if tt < 1.5: return "Driver steers into the drift angle (45 deg)"
    if tt < 5.0: return "Driver HOLDS the angle - centering pull is eased"
    if tt < 6.0: return "Driver relaxes the grip"
    return "Wheel returns to centre - pull is boosted while returning"


def render(vertical):
    W, H, dpi = (540, 960, 100) if vertical else (960, 540, 100)
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi, facecolor="white")
    fs = (lambda s: s * 0.8) if vertical else (lambda s: s)
    if vertical:
        cols = [[0.0 + 0.335 * i, 0.50, 0.33, 0.30] for i in range(3)]
        bars = [[0.02 + 0.335 * i, 0.30, 0.29, 0.17] for i in range(3)]
        rg = [0.12, 0.10, 0.84, 0.15]
    else:
        cols = [[0.02 + 0.325 * i, 0.40, 0.30, 0.38] for i in range(3)]
        bars = [[0.05 + 0.325 * i, 0.265, 0.24, 0.12] for i in range(3)]
        rg = [0.08, 0.115, 0.88, 0.13]
    fig.text(0.5, 0.968, "DSR Drift mode - steering feel (illustrative concept by Szalony i Nie Pokonany)",
             ha="center", va="center", fontsize=fs(10.5), weight="bold")
    ph = fig.text(0.5, 0.925, "", ha="center", va="center", fontsize=fs(11.5), color="#b00020", weight="bold")
    fig.text(0.5, 0.008, "Illustrative - NOT a validated controller. Force on the steering wheel only; the driver can always overpower it.",
             ha="center", va="bottom", fontsize=fs(6.8 if vertical else 7.5), color="#555")

    items = []
    for (name, feel, col), rect, brect in zip(PROFILES, cols, bars):
        ax = fig.add_axes(rect); ax.set_xlim(-1.7, 1.7); ax.set_ylim(-1.9, 2.2); ax.set_aspect("equal"); ax.axis("off")
        ax.add_patch(Circle((0, 0), 1.2, fill=False, lw=6, color="#222"))
        ax.add_patch(Circle((0, 0), 0.26, fc="#222"))
        ax.plot([0, 0], [1.36, 1.6], color="#b00020", lw=3)
        sp = [ax.plot([], [], color="#222", lw=5, solid_capstyle="round")[0] for _ in range(3)]
        mk, = ax.plot([], [], color="#d62728", lw=8, solid_capstyle="butt")
        ax.text(0, 2.15, name, ha="center", va="top", fontsize=fs(8.2), weight="bold", color=col)
        ang = ax.text(0, -1.5, "", ha="center", va="top", fontsize=fs(12), weight="bold")
        state = ax.text(0, -1.9, "", ha="center", va="top", fontsize=fs(7.5), color="#333")
        arrow = ax.annotate("", xy=(0, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=col, lw=3))
        b = fig.add_axes(brect); b.set_xlim(0, 5); b.set_ylim(0, 2); b.axis("off")
        b.text(0, 1.95, "driver torque", fontsize=fs(6.5), va="top"); b.text(0, 0.95, "centering torque", fontsize=fs(6.5), va="top")
        b.add_patch(Rectangle((0, 1.3), 5, 0.35, fill=False, ec="#999", lw=0.8)); b.add_patch(Rectangle((0, 0.3), 5, 0.35, fill=False, ec="#999", lw=0.8))
        bd = b.add_patch(Rectangle((0, 1.3), 0, 0.35, fc="#222")); bc = b.add_patch(Rectangle((0, 0.3), 0, 0.35, fc=col))
        items.append((sp, mk, ang, state, arrow, bd, bc, ax))

    g = fig.add_axes(rg)
    for (name, _, col), (t, th, td, tfb, gate) in zip(PROFILES, RUNS):
        g.plot(t, th / DEG, color=col, lw=1.6)
    g.set_xlim(0, T_END); g.set_ylabel("wheel [deg]", fontsize=fs(7)); g.set_xlabel("time [s]", fontsize=fs(7))
    g.grid(alpha=0.3); g.tick_params(labelsize=fs(7))
    cur = g.axvline(0, color="#d62728", lw=1.5)

    frames = []
    for tt in np.arange(0, T_END, 1.0 / FPS):
        k = int(round(tt / 0.001))
        ph.set_text(phase(tt))
        for (name, feel, col), (t, th, td, tfb, gate), (sp, mk, ang, state, arrow, bd, bc, ax) in zip(PROFILES, RUNS, items):
            a_ = th[k]
            for n, s in enumerate(sp):
                a0 = -a_ + math.radians((180, 0, 270)[n])
                s.set_data([0, 1.2 * math.cos(a0)], [0, 1.2 * math.sin(a0)])
            am = -a_ + math.pi / 2
            mk.set_data([1.12 * math.cos(am), 1.28 * math.cos(am)], [1.12 * math.sin(am), 1.28 * math.sin(am)])
            ang.set_text(f"{math.degrees(a_):.0f} deg")
            w = (th[min(k + 25, len(th) - 1)] - th[max(k - 25, 0)]) / 0.05
            towards = w * a_ < 0 and abs(w) > 20 * DEG and abs(a_) > 5 * DEG
            if gate[k] > 0.5 and feel.relief > 0:
                state.set_text("holding: pull eased")
            elif towards and feel.assist > 0:
                state.set_text("returning: pull boosted")
            else:
                state.set_text("centering pull")
            # centering torque arrow on the rim (tangential), length ~ torque
            m = abs(tfb[k]); sgn = -1 if tfb[k] > 0 else 1
            ex = 1.2 * math.cos(am); ey = 1.2 * math.sin(am)
            tx, ty = -math.sin(am) * sgn, math.cos(am) * sgn
            L_ = 0.35 * m
            arrow.xy = (ex + tx * L_, ey + ty * L_); arrow.set_position((ex, ey))
            bd.set_width(min(5, abs(td[k])) * 1.0); bc.set_width(min(5, m) * 1.0)
        cur.set_xdata([tt, tt])
        fig.canvas.draw()
        frames.append(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
    plt.close(fig)
    return frames


def save(frames, stem):
    OUT.mkdir(exist_ok=True)
    imgs = [Image.fromarray(f) for f in frames]
    gif = OUT / f"{stem}.gif"
    imgs[0].save(gif, save_all=True, append_images=imgs[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    print("saved", gif.name, f"{gif.stat().st_size / 1e6:.1f} MB")
    ff = shutil.which("ffmpeg")
    if ff:
        h, w = frames[0].shape[:2]
        p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
                              str(OUT / f"{stem}.mp4")], stdin=subprocess.PIPE)
        for f in frames:
            p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait()


if __name__ == "__main__":
    save(render(False), "dsr_feel_en")
    save(render(True), "dsr_feel_vertical_en")

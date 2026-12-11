#!/usr/bin/env python3
"""
DSR - animacja ilustracyjna (widok z góry) / illustrative animation (top view).
Autor koncepcji / Created by: Szalony i Nie Pokonany

ILUSTRACJA - to NIE jest zwalidowany sterownik pojazdu.
ILLUSTRATIVE ONLY - not a validated vehicle controller.

Pokazuje ten sam ruch kierownicą i trzy reakcje kół: stałe przełożenie 14:1,
DSR Sport i DSR Drift. Wymaga: numpy, matplotlib, pillow (opcjonalnie ffmpeg -> MP4).

Użycie:  python animate.py
Wynik:   figures/dsr_animacja_pl.gif, figures/dsr_animacja_pionowa_pl.gif (+ .mp4 jeśli jest ffmpeg)
"""
import math
import shutil
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Rectangle
from PIL import Image

import conceptual_model as cm

DEG = cm.DEG
OUT = Path(__file__).resolve().parent / "figures"
V = 15.0                      # m/s (54 km/h)
FPS = 20
T_END = 10.5
t = np.arange(0.0, T_END + 0.001, 0.001)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


import sys
SCEN = "evasive" if "evasive" in sys.argv[1:] else "basic"
MAG = 1.0
if SCEN == "basic":
    # wolny skręt -> powrót -> SZYBKI skręt -> powrót. Ten sam kąt końcowy: 90°.
    theta = 90 * DEG * (smooth((t - 0.5) / 2.0) - smooth((t - 3.5) / 2.0)
                        + smooth((t - 6.5) / 0.2) - smooth((t - 8.3) / 0.25))
else:
    # 150 km/h: spokojna jazda (8°), nagły unik (do 28° w 0.15 s), powrót, wolny powrót do 0
    V = 150 / 3.6
    MAG = 6.0   # kąty kół są małe - rysowane x6 dla czytelności
    theta = DEG * (8 * smooth((t - 0.5) / 2.0) + 20 * smooth((t - 4.0) / 0.15)
                   - 20 * smooth((t - 5.5) / 0.2) - 8 * smooth((t - 6.5) / 2.0))
w = np.gradient(theta, t)
tau = 0.8 * w + 4.0 * np.tanh(w / 0.2)                 # prosty zamiennik momentu (ilustracja)

LANG = "en"
TXT = {
 "en": dict(fixed="Fixed ratio 14:1", sport="DSR - Sport mode", drift="DSR - Drift mode",
  title="Dynamic Steering Response (DSR) - concept by Szalony i Nie Pokonany",
  foot="Illustrative concept - NOT a validated controller. Not for use in road vehicles.",
  wheel="Steering wheel", wheels="wheels: ", turn="{:.2f} turn", dec=".",
  ylab_sw="wheel [deg]", ylab_rw="road [deg]", xlab="time [s]",
  p0="Start: steering wheel straight", p1="SLOW turn to the right", p2="Wheel held - road wheels hold their angle",
  p3="Slow return", p4="Wheel straight", p5="FAST turn - same 90 deg wheel angle!",
  p6="Wheel held - DSR keeps the larger road-wheel angle", p7="Fast return",
  e0="150 km/h: straight ahead", e1="150 km/h: gentle, slow steering input", e2="OBSTACLE! Sudden fast steering input",
  e3="Wheel held - DSR keeps a slightly larger angle, capped by grip", e4="Fast return", e5="Slow return to straight",
  mag="road-wheel angles drawn x6 for visibility", speed="Speed: 150 km/h",),
 "pl": dict(fixed="Stałe przełożenie 14:1", sport="DSR – tryb Sport", drift="DSR – tryb Drift",
  title="Dynamic Steering Response (DSR) - concept by Szalony i Nie Pokonany",
  foot="Illustrative concept - NOT a validated controller. Not for use in road vehicles.",
  wheel="Kierownica", wheels="koła: ", turn="{:.2f} obrotu", dec=",",
  ylab_sw="wheel [deg]", ylab_rw="road [deg]", xlab="time [s]",
  p0="Start: kierownica prosto", p1="WOLNY ruch kierownicą w prawo", p2="Trzymamy kierownicę – koła też trzymają kąt",
  p3="Wolny powrót kierownicy", p4="Kierownica prosto", p5="SZYBKI ruch kierownicą – ten sam kąt 90°!",
  p6="Trzymamy kierownicę – DSR dalej trzyma większy kąt kół", p7="Szybki powrót",
  e0="150 km/h: prosto", e1="150 km/h: delikatny, wolny ruch kierownicą", e2="PRZESZKODA! Nagły, szybki ruch kierownicą",
  e3="Trzymamy kierownicę – DSR daje nieco większy kąt, ograniczony przyczepnością", e4="Szybki powrót", e5="Wolny powrót do prostej",
  mag="kąty kół rysowane x6 dla czytelności", speed="Prędkość: 150 km/h",),
}
def L(k): return TXT[LANG][k]

def series():
    return [
        (L("fixed"), cm.fixed_ratio(theta), "#6b6b6b"),
        (L("sport"), cm.dsr(t, theta, tau, V, cm.SPORT), "#e8710a"),
        (L("drift"), cm.dsr(t, theta, tau, V, cm.DRIFT), "#1a9850"),
    ]


def phase_text(tt):
    if SCEN == "evasive":
        k = 0 if tt < 0.5 else 1 if tt < 3.9 else 2 if tt < 4.2 else 3 if tt < 5.5 else 4 if tt < 6.5 else 5
        return L(f"e{k}")
    k = 0 if tt < 0.5 else 1 if tt < 2.5 else 2 if tt < 3.5 else 3 if tt < 5.5 else 4 if tt < 6.5 else 5 if tt < 6.7 else 6 if tt < 8.3 else 7
    return L(f"p{k}")


def car_patches(ax, ang, color):
    ax.set_xlim(-2.6, 2.6); ax.set_ylim(-3.6, 4.7); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(FancyBboxPatch((-1.0, -2.3), 2.0, 4.6, boxstyle="round,pad=0.0,rounding_size=0.5",
                                fc="#dfe6ee", ec="#33414f", lw=2))
    ax.add_patch(Rectangle((-0.8, 0.5), 1.6, 0.8, fc="#9fb4c8", ec="#33414f", lw=1))   # przednia szyba
    ax.add_patch(Rectangle((-0.8, -1.6), 1.6, 0.6, fc="#9fb4c8", ec="#33414f", lw=1))  # tylna szyba
    wheels = []
    for x, y, front in ((-1.15, 1.45, True), (1.15, 1.45, True), (-1.15, -1.45, False), (1.15, -1.45, False)):
        patch = Rectangle((-0.17, -0.42), 0.34, 0.84, fc="#222", ec="k", lw=1)
        ax.add_patch(patch)
        wheels.append((patch, x, y, front))
    arrows = [ax.plot([], [], color=color, lw=2.5)[0] for _ in range(2)]
    return wheels, arrows


def place_wheels(ax, wheels, arrows, d, color):
    tf = matplotlib.transforms.Affine2D
    for i, (patch, x, y, front) in enumerate(wheels):
        a = -d if front else 0.0
        patch.set_transform(tf().rotate(a).translate(x, y) + ax.transData)
        patch.set_facecolor(color if front else "#222")
    for j, ar in enumerate(arrows):
        x, y = wheels[j][1], wheels[j][2]
        ar.set_data([x, x + 1.3 * math.sin(d)], [y, y + 1.3 * math.cos(d)])


def render(vertical: bool):
    SERIES = series()
    W, H, dpi = (540, 960, 100) if vertical else (960, 540, 100)
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi, facecolor="white")
    fs = (lambda s: s * 0.8) if vertical else (lambda s: s)
    if vertical:
        r_title, r_phase = (0.5, 0.972), (0.5, 0.94)
        r_wheel = [0.20, 0.62, 0.60, 0.27]
        r_cars = [[0.00 + 0.335 * i, 0.30, 0.33, 0.34] for i in range(3)]
        r_g1, r_g2 = [0.12, 0.185, 0.84, 0.07], [0.12, 0.055, 0.84, 0.115]
    else:
        r_title, r_phase = (0.5, 0.965), (0.5, 0.905)
        r_wheel = [0.02, 0.36, 0.22, 0.50]
        r_cars = [[0.25 + 0.255 * i, 0.34, 0.25, 0.54] for i in range(3)]
        r_g1, r_g2 = [0.08, 0.25, 0.88, 0.06], [0.08, 0.105, 0.88, 0.135]

    fig.text(*r_title, L("title"),
             ha="center", va="center", fontsize=fs(11), weight="bold")
    ph = fig.text(*r_phase, "", ha="center", va="center", fontsize=fs(12), color="#b00020", weight="bold")
    fig.text(0.5, 0.008, (L("speed") + "  |  " + L("mag") + ("\n" if vertical else "  |  ") if SCEN == "evasive" else "") + L("foot"),
             ha="center", va="bottom", fontsize=fs(6.8 if SCEN == "evasive" else 7.5), color="#555")

    # kierownica
    ax = fig.add_axes(r_wheel); ax.set_xlim(-1.7, 1.7); ax.set_ylim(-2.3, 1.9); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((0, 0), 1.2, fill=False, lw=7, color="#222"))
    ax.add_patch(Circle((0, 0), 0.28, fc="#222"))
    ax.plot([0, 0], [1.38, 1.62], color="#b00020", lw=3)                       # stały znacznik odniesienia
    spokes = [ax.plot([], [], color="#222", lw=6, solid_capstyle="round")[0] for _ in range(3)]
    mark, = ax.plot([], [], color="#d62728", lw=9, solid_capstyle="butt")      # czerwony znacznik 12:00 na obręczy
    arc_holder = []
    sw_title = ax.text(0, 1.82, L("wheel"), ha="center", fontsize=fs(10), weight="bold")
    sw_txt = ax.text(0, -1.65, "", ha="center", va="top", fontsize=fs(15), weight="bold")
    sw_sub = ax.text(0, -2.2, "", ha="center", va="top", fontsize=fs(9), color="#444")

    # samochody
    car_axes = []
    for rect, (name, _, col) in zip(r_cars, SERIES):
        a = fig.add_axes(rect)
        wheels, arrows = car_patches(a, 0, col)
        a.text(0, 4.6, name, ha="center", va="top", fontsize=fs(9.5), weight="bold", color=col)
        txt = a.text(0, -3.0, "", ha="center", va="top", fontsize=fs(14), weight="bold", color=col)
        car_axes.append((a, wheels, arrows, txt, col))

    # wykresy
    g1 = fig.add_axes(r_g1); g2 = fig.add_axes(r_g2)
    g1.plot(t, theta / DEG, color="k", lw=1.5); g1.set_ylabel(L("ylab_sw"), fontsize=fs(7))
    for name, d, col in SERIES:
        g2.plot(t, d / DEG, color=col, lw=1.6)
    g2.set_ylabel(L("ylab_rw"), fontsize=fs(7)); g2.set_xlabel(L("xlab"), fontsize=fs(7))
    for g in (g1, g2):
        g.set_xlim(0, T_END); g.grid(alpha=0.3); g.tick_params(labelsize=fs(7))
    g1.set_xticklabels([])
    cur = [g.axvline(0, color="#d62728", lw=1.5) for g in (g1, g2)]

    frames = []
    for tt in np.arange(0, T_END, 1.0 / FPS):
        k = int(round(tt / 0.001))
        th = theta[k]
        ph.set_text(phase_text(tt))
        for n, s in enumerate(spokes):
            a0 = -th + math.radians((180, 0, 270)[n])
            s.set_data([0, 1.2 * math.cos(a0)], [0, 1.2 * math.sin(a0)])
        am = -th + math.pi / 2
        mark.set_data([1.12 * math.cos(am), 1.28 * math.cos(am)], [1.12 * math.sin(am), 1.28 * math.sin(am)])
        for p in arc_holder: p.remove()
        arc_holder.clear()
        if abs(th) > 1e-3:
            lo, hi = sorted((90, 90 - math.degrees(th)))
            arc_holder.append(ax.add_patch(Arc((0, 0), 3.0, 3.0, theta1=lo, theta2=hi, color="#d62728", lw=3)))
        sw_txt.set_text(f"{math.degrees(th):.0f}°")
        sw_sub.set_text(L("turn").format(abs(th) / (2 * math.pi)).replace(".", L("dec")))
        for (a, wheels, arrows, txt, col), (_, d, _) in zip(car_axes, SERIES):
            place_wheels(a, wheels, arrows, d[k] * MAG, col)
            txt.set_text(f"{L('wheels')}{math.degrees(d[k]):.1f}°".replace(".", L("dec")))
        for c in cur: c.set_xdata([tt, tt])
        fig.canvas.draw()
        frames.append(np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy())
    plt.close(fig)
    return frames


def save(frames, stem):
    OUT.mkdir(exist_ok=True)
    imgs = [Image.fromarray(f) for f in frames]
    gif = OUT / f"{stem}.gif"
    imgs[0].save(gif, save_all=True, append_images=imgs[1:], duration=int(1000 / FPS), loop=0, optimize=True)
    print("zapisano", gif, f"{gif.stat().st_size / 1e6:.1f} MB")
    ff = shutil.which("ffmpeg")
    if ff:
        h, w = frames[0].shape[:2]
        mp4 = OUT / f"{stem}.mp4"
        p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                              "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], stdin=subprocess.PIPE)
        for f in frames:
            p.stdin.write(f.tobytes())
        p.stdin.close(); p.wait()
        print("zapisano", mp4)


if __name__ == "__main__":
    import sys
    for LANG in ([x for x in sys.argv[1:] if x in ("en", "pl")] or ["en", "pl"]):
        base = "dsr_evasive" if SCEN == "evasive" else "dsr_animation"
        if SCEN != "evasive" or not (OUT / f"dsr_evasive_{LANG}.mp4").exists():
            save(render(False), f"{base}_{LANG}")
        save(render(True), f"{base}_vertical_{LANG}")

# DSR Simulation

*Created by Szalony i Nie Pokonany.*

> **Illustrative only.** `conceptual_model.py` is **not** a validated vehicle controller and is **not** intended to control any real vehicle, actuator or ECU. Do not connect it to hardware.

## Run
```bash
pip install -r requirements.txt
python conceptual_model.py            # runs built-in property checks, prints examples, writes figures/
python conceptual_model.py --no-plot  # no figures
python conceptual_model.py --show     # open plot windows
```

## What it demonstrates
* **Fig. 1** — same final wheel angle, slow vs. fast input; DSR holds the angle after input stops.
* **Fig. 2** — contribution of the angle, velocity and torque terms separately.
* **Fig. 3** — Street vs. Sport vs. Drift on a rapid steering reversal.
* **Fig. 4** — base ratio and quickest effective ratio vs. speed.
* **Animation** — `figures/dsr_animation_en.gif` (landscape) and `dsr_animation_vertical_en.mp4` (9:16, for social media); Polish versions: `*_pl.*`. Shows steering-wheel angle and road-wheel angle in real time.

* **Fig. 5** — evasive input at 150 km/h: faster response, angle capped by an assumed grip limit.
* **Evasive animation** — `figures/dsr_evasive_en.gif` and `dsr_evasive_vertical_en.mp4` (`python animate.py evasive en`; road-wheel angles drawn ×6 for visibility).

* **Fig. 6** — steering feel (`feedback_model.py`): holding 60° on a roundabout and letting go; hold relief per mode.

* **Steering-feel animation** — `figures/dsr_feel_en.gif`, `dsr_feel_vertical_en.mp4` (`python animate_feel.py`).

Built-in checks: hold property, centre consistency, angle and rate limits.

## Figures
![fig1](figures/fig1_input_speed_hold.png)
![fig2](figures/fig2_term_isolation.png)
![fig3](figures/fig3_modes_reversal.png)
![fig4](figures/fig4_ratio_vs_speed.png)
![fig5](figures/fig5_evasive_high_speed.png)
![fig6](figures/fig6_steering_feel.png)

## Caveats
No vehicle, tyre, actuator or driver model; torque is a crude proxy; parameters are hypotheses. See [../docs/LIMITATIONS.md](../docs/LIMITATIONS.md).

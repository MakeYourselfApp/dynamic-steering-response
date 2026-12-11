# Driving Modes

*Dynamic Steering Response (DSR) — created by Szalony i Nie Pokonany. Status: Experimental Concept. All values are hypotheses.*

Modes select parameter sets for the same DSR law ([MATHEMATICAL_MODEL.md](MATHEMATICAL_MODEL.md)). Every mode keeps the hold property and centre consistency.

| | Street | Sport | Drift |
|---|---|---|---|
| Goal | Smooth, predictable, comfortable | Direct, faster dynamics | Rapid reversals, responsive driver countersteer |
| Base ratio `i₀` | 14 | 12 | 10 |
| Authority `κ` | 0.10 | 0.25 | 0.45 |
| Velocity gain `a_ω` | 0.15 | 0.35 | 0.60 |
| Torque gain `a_τ` | 0.10 | 0.20 | 0.30 |
| Road-wheel rate limit | 150 °/s | 250 °/s | 400 °/s |
| Road-wheel angle limit | 35° | 38° | 45° |
| Speed attenuation `v₀` | 30 m/s | 40 m/s | 60 m/s |
| High-speed evasive boost `e` | 0 | 0.5 | 0.5 |
| Assumed lateral capability `a_y` | 6 m/s² | 8 m/s² | 10 m/s² |

## Street Mode
Conservative response; small dynamic contribution; strong speed attenuation. Prioritises stability and comfort. Default mode on every ignition cycle.

## Sport Mode
More direct base ratio and noticeably higher sensitivity to quick inputs. Intended for spirited driving on suitable roads or track.

## Drift Mode
Designed for rapid steering reversals: higher rate limit, larger authority, more weight on velocity and torque. It **allows rapid steering-angle changes within validated safety limits**.

**Drift Mode does not countersteer automatically.** The driver does all steering. Any future automatic countersteer assistance would be a **separate, explicitly enabled, independently validated control-assistance feature** — it is *not* part of DSR and not proposed here.

Intended for closed courses only. Concept-level safeguards: selectable only when stationary or at low speed, clear indication, reverts to Street on the next ignition cycle, and respects stability-system status flags.

## Figures
See `simulation/figures/fig3_modes_reversal.png` and `fig4_ratio_vs_speed.png` (illustrative).

## Steering feel per mode
Self-centering torque and hold relief differ by mode (Street 3.0 N·m / 0.50, Sport 3.5 N·m / 0.40, Drift 4.0 N·m / 0.30 with intent-aware return assist). Drift uses realistic, car-like centering that eases while you hold the angle and is boosted slightly when you move towards centre; it only shapes force on the wheel and never steers by itself. See [STEERING_FEEL.md](STEERING_FEEL.md).

## High-speed behaviour
At highway and track speeds all modes reduce the dynamic contribution and cap the road-wheel angle by an assumed grip limit. Street adds no evasive boost; Sport and Drift restore part of the quick-input response so that a sudden evasive input is answered faster, still within the grip cap. See [MATHEMATICAL_MODEL.md](MATHEMATICAL_MODEL.md#3b-high-speed-evasive-input-hypothesis).

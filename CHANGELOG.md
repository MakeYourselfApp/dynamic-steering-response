# Changelog

All notable changes are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.3.3] - 2026-12-11
### Added
- Roadmap in README.

## [0.3.2] - 2026-12-11
### Added
- Steering-feel animation for Drift mode (`simulation/animate_feel.py`).

## [0.3.1] - 2026-12-11
### Changed
- Drift mode: realistic self-centering with intent-aware modulation (hold relief, return assist); documented boundary against automatic countersteer.

## [0.3.0] - 2026-12-11
### Added
- Steering-feel model: gentle car-like self-centering with mode-dependent hold relief (`docs/STEERING_FEEL.md`, `simulation/feedback_model.py`).
### Changed
- Clarified that the DSR control law adds no automatic return while the steering feel remains car-like.

## [0.2.0] - 2026-12-11
### Added
- High-speed evasive-input behaviour: partial evasive boost of the velocity term and a speed-dependent, grip-based road-wheel angle limit; new figure and animation; docs updated.

## [0.1.1] - 2026-12-11
### Added
- Animated comparison (`simulation/animate.py`), discussion link in README.

## [0.1.0] - 2026-12-11
### Added
- Initial public release of the DSR experimental concept by Szalony i Nie Pokonany.
- Documentation: vision, architecture, mathematical model, driving modes, safety engineering, limitations, future research.
- Illustrative Python simulation and figures (not a validated controller).
- References and prior-art starting points.

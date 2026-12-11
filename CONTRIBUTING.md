# Contributing to DSR

*Dynamic Steering Response — created by Szalony i Nie Pokonany.*

Thank you for helping evolve this experimental concept. Useful contributions include: critique of the model, prior-art findings, vehicle-dynamics analysis, improved simulations, driver-in-the-loop study designs, documentation fixes.

## Ground rules
1. **Safety first.** No instructions for fitting DSR to road vehicles, for bypassing safety systems, or code meant to control real hardware.
2. **Separate fact from hypothesis.** Mark established engineering principles vs. DSR hypotheses.
3. **No invented claims.** Do not add made-up results, authorities, certifications, patents or affiliations. Cite sources with working links.
4. **Preserve attribution.** The concept's creator is Szalony i Nie Pokonany; keep attribution in README and relevant docs. Contributors are credited via git history.
5. By contributing you agree your work is released under the repository's MIT License.

## Workflow
1. Open an issue to discuss larger changes.
2. Fork, create a branch, make focused commits.
3. If you change the model, update `docs/MATHEMATICAL_MODEL.md` and run `python simulation/conceptual_model.py` (its built-in checks must pass).
4. Open a pull request using the template.

## Style
Professional technical English, SI units, consistent symbols as defined in `docs/MATHEMATICAL_MODEL.md`. Python: PEP 8, type hints where practical.

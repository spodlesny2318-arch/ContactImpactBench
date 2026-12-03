# Reproducibility

From a clean source tree with a dedicated Python environment:

```sh
python -m pip install build pytest
python -m build
python ci_check.py
```

Ensure `dist/` contains exactly one wheel. The driver installs it, tests outside the checkout using the supplied fixtures, verifies the historical archive, audits K and D, and verifies expected fault/invalid-input exit codes. Logs and JSON are written to `verification-ci/`. The GitHub workflow uses Windows and Ubuntu with Python 3.10–3.14. Capture logs and retain the source, wheel and sdist hashes separately; the outer RC archive SHA256SUMS.txt is not the historical provenance manifest or a self-referential checksum.

To rerun legacy examples, install the wheel then execute `examples/01_reduced_impact.py`, `02_independent_normal.py`, and `03_distributed_friction.py`. For hybrid examples see QUICKSTART.md. The optional C++ fixture regeneration requires g++ and its documented headers, and a new output directory: `python evidence/generator/regenerate.py regenerated`. Do not overwrite the archived fixtures. Separate research archives preserve historical development and external comparisons.

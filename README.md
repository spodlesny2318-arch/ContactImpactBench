# ContactImpactBench 0.2.0rc1

Research release candidate for verification of single sphere–plane compliant impacts. MIT licensed. Not experimental validation or a general-purpose contact engine. Cloud CI and final publication are pending.

## Install and run
Python >=3.10 (proposed CI matrix 3.10–3.14), NumPy >=1.24, SciPy >=1.10. Use a dedicated environment. From the repository root, `python -m pip install .` or install the supplied wheel with `python -m pip install dist/contactimpactbench-0.2.0rc1-py3-none-any.whl`. The legacy API and commands `contactimpactbench impact`, `normal`, `friction`, `verify`, `env` retain their 0.1.4 semantics; they reproduce historical numerical benchmarks, not the new event-resolved model. For new calculations use:

```sh
python -m cib_a5 simulate examples/hybrid/slide.json --step-us 5 --out trial
python -m cib_a5 audit trial.csv trial.json --full --out trial_audit.json
python -m cib_a5 friction 1 0.5 --nodes 64
```

`contactimpactbench-hybrid` is the equivalent console entry point. For a new K calculation use `examples/hybrid/kelvin.json`. `--out` for simulate is a file stem; existing outputs can be overwritten. See `docs/HYBRID_API.md` for units, schema, tolerances and limitations. Public `cib_a5.audit` includes full K constitutive equality; `cib_a5.hcea.audit` is the historical low-level balance-only routine.

## Reproducibility and test gate
`python -m pip install build pytest`, `python -m build`, `python ci_check.py` (one wheel in `dist`). The driver installs the wheel, runs outside the checkout, exercises historical regression and public hybrid audit. Local logs are separately packaged. GitHub Actions is configured, not yet executed. No publication workflow is enabled. See RELEASE_GATE.md. Evidence fixtures reproduce earlier coherent K faults; this is regression, not independent adoption. The separate A7 evidence bundle preserves previous research archives. Historical documentation refers to older versions.

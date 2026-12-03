# Quickstart

Install in a dedicated virtual environment from the source checkout (`python -m pip install .`) or the RC2 wheel. Run from the source directory to access supplied configs.

```sh
python -m contactimpactbench.hybrid simulate examples/hybrid/kelvin.json --step-us 2 --out k
python -m contactimpactbench.hybrid audit k.csv k.json --out k-audit.json
python -m contactimpactbench.hybrid simulate examples/hybrid/slide.json --step-us 20 --out d
python -m contactimpactbench.hybrid audit d.csv d.json --full --out d-audit.json
python -m contactimpactbench verify --full
```

```python
from contactimpactbench.hybrid import baseline, Initial, solve, audit
p = baseline()
rows, event = solve(p, Initial(), h=2e-6)
report = audit(rows, p)
print(report['status'], report['flag_codes'])
```

A valid K calculation can return PASS_DECLARED_RESET; this records a declared energy loss at release rather than validating a physical reset. D defaults to sampled constitutive checks; use `full=True` / `--full` to check every supplied contact record. The historical `verify --full` is a separate regression test. CLI codes 0/1/2 mean pass/residual failure/invalid or unsupported input. See the hybrid API for model scope.

# ContactImpactBench 0.2.0rc2

MIT-licensed research software for event-resolved numerical verification of reduced sphere–plane compliant impacts. The public hybrid solver offers two alternative closures (Kelvin memory K and distributed gross-slip friction D); an independent Hybrid Contact Energy Audit (HCEA) checks exported trajectories for energy, momentum, kinematics, event budgets and model-specific constitutive relations.

## Install and run

Python >=3.10, NumPy >=1.24, SciPy >=1.10. Use a dedicated environment. From the source directory, `python -m pip install .`, or install the supplied RC2 wheel. For new calculations:

```sh
python -m contactimpactbench.hybrid simulate examples/hybrid/slide.json --step-us 5 --out trial
python -m contactimpactbench.hybrid audit trial.csv trial.json --full --out trial_audit.json
python -m contactimpactbench.hybrid friction 1 0.5 --nodes 64
```

`contactimpactbench-hybrid` and `python -m cib_a5` are equivalent entry points. For a K calculation use `examples/hybrid/kelvin.json`. Output paths can overwrite existing files. Use `from contactimpactbench.hybrid import Model, Initial, baseline, solve, audit` in Python.

See [Quickstart](docs/QUICKSTART.md), [mathematical formulation](docs/MATHEMATICAL_FORMULATION.md), [hybrid API](docs/HYBRID_API.md), [trace schema](docs/TRACE_SCHEMA.md), [audit methodology](docs/HCEA_METHODOLOGY.md), [verification](docs/VERIFICATION.md), [reproducibility](docs/REPRODUCIBILITY.md) and [limitations](docs/LIMITATIONS.md).

The historical API and `contactimpactbench impact`, `normal`, `friction`, `verify`, `env` preserve 0.1.4 benchmark semantics; they are not the event-resolved solver. See [legacy API](docs/LEGACY_API.md).

## Release status

RC2 is a pre-release candidate, not a final published release. RC1 cloud verification is prior-version evidence only. Run the installed-wheel verification on RC2 before release; see [release gate](RELEASE_GATE.md). No new DOI or independent third-party adoption is claimed. This software verifies specified numerical models, not experimental contact physics.

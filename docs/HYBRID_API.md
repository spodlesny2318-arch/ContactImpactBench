# Hybrid model and audit contract (SI)

`from contactimpactbench.hybrid import Model, Initial, baseline, solve, audit, patch, distributed_friction`.
`solve(model, initial, h=5e-6, max_time=.05, event_tol=1e-12)` returns (list of row dictionaries, event information). `audit(rows, model_or_metadata, full=False)` returns a JSON-compatible report. `contactimpactbench.hybrid.read_trace` and `write_trace` read/write the schema. Single complete impact starts at touch with negative vz, ends at geometrical release, includes a free sample. Do not mix closures or use legacy N3.3 trace without adapter.

## Configuration
`m` kg, `R` m, `I` kg m² (scalar isotropic inertia), `pressure` Pa, `mu` dimensionless, `cn` N s/m², `law` A or B, `closure` kelvin or distributed, `kt` N/m and `ct` N s/m strictly positive for K only; null for D. `alpha` >=0 (prescribed profile exponent, D), `radial_nodes` integer >=16. `Initial(v,w)` expects 3-component vectors in m/s and rad/s; zero initial indentation and storage. Normal force N=max(0,Fel-cn*delta*vz), Fel=2*pi*R*pressure*delta (A) or pi*pressure*(2*R*delta-delta²) (B). Effective disk radius sqrt(2*R*delta); K uses chi=2*a/3 and fixed regularization epsilon²=1e-6 (m/s)². K reset is declared, not physically justified. D assumes full sliding and rejects modeled zero-slip/spin crossings and whole-patch rest under load; no stick transition. No external forces, general shell solution, or supported premature force-loss event. Both laws and closures reject indentation above R at all RK4 stages and accepted endpoints; trial negative indentation is permitted for release localization. This is a stage/record guard, not proof of a continuous-time bound.

## Trace CSV and JSON
`t` s; `mode` contact/free; `event` blank/pre/post; `delta` m; `vx,vy,vz` m/s; `w1,w2,w3` rad/s; `x1,x2` m (internal displacement); `z1,z2,g1,g2` m/s (elastic rate excluding frame rotation and remaining slip; D uses z=0,g=s); `N,Fx,Fy` N; `M` N m (axial torque); `D_event` J (nonzero only on declared K post reset); `D_patch` W (D only; zero for K). Metadata JSON uses Model fields plus `event_policy` declared_reset (K) or zero_storage (D). Pre/post records share exactly the same time; velocity continuous. Free records carry zero indentation, force and storage. Actual gaps/positions are not exported. Do not integrate across the event. All numeric trace fields must be finite. `D_patch` in K must be exactly zero, and initial memory magnitude must not exceed the existing geometry tolerance (1e-10 m). Both laws reject indentation above R and below -1e-10 m in external records.

## Audit semantics
K checks balances and constitutive equality on all supplied contact records. D checks balances on all records and reference force/moment/power on 33 evenly spaced contact indices plus the nearest q=1 index, or every record with `--full`. PASS_DECLARED_RESET means an explicit nonzero reset is consistent; PASS_SAMPLED_CONSTITUTIVE means sampled equalities; PASS_ALL_RECORDS refers to supplied records, not continuous time. Exit codes: 0 pass, 1 residual failure, 2 invalid/unsupported input. Diagnostics not proof of model correctness or error bounds. Trapezoidal quadrature uses export intervals H, distinct from step h. Fixed SI demonstration budgets, not scale-independent guarantees. Missing information or between-sample errors can remain undetected.

|Residual|Absolute tolerance|
|---|---:|
|Local energy and work (J)|1e-5|
|Global and sum of absolute energy (J)|1e-4|
|Event energy (J)|1e-8|
|Linear impulse (N s)|1e-5|
|Angular impulse (N m s)|1e-6|
|Normal/internal kinematics (m)|1e-7|
|Force (N)|1e-6|
|Moment (N m)|1e-7|
|Rate (m/s)|1e-8|
|Negative power (W)|1e-7|
|D patch power identity/reference (W)|1e-6|
|Velocity/angular velocity jump (SI)|1e-9|
|Geometry (m)|1e-10|

Independent reference uses elliptic/angular integration rather than solver quadrature. Integration warnings, estimated errors and scaled power identity are checked; failed integration is retried with a geometrically refined radial partition. If that also fails, `ReferenceConvergenceError` is raised (CLI exit 2), rather than returning an unverified PASS. Full audit can be expensive for mixed slip-spin. Historical HCEA remains available for counterexample comparisons only.

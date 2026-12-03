# Verification evidence

- Historical 0.1.4: 64 archived regression cases (36 oblique, 24 normal, four friction), retained for compatibility. Historical reference and discrete computations share prescribed laws.
- Hybrid: analytical pure-mode and normal-force cases, force/moment covariance, event budget checks, fault mutations and nine archived coherent K trajectories with C++ generators (three correct, six deliberately altered laws). These generators and the solver are author-developed independent implementations, not evidence of external adoption.
- Prior A6 work: MATLAB R2025b K/D and LAMMPS compatible normal/continuous sliding cases were archived separately. LAMMPS comparisons do not cover all K/D behavior or mixed spinning; evidence is limited to matching cases and model assumptions. These external solvers are not dependencies and have not been rerun as part of RC2 hardening.
- RC1 installed-wheel matrix evidence is retained separately (Windows and Linux, Python 3.10–3.14); it is not RC2 evidence. RC2 adds explicit input-schema, vector-shape, geometry, and reference-convergence regression tests. The configured CI matrix must run on RC2 before final release.

Reproduce using REPRODUCIBILITY.md and retain the exact version and numerical environment with outputs. No experimental validation or independent community adoption is established.

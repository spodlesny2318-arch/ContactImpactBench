## 0.2.0rc1 (2026-12-02; release candidate)

- Preserve the 0.1.4 numerical API and archived benchmark data.
- Add A6.4 hybrid solver and independent auditing as `cib_a5` and `contactimpactbench-hybrid`.
- Add external coherent-fault fixtures and installed-wheel CI.
- This candidate has not been published; cloud CI is pending.

# Changelog

## 0.1.4 — 2026-11-11 (authorship metadata correction; candidate)

- Updated the declared software authors/creators to **Serhii Podliesnyi,
  Oksana Chmykhova, Bohdan Vorobiov**, matching the accompanying SoftwareX
  article author list supplied by the author.
- Updated `CITATION.cff` (including ORCID and affiliation), packaging authors,
  `AUTHORS.md`, README and version-specific metadata tests.
- Source code and archived validation/reference CSV data are unchanged.
- The public v0.1.3 GitHub tag/Release and PyPI assets remain intact and
  historically attributable to their originally published metadata.


## 0.1.3 — 2026-11-10 (source release candidate)

- Corrected public release status following the successful 0.1.2 TestPyPI
  upload and clean Windows regression (36 + 24 + 4 = 64 cases).
- Added GitHub homepage/repository/issues/documentation metadata and the
  planned repository URL to the citation file.
- Updated README, release and Windows publishing guidance to remove stale
  unpublished/private-license claims.
- **No changes to numerical kernels, equations, calibration or archived CSV
  reference data.** Version/metadata-only change in Python package code.

## 0.1.2 — 2026-11-10 (public TestPyPI release)

- Published wheel and source distribution at
  https://test.pypi.org/project/contactimpactbench/0.1.2/.
- Verified in independent Windows venv (Python 3.14.3; NumPy 2.5.4;
  SciPy 1.18.1): dependency check and 64/64 regression pass.
- Added the MIT license, contributor attribution, `CITATION.cff`, build
  metadata, Windows instructions, and CI workflow source.

## 0.1.1 — private research release

- Reproducibility tools, environment report and archived regression suite.

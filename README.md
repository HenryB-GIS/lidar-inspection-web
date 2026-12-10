# LiDAR inspection and browser delivery

My UNIGIS LiDAR coursework explored point-cloud inspection and preparing a Gisborne dataset for a Potree browser viewer. A format-compatibility problem provides the central question: **what changes when a cloud is converted so another tool can read it?**

**Status: original viewer recovered and audited; new display build under review.** All 677,901 source and archived viewer points have been compared. A new 80,003-point format-8 sample and automated viewer build are prepared. No new public demo or visual pass is claimed yet.

## Evidence already recovered

The surviving Gisborne source is LAS 1.4, point format 8 with **677,901 decoded points**. A full record audit found a concrete compatibility problem: 66,130 points declare more than seven returns, exceeding the older format's standard field capacity. Every point has nonzero NIR data, which has no standard target field in point format 3. A direct laspy conversion is rejected rather than silently narrowing the return field.

The original viewer was subsequently recovered from its recorded build folder. Its point count, RGB, intensity, classification, source ID and GPS-time values match the source, but it changed 16,154 return numbers and 66,130 return counts, omitted NIR and rounded scan angles. Coordinates differ by at most approximately 1 mm per axis. The intermediate converted LAZ is still absent, so these changes are measured across the complete source-to-viewer chain.

The revised approach keeps the source format and tests a compatible viewer conversion. A successful screenshot alone does not demonstrate data preservation. [Read the measured before state](evidence/archived_viewer_comparison.json).

[Read the case study](docs/case_study.md) · [Inspect the header audit](evidence/header_audit.json)

The audit includes three further coursework samples, with point formats, declared counts, coordinate metadata, file sizes and hashes. Those three remain header-only inspections. [The Gisborne record audit](evidence/gisborne_point_audit.json) additionally verifies decoded count, coordinate bounds, finite coordinates, return-number consistency and an unchanged source hash.

## Reproduce the inspection

```console
python -m pip install -r requirements-audit.txt
python scripts/inspect_headers.py --archive "PATH/TO/LiDAR in Theory and Application"
python scripts/audit_gisborne.py --source "PATH/TO/Gisborne.laz" --output evidence/gisborne_point_audit.json
python scripts/compare_archived_viewer.py --source "PATH/TO/Gisborne.laz" --viewer-cloud "PATH/TO/build/pointclouds/Gisborne" --output evidence/archived_viewer_comparison.json
python -m unittest discover -s tests -v
```

Tested against the private archive with Python 3.11 and laspy 2.5.4. Six tests cover format limits and point alignment, including duplicate identities. The audits read inputs without changing them.

## New display sample and build

The included [format-8 sample](data/gisborne_sample.laz) retains all source point dimensions, including NIR and extended returns. It contains 80,003 points selected by a documented deterministic method. Its compressed-file roundtrip checks pass. [Sample manifest](evidence/sample_manifest.json) · [Data licence and credits](DATA_SOURCES.md).

The **Build and inspect Gisborne viewer** workflow downloads checksum-pinned PotreeConverter 2.1.5, creates a viewer and compares every output record. Point count, preserved identity attributes, NIR and coordinate tolerance are required display checks. Any return or scan-angle differences are reported separately and shown in the viewer banner. Passing those checks would establish only their stated scope, not a universally lossless conversion.

The workflow saves a review artifact; it does not automatically publish a website. Its browser appearance and interactions still require review.

## Contribution and next step

I used existing LiDAR tools and Potree for the original coursework. The auditors, tests, sample preparation, build workflow and portfolio text are AI-assisted additions from December 2026. The original data are credited to their providers. No validated classifier or lossless conversion is claimed.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)

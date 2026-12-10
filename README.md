# LiDAR inspection and browser delivery

My UNIGIS LiDAR coursework explored point-cloud inspection and preparing a Gisborne dataset for a Potree browser viewer. A format-compatibility problem provides the central question: **what changes when a cloud is converted so another tool can read it?**

**Status: data checks pass; browser review pending.** All 677,901 source and archived viewer points have been compared. The revised 80,003-point viewer build restores extended returns and passes its record-level checks. No new public demo or visual pass is claimed yet.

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

Tested against the private archive with Python 3.11 and laspy 2.5.4. Nine tests cover format limits, point alignment and repair of reordered records, including refusal on mismatched inputs. The source files remain unchanged; the explicit repair option changes only the generated viewer derivative.

## New display sample and build

The included [format-8 sample](data/gisborne_sample.laz) retains all source point dimensions, including NIR and extended returns. It contains 80,003 points selected by a documented deterministic method. Its compressed-file roundtrip checks pass. [Sample manifest](evidence/sample_manifest.json) · [Data licence and credits](DATA_SOURCES.md).

The first checksum-pinned PotreeConverter 2.1.5 build preserved NIR and scan angles, but still changed 1,895 return numbers and 7,758 return counts. [Measured first-build evidence](evidence/viewer_build_before_repair.json).

The revised workflow explicitly restores the two return fields from matched source records, rereads the written bytes and checks the result. It also restores horizontal projection metadata and preserves the full source CRS as WKT. The complete generated build passed on 10 December 2026: all 80,003 points were matched, and return values, NIR, scan angles and user data match the source exactly. Coordinate changes stay within approximately 1 mm per axis. [After-repair evidence](evidence/viewer_build_after_repair.json).

This is a display derivative: coordinates are quantised and some acquisition flags are not exported separately. The included LAZ retains the source dimensions. Record-level agreement does not establish survey accuracy or correct browser rendering.

The workflow saves a review artifact; it does not automatically publish a website. Its browser appearance and interactions still require review. [Open and review the build](docs/viewer_review.md).

## Contribution and next step

I used existing LiDAR tools and Potree for the original coursework. The auditors, tests, sample preparation, build workflow and portfolio text are AI-assisted additions from December 2026. The original data are credited to their providers. No validated classifier or lossless conversion is claimed.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)

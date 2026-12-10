# LiDAR inspection and browser delivery

My UNIGIS LiDAR coursework explored point-cloud inspection and preparing a Gisborne dataset for a Potree browser viewer. A format-compatibility problem provides the central question: **what changes when a cloud is converted so another tool can read it?**

**Status: full Gisborne record audit completed; viewer preparation pending.** Four source headers and all 677,901 Gisborne points have been inspected. The original report shows a viewer, but its converted cloud and deployable viewer have not yet been recovered.

## Evidence already recovered

The surviving Gisborne source is LAS 1.4, point format 8 with **677,901 decoded points**. A full record audit found a concrete compatibility problem: 66,130 points declare more than seven returns, exceeding the older format's standard field capacity. Every point has nonzero NIR data, which has no standard target field in point format 3. A direct laspy conversion is rejected rather than silently narrowing the return field.

The revised approach keeps the source format and tests a compatible viewer conversion. A successful screenshot alone would not demonstrate data preservation.

[Read the case study](docs/case_study.md) · [Inspect the header audit](evidence/header_audit.json)

The audit includes three further coursework samples, with point formats, declared counts, coordinate metadata, file sizes and hashes. Those three remain header-only inspections. [The Gisborne record audit](evidence/gisborne_point_audit.json) additionally verifies decoded count, coordinate bounds, finite coordinates, return-number consistency and an unchanged source hash.

## Reproduce the inspection

```console
python -m pip install -r requirements-audit.txt
python scripts/inspect_headers.py --archive "PATH/TO/LiDAR in Theory and Application"
python scripts/audit_gisborne.py --source "PATH/TO/Gisborne.laz" --output evidence/gisborne_point_audit.json
python -m unittest discover -s tests -v
```

Tested against the private archive with Python 3.11 and laspy 2.5.4. The full record audit uses lazrs to decompress LAZ. Three boundary tests run without private data. No cloud is written or redistributed.

## Contribution and next step

I used existing LiDAR tools and Potree for the original coursework. The auditors, tests and portfolio text are AI-assisted additions from December 2026. Next: test a format-8-compatible PotreeConverter release, check output counts and attributes, and establish a permitted small sample for browser delivery. No validated classifier, completed new viewer or lossless conversion is claimed.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)

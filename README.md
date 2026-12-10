# LiDAR inspection and browser delivery

My UNIGIS LiDAR coursework explored point-cloud inspection and preparing a Gisborne dataset for a Potree browser viewer. A format-compatibility problem provides the central question: **what changes when a cloud is converted so another tool can read it?**

**Status: private case-study draft.** Four source headers have been audited. The original report shows a viewer, but a deployable Gisborne viewer and its converted cloud have not yet been recovered.

## Evidence already recovered

The surviving Gisborne source declares LAS 1.4, point format 8 and **677,901 points**, with RGB and NIR dimensions. That supports the source-format description in the report. It does not establish which attributes survived the reported conversion to LAS 1.2 point format 3.

[Read the case study](docs/case_study.md) · [Inspect the header audit](evidence/header_audit.json)

The audit includes three further coursework samples, with point formats, declared counts, coordinate metadata, file sizes and hashes. These are header observations, not a validation of every point record.

## Reproduce the inspection

```console
python -m pip install -r requirements-audit.txt
python scripts/inspect_headers.py --archive "PATH/TO/LiDAR in Theory and Application"
```

Tested against the private archive with Python 3.11 and laspy 2.5.4. No decompression backend is needed for this header-only inspection. The raw point clouds are not redistributed.

## Contribution and next step

I used existing LiDAR tools and Potree for the original coursework. The auditor and portfolio text are AI-assisted additions from December 2026. Next: recover or repeat the conversion on a preserved copy, compare counts/coordinates/attributes and establish a permitted small sample for browser delivery. No validated classifier or lossless conversion is claimed.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)

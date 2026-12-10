# Inspect first, convert second

My UNIGIS LiDAR coursework included inspecting point-cloud metadata, comparing datasets and preparing a Gisborne cloud for a Potree browser viewer. The original report records a compatibility problem with LAS 1.4 point format 8, followed by conversion to LAS 1.2 point format 3 and a working-viewer screenshot.

That makes a useful case study in data delivery: a successful visual display is only one part of a successful conversion. The output must also be checked for lost fields, altered coordinates, changed counts and retained reference-system information.

## What the archive establishes now

A read-only header audit on 9 December 2026 recovered:

| Source | LAS version | Point format | Header point count |
| --- | --- | ---: | ---: |
| 2219.las | 1.4 | 6 | 4,825,235 |
| Hamilton.las | 1.4 | 7 | 651,544 |
| Mexico.las | 1.2 | 1 | 5,005,397 |
| Gisborne.laz | 1.4 | 8 | 677,901 |

The Gisborne header includes RGB and NIR dimensions. The source format described in the report is therefore supported by the surviving file. The converted output and deployable Gisborne viewer have not yet been recovered, so this repository does **not** claim a verified lossless conversion or contain a working Potree demo.

The header audit also records scales, offsets, bounds, CRS metadata, file sizes and hashes. Those are reported metadata, not record-level validation. Hamilton's header minimum Z of -580.107 is an inspection flag; without checking records and classifications, no explanation is asserted.

## Full Gisborne record audit, 10 December 2026

The new auditor decompressed all 677,901 points, rather than relying on header declarations. Decoded count and coordinate minima/maxima match the header; all coordinates are finite; each return number is between one and its declared number of returns. The source file hash is unchanged after inspection. These are integrity checks, not a survey-accuracy or classification-accuracy assessment.

| Check against standard LAS 1.2 point-format-3 fields | Affected points |
| --- | ---: |
| Return number exceeds seven | 9,190 |
| Declared number of returns exceeds seven | 66,130 |
| Nonzero NIR with no standard target field | 677,901 |
| Scan angle cannot be represented exactly as integer degrees | 675,574 |
| Classification exceeds 31 | 0 |
| Nonzero overlap flag or scanner channel | 0 |

These categories overlap and must not be added together. The scan-angle comparison uses the format-8 unit of 0.006 degrees against the older integer-degree rank. This is potential precision loss, not an observed comparison with the missing original output. NIR ranges from 256 to 60,416. Horizontal CRS metadata identifies EPSG:2193 and the vertical component EPSG:7839; that metadata does not independently establish positional or height accuracy.

An in-memory conversion probe using laspy 2.5.4, requesting LAS 1.2 format 3, raises `OverflowError: value 11 is greater than allowed (max: 7)`. No converted cloud is written. The original converter may have handled these fields differently; without its output, its exact losses remain unknown. Clamping returns, dropping points or silently discarding NIR would not be an acceptable preservation claim.

The audit and three small tests are in [audit_gisborne.py](../scripts/audit_gisborne.py) and [test_legacy_preflight.py](../tests/test_legacy_preflight.py). Exact counts, histograms, source hash and software versions are in [gisborne_point_audit.json](../evidence/gisborne_point_audit.json). The preflight deliberately covers format 8 to standard format 3; it is not a universal LAS validator or a complete metadata-compatibility test.

### A better next conversion target

The official [PotreeConverter 2.1.3 release](https://github.com/potree/PotreeConverter/releases/tag/2.1.3) added format-8 support; [2.1.5](https://github.com/potree/PotreeConverter/releases/tag/2.1.5) records a correction to NIR handling. Those release notes justify testing 2.1.5 directly from the preserved source. They do not prove that a new output retains every field. The next acceptance check must inspect counts, coordinate encoding, returns, NIR and reference metadata before any viewer is described as validated.

Format references: [ASPRS LAS specification archive](https://www.asprs.org/divisions-committees/lidar-division/laser-las-file-format-exchange-activities) and [laspy conversion API](https://laspy.readthedocs.io/en/latest/api/laspy.lib.html#laspy.lib.convert). Source-format dimensions can also be inspected through laspy's point-format definitions.

## Contribution and scope

I used existing LiDAR tools and Potree for the original exercise, inspected data and investigated compatibility. I did not implement Potree or a LAS converter. The Python auditors, tests and this case study were prepared with AI assistance in December 2026. They are later portfolio work, not original assessed code.

The course's ground-classification experiment is outside this case study: it had no independent accuracy assessment. A LASD reference file is also not compressed point data. The useful claim here is practical inspection and an explicitly documented conversion question.

## Next edition

Test the current format-8-capable conversion from the preserved source and inspect the resulting attributes. Confirm source data terms and use a suitably small permitted sample for web hosting. Preserve the source and document every intended loss. The archived conversion remains unverified.

Source: `Lidar_Briscoe_108478.pdf`, especially pp13-16, 30-38 and 40-43; the four files listed in [header_audit.json](../evidence/header_audit.json). Full clouds and course material are not included.

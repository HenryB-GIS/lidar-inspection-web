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

## Contribution and scope

I used existing LiDAR tools and Potree for the original exercise, inspected data and investigated compatibility. I did not implement Potree or a LAS converter. The Python header auditor and this case study were prepared with AI assistance in December 2026. They are later portfolio work, not original assessed code.

The course's ground-classification experiment is outside this case study: it had no independent accuracy assessment. A LASD reference file is also not compressed point data. The useful claim here is practical inspection and an explicitly documented conversion question.

## Next edition

Recover the converted Gisborne cloud/viewer or make a fresh, labelled conversion from the preserved source. Compare point counts, coordinates, classifications, returns, colour, NIR and reference-system metadata. Confirm source data terms and use a suitably small permitted sample for web hosting. Preserve the source and document every intended loss.

Source: `Lidar_Briscoe_108478.pdf`, especially pp13-16, 30-38 and 40-43; the four files listed in [header_audit.json](../evidence/header_audit.json). Full clouds and course material are not included.

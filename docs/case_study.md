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

The Gisborne header includes RGB and NIR dimensions. The source format described in the report is therefore supported by the surviving file. The original viewer was later recovered from the build folder explicitly named in the report. Its intermediate downgraded LAZ remains absent. The revised sample is available in a [public viewer](https://henryb-gis.github.io/lidar-inspection-web/). It is an inspected display derivative, not a lossless conversion.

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

An in-memory conversion probe using laspy 2.5.4, requesting LAS 1.2 format 3, raises `OverflowError: value 11 is greater than allowed (max: 7)`. No converted cloud is written by that probe. The recovered viewer now permits a separate measurement of the original conversion chain's changes, described below. Clamping returns, dropping points or silently discarding NIR would not be an acceptable preservation claim.

The audit and three small tests are in [audit_gisborne.py](../scripts/audit_gisborne.py) and [test_legacy_preflight.py](../tests/test_legacy_preflight.py). Exact counts, histograms, source hash and software versions are in [gisborne_point_audit.json](../evidence/gisborne_point_audit.json). The preflight deliberately covers format 8 to standard format 3; it is not a universal LAS validator or a complete metadata-compatibility test.

### Choosing a converter for the revised sample

The official [PotreeConverter 2.1.3 release](https://github.com/potree/PotreeConverter/releases/tag/2.1.3) added format-8 support; [2.1.5](https://github.com/potree/PotreeConverter/releases/tag/2.1.5) records a correction to NIR handling. Those release notes justify testing 2.1.5 directly from the preserved source. They do not prove that a new output retains every field. The revised build therefore checks counts, coordinates, returns, NIR and reference metadata.

## What actually happened in the original viewer

The recovered `Gisborne.html` references a complete Potree cloud with 677,901 records, 248 hierarchy nodes and an uncompressed 35-byte record layout. The hierarchy byte ranges partition the point payload without gaps or overlaps. All records were matched to the source using GPS time, intensity, RGB, point source ID and classification. One two-record duplicate key was resolved by a unique minimum-distance coordinate assignment.

| Attribute | Measured source-to-viewer result |
| --- | --- |
| Point count and matching identity attributes | All 677,901 records accounted for |
| Coordinates | Maximum change approximately 1 mm per axis |
| Number of returns | 66,130 records changed; values capped at seven |
| Return number | 16,154 records changed; remapped for pulses with more than seven returns |
| Scan angle | Rounded to nearest degree, with half values rounded away from zero; maximum change 0.5 degrees |
| NIR | Field absent from viewer output |
| Projection metadata | Empty in recovered viewer metadata |

For a pulse declaring more than seven returns, the observed mapping assigns its final return to seven and caps other return numbers at six. This exactly matches the decoded records. It is more specific than assuming every return number was simply capped at seven.

The scan-angle payload has the signed values expected for the older LAS field, but its viewer metadata declares an unsigned type despite negative bounds. That inconsistency is recorded; the original archived viewer was not retested in a browser. Likewise, an empty projection string does not mean the coordinates were reprojected.

These are measurements across the full source-to-viewer chain. They do not isolate which intermediate program introduced each change, because the downgraded LAZ is missing. The original report already mentioned downgrade warnings; the new audit quantifies their consequences. [Complete comparison and hashes](../evidence/archived_viewer_comparison.json).

## Reproducible display revision

A new 80,003-point display sample preserves format 8 and all source dimensions. It selects 80,000 records using a fixed random seed and adds three rare or extended-return examples. Complete point-record equality, CRS, scale and offset checks pass after LAZ writing and rereading. This display selection is not a weighted analysis sample.

The first automated PotreeConverter 2.1.5 build preserved NIR and scan angles exactly, but changed 1,895 return numbers and 7,758 return counts in the sample. That is measured evidence that format-8 support alone did not establish preservation of extended returns. [First-build record](../evidence/viewer_build_before_repair.json).

An explicit post-conversion repair now restores the two return fields from matched source records. It preserves point order, record sizes and hierarchy offsets, updates field ranges and histograms, then rereads the output bytes. Point identity or coordinate mismatches prevent repair. Horizontal projection metadata is restored from the source; the full compound CRS is retained as WKT without transforming coordinates. Nine tests include reordered records, unchanged unrelated fields and refusal on inconsistent inputs; they pass locally and in GitHub Actions.

The complete revised build passed on 10 December 2026. All 80,003 points matched; the saved return fields, NIR, scan angle and user data exactly matched the source sample. Coordinates stayed within approximately 1 mm per axis, the signed-angle metadata was consistent and the source hash was unchanged. [After-repair evidence and exact build](../evidence/viewer_build_after_repair.json).

| Sample attribute | Converter output before repair | Saved viewer after repair |
| --- | ---: | ---: |
| Altered return numbers | 1,895 | 0 |
| Altered return counts | 7,758 | 0 |
| Altered NIR values | 0 | 0 |
| Altered scan angles | 0 | 0 |

The two return-change counts overlap. They are field-specific counts, not a sum of distinct affected points.

The generated viewer links its validation JSON and displays attribution. Coordinates remain quantised, and scanner channel, scan-direction flag and edge-of-flight-line flag are not exported as separate viewer fields. The original source and the included format-8 LAZ sample retain their dimensions. This is an inspected display derivative, not a lossless LAS replacement. The workflow saves a review artifact and deploys checked builds from main to GitHub Pages. A separate delivery check compares hosted files and HTTP byte-range responses with the build.

The [source and licence record](../DATA_SOURCES.md) identifies the OpenTopography/LINZ dataset and its CC BY 4.0 terms. This resolves the Gisborne sample's attribution question; it does not license unrelated coursework clouds or the complete report.

Format references: [ASPRS LAS specification archive](https://www.asprs.org/divisions-committees/lidar-division/laser-las-file-format-exchange-activities) and [laspy conversion API](https://laspy.readthedocs.io/en/latest/api/laspy.lib.html#laspy.lib.convert). Source-format dimensions can also be inspected through laspy's point-format definitions.

## Contribution and scope

I used existing LiDAR tools and Potree for the original exercise, inspected data and investigated compatibility. I did not implement Potree or a LAS converter. The Python auditors, tests and this case study were prepared with AI assistance in December 2026. They are later portfolio work, not original assessed code.

The course's ground-classification experiment is outside this case study: it had no independent accuracy assessment. A LASD reference file is also not compressed point data. The useful claim here is practical inspection and an explicitly documented conversion question.

## Public demonstration

The attributed demonstration is published. [Browser review and deployment evidence](viewer_review.md) records its checks and the hosted-loading fault found during publication. Numerical agreement and visual behaviour remain separate checks. The source and both conversion audits are preserved as before states.

Source: `Lidar_Briscoe_108478.pdf`, especially pp13-16, 30-38 and 40-43; the four files listed in [header_audit.json](../evidence/header_audit.json), and the recovered original viewer. Only the attributed display sample is included, not the full clouds or course report.

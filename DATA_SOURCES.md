# Gisborne display sample and attribution

The display sample derives from **Gisborne, New Zealand 2023**, collected by Landpro for NIWA and distributed by LINZ and OpenTopography. The original coursework cites access on 2 September 2024. The December 2026 audit verifies the surviving local subset, rather than claiming it is the entire regional survey.

Dataset: [DOI 10.5069/G9MK6B34](https://doi.org/10.5069/G9MK6B34). [Provider metadata and licence](https://portal.opentopography.org/datasetMetadata?otCollectionID=OT.022024.2193.1), checked 10 December 2026. Data licence: [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).

**Copyright in the underlying dataset from which this work has been derived is owned by NIWA.**

Citation: Ministry of Business, Innovation and Employment; Toitu Te Whenua Land Information New Zealand (LINZ), 2024, *Gisborne, New Zealand 2023*. Collected by Landpro; distributed by OpenTopography and LINZ. DOI above.

## Changes and scope

`data/gisborne_sample.laz` is a new deterministic display sample of the archived 677,901-point coursework subset. It retains LAS 1.4 point format 8, including NIR and extended returns. It uses 80,000 randomly selected records plus rare class-18 and 12-return examples. The exact count, algorithm, seed, source hash, sample hash and roundtrip checks are in [sample_manifest.json](evidence/sample_manifest.json).

This selection supports a compact viewer and compatibility checks. It is not a statistically weighted representation of the survey. Coordinates are not reprojected. Source metadata identifies NZTM2000/NZGD2000 (EPSG:2193) horizontally and NZVD2016 height (EPSG:7839) vertically.

The recovered 2024 viewer is a separate derivative with measured attribute losses. It must not be substituted for the format-8 sample. Neither the source data providers nor the software authors endorse this portfolio.

The three other coursework clouds in the header audit are not covered by this sample's licence statement and are not redistributed. The complete coursework report is also excluded.

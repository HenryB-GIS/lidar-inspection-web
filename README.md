# What did the LiDAR conversion change?

The original 3D viewer showed a patch of forest near Gisborne, New Zealand. It also kept all **677,901 points**. Yet the conversion changed the recorded number of returns for **66,130 points** and dropped the near-infrared channel.

A single laser pulse can reflect off several surfaces, such as a treetop and the ground beneath it. The order and number of those reflections help describe the structure of the forest. A plausible picture can hide changes to that information.

**[Explore the 3D sample](https://henryb-gis.github.io/lidar-inspection-web/)** · [Read the case study](docs/case_study.md) · [Data and attribution](DATA_SOURCES.md)

## Try it in the viewer

Choose **Height** to see how the canopy varies, then **Return number** to see the sequence of reflections. Drag to rotate, scroll to zoom and select **Fit cloud** to bring the sample back into view. The menu opens Potree's advanced controls.

The viewer shows **80,003 points** selected from my coursework data. It includes a few deliberately chosen rare examples, so it cannot be used to estimate how common they are across the survey.

## What the checks found

| Stage | Result |
| --- | --- |
| [Original conversion](evidence/archived_viewer_comparison.json) | All points matched. The return number changed for 16,154 points and the return count changed for 66,130. Scan angles were rounded. |
| [New conversion of the sample](evidence/viewer_build_before_repair.json) | PotreeConverter 2.1.5 retained near-infrared values and scan angles but changed 1,895 return numbers and 7,758 return counts. |
| [After repair](evidence/viewer_build_after_repair.json) | Both return fields matched the source for every sample point when the saved file was read again. Coordinate changes stayed within about 1 mm per axis. |

A point can have changes to both fields, so the two figures in each row overlap. The original intermediate file is missing, so the first comparison covers the entire conversion process. It cannot identify which program introduced each change.

## How to check the work

The Python tools match points even when the converter changes their order. The repair uses the original sample values and stops if point identities or coordinates disagree beyond the checks described in the [case study](docs/case_study.md). The source file must keep its original hash.

GitHub Actions verifies the converter download, builds the sample and checks every record before deployment. It also compares the files and selected byte ranges served by GitHub Pages with the build. [See the browser review and delivery checks](docs/viewer_review.md).

Run the nine tests from the repository root with Python 3.11.

```console
python -m pip install -r requirements-audit.txt
python -m unittest discover -s tests -v
```

The [included LAZ](data/gisborne_sample.laz) is sufficient to rebuild the demonstration using the Windows steps in the [viewer workflow](.github/workflows/viewer.yml). The [sample manifest](evidence/sample_manifest.json) records the selection method and roundtrip checks. Repeating the original full comparison requires the archived coursework cloud and viewer, which are excluded from this repository.

## My contribution and the limits of the result

For my UNIGIS coursework I inspected the point clouds, investigated compatibility and used existing conversion tools and Potree to prepare the original viewer. The Python audits, sample preparation, repair, tests, interface and publication workflow were developed with AI assistance in December 2026.

The revised viewer still rounds coordinates and omits some acquisition flags as separate fields. Keep the LAZ for analysis. The audit checks data preservation and leaves survey accuracy and the supplied classifications unevaluated.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)

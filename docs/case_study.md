# What a working 3D viewer can hide

A forest can look convincing in a browser even when a conversion has changed the information attached to individual points. My UNIGIS coursework gave me a way to test this. I could compare the original Gisborne point cloud with the data behind the viewer I had built.

## Follow one laser pulse

Imagine a pulse that produces several echoes as it passes through a canopy. Two fields tell us where an echo belongs in that sequence. **Return number** gives its position. **Number of returns** gives the total for the pulse. A point can stay in the same place while one or both fields change. Counting the points or looking at the canopy would miss the problem.

The [comparison with the original viewer](../evidence/archived_viewer_comparison.json) checks attributes after matching points, since the converter can reorder them. The intermediate file has not survived. The comparison covers the whole conversion process and cannot identify the step responsible for each change.

## Test the repair

The revised workflow uses an attributed [display sample](../DATA_SOURCES.md). It checks point identities and coordinates before copying the two return fields from the sample. If the match is uncertain, it stops. It then reads the saved viewer data again and compares the fields with the source.

Compare the [first build](../evidence/viewer_build_before_repair.json) with the [checked build](../evidence/viewer_build_after_repair.json). Both return fields need to agree. A point can fail both checks, so adding the two counts would double-count some points.

## What the viewer can show

In the [viewer](https://henryb-gis.github.io/lidar-inspection-web/), switch between **Height** and **Return number**. The first shows vertical structure. The second shows where each echo falls in its pulse sequence. The sample deliberately includes uncommon examples, so its colour proportions cannot tell us their prevalence across the forest.

I prepared the original coursework viewer. The later Python checks, repair and documentation were developed with AI assistance. The [browser review](viewer_review.md) covers a separate question, whether visitors can load and explore the published sample.

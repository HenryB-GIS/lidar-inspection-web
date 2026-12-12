# Viewer review and deployment evidence

**Reviewed 11 December 2026.** [Open the public demonstration](https://henryb-gis.github.io/lidar-inspection-web/).

The display build at [b98b50b](https://github.com/HenryB-GIS/lidar-inspection-web/commit/b98b50b16f5792151c4da47106ee95ee6c9f09dd) passed its record checks, deployment and published-file checks in [run 48803364527](https://github.com/HenryB-GIS/lidar-inspection-web/actions/runs/48803364527). Its nine Python tests also passed.

## What was observed

In the ChatGPT in-app Chromium browser:

- The cloud rendered in RGB, height, source classification, intensity and return-number modes.
- Dragging rotated the scene; scrolling changed the zoom. **Fit cloud** worked by mouse and Enter key.
- The advanced sidebar opened and closed.
- The 390 × 844 narrow layout kept the sample label, attribution, colour selector and fit control readable. Document and scroll widths were both 390 CSS pixels.
- **Full checks** opened the validation JSON, reporting 80,003 points and all essential record checks true.
- No error/warning entries or failed-load messages were captured during the final checks.

This is a focused functional review, not a complete accessibility, touch-device, cross-browser or performance audit. Classification and return colouring use Potree's display rules; visual colours do not independently verify every numerical attribute value. The source classifications and survey accuracy have not been independently assessed.

## A deployment fault found and fixed

The first published viewer showed an empty scene in both the in-app browser and desktop Vivaldi. Its loader sent `Content-Type: multipart/byteranges` on bodyless single-range GET requests. GitHub Pages returned HTTP 400, and Potree tried to parse the error response as a binary hierarchy.

The complete hosted metadata, hierarchy and point payload matched the build, so missing or corrupted deployment files were ruled out. Removing the two multipart request headers from the checksum-pinned bundle restored HTTP 206 responses with the correct byte slices. The Range headers, decoder and cloud payload remain unchanged.

[Diagnostic failure](https://github.com/HenryB-GIS/lidar-inspection-web/actions/runs/48802546081) · [Verified delivery fix](https://github.com/HenryB-GIS/lidar-inspection-web/actions/runs/48802890443) · [Machine-readable review record](../evidence/publication_review.json).

## Repeat the review

Open the viewer, rotate and zoom, change colour modes, fit the cloud, open/close the sidebar and follow **Full checks**. Repeat at a narrow window width. Review the build's record checks and deployment's file checks separately.

For a fresh build, use **Actions → Build, inspect and publish Gisborne viewer → Run workflow** on `main`. The workflow also stores **gisborne-viewer-review** for 30 days. A failed verification can leave a diagnostic artifact; an artifact's existence is not proof that checks passed.

The sample is a display selection, not the complete survey or a weighted statistical sample. Its source LAZ retains its dimensions; viewer coordinates are quantised and some acquisition flags are not separately exported.

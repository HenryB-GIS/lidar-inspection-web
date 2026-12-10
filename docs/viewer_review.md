# Review the generated viewer

The data checks pass. This short review is still needed before the browser demonstration is published.

1. Open the [verified build run](https://github.com/HenryB-GIS/lidar-inspection-web/actions/runs/48551243700). Download **gisborne-viewer-review** from Artifacts and extract it. The saved artifact expires on 9 January 2027; the workflow can build it again.
2. In the extracted folder containing `index.html`, run `python -m http.server 8000 --bind 127.0.0.1`. Open http://localhost:8000. Use HTTP because the viewer fetches binary cloud files.
3. Check that the cloud appears; orbit, zoom and fit the view; open the sidebar and try RGB, classification, intensity and return-number colouring where offered.
4. Confirm the title, 80,003-point sample label, data credit, source link and **Full checks** link are readable. Narrow the browser window and check that the banner and controls remain usable.
5. Record the browser, date and observed problems. Numerical checks do not prove that the renderer handles every attribute correctly.

The sample is a historical display selection, not the complete survey or a weighted statistical sample. Its source LAZ is preserved. Viewer coordinates are quantised and some acquisition flags are not separately exported. Do not use a screenshot to infer survey accuracy.

For a fresh build, open **Actions → Build and inspect Gisborne viewer → Run workflow** on `main`. Inspect both the job outcome and `build_validation.json`; a failed build may still upload files for diagnosis.

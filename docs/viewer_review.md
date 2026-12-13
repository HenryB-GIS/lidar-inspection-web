# Checking the published viewer

[Open the Gisborne sample](https://henryb-gis.github.io/lidar-inspection-web/)

## Reading the return colours

Select **Return number**. Yellow marks a pulse with a single echo. Red marks the first of several echoes, green an intermediate echo and blue the last echo. The key counts the entire display sample, including points beyond the current view.

## Browser review

The review on 11 December 2026 covered loading, navigation and switching colour modes. An earlier hosted build opened with an empty scene. Checking the files on the server and then testing the requests made by the browser helped isolate a delivery problem. The [publication checks](../evidence/publication_review.json) complement the [point comparisons](case_study.md).

To repeat the visual check, rotate the cloud, zoom in, switch modes and select **Fit cloud**. Open and close the sidebar, follow **Full checks** and repeat at a narrow window width. Check that the scene itself appears. A working menu alone does not establish that the points loaded.

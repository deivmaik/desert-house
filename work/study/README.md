# Desert House · Study 02

This revision is for model review. The previous photographs represent version 1. No new photographic imagery was made for Study 02.

[Review the model](../../outputs/Desert%20House%20-%20Study.html) · [Download the GLB](../../outputs/Desert%20House%20-%20Study.glb) · [Architectural drawings](../../outputs/Desert%20House%20-%20Drawing%20Set.pdf)

## Inspecting the design

The longitudinal section follows A on sheet A.01. The roof-off view cuts the model at 1.40 m above the finished floor. The dark spaces behind the habitable rooms are enclosed voids. The section and plan use the same cuts as the drawings. Drag to orbit, double-click a part to focus, Shift-drag to pan and scroll or pinch to zoom. The Entry, Outside, Roof off and Section buttons reset their respective cameras. In the interior, drag to turn, use the wheel to travel and use WASD and Q/E to walk or change height.

The exported model uses metres and a 68.9 by 48.7 m presentation base. Its presentation rotation of 154 degrees about glTF Y is recorded on the earth mesh. The web viewer and validation script remove this display rotation before using the solar coordinates. The drawing north arrow is in the design frame. Local solar time, declination, latitude, and the 296.19-degree sunset azimuth retain the original study assumptions.

The print set contains two plans, four sections, four elevations and four enlarged details across seven A1 sheets. Print at actual size. The cut contours come from the Blender shell. Thin projection lines, material symbols and the sand profile are graphic conventions. Wall hatches and aggregate illustrate rammed earth. This study does not establish structural feasibility of the projecting earth forms, construction joints, weatherproofing or building services.

## Rebuilding the study

Run rebuild.sh from the repository with Blender 5.3, a Python interpreter with ReportLab, the macOS Arial and Courier New fonts, Poppler, Chrome, Node and the libraries listed in the original README. Set PYTHON and BLENDER to select installed binaries. The process uses the original loam.jpg. It does not call Cycles or an image generation model. The drawings are generated from sections.py, beyond.py and grades.py with drawings.py. The optional gridtest.cjs uses Playwright request interception to test a local GLB in the existing Grid 3D tab. It makes no writes to the remote project.

## Publishing from a commit

Run python3 work/study/manifest.py HEAD from the project root. This stages four byte-identical Git blobs, including the viewer screenshot, under work/study/snapshot with Grid-compatible names and records their original paths, commit ID and SHA-256 digests. It verifies the HTML embeds exactly the exported GLB. The script does not publish. Use the staged files for publication and check Grid's returned file hashes against the manifest. Grid's separately generated README and native camera controls are outside this mapping.

# Desert House

## Study 02 · Desert House at sunset

[Interactive model](outputs/Desert%20House%20-%20Study.html) · [GLB](outputs/Desert%20House%20-%20Study.glb) · [Seven architectural sheets](outputs/Desert%20House%20-%20Drawing%20Set.pdf) · [Source and Git export procedure](work/study/README.md)

Use **Roof off** and **Section** to inspect the new geometry. The [exterior render](outputs/Desert%20House%20-%20Study.png) shows the revised entrance at 18:18 local solar time. The original photographs are archived under Study 01.

[![Study 02 with the windward fins and entrance at sunset](outputs/Desert%20House%20-%20Study.png)](outputs/Desert%20House%20-%20Study.png)

<details>
<summary>Study 01 · Original release and photography</summary>


[Interactive viewer](outputs/Desert%20House.html) · [3D model](outputs/Desert%20House.glb) · [Floor plan](outputs/Desert%20House%20-%20Plan.png) · [Scripts and checks](outputs/Desert%20House%20-%20Scripts%20and%20checks.zip)

![Desert House at sunset](outputs/Desert%20House%20-%20Outside.png)

</details>

## A house measured by the sun

The long wall hides a circular plan. A 12 m fissure narrows the view to the ramp, which drops 820 mm and turns into the courtyard. The covered walk serves three sleeping rooms, two baths, the kitchen, a dining table and a domed salon. A shallow pool sits just below the floor. The hatched spaces on the plan are sealed cavities inside the earth mass. The outer wall is generally 1.65 m at the base. Junctions, the buried toe and the earth around the deep reveals are thicker.

The study uses local apparent solar time on 24 June 2026 at 24° N. No civil time zone or site longitude is assumed. The solar declination is held at the day's noon value of +23.404°. A conventional horizon altitude of −0.833° for the solar center sets the rise and set limits. The ray directions between those limits are geometric. Actual visible sunset would depend on atmospheric refraction and the local horizon. Calculation background can be found in [NOAA's solar calculation notes](https://gml.noaa.gov/grad/solcalc/calcdetails.html).

The GLB is in metres with +Y up, +X east and −Z north. The design frame in Blender uses Z up. The script rotates the design on export to aim the 640 mm slit at 296.19° from north. At local noon the sun reaches 89.404°. The oculus has a subtle rake along the noon vector. Its lower edge sits 10 m above the room, with a 1.8 m throat above that.

## Viewer

Open Desert House.html locally in a WebGL 2 browser. It contains the same GLB, including the scale figure. The figure is repositioned for the living room view. Drag to turn, use the wheel or pinch to travel along the viewing direction, use WASD for horizontal movement and Q/E for elevation. Shift increases keyboard speed. A view button restores the camera. This is a free camera that can pass through geometry.

The direct light and dust in the viewer sample a directional depth map rendered from the model. The water uses a reflected camera. Sky colour, atmospheric scattering, surface tones and indirect light are artistic approximations. The viewer is a design study, not a calibrated illuminance simulation.

## Rebuilding

Keep the work and outputs directories adjacent. Run the following in work. The original host had Blender 5.3 with Metal, Chrome, Node 22, Three.js 0.180.0, esbuild 0.28.2, gltf-validator 2.0.0-dev.3.10, playwright-core 1.66.1, FFmpeg and Python with NumPy, SciPy and Pillow. No package installation is performed. The blender wrapper selects the existing macOS application. The archive includes the generated loam texture so step one can be skipped.

```sh
python3 strata.py
./blender --python-exit-code 1 -P build.py -- export
./blender house.blend --python-exit-code 1 -P render.py -- Camera 1152 14 out in court air
./blender house.blend -P slice.py
python3 plan.py
node plate.cjs
./blender -P check.py
node validate.cjs
node pack.cjs
node browser.cjs
```

The main dimensions, site, day and random seed are in parameters.py. The room layout, furniture and wall cuts live in build.py. Changes to the main dimensions should be followed by the same checks, especially at joints. The camera compositions are in render.py and tour.js. plate.cjs renders plate.svg into plan.png. pack.cjs bundles page.html, tour.js, world.glsl, survey.json and the GLB with Three.js.

## Evidence

The reference and checks folders are inside the scripts and checks ZIP in `outputs/`.

The reference folder contains the Cycles input views and a later check of the roof and the two camera positions. The final photographs are image-model interpretations of the Cycles inputs. They preserve the composition, but exact pixel registration is not guaranteed. The image model supplied raster images at 1586 × 992. deliver.sh resamples both to 2400 × 1500 with FFmpeg using the exterior and interior files as arguments. The interactive page uses the actual model independently of both images.

The checks folder includes the Chrome controls test and representative captures. The audit reimports the GLB, welds render seams for manifold checks, measures the apertures, casts light rays, tests furnishing contacts and scans the terrain seam. Its ray transects are samples. Empty ranges mean the selected line on the floor or wall received no direct sun. The evidence describes conceptual geometry, not structural, construction, ventilation, plumbing or code approval.

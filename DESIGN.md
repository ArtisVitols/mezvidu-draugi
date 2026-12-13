# Mežvidu Draugi • Web graphics design log

**Baseline** [Web 2.3.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/841b5f0ee46d3a4522bdcb2c98beb66720bc42e1) · 12 December 2026 · `main` · central garden, Mežvidu sēta (`FARM`, zone `c`)

This document records what shipped, why it looks this way, and how to reproduce it. The [player guide](README.md) and [release notes](CHANGELOG.md) are in Latvian. The [model guide](tools/garden.md) covers export formats and file regeneration. Android has a separate implementation on `godot-android` with its own version numbers.

## Web 2.6.0 · Winter country

Follow the north road from the garden to the Christmas plaza. The ski lift runs from the valley to the summit. The chalet is east of the lift and the snowball arena is west of the plaza.

| Ski chalet | Christmas plaza |
|---|---|
| ![Chalet and frosted spruces](docs/winter/high-chalet.jpg) | ![Tree, lights and snowmen](docs/winter/high-plaza.jpg) |
| **Valley station** | **Summit** |
| ![Ski rack and timber shelter](docs/winter/high-lift.jpg) | ![Moving chair and summit station](docs/winter/high-summit.jpg) |
| **Snowmobile** | **Snowball arena** |
| ![Two-seat tracked snowmobile](docs/winter/high-sled.jpg) | ![Block walls and targets](docs/winter/high-arena.jpg) |

The [Blender file](tools/winter.blend) contains 18 model entries. Four are near and distant versions of two spruce shapes. The remaining entries cover the chalet, both lift stations, the chair, snowmobile, ski rack, two snowmen, arena wall, sleigh, lantern, rail, rose hips and snow-covered rocks. The existing reindeer, car and bus shelters use the previous Blender work. The piste, cables, towers, signs, gifts, ornaments and some small props are still built in Three.js.

### Materials and performance

[Blender Python](tools/winter.py) generates geometry, materials, UVs and vertex occlusion with [shared mesh helpers](tools/blender_mesh.py). Folded branches sample a transparent WebP painted by [spruce.py](tools/spruce.py). The [panorama generator](tools/alpine_sky.py) projects multiple bands of snowy relief into a cylindrical horizon. The game uses cloud sprites, drifting chimney smoke, animated snowfall, fog, and a lower warm sun. It does not ray march clouds. A terrain mask adds contact shading under trees and buildings even when live shadows are disabled. The road uses a tread texture and the piste has groomed grooves. A reusable buffer records the last 144 ski-track sections.

The winter mesh pack, ridge panorama and spruce texture total 891,887 bytes. The browser requests the pack on winter entry. A slow or failed download leaves the existing builders available. The scene uses instancing for trees, ground cover and 28 lift chairs. The game's automatic graphics setting determines tree detail distance, fog range, flake budget and shadows. Inspect the [lowest preset](docs/winter/lowest-lift.jpg) for the appearance without real-time shadows.

### Rebuild and verify

Run from the web repository root with Pillow, Blender 5.3.1 and Blender's bundled NumPy.

```sh
python3 tools/spruce.py
blender -b --factory-startup --python-exit-code 1 -P tools/alpine_sky.py
blender -b --factory-startup --python-exit-code 1 -P tools/winter.py
```

With a local server, playwright-core, Chromium and an existing capture directory, run the following commands.

```sh
export URL=http://127.0.0.1:8801/ CHROME=/path/to/chrome SHOTS=/tmp
LEVEL=lowest node tools/tests/winter.mjs
LEVEL=high node tools/tests/winter.mjs
```

The test seeds a winter save position in an isolated browser, checks the model set and snowmobile, rides the lift, verifies the skiing handoff, creates tracks and checks a target hit. Captures use fixed cameras, a light-weather setting, and the direct scene render with flakes hidden for visibility. They exclude the HUD and post-processing. The 540 × 304 touch viewport and SwiftShader exercise browser behavior. Physical phone performance and multiplayer sessions remain unmeasured.

## Web 2.5.0 · Eight replacement models

![Greenhouse and fieldstone path in the running garden on the lowest preset](docs/village/garden.jpg)

The garden has four new greenhouses with open sliding doors. Flower beds flank the entrance and a fieldstone path leads back to the main track. Look through the front to see the paved path between the tomato beds. The shelter uses a raised bus symbol that works without an emoji font. The utility car has a four-seat interior, a windscreen, steering and treaded tyres. The roe deer and reindeer use different proportions and coats. Three berry plants have separate branches and harvestable fruit.

| Garden greenhouse | Timber bus shelter |
|---|---|
| ![Glazing and staked tomatoes](docs/village/greenhouse.png) | ![Metal roof and bench](docs/village/stop.png) |
| **Four-seat car** | **Reindeer and roe deer** |
| ![Car with wheels turned](docs/village/car.png) | ![Two adult deer](docs/village/deer.png) |
| **Bilberry, raspberry and cranberry** | **The same bushes after picking** |
| ![Berry clusters](docs/village/berries.png) | ![Bare stems and leaves](docs/village/picked.png) |

These are Chromium captures of the actual Three.js builders under a neutral inspection light. See also the [front elevation](docs/village/doors.png).

### How the models reach the game

The [Blender 5.3.1 generator](tools/village.py) constructs new meshes from cross sections, rods, bevelled panels and folded leaves. It writes the [Blender scene](tools/village.blend) for inspection and exports joint-local positions, split normals, material parameters, triangle indices and vertex occlusion to a 613,578-byte gzip file. The Python script is the source for regeneration. The Blender file shows the parts in their rest pose. Animation lives in Three.js.

The web loader assigns mesh groups to the original joints, including four rotating wheels and two steering pivots. The body colour uses the player's paint. The shader uses per-surface roughness and metalness with the shared detail texture. Glass has a separate transparent pass. Berry clusters retain the group name used by the harvest system. Existing collision segments, seat locations and map coordinates remain unchanged.

On slow connections the previous models remain available. Objects created before the pack arrives keep their fallback until rebuilt. Baby pets, playable characters, other vehicles and other structures keep their earlier models. This release adds detail to the selected objects and retains the game's stylized proportions in other areas.

### Reproduce

Run the generator from the repository root. Start a local server on port 8798 in another shell. The browser scripts require playwright-core, Chromium and an existing output directory.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/village.py
export URL=http://127.0.0.1:8798/ CHROME=/path/to/chrome SHOTS=/tmp
node tools/tests/village.mjs
node tools/tests/catalogue.mjs
LEVEL=lowest node tools/tests/garden.mjs
LEVEL=high node tools/tests/garden.mjs
```

The village test checks model selection, indices, joint references, the doorway and fruit visibility. The catalogue test blocks the replacement download to exercise fallback geometry. The garden test checks all four greenhouses and the bus shelters in the running game. Software rendering does not measure phone frame rates.

## Web 2.4.0 · Shared object library

![Fox, bear, cat and hare in the browser model test](docs/garden/2.4-animals.png)

The [coverage list](tools/coverage.json) maps 212 shared catalogue entries and 22 adventure models to 225 mesh layouts, including separate glass, clothing, fruit and accessory parts. The screenshot shows the neutral pose in Three.js. The first preview showed a gap between paws and legs. The revised legs taper from thigh to ankle and overlap the paw through the knee joint. Smaller layered eyes replace the white dots and pink cheeks. The characters retain their upright stance and exaggerated heads.

**Method.** Node runs the existing Three.js builders in their bind pose. Blender 5.3.1 reconstructs each mesh, varies its surface, casts short rays against the mesh to bake occlusion, and grows tapered strands on selected animal and plant vertices. The [Blender file](tools/catalogue.blend) is an inspection grid of the processed geometry with baked vertex colour. Changes to the game come from the scripts. Editing the grid by hand does not update the web pack.

The web game keeps its animation controllers, labels, colours and indices. A compressed file carries local displacements, shading and additional triangles. Each triangle follows the skin and wind weights of its anchor. Blender also generates a tile containing fibre, grain and pore patterns. The standard material selects a pattern using roughness and samples it in local space. This approximation can stretch on angled faces. Both downloads together add 1,460,697 bytes. The browser requests them during the menu. Launch waits up to 1.2 seconds for the mesh pack. Models built before it loads keep their base geometry for that instance.

**Limits.** This is a batch refinement of the shared library. Vehicles, buildings and props still have their original silhouettes. The bake does not cover every custom outfit combination, procedural object in winter, adventure or racing, dynamic terrain or individually generated map decorations. Existing garden Blender scenery has its own export pipeline below.

### Rebuild and test

Use the same Three.js r160 module as the import map, saved locally with an mjs extension. Run from the repository root.

```sh
node tools/catalogue.mjs /tmp/three.mjs /tmp/models
blender -b --factory-startup --python-exit-code 1 -P tools/catalogue.py -- /tmp/models
blender -b --factory-startup --python-exit-code 1 -P tools/surfaces.py
```

With a local server, playwright-core and Chromium, run the following command. The test checks the live builders against the manifest, verifies positions change, checks indices and skin attribute lengths, and captures the four characters above.

```sh
URL=http://127.0.0.1:8797/ CHROME=/path/to/chrome SHOTS=/tmp node tools/tests/catalogue.mjs
```

## The same cottage through five releases

| 1.49.0 · Original web scene | 2.0.0 · First Blender exterior details |
|---|---|
| ![Red cottage in an open field](docs/garden/history/1.49.0-house.jpg) | ![Blue roof, flower beds and pastel tree crowns](docs/garden/history/2.0.0-house.jpg) |
| **2.1.0 · Birch and oak avenue** | **2.2.0 · Timber cottage and meadow** |
| ![Red cottage with branching trees](docs/garden/history/2.1.0-house.jpg) | ![Timber cottage with a tiled porch, daisies and lupines](docs/garden/history/2.2.0-house.jpg) |

**2.3.0 · Dormers, window boxes and afternoon light**

![Timber cottage with a dormer, red flowers and fieldstone path](docs/garden/history/2.3.0-house.jpg)

[Inspect the porch close up](docs/garden/high-porch.jpg) to see the glazing, handles, lamp and planters.

The five cottage views above are in-game captures from the same camera position. Presets and lighting vary between releases. Use them to judge shape, layout and materials. For a controlled comparison, run the same preset on both versions. See also the [crossroads](docs/garden/high-start.jpg) and [garden gate](docs/garden/high-gate.jpg).

## Visual direction

Aim for a lived-in Latvian countryside in warm afternoon light. From the crossroads, players should recognize their route by the windmills, birch trunks, gates and roofs. At walking distance they should see individual leaves, wood grain, overlapping tiles and patches of worn soil. Keep the playable animals, garden signs, roads and interactive crops easy to distinguish on a small screen.

- **Cottages** use timber siding, fieldstone bases, clay roof courses, painted shutters, recessed windows, gutters and an open porch. The door faces local +X. Keep the existing 1.2 m opening, 6.4 × 4.6 m wall footprint and interior trigger aligned. On entry the exterior hides and the existing interior becomes visible.
- **Vegetation** uses tapered branches, irregular silhouettes, green leaf clusters with gaps, and wind. The owner rejected the large pink and lime ball-shaped crowns. Keep seasonal colour in smaller flowers and avoid returning to solid pastel canopies.
- **Terrain** transitions from grass through moss and disturbed soil into tracks with irregular margins. Preserve the paths to doors, gate clearance and the 20 × 20 grid of 2.5 m planting tiles in each plot.
- **Composition** keeps the initial camera clear. Earlier versions put a tree and later a lantern directly between the camera and player. Check the starting view whenever fence props move. Protect the sightline to the hanging player name.
- **Scope** covers the garden environment. Characters, vehicles and several existing structures still use the game's stylized assets. New garden effects should stay scoped to the farm, and shared light and fog settings should recover on zone changes.

### Material palette

Values below are authoring inputs. Texture colour, baked shading, sun direction and tone mapping change their final appearance.

| Surface | Colour or setting | Use |
|---|---|---|
| Siding | `#89553a` to `#a5744b` | Vary adjacent boards and align the grain to the long edge |
| Trim and shutters | `#e9dfc2`, `#425d50` | Separate the window frame, shutter and dark reveal |
| Clay and iron | `#96432b` to `#b96542`, `#323837` | Stagger roof colour and keep gutters darker |
| Foundation | `#665f57` to `#a0937f` | Vary masonry size and tone across courses |
| Meadow | `#385b23`, `#829546`, `#fff7dc`, `#7566be` | Cool and warm greens, pale daisies, violet lupines |
| Sun and haze | `#ffdbab` at 4.25, fog `#d2d2c8` | Warm direct light and cooler distant silhouettes |

The cottage uses roughness 0.84 and the trees use 1.0. The windows simulate reflected light in the material shader. They do not render a second view of the world.

The homestead atlas reserves a neutral strip for glass. Blender V = 0.982 becomes V = 0.018 in glTF. The shader uses V below 0.038, then distinguishes the warm pendant from cooler panes by vertex colour. Glass uses roughness 0.115. Review this mask if the atlas or export orientation changes.

## Release and tool history

| Date | Web release | Work and reasoning |
|---|---|---|
| 2026-11-24 | [1.49.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/a3594e6) | Starting point for the graphics work. Three.js already handled terrain, multiplayer, quality selection and player-centred shadows. |
| 2026-12-12 | [1.50.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/9122b53) | Added procedural avenues, flower beds, contact shadows, roof details and gates in JavaScript. Instancing kept repeated objects in batches. Moved the corner tree after testing the starting camera. |
| 2026-12-12 | [2.0.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/eef8260) | Used Blender's Python engine for cottage additions, windmills, sails and lamps. Added animated blades, insects, petals, shaded cloud sprites, ground blending and raised watered beds. Moved a lantern after a camera test. |
| 2026-12-12 | [2.1.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/0dace51) | Replaced 80 ornamental trees with birch and oak instances. Built them with Python and Blender 4.3, then opened and rendered the packed file with installed Blender 5.3.1. |
| 2026-12-12 | [2.2.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/dd496b5) | Used Linux Blender 5.3.1 to build the complete exterior and meadow clump. A Cycles preview revealed gaps at the roof ridge and floor. Browser tests led to brighter shaded windows and porch, a timber trellis, revised paths and ground shade. |
| 2026-12-12 | [2.3.0](https://github.com/ArtisVitols/mezvidu-draugi/commit/841b5f0ee46d3a4522bdcb2c98beb66720bc42e1) | Blender 5.3.1 and Cycles previews guided dormer placement, roof ribs, flower boxes, the pendant and separate glazing. A close-up revealed reversed flower normals. The final model faces petals toward the porch camera. Three.js uses a shared sun direction for garden lighting and projected shade. |

**Engine decision.** Keep Three.js for the web game. Replacing the models solved the unwanted tree silhouettes while preserving the garden layout, networked interactions and saves. No competing engine has been benchmarked for this scene. Revisit this decision if a repeatable device profile shows a bottleneck that asset, shader or rendering changes cannot resolve.

## Source assets and reproduction

Run generators from the repository root. They overwrite generated assets and, for the orchard and homestead, the editable Blender files. Save any manual edits separately before regenerating. Each generator has its own output set.

| Authoring source | Output used by the browser | Notes |
|---|---|---|
| [garden.py](tools/garden.py) | [village.bin.gz](assets/garden/village.bin.gz), [grain](assets/garden/grain.webp), [moss](assets/garden/moss.webp), [cloud](assets/garden/cloud.webp) | Quantized indexed geometry, baked vertex light, UV grain and precomputed cloud volume projection. The older façade remains a fallback. |
| [orchard.py](tools/orchard.py) and [orchard.blend](tools/orchard.blend) | [orchard.glb](assets/garden/orchard.glb) | Four named meshes, BirchWood, BirchLeaves, OakWood and OakLeaves. Preserve shared local origins. Textures are packed. |
| [homestead.py](tools/homestead.py) and [homestead.blend](tools/homestead.blend) | [homestead.glb.gz](assets/garden/homestead.glb.gz) | TimberCottage and Wildflowers. Blender ray tests bake local occlusion to vertex colours. The glTF material combines COLOR_0 with the packed grain atlas. |

The first two generators use Python 3.11, Blender's `bpy` 4.3.0, NumPy 1.26.4 and Pillow 13.0.0. The latest cottage uses the installed Blender 5.3.1 executable, located at `/snap/bin/blender` on the development machine. Blender can remain closed during generation.

```sh
uv run --python 3.11 --with bpy==4.3.0 --with numpy==1.26.4 --with pillow==13.0.0 tools/garden.py
uv run --python 3.11 --with bpy==4.3.0 --with numpy==1.26.4 --with pillow==13.0.0 tools/orchard.py
blender -b --factory-startup --python-exit-code 1 -P tools/homestead.py
```

Open the editable sources with `blender tools/homestead.blend` or `blender tools/orchard.blend`. The two files contain reusable models. The browser assembles the full world. For a visual change, review the result in the game as well as Blender.

## How the web scene renders

1. [index.html](index.html) loads native ES modules and Three.js r160. [game.js](js/game.js) creates the camera, renderer, sky, sun and fog. [gfx.js](js/gfx.js) handles HDR environment lighting, terrain texture arrays and post-processing.
2. [world.js](js/world.js) builds the terrain, roads, fences, buildings, height samples and collision data. [summer.js](js/summer.js) reads compressed assets, installs the cottage mesh, animates mill sails and renders butterflies, bees, pollen and petals. Clouds use a baked image on moving sprites.
3. [bloom.js](js/bloom.js) places trees, flower beds, stepping stones and contact shadows. [util.js](js/util.js) supplies shared wind animation. The game reuses four tree meshes for 80 trees. Leaf opacity is cut out of textured geometry. Grass uses nine triangular blades per clump, with density reduced over paths and planted tiles.
4. [summer.js](js/summer.js) blends soil, grass and moss. A 1024 × 1024 canvas stores approximate shade from buildings, fences and trees for roads, terrain and grass. This is separate from the baked model occlusion and real-time sun shadow map. [game.js](js/game.js) follows the player with the shadow camera.
5. [farm.js](js/farm.js) controls wet soil, growth, grass removal and the house cutaway. [quality.js](js/quality.js) changes resolution, detail, materials and shadow settings at runtime. Keep house entry, harvesting and plot geometry independent of graphics quality.

## Phone performance and checks

The following settings describe web 2.3.0. Pixel ratio is capped by the device. Grass counts are submitted instances before shader thinning.

| Preset | Pixel ratio cap | Dynamic shadows | Garden grass clumps | Photo terrain | Post-processing |
|---|---:|---|---:|---|---|
| Viszemākā | 1.0 | Off | 5,800 | No | No |
| Zema | 1.0 | 1024², every other frame | 7,250 | No | No |
| Vidēja | 1.25 | 2048², soft | 14,500 | Yes | No |
| Augsta | 1.5 | 2048², soft | 14,500 | Yes | Yes |

Auto samples approximately three-second windows. Below 27 FPS it reduces quality. Two consecutive windows at 50 FPS or above can trigger an upgrade. A trial below 40 FPS rolls back. The lowest setting can scale resolution down to 85%.

**Measured asset baseline.** The six files in `assets/garden/` total 798,978 bytes on disk, including 422,234 bytes for the compressed cottage and meadow. The 2.3.0 update adds 70,561 bytes over 2.2.0. The stone instances reuse an existing rock texture. Shared textures, sound, scripts, runtime GPU memory and network overhead are outside this figure. Check changes with `wc -c assets/garden/*`.

**Proposed device targets.** Aim for 30 FPS on budget phones, 45–60 FPS on mid-range phones and 60 FPS on flagship phones. These are unverified goals. Record phone model, browser version, preset, frame times, draw calls, triangle count and sustained performance after ten minutes of play before making device claims.

### Repeating the visual test

The [garden test](tools/tests/garden.mjs) uses a touch-enabled 800 × 420 browser viewport. The recorded setup used Node.js 24.18.1, Playwright Core 1.61.1, Chrome for Testing 149.0.7827.55 and SwiftShader. Ensure `playwright-core` resolves from the test module and point `CHROME` to the local executable. Run the server in one terminal and the tests in a second.

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

```sh
export URL=http://127.0.0.1:8765/
export CHROME=/path/to/chrome
export SHOTS="$(mktemp -d)"
LEVEL=lowest node tools/tests/garden.mjs
LEVEL=high node tools/tests/garden.mjs
```

Both presets passed for 2.3.0. The test checks four cottages, interior visibility, 80 trees, meadow geometry, two mills, sail rotation, grass and raised wet soil. Inspect the crossroads, gate, cottage, porch and mill captures manually. Check the sun direction against the fence shadows on both presets. The test renders the scene directly, so the captures do not cover the full post-processing chain, HUD, extended multiplayer sessions or physical phone performance.

## Proposed next work

These ideas are unapproved and unimplemented. Keep each proposed map change separate so players can compare it against the previous version.

| Map | Candidate improvement | Check before accepting |
|---|---|---|
| Central garden | Refine greenhouse glass, the cottage interior and the transition at the doorway | Keep plants visible, preserve the cutaway and measure transparency cost |
| East forest | Vary canopy layers and market materials | Keep trails, vendors and collectibles visible through the understory |
| North winter | Add wind-shaped snow and cooler shaded surfaces | Keep tracks legible and test particle cost during snowstorms |
| South adventure forest | Improve riverbanks, damp stone and shoreline transitions | Check bridge, boat and quest interactions from both approaches |
| West racetrack | Add worn asphalt, curbs and distance markers | Check corner visibility at speed and avoid distracting shimmer |

## Maintaining this log

For each graphics release, add the date, version, commit, map, visual goal, tools and versions, changed source assets, reason for the design decision, tests and remaining limitations. Save a versioned capture in `docs/garden/history/` before replacing a live preview. Update the material and performance tables when their values change. Keep player-facing notes in Latvian in the README and changelog.

## 2.7.0 · Mobile interface and the remaining three landscapes

The opening illustration combines an original SVG mountain lake, layers of fir trees and a fox wearing a scout scarf. The same artwork carries into loading. The name, character and room screens share a three-step indicator, warm paper background, dark teal type and amber primary action. The 3D character camera follows the preview canvas as the phone rotates. Each animal has its own vector portrait. Nunito variable Latin and Latin Extended and the Noto Emoji fallback ship with their OFL licences in `assets/ui`.

[Start](docs/mobile/name390.jpg) · [Character](docs/mobile/char844.jpg) · [Room](docs/mobile/room390.jpg) · [HUD](docs/mobile/hud.jpg) · [Menu](docs/mobile/menu.jpg) · [Inventory](docs/mobile/bag.jpg)

Blender 5.3.1 builds the six scenery collections in [landscape.blend](tools/landscape.blend). Run the following from the web repository to regenerate the editable scene and compressed browser data.

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/landscape.py
```

The shared mesh exporter triangulates the geometry and bakes occlusion into vertex data. Three.js uses the existing material pipeline, including vendor-specific cloth colour. These models use vertex shading and procedural materials. The original builders remain available if the compressed pack fails to load.

- [Market](docs/mobile/e.jpg) has striped canvas canopies, stocked shelves, timber counters and lanterns. The surrounding cottages have new porches, planted window boxes and shutters.
- [Circuit](docs/mobile/w.jpg) uses the existing start-line transform for the steel frame and signal lenses. The lights are decorative. The grandstand sits opposite the pit entrance.
- [Trail](docs/mobile/s.jpg) has timber portals outside both ends of the repairable bridge. Flowering ground cover shares the understory instance batches. The trail now uses the forest tree generator, with branches and wind-driven foliage up close and a rendered atlas farther away. The screenshot shows the bridge before its repair quest.

The forest and circuit use individual grass blades. Their basic terrain materials and the trail's basic terrain mix two scales of moss detail. Photo mode keeps the existing photographic ground materials. The forest and trail share the garden sun direction and moving insects. The other summer maps reuse the garden cloud texture.

The Playwright tests in `tools/tests/interface.mjs` and `tools/tests/landscape.mjs` use URL, CHROME and a writable SHOTS directory. Set PLAY=1 to continue past room selection into solo play. The landscape test uses saved-position entry followed by zone transitions and captures the lowest preset by default. The catalogue test blocks both replacement model packs to check fallback coverage.

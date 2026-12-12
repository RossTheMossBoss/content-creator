# Blender: real 3D for this skill (verified with Blender 5.3.1 on Windows 11)

`blend.py` finds Blender 5.x where it is installed. Like the ArtCraft
apps, it runs **without a window** from a Python script. Everything below was rendered and checked here.

## When Blender, when not

Use Blender when the shot needs **real depth**: light that falls across a surface, an orbiting camera, depth of
field, things that fall and collide, or extruded 3D type. Use EffectCraft for everything flat or 2.5D (text,
captions, cut-outs, cards, camera push, whips) and for the final edit. Usually it is both: Blender renders one shot
or layer, and EffectCraft builds the video around it.

| Want | Tool |
|---|---|
| Product on a seamless studio backdrop, soft shadow, slow orbit | Blender (`cove` + `studio` + `photo_plane` or a model + `orbit`) |
| 3D logo or word that drops, spins or lands with a real shadow | Blender `text3d` + `fly_in`/`pop_in` |
| Objects falling and tumbling (colour swatches, boxes, sugar cubes) | Blender `rigid` + `simulate` |
| Loop for a background or a reel cover (turntable, floating object) | Blender `turntable` + `loop` |
| Captions, brand text, end card, transitions, cuts on the beat | EffectCraft (editkit, adkit, cut.py) |
| A character animating (walk, sip) | An AI image-to-video clip (see generated-media.md); there is no rigged character here |
| A person wearing the product | A real photo or footage |

The real product stays the real photo. Blender places the store PNG as an **unlit photo plane** (pixels exactly as
in the file) in a lit 3D scene. Never model or retexture the product. Don't make it look like something it isn't.

## How to run

```powershell
python -I <skill>/scripts/blend.py scene.py [args]
```

`blend.py` finds Blender, runs it with `--factory-startup` (the user's add-ons and preferences can't change a
render), hides the log noise and exits non-zero on a Python error. In `scene.py`:

```python
import sys, os; sys.path.insert(0, r"<skill>/scripts"); import blendkit as bk
OUT = os.path.dirname(os.path.abspath(__file__))
bk.reset(1080, 1920, fps=30, seconds=4, engine="EEVEE", view="Standard")
bk.cove("#F7F1E3"); bk.studio("softbox")
prod = bk.photo_plane(r"C:\...\product-cutout.png", height=1.3)
cam = bk.camera(lens=50, loc=(0, -5.2, 1.0), target=(0, 0, 0.85), f_stop=2.8, focus=prod)
bk.orbit(cam, center=(0, 0, 0.85), radius=5.2, height=0.25, a0=-10, a1=10)
bk.render_frames(os.path.join(OUT, "frames", "f_####.png"))   # or bk.render_mp4(...) for a finished shot
bk.save(os.path.join(OUT, "scene.blend"))                       # the user can open and tweak it in Blender
```

Coordinates: metres, Z up, the subject at the origin, the camera on −Y looking toward +Y.

## blendkit.py (all verified unless marked)

| Helper | What it does |
|---|---|
| `reset(w, h, fps, seconds, engine, transparent, view, look, samples)` | Empty scene + render settings. EEVEE default. |
| `cove(color, front, back, height, curve, shadow_catcher)` | Seamless infinity backdrop (floor bending up into a wall). |
| `studio("softbox" / "three_point" / "rim", power)` | Light rigs. `softbox` at power 1 renders a cream cove at its own colour. |
| `sun`, `area`, `world_color`, `hdri` | Single lights and environment (`hdri` untested: needs an .hdr the user has). |
| `photo_plane(path, height, unlit=True)` | Real photo / cut-out PNG standing on the floor; casts a shadow from its alpha. |
| `text3d(s, font, size, extrude, bevel, m)` | Extruded type; a variable font loads its default instance. |
| `box`, `mat`, `preset(kind, color)` | Bevelled boxes; Principled materials (cloth, ceramic, plastic, metal, glass, paper). |
| `camera(lens, loc, target, f_stop, focus)` | Camera with optional depth of field. |
| `orbit`, `track`, `target_empty` | Camera arc around the subject, eased. |
| `key`, `linear`, `loop` | Keyframes with interpolation/easing on Blender 5 layered actions; cyclic loops. |
| `pop_in`, `fly_in`, `turntable` | 3D twins of EK.spring, card deal, and a constant spin. |
| `subsurf`, `solidify`, `shell` | Organic shapes: subdivision; thickness; a layer copied from part of a surface (icing, snow on a roof). |
| `color_variation`, `noise_bump` | Procedural colour blotches and fine bump on a material: nothing looks CG-clean. |
| `scatter(target, source, density, ...)` | Geometry Nodes: many small objects over a surface (sprinkles, tea leaves, snow, confetti); a collection = random pick per point. |
| `lathe(profile)` | Round objects from a side profile (Screw modifier): teacup, mug, saucer, jar, vase. |
| `bevel_hard`, `squash`, `ring` | Hard-surface bevel + weighted normals; cartoon squash on a landing; objects on a spinning circle (carousel). |
| `kelvin(K)`, `bubble_mat`, `animate_noise` | Light colour by temperature; soap-bubble film; noise textures that move by themselves. |
| `cuts([(frame, cam), ...])`, `clay()`, `region()` | Several cameras in one render; clay look/check; render only part of the frame. |
| `rigid` + `simulate()` | Rigid-body physics. **Call `simulate()` before rendering** or objects stay frozen. |
| `cloth` | Cloth modifier (untested in a shot). |
| `render_still`, `render_frames`, `render_mp4`, `save` | PNG still, PNG sequence (RGBA if transparent), H.264 MP4, .blend. |
| `scripts/cutout.py in.jpg out.png` (plain Python) | Cut a packshot/mockup out of its white background for a `photo_plane`. |
| `scripts/meshfix.py` (`import meshfix as mf`) | Import and clean AI-generated 3D models: `import_model`, `report`, `clean`, `fit`, `decimate`, `remesh`, `unwrap`, `bake`, `export_glb`. See "AI-generated 3D models". |

## Into EffectCraft (the bridge)

1. Blender: `reset(..., transparent=True)` and `render_frames(".../f_####.png")` at the comp's fps.
2. EffectCraft: `EK.seq("C:/job/frames/f_0001.png", x, y, scalePct, startTime)` (in editkit.jsx).

Alpha comes through. With Cycles and `cove(shadow_catcher=True)` the **shadows** come through too, so a 3D object
lands on any EffectCraft background with a real shadow. Tested formats: PNG sequence, ProRes 4444 `.mov` and VP9
`.webm` with alpha all import. A QuickTime `.mov` with the PNG codec imports but **renders invisible**: don't use it.

## Speed (measured on a laptop with integrated graphics)

| Engine | 540x960 | Use |
|---|---|---|
| EEVEE, 32-64 samples | ~0.7-1 s/frame (+~14 s shader compile on the first frame) | **Default for anything that moves.** 1080x1920 is about 4x. |
| Cycles, 16 samples, denoised | ~6 s/frame, CPU and integrated GPU about the same | Stills, hero frames, shadow-catcher layers of 1-2 s. 1080x1920 ≈ 25 s/frame. |

Budget: a 3 s EEVEE shot at 1080x1920 ≈ 90 frames × ~3 s ≈ 5 min. A 3 s Cycles shot at full size ≈ 40 min. Run
long renders in the background. Preview at half size or a few frames first (`render_still` at 3-4 key frames).

## A product ad that worked

- **One world.** Every shot sits on the same studio cove, so the ad never jumps between looks.
- **The product is its real photo**, cut out with `scripts/cutout.py` and standing as an unlit `photo_plane`.
- **Hero:** 85 mm, f/4 on the product. A braking push-in as the hook (frames 1-12, `EXPO` ease-out), a slow drift, a
  light sweep, then a 10-frame `CUBIC` ease-in rush onto a detail with motion blur. Cut on the bar line to a real macro.
- **Line-up:** all variants on one line, parented to an empty that slides while camera and lights stay fixed; a 6-frame
  hold on the last; shutter 0.3 so colours stay readable.
- **Light per framing:** render a 270x480 still and compare wall and floor pixels with the hex you want. Keep the
  ambient white: a tinted world colour doubles the cast.

## Look and craft (from the tests and the lighting guides)

- **Colour management:** `view="Standard"` when brand colours and real photos must match their files. `"AgX"`
  (with looks like `"AgX - Punchy"`) for fully 3D scenes: softer highlights, more filmic. Under AgX an unlit
  photo plane gets slightly desaturated.
- **Light:** big soft sources (area lights 2-3 m) for product calm. A rim light from behind separates the subject
  from a same-colour backdrop. Key at an angle, never straight on. Keep the backdrop at the brand colour: measure a
  floor pixel against the hex (the softbox rig is calibrated for that).
- **Camera:** 50 mm natural; 85-135 mm product (flatter, less distortion); 24-35 mm dynamic. An f/2.8 focus on the
  product softens the backdrop. Slow orbits (±10-20° over 3-4 s) feel premium; fast moves belong to the edit.
- **Motion:** never linear except spins and loops; overshoot (`BACK`) for landings; physics for chaos that a
  keyframe can't fake. Same rhythm rules as craft-rules.md (land on beats).
- **Finishing** (grain, vignette, glow, grade) in EffectCraft, where it is verified. Blender 5.3's compositor
  effect stack wants node groups; not used.

## Blender 5.x API notes (most online tutorials are for 2.8-4.x)

- EEVEE engine id `BLENDER_EEVEE` (not `BLENDER_EEVEE_NEXT`); Cycles `CYCLES`; GPU type `ONEAPI` on Intel.
- Actions are layered: `action.layers[0].strips[0].channelbags[i].fcurves` (no `action.fcurves`).
- Compositor: `scene.compositing_node_group = bpy.data.node_groups.new(n, "CompositorNodeTree")` (no `scene.node_tree`).
- Video: `image_settings.media_type = "VIDEO"`, `file_format = "FFMPEG"`, `ffmpeg.format = "MPEG4"`, `codec = "H264"`.
- Sequencer: `sequence_editor.strips`. Images as planes is core: `bpy.ops.image.import_as_mesh_planes`.
- Headless physics needs frames stepped in order (`bk.simulate()`).
- `$.evalFile` of editkit.jsx is blocked in EffectCraft outside the script folder: paste editkit inline (as before).

## Organic shapes, materials and scattering (from the Blender Guru donut tutorial, verified 2026-12-11)

Blender Guru's "Beginner Blender Tutorial (2026)" (youtube.com/watch?v=z-Xl9tGqH14, 4 h 19 min, 3.2M views) teaches the
basics in eight parts: basics, basic modelling, organic modelling, materials, texturing, UV unwrapping, scattering,
lighting and rendering. The transcript was blocked that day (YouTube rate limit), so this comes from the chapters
and the well-known course. What the kit lacked is now in blendkit and tested in `scripts/donut_test.py OUT_DIR`
(a matcha donut, 5 s in EEVEE):

```python
bk.subsurf(dough, 1, 2)                                     # low-poly torus -> smooth
dm = bk.mat("dough", "#E2B47A", rough=0.55, sheen=0.3)
bk.color_variation(dm, "#A8663A", scale=3); bk.noise_bump(dm, scale=90, strength=0.25)
icing = bk.shell(dough, lambda c: c.z > 0.26 + 0.035 * math.sin(math.atan2(c.y, c.x) * 7))   # world coords
bk.solidify(icing, 0.03); bk.subsurf(icing, 2)
bk.scatter(icing, sprinkles_collection, density=260, scale=(0.85, 1.15), align=True, spin=True, tilt=0.15)
```

- `scatter` density is **per square metre** of the evaluated surface, both sides of a solidified shell included.
  Start low (a 1.8 m donut: 260 looked right, 700 was a carpet). Model the source with its long axis on X so
  `align=True` lays it flat on the surface.
- Uses for us: tea leaves or sugar scattered on the cove, snow on a paper roof, confetti on an end card, petals.
- Gotchas found in the test (cost an hour):
  - **`bpy.ops.object.transform_apply()` applies location too by default.** The source sprinkles ended up 5-10 m
    away from their instances. Always pass `location=False` unless you mean it. `box()` fixed the same way
    (its origin now stays at the box centre, so a rotated box turns around itself).
  - **Hiding a scatter source with `hide_render` also hides every instance.** `scatter()` moves the sources into an
    excluded collection instead.
  - Debug an invisible scatter by counting instances in `depsgraph.object_instances` and reading their positions;
    realize the instances and measure where the vertices are.
- Still from the course, not in the kit: real-world scale (a donut is ~9 cm: helps light and DOF behave), texture
  painting, weight painting to steer density (`scatter(mask="group")` reads a painted vertex group: written, not yet tested),
  HDRI lighting (needs a CC0 HDRI from Poly Haven; ask before downloading).

## Props and shot tools (from three tip videos, verified 2026-12-11)

Studied: CG Boost "100+ Tips to Boost Modeling in Blender" (2020, 1.3M views, 102 tips), Bryson McBee "Beginner
Blender 3D Tips I Wish I Knew When I Started" (May 2026, 16 topics), Kaizen "34 Blender Tips in 12 Minutes".
YouTube refused their captions that day (HTTP 429), so this comes from their full chapter lists. Most of the
tips are keyboard shortcuts and interface tricks, which mean nothing headless. Kept the ones that make a better
shot, as tested helpers:

```python
cup = bk.lathe([(0, 0), (0.12, 0), (0.2, 0.1), (0.245, 0.235), (0.228, 0.235), (0.185, 0.11), (0.12, 0.03), (0, 0.03)],
               m=ceramic)                                      # outside up, inside down = a wall with thickness
bk.squash(cup, 9, amount=0.16)                                 # lands on frame 9 (origin at the base)
bk.bevel_hard(tea_box)                                         # crisp edges that catch light
key.data.color = bk.kelvin(4300); rim.data.color = bk.kelvin(3000)   # warm key, warmer rim, cool fill (7000)
bk.animate_noise(tea_mat, 0.05)                                # the tea surface moves on its own
carousel = bk.ring(product_planes, radius=1.05, center=(8, 0, 0)); bk.key(carousel, "rotation_euler", ...)
bk.cuts([(1, camA), (25, camB)])                               # shot A then shot B in one render_frames()
bk.clay(True)  # check light/form;  bk.region(0.3, 0.3, 0.7, 0.6)  # fast check of one detail
mf.quadriflow(model, faces=3000)                               # meshfix: all-quad remesh of a clean mesh
```

Measured: the camera switches on frame 25 (stills at 10/20 used camA, at 30/40 camB); the noise W goes 0.05 -> 1.5
from frame 1 to 30; QuadriFlow turned a 2,036-face head (60 tris) into 2,894 quads, 0 tris, no holes.
Gotchas found:
- **Parenting to a new empty:** its `matrix_world` is not updated until the depsgraph runs, so
  `matrix_parent_inverse = empty.matrix_world.inverted()` is identity and children double their offset (the
  carousel landed 8 m away). `ring()` sets children local to the empty instead.
- **Bubbles:** with IOR 1.0 they vanish; with 1.33 + `thickness_mode="SLAB"` + raytraced refraction they look right
  in EEVEE. In Cycles the same material is a solid glass ball: give the sphere `solidify(0.001)`. The rainbow
  fringe is faint under white light; it needs colour around it.
- `color_variation` now uses Object coordinates: on a flat disc (the tea) Generated coordinates gave wood-grain
  streaks.
- Squash and stretch only on props and the mascot, never on the real product photo (it would change the product).
- Lights are per shot: shot B sits 8 m away from the rig, so its wall rendered grey. Give each shot its own lights,
  or move the rig with the camera.
Ideas kept for later (not in the kit yet): lattice deform (bend a prop), skin modifier (quick tubes and branches),
curve rigging (a cable or tail that follows a curve), dynamic-paint rain ripples on a puddle.

## AI-generated 3D models (meshfix.py, verified 2026-12-11)

Models from AI 3D tools (Tripo, Meshy, Hunyuan3D, Rodin...) arrive broken in predictable ways: all triangles,
duplicated vertices, faces pointing inward, holes, floating fragments, a rotated/scaled parent (cm, Y-up), millions
of faces, messy UVs. `scripts/meshfix.py` fixes the safe part headless, in the order the clean-up guides use:
inspect, remove junk and fix normals, topology and poly count, UVs and bake.

```python
import blendkit as bk, meshfix as mf          # same sys.path line as blendkit
m = mf.import_model(r"C:\job\model.glb", height=1.2)   # .glb .gltf .obj .fbx .stl .ply; joined, scale 1, on the floor
print(mf.report(m))      # duplicates, loose bits, islands, holes, non-manifold, inward faces, tris/quads, UVs
orig = mf.clean(m)       # keeps a hidden untouched copy (<name>_orig) and returns it
mf.fit(m, height=1.2)    # again, if clean() removed fragments that changed the bounding box
mf.decimate(m, target_faces=60000)                     # props/stills: keeps UVs and texture
low = mf.remesh(mf.duplicate(m, "low"), voxel=0.01)    # broken or uneven mesh: even quads, watertight, no UVs
mf.unwrap(low); mf.bake(orig, low, "DIFFUSE", size=2048, path=r"C:\job\low_color.png")   # colour back on
```

`clean()` steps: apply transforms, merge by distance (0.1 mm), delete loose verts/edges, delete fragments under 1 %
of the faces, recalculate normals outward, fill holes up to 12 edges, triangles to quads (40 degrees), smooth by
angle. `bake()` kinds: DIFFUSE, EMIT (unlit models), NORMAL, AO; Cycles selected-to-active, cage extrusion 0.02.

Test (`scripts/meshfix_test.py OUT_DIR`, 5 s): a sphere broken on purpose (every vertex doubled, a third of the faces
flipped, two holes, 5 fragments, 20 loose verts, a cm/Y-up parent) round-tripped through GLB. Before: 9,932
duplicates, 3,976 islands, 1,315 inward faces, 11,958 boundary edges. After `clean()`: 0 / 1 / 0 / 0, 2,048 faces
(1,920 quads), exactly the original sphere. Remesh at 0.02 m + bake: the colour grid comes back sharp.

Limits (seen in the test, and in the tutorial below):
- **A filled hole has no colour in the original.** The bake ray finds the inside of the far side, so the patch
  bakes in a wrong colour. Paint it over, or fill the holes before texturing in the AI tool.
- Remesh destroys UVs and every detail smaller than `voxel`. Start at about 1/150 of the height and check a still.
- Decimate too far gives messy triangles and shading streaks. Look at a still each time.
- Not automatic: sculpting big holes shut (Inflate brush, then remesh), retopology with real edge loops for rigging
  (fingers, elbows, knees), separate eyes, teeth and tongue for a face rig. Regenerate the part instead.
  Generating a character in separate parts (head, arms, garment) gives far more detail than one generation.
- Mixamo auto-rig wants an OBJ under ~700k faces (decimate first).
- **An AI 3D model is never the real product**: show the real photo. A 3D version of a brand's mascot needs the
  user's OK and must look like the real one. AI 3D tools need an account, which the user creates.

## Learning more

Channels worth studying for new techniques (watch, then turn what works into a tested blendkit helper):
Ducky 3D (motion graphics), CG Geek (product visualisation), Blender Guru (lighting, realism), CG Fast Track
(fundamentals). Blender's own `background_job.py` template shows the headless pattern. Official release notes:
developer.blender.org/docs/release_notes/ (refuses automated fetches; read in the built-in browser).
AI 3D clean-up tutorial studied (2026-12-11): "How to Fix AI Generated 3D Models - Vol. 1" (youtube.com/watch?v=O6G6taj5M14,
23 min): parts generated separately, inflate + remesh for high-poly holes, F + dissolve for low-poly holes, Alt+J for
quads, decimate for props, Smart UV vs seams, bake high to low (Marmoset or Blender), AO multiplied on the colour.

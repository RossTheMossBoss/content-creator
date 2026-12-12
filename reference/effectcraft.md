# EffectCraft scripting (verified on EffectCraft 0.26.0)

EffectCraft runs After Effects-style ExtendScript (`app.project`, comps, layers, properties). Everything below was
run and rendered on Windows 11.

## Commands

```powershell
$e = "<the EffectCraft path from apps.py --json>"
& $e script video.jsx --empty --save-as video.ecproj          # build a new project from a script
& $e script more.jsx --project video.ecproj --save            # change an existing project
& $e render-frame --project video.ecproj --comp Main --time 2.5 --out f.png --max-side 960
& $e render --project video.ecproj --comp Main --out video.mp4 --format h264 --audio on
& $e render --project video.ecproj --comp Main --out clip.webm --format webm          # transparent: --channels rgba
& $e render --project video.ecproj --comp Main --out anim.gif --format gif --resolution half
& $e props video.ecproj ...    # (with --project) a layer's property tree: props <comp> <layer> --flat
& $e script --eval "app.project.numItems" --project video.ecproj                      # quick query
```

- `writeLn(...)` prints from a script. A script error prints `file:line:col` and exits 1. **The project is still
  saved up to the failing line**, so fix the script and rebuild from `--empty`, don't append to a broken project.
- `app.project.save()` and `Folder.current` don't work in the CLI: save with `--save-as` / `--save`.
- `--empty` projects already contain 2 items; look comps up by name, not by index.
- Use absolute paths with forward slashes in `new File("C:/path/to/file.png")`.
- Render speed: 100-160 fps at 1080p for simple comps (text, shapes, solids), but about **10 fps** with heavy effects
  (particles like Snowfall, Glow, blur over the full frame): a 36 s 1080p music video took 111 s. Run long renders
  in the background, and preview with `--resolution half` or a short range (`--start 0 --end 4`). `--gpu` was slower
  than the CPU default in our test, so leave it off.

## Building blocks

```js
var W = 1920, H = 1080, DUR = 15, FPS = 30;
var comp = app.project.items.addComp("Main", W, H, 1, DUR, FPS);

// Background: solid + gradient
var bg = comp.layers.addSolid([0, 0, 0], "BG", W, H, 1);
var ramp = bg.property("Effects").addProperty("ADBE Ramp");
ramp.property("Start Color").setValue([0.1, 0.1, 0.4]);
ramp.property("End Color").setValue([0.6, 0.1, 0.4]);

// Text, styled. Layers added later sit ON TOP.
var t = comp.layers.addText("Hello");
var st = t.property("Source Text"), d = st.value;
d.font = "Arial-BoldMT";          // PostScript names: ArialMT, Arial-BoldMT, SegoeUI, SegoeUI-Bold, Impact, Georgia, Consolas...
d.fontSize = 140; d.fillColor = [1, 1, 1]; d.tracking = 50;
d.applyStroke = true; d.strokeColor = [0, 0, 0]; d.strokeWidth = 6;
d.justification = ParagraphJustification.CENTER_JUSTIFY;
st.setValue(d);
t.property("Transform").property("Position").setValue([W / 2, H / 2]);  // text anchor = baseline

// Timing: when a layer is visible
t.inPoint = 0.5; t.outPoint = 5;          // or layer.startTime = 3 to shift a whole layer/footage

// Keyframes with easing (never leave motion linear)
var sc = t.property("Transform").property("Scale");
sc.setValueAtTime(0.5, [0, 0]); sc.setValueAtTime(1.2, [100, 100]);
var ease = new KeyframeEase(0, 80);                      // speed 0, influence 80% = strong ease
sc.setTemporalEaseAtKey(2, [ease, ease, ease]);          // one KeyframeEase per dimension (Scale has 3)
var op = t.property("Transform").property("Opacity");
op.setValueAtTime(0.5, 0); op.setValueAtTime(1, 100);
op.setValueAtTime(4.5, 100); op.setValueAtTime(5, 0);

// Expressions (JavaScript): wiggle, loopOut, time, Math
t.property("Transform").property("Position").expression = "wiggle(2, 15)";
t.property("Transform").property("Scale").expression = "var s = 100 + 4*Math.sin(time*3); [s, s]";

// Effects by match name (full list: effectcraft-effects.md)
t.property("Effects").addProperty("ADBE Glo2");                                   // Glow
t.property("Effects").addProperty("ADBE Drop Shadow").property("Distance").setValue(12);
var blur = t.property("Effects").addProperty("ADBE Gaussian Blur 2").property("Blurriness");
blur.setValueAtTime(0.5, 40); blur.setValueAtTime(1.2, 0);                         // blur-in

// Typewriter / reveal text animator
var an = t.property("Text").property("Animators").addProperty("ADBE Text Animator");
an.property("Properties").addProperty("ADBE Text Opacity").setValue(0);
var sel = an.property("Selectors").addProperty("ADBE Text Selector");
sel.property("Start").setValueAtTime(0.5, 0); sel.property("Start").setValueAtTime(2, 100);

// Shape layer: ellipse / rectangle with fill (and stroke)
var sh = comp.layers.addShape(); sh.name = "Dot";
var g = sh.property("Contents").addProperty("ADBE Vector Group");
g.property("Contents").addProperty("ADBE Vector Shape - Ellipse").property("Size").setValue([160, 160]);
// rectangle: "ADBE Vector Shape - Rect" (Size, Roundness); stroke: "ADBE Vector Graphic - Stroke" (Color, Stroke Width)
g.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue([1, 0.3, 0.5]);
sh.property("Transform").property("Position").setValue([W / 2, H / 2]);

// Footage: images, video, audio (music!)
var img = app.project.importFile(new ImportOptions(new File("C:/job/photo.jpg")));
var il = comp.layers.add(img);                       // centred; scale to cover:
var s = Math.max(W / img.width, H / img.height) * 100;
il.property("Transform").property("Scale").setValue([s, s]);
var song = app.project.importFile(new ImportOptions(new File("C:/job/song.wav")));
comp.layers.add(song);                               // audio layer; render with --audio on
// song.duration (seconds) -> make the comp that long: create the comp after importing.

// Nested comp (precomp), e.g. a reusable lower third
var sub = app.project.items.addComp("LowerThird", W, H, 1, 4, FPS);
sub.layers.addText("Name");
var l = comp.layers.add(sub); l.startTime = 2;

// Particles / atmosphere
var snow = comp.layers.addSolid([0, 0, 0], "Snow", W, H, 1);
snow.property("Effects").addProperty("ec.sim.ccsnowfall");
snow.blendingMode = BlendingMode.SCREEN;

// Camera (3D) — 3D layers need layer.threeDLayer = true
comp.layers.addCamera("Cam", [W / 2, H / 2]);
```

## Recipes

- **Slideshow / photo video:** for each photo, a layer with `startTime = i * D`, `outPoint = startTime + D + 0.5`
  (overlap), a slow Ken Burns zoom (Scale 100 → 110 eased over D) and an Opacity fade-in over the overlap.
  Optional caption text per photo. Put the music layer at the bottom; make DUR = song length.
- **Beat sync:** beat = 60 / bpm. Put cuts and keyframes on `n * beat`. A pulse on the beat:
  `var b = 60/BPM; var p = (time % b) / b; var s = 100 + 8 * Math.exp(-p * 6); [s, s]` on Scale.
- **Audio visualizer (verified):** a solid with `ADBE AudSpect`, blending mode ADD:
  `Audio Layer` = musicLayer.index, `Start Point`/`End Point` = [160, H-120] / [W-160, H-120],
  `Maximum Height` 2500, `Thickness` 14, `Frequency bands` 48, `End Frequency` 4000, `Softness` 20,
  `Inside Color` / `Outside Color`. (Smaller Maximum Height values give barely visible bars.) `ADBE AudWave`
  draws a waveform the same way.
- **Lyric video:** one text layer per line with inPoint/outPoint from the lyric timings, typewriter animator, glow.
- **Lower third:** a rounded rectangle shape sliding in from the left (Position keyframes eased), name + title text
  parented to it (`textLayer.parent = shapeLayer`).
- **Transitions between scenes:** precomp each scene, overlap them 0.5 s, and fade or wipe the upper one
  (`ADBE Linear Wipe` Transition Completion 0 → 100, or the `ADBE Radial Wipe`, `ec.transition.*` effects).

## Layout checks

Text should stay inside the title-safe area (5% margin). After `render-frame`, look at the PNG: if text is cut off or
crowded, reduce `fontSize`, use a box (`comp.layers.addBoxText([w, h], "text")`) or split lines with `\r`.

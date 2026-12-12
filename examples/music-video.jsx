// Music video for "Neon Afternoon" (112 bpm, 16 bars + 1 tail bar)
var DIR = "C:/path/to/job/";   // the job folder, forward slashes
var W = 1920, H = 1080, FPS = 30, BPM = 112, BEAT = 60 / BPM, BAR = 4 * BEAT;

var song = app.project.importFile(new ImportOptions(new File(DIR + "neon-afternoon.wav")));
var DUR = song.duration;
var comp = app.project.items.addComp("Main", W, H, 1, DUR, FPS);

function easeKeys(prop) { var e = new KeyframeEase(0, 75); for (var k = 1; k <= prop.numKeys; k++) { var dims = prop.value instanceof Array ? prop.value.length : 1; var arr = []; for (var d = 0; d < dims; d++) arr.push(e); prop.setTemporalEaseAtKey(k, arr, arr); } }
function styledText(str, size, color, font) {
  var t = comp.layers.addText(str); var p = t.property("Source Text"); var d = p.value;
  d.font = font || "Arial-BoldMT"; d.fontSize = size; d.fillColor = color; d.tracking = 40;
  d.justification = ParagraphJustification.CENTER_JUSTIFY; p.setValue(d); return t;
}

// 1. Background gradient that slowly shifts hue
var bg = comp.layers.addSolid([0, 0, 0], "BG", W, H, 1);
var ramp = bg.property("Effects").addProperty("ADBE Ramp");
ramp.property("Start Color").setValue([0.98, 0.36, 0.45]);
ramp.property("End Color").setValue([0.17, 0.06, 0.34]);
var hue = bg.property("Effects").addProperty("ADBE HUE SATURATION");

// 2. Snow-like sparkle particles for depth
var sp = comp.layers.addSolid([0, 0, 0], "Sparkles", W, H, 1);
sp.property("Effects").addProperty("ec.sim.ccsnowfall");
sp.blendingMode = BlendingMode.SCREEN;
sp.property("Transform").property("Opacity").setValue(60);

// 3. Beat-pulsing sun (circle) that grows in the chorus
var sun = comp.layers.addShape(); sun.name = "Sun";
var g = sun.property("Contents").addProperty("ADBE Vector Group");
g.property("Contents").addProperty("ADBE Vector Shape - Ellipse").property("Size").setValue([420, 420]);
g.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue([1, 0.82, 0.45]);
sun.property("Transform").property("Position").setValue([W / 2, H * 0.42]);
sun.property("Transform").property("Scale").expression =
  "var b = " + BEAT + "; var p = (time % b) / b; var base = time < " + (8 * BAR) + " ? 85 : 100; var s = base + 7 * Math.exp(-p * 6); [s, s]";
sun.property("Effects").addProperty("ADBE Glo2");

// 4. Audio spectrum visualizer along the bottom
var musicLayer = comp.layers.add(song);
var vis = comp.layers.addSolid([0, 0, 0], "Visualizer", W, H, 1);
var spec = vis.property("Effects").addProperty("ADBE AudSpect");
writeLn("spectrum props:");
for (var i = 1; i <= spec.numProperties; i++) writeLn("  " + spec.property(i).name);
try { spec.property("Audio Layer").setValue(musicLayer.index); } catch (e) { writeLn("audio layer: " + e); }
try { spec.property("Start Point").setValue([160, H - 120]); spec.property("End Point").setValue([W - 160, H - 120]); } catch (e) { writeLn("points: " + e); }
try { spec.property("Maximum Height").setValue(2500); spec.property("Thickness").setValue(14); spec.property("Frequency bands").setValue(48); spec.property("End Frequency").setValue(4000); spec.property("Softness").setValue(20); } catch (e) { writeLn("height: " + e); }
try { spec.property("Inside Color").setValue([1, 1, 1]); spec.property("Outside Color").setValue([1, 0.6, 0.8]); } catch (e) { writeLn("colors: " + e); }
vis.blendingMode = BlendingMode.ADD;

// 5. Title: blur-in + typewriter reveal in the intro, then slides up
var title = styledText("NEON AFTERNOON", 150, [1, 1, 1]);
title.property("Transform").property("Position").setValue([W / 2, H * 0.80]);
var tb = title.property("Effects").addProperty("ADBE Gaussian Blur 2").property("Blurriness");
tb.setValueAtTime(0.3, 30); tb.setValueAtTime(1.6, 0); easeKeys(tb);
var an = title.property("Text").property("Animators").addProperty("ADBE Text Animator");
an.property("Properties").addProperty("ADBE Text Opacity").setValue(0);
var sel = an.property("Selectors").addProperty("ADBE Text Selector");
sel.property("Start").setValueAtTime(0.3, 0); sel.property("Start").setValueAtTime(2.2, 100);
title.property("Effects").addProperty("ADBE Drop Shadow").property("Distance").setValue(10);
var tp = title.property("Transform").property("Position");
tp.setValueAtTime(4 * BAR - 0.6, [W / 2, H * 0.80]); tp.setValueAtTime(4 * BAR, [W / 2, H * 0.12]); easeKeys(tp);
var ts = title.property("Transform").property("Scale");
ts.setValueAtTime(4 * BAR - 0.6, [100, 100]); ts.setValueAtTime(4 * BAR, [45, 45]); easeKeys(ts);

// 6. Section captions, each fades in/out on bar lines
function caption(str, t0, t1) {
  var c = styledText(str, 64, [1, 0.95, 0.9], "ArialMT");
  c.property("Transform").property("Position").setValue([W / 2, H * 0.74]);
  c.inPoint = t0; c.outPoint = t1;
  var o = c.property("Transform").property("Opacity");
  o.setValueAtTime(t0, 0); o.setValueAtTime(t0 + 0.5, 100); o.setValueAtTime(t1 - 0.5, 100); o.setValueAtTime(t1, 0);
  var p = c.property("Transform").property("Position");
  p.setValueAtTime(t0, [W / 2, H * 0.74 + 30]); p.setValueAtTime(t0 + 0.6, [W / 2, H * 0.74]); easeKeys(p);
  return c;
}
caption("made by Claude", 4 * BAR + 0.2, 8 * BAR);
caption("with ArtCraft  \u2022  EffectCraft + SoundCraft + FilmCraft", 8 * BAR, 12 * BAR);
caption("112 bpm  \u2022  C major  \u2022  36 seconds", 12 * BAR, 16 * BAR);

// 7. White flash on the downbeat of the chorus + fade to black at the end
var flash = comp.layers.addSolid([1, 1, 1], "Flash", W, H, 1);
var fo = flash.property("Transform").property("Opacity");
fo.setValueAtTime(8 * BAR - 0.05, 0); fo.setValueAtTime(8 * BAR, 70); fo.setValueAtTime(8 * BAR + 0.6, 0);
var black = comp.layers.addSolid([0, 0, 0], "FadeOut", W, H, 1);
var bo = black.property("Transform").property("Opacity");
bo.setValueAtTime(DUR - 2, 0); bo.setValueAtTime(DUR, 100);
bo.setValueAtTime(0, 100); bo.setValueAtTime(0.6, 0);  // fade in from black too
hue.property("Master Hue").setValueAtTime(0, 0); hue.property("Master Hue").setValueAtTime(DUR, 40);
writeLn("duration " + DUR + "s, layers " + comp.numLayers);


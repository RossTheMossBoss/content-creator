// editkit.jsx: reusable animation and editing moves for EffectCraft (ExtendScript, ES3: no let/const/arrow).
// Load at the top of a video script:
//   $.evalFile(new File("<skill>/scripts/editkit.jsx"));
//   var comp = EK.init(app.project.items.addComp("Main", 1080, 1920, 1, 12, 30));
// Every move is an expression term added on top of the layer's own value, so moves stack on one property
// (e.g. spring + punch + bob on Scale/Position). Layer names must be unique (EK.place/EK.shape make them unique).
// Verified on EffectCraft 0.26 (see reference/editing-playbook.md).

var EK = { comp: null, W: 1920, H: 1080, _terms: {}, _items: {}, _n: 0 };

EK.init = function (comp) { EK.comp = comp; EK.W = comp.width; EK.H = comp.height; return comp; };
EK.rgb = function (h) { return [parseInt(h.substr(1, 2), 16) / 255, parseInt(h.substr(3, 2), 16) / 255, parseInt(h.substr(5, 2), 16) / 255]; };
EK.tr = function (l, name) { return l.property("Transform").property(name); };
EK.beat = function (bpm) { return 60 / bpm; };
EK.uid = function (base) { EK._n++; return base + "#" + EK._n; };

// ---- expression stacking -------------------------------------------------------------------------
EK.term = function (layer, propName, stmt) {
  var key = layer.name + "|" + propName;
  if (!EK._terms[key]) EK._terms[key] = [];
  EK._terms[key].push(stmt);
  EK.tr(layer, propName).expression = "var v = value;\n" + EK._terms[key].join("\n") + "\nv;";
  return layer;
};
function _n(x) { return String(Math.round(x * 10000) / 10000); }

// ---- footage, shapes, text -----------------------------------------------------------------------
EK.item = function (path) {            // import once, reuse
  if (!EK._items[path]) EK._items[path] = app.project.importFile(new ImportOptions(new File(path)));
  return EK._items[path];
};
EK.place = function (pathOrItem, x, y, scalePct, tin, tout, name) {
  var it = (typeof pathOrItem === "string") ? EK.item(pathOrItem) : pathOrItem;
  var l = EK.comp.layers.add(it);
  l.name = EK.uid(name || "img");
  EK.tr(l, "Position").setValue([x, y]);
  if (scalePct !== undefined && scalePct !== null) EK.tr(l, "Scale").setValue([scalePct, scalePct]);
  if (tin !== undefined && tin !== null) l.inPoint = tin;
  if (tout !== undefined && tout !== null) l.outPoint = tout;
  return l;
};
EK.fitWidth = function (l, w) { var s = w / l.source.width * 100; EK.tr(l, "Scale").setValue([s, s]); return l; };
EK.anchorBottom = function (l) {        // pivot at the feet: squash/hop/tilt look right
  var w = l.source.width, h = l.source.height, p = EK.tr(l, "Position").value, s = EK.tr(l, "Scale").value[1] / 100;
  EK.tr(l, "Anchor Point").setValue([w / 2, h]);
  EK.tr(l, "Position").setValue([p[0], p[1] + h * s / 2]);
  return l;
};
EK.solid = function (hex, name, tin, tout) {
  var l = EK.comp.layers.addSolid(EK.rgb(hex), EK.uid(name || "solid"), EK.W, EK.H, 1);
  if (tin !== undefined) l.inPoint = tin; if (tout !== undefined) l.outPoint = tout; return l;
};
EK.shape = function (kind, size, hex, x, y, name, roundness) {   // kind: "ellipse" | "rect"
  var l = EK.comp.layers.addShape(); l.name = EK.uid(name || kind);
  var g = l.property("Contents").addProperty("ADBE Vector Group");
  var s = g.property("Contents").addProperty(kind === "ellipse" ? "ADBE Vector Shape - Ellipse" : "ADBE Vector Shape - Rect");
  s.property("Size").setValue(size);
  if (kind !== "ellipse" && roundness) s.property("Roundness").setValue(roundness);
  g.property("Contents").addProperty("ADBE Vector Graphic - Fill").property("Color").setValue(EK.rgb(hex));
  EK.tr(l, "Position").setValue([x, y]);
  return l;
};
EK.text = function (str, x, y, o) {     // o: {font, size, color, tracking, stroke, strokeWidth, justify}
  o = o || {};
  var l = EK.comp.layers.addText(str); l.name = EK.uid("txt");
  var st = l.property("Source Text"), d = st.value;
  d.font = o.font || "Inter-SemiBold"; d.fontSize = o.size || 60; d.fillColor = EK.rgb(o.color || "#111111");
  d.tracking = o.tracking || 0;
  if (o.stroke) { d.applyStroke = true; d.strokeColor = EK.rgb(o.stroke); d.strokeWidth = o.strokeWidth || 8; }
  d.justification = ParagraphJustification.CENTER_JUSTIFY; st.setValue(d);
  EK.tr(l, "Position").setValue([x, y]);
  return l;
};

// ---- entrances and exits (Scale) ------------------------------------------------------------------
// spring: 0 -> overshoot -> settle. freq ~ bounciness (18 lively, 12 soft), damp ~ how fast it settles.
EK.spring = function (l, t, freq, damp) {
  freq = freq || 18; damp = damp || 7;
  return EK.term(l, "Scale", "if (time < " + _n(t) + ") { v = [0, 0]; } else { var x = time - " + _n(t) +
    "; var k = 1 - Math.exp(-x * " + damp + ") * Math.cos(x * " + freq + "); v = [v[0] * k, v[1] * k]; }");
};
EK.popOut = function (l, t, d) {         // small grow, then shrink to 0
  d = d || 0.25;
  return EK.term(l, "Scale", "if (time >= " + _n(t) + ") { var x = Math.min(1, (time - " + _n(t) + ") / " + _n(d) +
    "); var k = x < 0.3 ? 1 + 0.12 * x / 0.3 : 1.12 * (1 - (x - 0.3) / 0.7); k = Math.max(0, k); v = [v[0] * k, v[1] * k]; }");
};
EK.punch = function (l, t, amt) {        // a hit on the beat: +amt then decays
  amt = amt || 0.08;
  return EK.term(l, "Scale", "var x = time - " + _n(t) + "; if (x >= 0 && x < 1) { var k = 1 + " + amt +
    " * Math.exp(-x * 10) * Math.cos(x * 20); v = [v[0] * k, v[1] * k]; }");
};
EK.breathe = function (l, amt, period) { // idle life for a standing character
  amt = amt || 0.015; period = period || 2.4;
  return EK.term(l, "Scale", "var k = Math.sin(time * 2 * Math.PI / " + _n(period) + "); v = [v[0] * (1 - " + amt +
    " * k * 0.5), v[1] * (1 + " + amt + " * k)];");
};

// ---- movement (Position / Rotation) ---------------------------------------------------------------
EK.slideIn = function (l, t, dx, dy, d) {   // arrives from offset (dx,dy) with a little overshoot (easeOutBack)
  d = d || 0.45;
  return EK.term(l, "Position", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) +
    ")); var c = 1.70158; var e = 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); v = [v[0] + " + dx +
    " * (1 - e), v[1] + " + dy + " * (1 - e)];");
};
EK.slideOut = function (l, t, dx, dy, d) {  // leaves towards (dx,dy), accelerating (easeInBack)
  d = d || 0.35;
  return EK.term(l, "Position", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) +
    ")); var c = 1.70158; var e = (c + 1) * p * p * p - c * p * p; v = [v[0] + " + dx + " * e, v[1] + " + dy + " * e];");
};
EK.moveTo = function (l, t, d, x, y) {      // eased move from current value to (x, y) (smoothstep)
  return EK.term(l, "Position", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) +
    ")); var e = p * p * (3 - 2 * p); v = [v[0] + (" + x + " - v[0]) * e, v[1] + (" + y + " - v[1]) * e];");
};
EK.whip = function (l, t, dx, d) {          // very fast slide-in with directional motion blur
  d = d || 0.22;
  EK.slideIn(l, t, dx, 0, d);
  var fx = l.property("Effects").addProperty("ADBE Motion Blur");
  fx.property("Direction").setValue(90);
  fx.property("Blur Length").expression = "var x = (time - " + _n(t) + ") / " + _n(d) +
    "; (x >= 0 && x <= 1) ? 140 * Math.sin(Math.PI * x) : 0";
  return l;
};
EK.hop = function (l, t, h, d) {            // anticipation squash -> jump (stretch) -> landing squash
  h = h || 120; d = d || 0.45;              // use EK.anchorBottom(l) first so it squashes at the feet
  EK.term(l, "Position", "var x = (time - " + _n(t) + ") / " + _n(d) + "; if (x >= 0 && x <= 1) { v = [v[0], v[1] - " +
    h + " * Math.sin(Math.PI * x)]; }");
  return EK.term(l, "Scale", "var a = time - " + _n(t) + "; var sx = 1, sy = 1;" +
    " if (a > -0.12 && a < 0) { var q = (a + 0.12) / 0.12; sx = 1 + 0.08 * q; sy = 1 - 0.1 * q; }" +
    " else if (a >= 0 && a <= " + _n(d) + ") { var q2 = Math.sin(Math.PI * a / " + _n(d) + "); sx = 1 - 0.04 * q2; sy = 1 + 0.06 * q2; }" +
    " else if (a > " + _n(d) + " && a < " + _n(d + 0.2) + ") { var q3 = 1 - (a - " + _n(d) + ") / 0.2; sx = 1 + 0.1 * q3; sy = 1 - 0.12 * q3; }" +
    " v = [v[0] * sx, v[1] * sy];");
};
EK.walk = function (l, beat, stepH, tilt, t0, t1) { // one bounce per beat + a sway: a cut-out walk cycle
  stepH = stepH || 20; tilt = tilt || 3; t0 = t0 || 0; t1 = t1 || 9999;
  var on = "(time >= " + _n(t0) + " && time <= " + _n(t1) + ")";
  EK.term(l, "Position", "if " + on + " { v = [v[0], v[1] - " + stepH + " * Math.abs(Math.sin(Math.PI * time / " + _n(beat) + "))]; }");
  return EK.term(l, "Rotation", "if " + on + " { v = v + " + tilt + " * Math.sin(Math.PI * time / " + _n(beat) + "); }");
};
EK.bob = function (l, amp, period, phase) { // floating idle (bubbles, stickers)
  amp = amp || 10; period = period || 1.6; phase = phase || 0;
  return EK.term(l, "Position", "v = [v[0], v[1] + " + amp + " * Math.sin(time * 2 * Math.PI / " + _n(period) + " + " + phase + ")];");
};
EK.shake = function (l, t, d, amp) {        // impact shake, decays to 0 (use on the camera null for the whole frame)
  d = d || 0.35; amp = amp || 18;
  return EK.term(l, "Position", "var x = time - " + _n(t) + "; if (x >= 0 && x <= " + _n(d) + ") { var a = " + amp +
    " * (1 - x / " + _n(d) + "); v = [v[0] + a * Math.sin(x * 83), v[1] + a * Math.cos(x * 61)]; }");
};
EK.wobble = function (l, t, d, deg) {       // excited rotation wiggle, decays
  d = d || 0.6; deg = deg || 8;
  return EK.term(l, "Rotation", "var x = time - " + _n(t) + "; if (x >= 0 && x <= " + _n(d) + ") { v = v + " + deg +
    " * (1 - x / " + _n(d) + ") * Math.sin(x * 30); }");
};
// fades go to / from the layer's own opacity (a shadow set to 16 % fades to 16 %, not 100 %)
// The layer's own opacity, before any expression (blurSlide etc. multiply it): fades go to/from that value.
EK._baseOpacity = function (o) {
  if (o.numKeys) return 100;
  if (o.expression) { try { return o.valueAtTime(0, true); } catch (e) { return 100; } }
  return o.value;
};
EK.fadeIn = function (l, t, d) { var o = EK.tr(l, "Opacity"), v = EK._baseOpacity(o); o.setValueAtTime(t, 0); o.setValueAtTime(t + (d || 0.3), v); return l; };
EK.fadeOut = function (l, t, d) { var o = EK.tr(l, "Opacity"), v = EK._baseOpacity(o); o.setValueAtTime(t, v); o.setValueAtTime(t + (d || 0.3), 0); return l; };

// ---- camera ---------------------------------------------------------------------------------------
// A null at the comp centre that the scene's layers are parented to. Scale/move/shake it like a camera.
EK.camera = function (layers) {
  var cam = EK.comp.layers.addNull(); cam.name = EK.uid("CAM");
  EK.tr(cam, "Position").setValue([EK.W / 2, EK.H / 2]);
  for (var i = 0; i < layers.length; i++) layers[i].parent = cam;
  return cam;
};
EK.push = function (cam, t, d, s1, fx, fy) { // ease the camera to scale s1 (%) keeping point (fx,fy) fixed on screen
  var cx = EK.W / 2, cy = EK.H / 2, k = s1 / 100;
  EK.term(cam, "Position", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) +
    ")); var e = p * p * (3 - 2 * p); var s = 1 + (" + _n(k) + " - 1) * e; v = [" + fx + " - s * (" + fx + " - " + cx +
    "), " + fy + " - s * (" + fy + " - " + cy + ")];");
  return EK.term(cam, "Scale", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) +
    ")); var e = p * p * (3 - 2 * p); var s = 1 + (" + _n(k) + " - 1) * e; v = [v[0] * s, v[1] * s];");
};

// ---- graphic accents ------------------------------------------------------------------------------
EK.burst = function (x, y, t, hex, n, r) {  // comic action lines radiating from a point (impact, "ta-da", reveal)
  n = n || 10; r = r || 170; hex = hex || "#111111";
  var out = [];
  for (var i = 0; i < n; i++) {
    var a = i * 2 * Math.PI / n, l = EK.shape("rect", [12, 54], hex, x, y, "ray", 6);
    EK.tr(l, "Rotation").setValue(a * 180 / Math.PI + 90);
    EK.term(l, "Position", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / 0.35)); var e = 1 - Math.pow(1 - p, 3); var R = " +
      r + " * (0.55 + 0.45 * e); v = [v[0] + R * " + _n(Math.cos(a)) + ", v[1] + R * " + _n(Math.sin(a)) + "];");
    EK.term(l, "Scale", "var p = (time - " + _n(t) + ") / 0.35; v = (p < 0 || p > 1) ? [0, 0] : [v[0] * (1 - p * 0.6), v[1] * (1 - p)];");
    l.inPoint = t; l.outPoint = t + 0.4; out.push(l);
  }
  return out;
};
EK.twinkle = function (l, t, period) {      // sparkle: springs in, then pulses and turns slowly
  EK.spring(l, t, 22, 8);
  EK.term(l, "Scale", "var k = 1 + 0.18 * Math.sin((time - " + _n(t) + ") * 2 * Math.PI / " + _n(period || 0.9) + "); v = [v[0] * k, v[1] * k];");
  return EK.term(l, "Rotation", "v = v + (time - " + _n(t) + ") * 40;");
};

// ---- transitions ----------------------------------------------------------------------------------
// Cartoon iris: a full-frame colour with a round hole that closes on (x,y) at time t (scene cut at t),
// then opens again on the next scene at t + hold. Add it LAST so it sits on top.
EK.iris = function (x, y, t, hex, d, hold, reopen) {
  d = d || 0.45; hold = hold || 0.2;
  var big = Math.sqrt(EK.W * EK.W + EK.H * EK.H) * 2.2;
  var hole = EK.shape("ellipse", [big, big], "#FFFFFF", x, y, "irisHole");
  // NB: expressions do not run on a layer used as a track matte in EffectCraft: keyframes only here.
  var sc = EK.tr(hole, "Scale");
  sc.setValueAtTime(t - d, [100, 100]); sc.setValueAtTime(t - d * 0.35, [12, 12]); sc.setValueAtTime(t, [0, 0]);
  if (reopen !== false) { sc.setValueAtTime(t + hold, [0, 0]); sc.setValueAtTime(t + hold + d * 0.65, [12, 12]); sc.setValueAtTime(t + hold + d, [100, 100]); }
  var cover = EK.solid(hex || "#111111", "irisColour");
  cover.setTrackMatte(hole, TrackMatteType.ALPHA_INVERTED);
  cover.inPoint = t - d; if (reopen !== false) cover.outPoint = t + hold + d;
  return cover;
};
EK.panelWipe = function (t, hex, dir, d) {  // a colour panel sweeps across; cut the scenes at t (panel covers frame)
  d = d || 0.4; dir = dir || 1;
  var p = EK.shape("rect", [EK.W * 1.3, EK.H * 1.1], hex || "#E2B43C", EK.W / 2, EK.H / 2, "panel");
  EK.term(p, "Position", "var x = (time - " + _n(t - d / 2) + ") / " + _n(d) + "; x = Math.min(1, Math.max(0, x)); var e = x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; v = [v[0] + " +
    dir + " * " + EK.W * 1.35 + " * (1 - 2 * e), v[1]];");
  p.inPoint = t - d / 2; p.outPoint = t + d / 2;
  return p;
};
EK.wipeReveal = function (l, t, d, angle) { // reveal a layer with a soft linear wipe
  var w = l.property("Effects").addProperty("ADBE Linear Wipe");
  w.property("Wipe Angle").setValue(angle === undefined ? 90 : angle); w.property("Feather").setValue(60);
  var c = w.property("Transition Completion"); c.setValueAtTime(t, 100); c.setValueAtTime(t + (d || 0.5), 0);
  return l;
};

// ---- real footage (editing the user's videos) ----------------------------------------------------
// clip: place a trimmed piece of a video (or a photo) on the timeline.
//   at = comp time it starts, from = source time it starts at, dur = how long it stays, speed (2 = twice as fast),
//   fit "cover" (fill, crop) | "contain" (whole frame, bars), fx/fy = focus point 0..1 kept in frame when cropping,
//   audioDb: null = mute, a number = keep the clip's own sound at that gain.
// Verified: startTime/inPoint/outPoint trim and layer.stretch (50 = 2x) play the right source frames.
EK.clip = function (path, at, from, dur, o) {
  o = o || {};
  var it = EK.item(path), speed = o.speed || 1;
  var l = EK.comp.layers.add(it); l.name = EK.uid(o.name || "clip");
  if (speed !== 1) l.stretch = 100 / speed;
  l.startTime = at - (from || 0) / speed; l.inPoint = at; l.outPoint = at + dur;
  var sw = it.width, sh = it.height, s = (o.fit === "contain") ? Math.min(EK.W / sw, EK.H / sh) : Math.max(EK.W / sw, EK.H / sh);
  s = s * 100 * (o.zoom || 1);
  EK.tr(l, "Scale").setValue([s, s]);
  var fx = (o.fx === undefined) ? 0.5 : o.fx, fy = (o.fy === undefined) ? 0.5 : o.fy;
  var ex = Math.max(0, sw * s / 100 - EK.W), ey = Math.max(0, sh * s / 100 - EK.H);
  EK.tr(l, "Position").setValue([EK.W / 2 + (0.5 - fx) * ex, EK.H / 2 + (0.5 - fy) * ey]);
  if (it.hasAudio) {
    if (o.audioDb === null || o.audioDb === undefined) l.audioEnabled = false;
    else l.property("Audio").property("Audio Levels").setValue([o.audioDb, o.audioDb]);
  }
  return l;
};
// kenburns: slow push / pull / pan over a layer's life (t0..t1). s0,s1 = scale factors (1.0 -> 1.08 = push-in),
// dx,dy = pixels the frame drifts. Smooth (sine ease), so it reads as a camera move, not a zoom effect.
EK.kenburns = function (l, t0, t1, s0, s1, dx, dy) {
  var p = "Math.min(1, Math.max(0, (time - " + _n(t0) + ") / " + _n(t1 - t0) + "))";
  EK.term(l, "Scale", "var p = " + p + "; var e = 0.5 - 0.5 * Math.cos(Math.PI * p); var k = " + s0 + " + (" + s1 + " - " + s0 + ") * e; v = [v[0] * k, v[1] * k];");
  if (dx || dy) EK.term(l, "Position", "var p = " + p + "; var e = 0.5 - 0.5 * Math.cos(Math.PI * p); v = [v[0] + " + (dx || 0) + " * (e - 0.5), v[1] + " + (dy || 0) + " * (e - 0.5)];");
  return l;
};
// flash: a quick white (or brand-colour) frame flash centred on t: hides a hard cut, lands a beat.
EK.flash = function (t, hex, d, peak) {
  d = d || 0.16;
  var f = EK.solid(hex || "#FFFFFF", "flash", t - d / 2, t + d / 2);
  var o = EK.tr(f, "Opacity"); o.setValueAtTime(t - d / 2, 0); o.setValueAtTime(t - d / 8, peak || 85); o.setValueAtTime(t + d / 2, 0);
  return f;
};
// zoomIn: zoom transition into a cut at t: the outgoing layer rushes in, the incoming one settles from 1.25x.
EK.zoomCut = function (outL, inL, t, d) {
  d = d || 0.22;
  EK.term(outL, "Scale", "var x = (time - " + _n(t - d) + ") / " + _n(d) + "; if (x > 0) { var k = 1 + 0.35 * Math.pow(Math.min(1, x), 2); v = [v[0] * k, v[1] * k]; }");
  EK.term(inL, "Scale", "var x = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d * 1.4) + ")); var k = 1 + 0.25 * Math.pow(1 - x, 3); v = [v[0] * k, v[1] * k];");
  EK.flash(t, "#FFFFFF", 0.1, 45);
};

// ---- moves learned from video-shotcraft (Apache-2.0) shot cards, rebuilt for EffectCraft (2026-12-09) ----------
// See reference/craft-rules.md (rules) and reference/shot-recipes.md (which card maps to which move).

// dealIn: a group lands like cards being dealt, each one sooner than the last (speed from acceleration, rule R2).
// layers already sit at their final slots; each arrives from (dx,dy) with a little spin and lands with a tiny squash.
// o: {dx, dy, first gap s (0.28), ratio (0.78), min gap (0.07), d travel s (0.32), rot deg (10)}.
// Returns the time the last one lands: hold everything still for >= 0.5 s after it before the next beat.
EK.dealIn = function (layers, t, o) {
  o = o || {};
  var dx = (o.dx === undefined) ? 0 : o.dx, dy = (o.dy === undefined) ? EK.H * 0.7 : o.dy;
  var gap = o.first || 0.28, ratio = o.ratio || 0.78, mn = o.min || 0.07, d0 = o.d || 0.32, rot = (o.rot === undefined) ? 10 : o.rot;
  var ti = t, last = t;
  for (var i = 0; i < layers.length; i++) {
    var l = layers[i], d = Math.max(0.14, d0 * Math.pow(ratio, i)), sgn = (i % 2) ? -1 : 1;
    var p = "Math.min(1, Math.max(0, (time - " + _n(ti) + ") / " + _n(d) + "))";
    EK.term(l, "Position", "var p = " + p + "; var e = 1 - Math.pow(1 - p, 3); v = [v[0] + " + dx + " * (1 - e), v[1] + " + dy + " * (1 - e)];");
    EK.term(l, "Rotation", "var p = " + p + "; var e = 1 - Math.pow(1 - p, 3); v = v + " + (rot * sgn) + " * (1 - e);");
    EK.term(l, "Scale", "var a = time - " + _n(ti + d) + "; if (a >= 0 && a < 0.12) { var q = 1 - a / 0.12; v = [v[0] * (1 + 0.05 * q), v[1] * (1 - 0.05 * q)]; }");
    EK.term(l, "Opacity", "if (time < " + _n(ti) + ") { v = 0; }");
    last = ti + d;
    ti += gap; gap = Math.max(mn, gap * ratio);
  }
  return last;
};

// crashZoom: "look at THIS!": a 0.2 s pull-back, a 0.2 s accelerating rush to scale s1 around (fx,fy), then either
// the target is pulled to the frame centre; then a small overshoot settle ("bounce", elastic) or a hard stop with a decaying shake ("slam", weight). Use it on the
// camera null from EK.camera. Composes with earlier camera moves (scales about the point from where the camera is).
// A whole-frame hit: at most 3 per film (rule R4). Hold the wide >= 1 s before and the close-up >= 1.5 s after.
EK.crashZoom = function (cam, t, s1, fx, fy, style) {
  var k = s1 / 100, fin = (style === "slam") ? k : k * 0.955;
  var s = "var a = time - " + _n(t) + "; var s = 1;" +
    " if (a >= -0.2 && a < 0) { var q = (a + 0.2) / 0.2; s = 1 - 0.03 * q * q * (3 - 2 * q); }" +
    " else if (a >= 0 && a < 0.2) { var q2 = a / 0.2; s = 0.97 + (" + _n(k) + " - 0.97) * q2 * q2 * q2; }" +
    " else if (a >= 0.2) { var q3 = Math.min(1, (a - 0.2) / 0.17); s = " + _n(k) + " + (" + _n(fin) + " - " + _n(k) + ") * (1 - Math.pow(1 - q3, 2)); }";
  EK.term(cam, "Scale", s + " v = [v[0] * s, v[1] * s];");
  // the target also travels to the frame centre during the rush (m: 0 -> 1), so the close-up is centred on it
  var m = " var m = (a < 0) ? 0 : ((a < 0.2) ? Math.pow(a / 0.2, 3) : 1);";
  EK.term(cam, "Position", s + m + " v = [" + fx + " - s * (" + fx + " - v[0]) + (" + _n(EK.W / 2) + " - " + fx + ") * m, " +
    fy + " - s * (" + fy + " - v[1]) + (" + _n(EK.H / 2) + " - " + fy + ") * m];");
  if (style === "slam") EK.shake(cam, t + 0.2, 0.22, 14);
  return cam;
};

// blurSlide: a calm text or element entrance: rises dy px, un-blurs and fades in on one ease-out curve.
// For a line of words, give each word layer its own call ~0.13 s apart (EK.blurWords does that).
EK.blurSlide = function (l, t, dy, d, blur) {
  dy = (dy === undefined) ? 40 : dy; d = d || 0.5; blur = (blur === undefined) ? 18 : blur;
  var e = "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) + ")); var e = 1 - Math.pow(1 - p, 3);";
  EK.term(l, "Position", e + " v = [v[0], v[1] + " + dy + " * (1 - e)];");
  EK.term(l, "Opacity", e + " v = v * e;");
  var b = l.property("Effects").addProperty("ADBE Gaussian Blur 2");
  b.property("Blurriness").expression = "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) + ")); " + blur + " * Math.pow(1 - p, 3)";
  return l;
};
EK.blurWords = function (layers, t, gap, dy, d) {
  gap = gap || 0.13;
  for (var i = 0; i < layers.length; i++) EK.blurSlide(layers[i], t + i * gap, dy, d);
  return t + (layers.length - 1) * gap + (d || 0.5);
};

// marker: a highlighter stroke drawn left -> right behind a key word (one per frame, the word that matters).
// (x,y) = centre of the word, w,h = its box. Call it BEFORE you add the word's layer so it sits underneath.
// Draws in d s (0.3) starting 0.15-0.25 s after the word lands.
EK.marker = function (x, y, w, h, t, hex, d) {
  d = d || 0.3;
  var l = EK.shape("rect", [w, h], hex || "#E2B43C", 0, 0, "marker", h * 0.35);
  EK.tr(l, "Anchor Point").setValue([-w / 2, 0]);
  EK.tr(l, "Position").setValue([x - w / 2, y]);
  EK.tr(l, "Rotation").setValue(-1.5);
  EK.tr(l, "Opacity").setValue(80);
  EK.term(l, "Scale", "var p = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) + ")); var e = 1 - Math.pow(1 - p, 2); v = [v[0] * e, v[1]];");
  return l;
};

// Contact shadow + lift: an object that rises shows it through its shadow (bigger, softer, fainter), so it never
// looks like it is floating. shadowFor makes a soft ellipse at (x,y) (the object's feet); lift raises the object h px
// over d s at t, holds, and sets it down again at `until` (omit to stay up).
EK.shadowFor = function (x, y, w, hex) {
  var s = EK.shape("ellipse", [w, w * 0.16], hex || "#111111", x, y, "shadow");
  EK.tr(s, "Opacity").setValue(30);
  s.property("Effects").addProperty("ADBE Gaussian Blur 2").property("Blurriness").setValue(10);
  return s;
};
EK.lift = function (obj, shadow, t, d, h, until) {
  d = d || 0.5; h = h || 60; until = (until === undefined) ? 99999 : until;
  var L = "var u = Math.min(1, Math.max(0, (time - " + _n(t) + ") / " + _n(d) + ")); var dn = Math.min(1, Math.max(0, (time - " + _n(until) +
    ") / " + _n(d * 0.7) + ")); var L = u * u * (3 - 2 * u) * (1 - dn * dn);";
  EK.term(obj, "Position", L + " v = [v[0], v[1] - " + h + " * L];");
  if (shadow) {
    EK.term(shadow, "Scale", L + " v = [v[0] * (1 + 0.3 * L), v[1] * (1 + 0.3 * L)];");
    EK.term(shadow, "Opacity", L + " v = v * (1 - 0.55 * L);");
  }
  return obj;
};

// ---- Blender bridge (verified 2026-12-10) -------------------------------------------------------------------
// EK.seq: put a Blender render (PNG sequence f_0001.png, f_0002.png... from blendkit.render_frames, RGBA when the
// Blender scene used transparent=True) on the timeline. Alpha and shadow-catcher shadows come through. Render the
// Blender scene at the comp's fps. ProRes 4444 .mov and VP9 .webm with alpha also import; QuickTime-PNG .mov does NOT.
EK.seq = function (firstFrame, x, y, scalePct, tin, name) {
  var io = new ImportOptions(new File(firstFrame)); io.sequence = true;
  var l = EK.comp.layers.add(app.project.importFile(io)); l.name = EK.uid(name || "blender");
  EK.tr(l, "Position").setValue([x === undefined ? EK.W / 2 : x, y === undefined ? EK.H / 2 : y]);
  if (scalePct) EK.tr(l, "Scale").setValue([scalePct, scalePct]);
  if (tin) l.startTime = tin;
  return l;
};

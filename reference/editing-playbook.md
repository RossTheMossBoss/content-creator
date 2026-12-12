# Editing playbook: craft rules and tools for any edited video

Read this before building any ad, reel, short or edit. It has two parts:
- **B**: craft rules that hold for short-form video in general.
- **C**: the tools that make them cheap. They are tested:
  - `editkit.jsx` (EffectCraft moves);
  - `blendkit.py` (Blender 3D shots and layers, see blender.md; bring them in with `EK.seq`);
  - `adkit.py` (graphics);
  - `cut.py` (editing real footage);
  - `analyze.py` (measuring any video).

Also read [craft-rules.md](craft-rules.md) (rules with IDs for planning and the pre-delivery self-check: holds,
acceleration, at most 3 whole-frame hits, text sizes, sound) and pick shots from
[shot-recipes.md](shot-recipes.md) (a menu of single-shot moves mapped to the kit).

What a *particular* kind of video should look like (its pace, structure and tricks) lives in the reference
library, not here: `memory.py cards` lists the style cards. The films studied so far, with their measurements,
are reference cards in `../library/references/`. The user's brands are in their memory home.

## B. Craft rules for short video

**Hook (0-3 s)**
- Something moves in the first frame, with on-screen text by 0.5 s.
- No logo intro: the brand comes later, or lives in the character.
- Start in the middle of the action.
- Meta rates Hook Rate as 3-second views divided by impressions. Test 2-3 hooks with the same body.

**Length**
- 9-15 s for a mascot episode; 15-30 s at most for Reels ads.
- One idea per ad.

**Cut rhythm**
- Cut **on the beat or the bar**. At 110 bpm one bar is 2.18 s, so shots of 1 or 2 bars work.
- Calm story: 2-4 s per shot. Energetic or montage: 1-2 s.
- Speed up into the climax, then hold the end card 2.5-4 s.
- Cut on the word when there is narration or a caption.

**Every shot has one new thing**
- A new angle, a new action, a new piece of text, or a new product.
- If nothing changes for 2 s, add a beat: punch, bubble, sparkle, or a camera push.

**Sound off first**
- About 20-85 % watch muted (sources disagree; design for muted).
- Big captions in the brand font, built word by word on the beat.
- Emotion goes in **bubbles** (heart, ?, !) and **onomatopoeia** (POP!, SIP.), never in speech only.

**Sound on is a bonus**
- Every pop, hit and cut gets a sound: a hit from the song, or real licensed foley.
- The music follows the action: it stops when the character stops, and a drop lands on the reveal.

**Character acting (the 12 principles, adapted for cut-out PNGs)**
- **Anticipation** before every big move: squash before a hop, a pull back before a whip.
- **Overshoot** on every arrival: spring and easeOutBack. Never linear.
- **Squash and stretch** on hops and landings.
- **Follow-through and secondary action**: bubbles bob, sparkles keep twinkling, the shadow breathes with the step.
- **Holds**: after a gag, freeze 0.5-1 s so it reads.
- **Stagger**: things never appear together. Offset them 2-4 frames, or half a beat for a list.
- **Staging**: one focal point per moment. Push the camera toward it; the rest stays quiet.

**Scale and the real product**
- The product is always the real photo, never redrawn. The character interacts with it: points at it, lifts it, sits in it, tries it on.
- A small character next to a big product photo is a good gag, and it makes the product the hero.

**Transitions that feel animated**
- Iris close on the character, then iris open: a cartoon ending or a chapter break.
- A colour panel wipe in a brand colour.
- A whip with motion blur.
- A match cut on shape (cap to cap, cup to cup).
- Cross dissolves are for calm moods only.

**End card**
- Logo, product name, one line and the tagline, with the character beside the logo (Max/Bugs style).
- Inside the safe zone. Hold it 2.5-4 s.
- Keep text out of the bottom 35 % of 9:16 (Meta's guidance for Reels ads), plus about 250 px at the top and 120 px on the right.

**Colour script**
- Pick a mood per scene: calm = a soft neutral; peak = a saturated brand colour; end = calm again.
- One accent colour per frame.

## C. The kit (tested)

### `scripts/adkit.py` (Pillow)

Makes the graphics EffectCraft can't: brand fonts, bubbles and stickers.

```python
import sys; sys.path.insert(0, r"<skill>/scripts"); import adkit
k = adkit.Kit(out_dir, font=r"...\BrandFont-Variable.ttf", axes=[72, 600, 50, 0])   # axes: only for a variable font, in its own order
k.text("Nobody reads the label.", 76)                      # {"path","w","h"} tight transparent PNG (stroke= for an outline)
k.caption("Five colours. One small box.", 88, cx=540, y=330, max_w=900, emphasis={"small"})
                                                      # per-word PNGs with centre x,y on one baseline: pop each on a beat
k.bubble("heart")    # also question | exclaim | note | sparkle | "text:OK"; tail="left"/"right"
k.sfx_word("POP!", 150)                               # heavy type, thick outline, tilted
k.sparkle(110); k.sticker(png, border=40)             # 4-point star; die-cut outline + soft shadow
adkit.beats(110, 8, start=0.0, every=1)               # beat times; every=4 gives bar lines
```

### `scripts/editkit.jsx` (EffectCraft moves)

**Paste it inline at the top of the generated script**:
`js = open(r"<skill>/scripts/editkit.jsx").read() + your_js`.
`$.evalFile` is blocked outside the script's own folder; don't change that security preference.

Moves are stacked expression terms, so several can share one property. Layer names must be unique: `EK.place` and
`EK.shape` handle that.

| Call | What it does |
|---|---|
| `EK.init(comp)` | Must come first. |
| `EK.place(path, x, y, scale, tin, tout, name)` | Import (cached) and place. |
| `EK.fitWidth(l, w)`, `EK.anchorBottom(l)` | `anchorBottom` puts the pivot at the feet, for hop and squash. |
| `EK.solid(hex)`, `EK.shape("ellipse"/"rect", [w,h], hex, x, y)`, `EK.text(str, x, y, {font,size,color})` | Basic layers. |
| `EK.spring(l, t, freq=18, damp=7)` | Pop in with overshoot. Use 12 for soft, 22 for snappy. |
| `EK.popOut(l, t)`, `EK.punch(l, t, 0.08)`, `EK.breathe(l)` | Exit, a hit on the beat, idle life. |
| `EK.slideIn(l, t, dx, dy, d)`, `EK.slideOut(...)` | easeOutBack in, easeInBack out. |
| `EK.moveTo(l, t, d, x, y)` | Smoothstep move. |
| `EK.whip(l, t, dx, d=0.22)` | Fast slide-in with directional motion blur. |
| `EK.hop(l, t, h, d)` | Anticipation squash, jump stretch, landing squash. |
| `EK.walk(l, beat, stepH, tilt, t0, t1)` | Bounce and sway per beat: a cut-out walk. |
| `EK.bob(l, amp, period)`, `EK.wobble(l, t, d, deg)`, `EK.shake(l, t, d, amp)` | Float, excited wiggle, impact shake. |
| `EK.fadeIn` / `EK.fadeOut(l, t, d)` | Opacity fades. |
| `EK.camera([layers])` | Returns a null "camera" with the layers parented to it. |
| `EK.push(cam, t, d, scale%, fx, fy)` | Eased push-in that keeps (fx, fy) fixed. Use `EK.shake(cam, ...)` for impacts. |
| `EK.burst(x, y, t, hex, n, r)` | Comic action lines. |
| `EK.twinkle(l, t)` | Sparkle: pops in, pulses and turns. |
| `EK.iris(x, y, t, hex, d, hold, reopen)` | Cartoon iris closes on (x, y) at t, then opens on the next scene. Add it last. |
| `EK.panelWipe(t, hex, dir, d)` | Colour panel sweep; swap the scenes at t. Add it last. |
| `EK.wipeReveal(l, t, d, angle)` | Soft linear-wipe reveal of one layer (logo, wordmark). |
| `EK.clip(path, at, from, dur, {speed, fit, fx, fy, audioDb, zoom})` | Real footage: the piece of `path` from `from`, placed at `at` for `dur`. `speed` 2 = twice as fast. `fit` "cover"/"contain"; `fx`/`fy` is the focus point kept when cropping. `audioDb` null mutes. |
| `EK.kenburns(l, t0, t1, s0, s1, dx, dy)` | Slow push, pull or pan over a still or clip (sine eased). |
| `EK.flash(t, hex, d, peak)` | Quick flash frame centred on a cut. |
| `EK.zoomCut(outLayer, inLayer, t, d)` | Zoom transition: the outgoing layer rushes in, the incoming one settles, with a small flash. |
| `EK.dealIn(layers, t, {dx, dy, first, ratio, min, d, rot})` | A group lands like dealt cards, each sooner than the last, with a small spin and landing squash. Layers start at their final slots. Returns the last landing time: hold ≥ 0.5 s after it. |
| `EK.crashZoom(cam, t, scale%, x, y, "bounce"/"slam")` | 0.2 s pull-back, 0.2 s accelerating rush that brings (x, y) to the centre at `scale`, then an elastic settle or a hard stop with shake. A whole-frame hit: ≤ 3 per film. |
| `EK.blurSlide(l, t, dy, d, blur)`, `EK.blurWords(layers, t, gap)` | Calm entrance: rise + unblur + fade on one ease-out curve; `blurWords` staggers words ~0.13 s apart and returns when the last one settles. |
| `EK.marker(x, y, w, h, t, hex, d)` | Highlighter stroke drawn left to right on one key word. Call it before adding the word's layer. y = baseline + 4 for an underline, baseline - 0.35 × size for a highlight behind. |
| `EK.shadowFor(x, y, w, hex)`, `EK.lift(obj, shadow, t, d, h, until)` | Soft contact shadow; lift raises the object and the shadow grows and fades with it, then sets it down at `until`. Nothing floats. |

### `scripts/cut.py` (edit the user's footage, photos and generated clips)

One JSON edit list in, an MP4 out. The full format is in the docstring at the top of `cut.py`. In short:

```json
{"name": "recap", "size": [1080, 1920], "brand": "my-brand",
 "music": {"src": "song.wav", "bpm": "auto"},
 "clips": [{"src": "a.mp4", "from": 3.2, "beats": 4, "move": "push-in"},
           {"src": "photo.jpg", "beats": 2, "in": "whip-left", "move": "pan-right"},
           {"src": "b.mp4", "from": 0, "dur": 1.6, "speed": 1.5, "in": "zoom", "punch": "beats"}],
 "texts": [{"text": "Saturday, 6 am.", "at": 0.15, "dur": 2, "kind": "caption", "emphasis": ["saturday"]}],
 "sfx": [{"src": "sip.wav", "at": 8.0, "peak": 0.3}]}
```

- **Clips** play in order. Give each one a length:
  - `"dur"` in seconds;
  - or `"beats"`, which snaps the clip to the music's beat grid: auto-detected, or `"bpm"` with `"first_beat"`.
- **Transitions** (`"in"`): cut, flash, whip-left, whip-right, zoom, dissolve, dip, iris, wipe.
- **Camera moves** (`"move"`): push-in, pull-out, pan-left, pan-right, drift-up. Stills get a push-in by default.
- **Text kinds**: caption (word by word on half beats), title, sfx (onomatopoeia), label.
- **Brand look**: `"brand"` pulls the font and colours from the user's brand profile (`memory.py brand NAME` creates it).
- **Output**:
  - always: `<name>.jsx`, `<name>.ecproj` (open it in EffectCraft to keep editing by hand) and
    `<name>_frames.jpg`;
  - the MP4 too, unless you pass `--frames-only`.
- `--style <style>` measures the result against the style card.
- Verified 2026-12-09: AI clips + illustrated stills + 110 bpm music; whip, zoom, flash, dissolve and iris all
  rendered correctly; the cuts landed on the beat.
- Clip audio is muted by default. Set `"audio_db": 0` to keep someone talking.
- The music fades out over the last second.
- Respect the user's own footage: cut and arrange it, never alter how their people or products look.

### `scripts/analyze.py` (measure any video: references, raw footage, our renders)

`python -I analyze.py FILE [--style STYLE] [--start S --end S]` writes to `<file>_analysis/`:
- `analysis.json`:
  - every shot (start, length, motion, brightness, saturation, 3 main colours, sharpness);
  - cuts, soft changes (whips, wipes) and all changes;
  - audio: bpm with alternatives, beat times, loudness per second;
  - metrics: average shot and change length, cuts per 10 s, pace per 5 s window, first motion, first cut,
    last shot, cuts on beat and half beat.
- `shots.jpg`: one frame per shot on a timeline strip with cuts, beats and loudness.
- `frames.jpg`: 24 evenly spaced frames.

What it's for:
- **References**: turn a video into numbers for a reference card.
- **Raw footage**:
  - pick the sharpest, most active moments (`sharpness`, `motion` per shot) before writing a `cut.py` list;
  - find the bpm of the user's music.
- **Our renders**: `--style` prints PASS/MISS against the style card's targets.

Accuracy in our tests:
- tempo is exact (110 measured as 110.0);
- all 8 hard cuts of a test film were found.

Limits:
- Tempo can come out at double or half (152 vs 76): check `bpm_alternatives` and `cuts_on_half_beat_pct`.
- Dissolves count as soft changes, not cuts.

For online videos, use the browser method in [analyze-online.md](analyze-online.md).

**Gotchas found while testing**
- **Expressions don't run on a layer used as a track matte** (EffectCraft 0.26). Animate mattes with keyframes, as
  `EK.iris` does.
- `layer.parent`, `addNull`, `setTrackMatte(layer, TrackMatteType.ALPHA_INVERTED)`, `sourceRectAtTime` and
  `new Shape()` paths all work.
- Effect props: Directional Blur `ADBE Motion Blur` has "Direction" and "Blur Length". Linear Wipe has
  "Transition Completion", "Wipe Angle" and "Feather".
- Expressions on Opacity and on an effect's property (Gaussian Blur "Blurriness") work, so `EK.term` can drive them.
  Verified 2026-12-09 with `dealIn`, `crashZoom`, `blurWords`, `marker` and `lift` in a 1080x1920 test.
- `EK.fadeIn`/`EK.fadeOut` also work on layers with an opacity expression (blurSlide words): they read the value
  before the expression (fixed 2026-12-10; before, a fadeOut on a blurSlide word hid it for the whole clip).
- `EK.fadeIn`/`EK.fadeOut` fade to/from the layer's own opacity (fixed 2026-12-09: they used to force 100 %, which
  turned a 16 % contact shadow into a dark bar).
- `crashZoom` + cut: the rush is ease-in, so most of the zoom happens in its last 3 frames. Cutting to a real
  macro photo on the bar line at the peak (with a small `EK.flash`) reads well and avoids upscaling the photo.

## Before you deliver

00. Run the [craft-rules.md](craft-rules.md) self-check: one line per rule that applies (`R1 ✓`, `S4 ✗ (6.2 s)`).
0. `analyze.py out.mp4 --style <style>`: fix every MISS or explain it to the user.
1. Contact sheet of 12-24 frames (`render-frame`, or the `cut.py` preview).
   - Hook visible by 0.5 s.
   - One focal point per frame.
   - Text readable and inside the safe zones.
   - Nothing overlapping by accident.
2. Something changes at least every 2 s.
3. Cuts and pops land on beats.
4. The end card holds 2.5 s or more.
5. Watch it muted: the story still reads.
6. Real product photos are unaltered: colour, details, no redraw.

Sources for the platform numbers (directional; mostly agency blogs, Meta guidance only second-hand):
[Benly on Reels ads](https://benly.ai/learn/meta-ads/meta-ads-reels-ads-guide),
[Adligator](https://adligator.com/blog/short-form-video-ads-facebook-instagram),
[Increditors](https://increditors.com/video-editing-for-meta-ads/), [Adlibrary](https://adlibrary.com/posts/reels-ads),
[Meta developer docs, Reels ads](https://developers.facebook.com/documentation/ads-commerce/marketing-api/creative/reels-ads),
[System1 × TikTok study](https://www.chiefmarketer.com/system1-tiktok-study-branding-elements-and-creator-led-content-improve-short-form-video-ads/),
[Cadbury × Oreo credits](https://campaignbrief.com/?p=131787), [ElevenLabs × Hasbro](https://elevenlabs.io/blog/hasbro).

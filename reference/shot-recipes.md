# Shot recipes: a vocabulary of single-shot moves, mapped to our kit

A menu of shots to plan with, one idea per shot. It comes from video-shotcraft's 124 shot cards (Apache-2.0,
<https://github.com/Vincentwei1021/video-shotcraft>, `references/shots/`), studied 2026-12-09. They are built in Remotion
for web-product promos; here they are restated briefly and mapped to EffectCraft (`editkit.jsx`, `adkit.py`, `cut.py`).
The rules behind them (holds, acceleration, ≤ 3 whole-frame hits) are in [craft-rules.md](craft-rules.md).

To see a move before choosing it, open the card's name in the gallery: <https://vincentwei1021.github.io/video-shotcraft/library.html>
(motion previews; the user can pick from there too).

**Status:** **kit** = one call exists · **recipe** = a few existing calls, as written · **build** = needs new work (test
it with a render, then add it to `editkit.jsx`) · Energy: L low, M medium, H high.

## Openings

| Card | What it does | Len | E | How we build it | Status |
|---|---|---|---|---|---|
| brand-ink-open | a mark draws/stamps in, subtitle types on, holds a full second, then drifts away | 2.8 s | L | `EK.wipeReveal` on the wordmark PNG, typewriter text animator (effectcraft.md), hold ≥ 1 s, `EK.slideOut` small + fade | recipe |
| spotlight-hero-card | a dark stage, a spotlight finds one object, camera pushes, it lifts, an outline light runs round it, it settles back | 5.7 s | M | black solid + soft white ellipse (blurred) moving to the target, `EK.push`, `EK.lift` with `EK.shadowFor`; skip the outline light unless it looks good (Q3) | recipe |
| crane-rise-reveal | starts tight on one detail, camera rises and pulls back until the whole picture fills the frame | 5.5 s | M | the full image at 300 %, `EK.kenburns(l, t0, t1, 3.0, 1.0, 0, -400)`; for footage, `cut.py` `pull-out` | recipe |
| text-as-mask | a giant word on a light stage with moving footage inside the letters; the word then rushes in and the footage takes over | 5.5 s | M-H | text layer as alpha track matte over the clip (keyframes only on mattes), then scale the text ×40 with ease-in | build |
| letterspace-materialize | widely tracked wordmark whose letters all draw at once, like handwriting | 3-4 s | L | text animator on tracking + opacity per character, or `EK.wipeReveal` per letter PNG | recipe |
| fracture | tiles assemble from scattered pieces into a poster, hold, then fly apart | 5.2 s | H | grid of cropped PNG tiles (Pillow), each `EK.slideIn` from a radial offset with delay by distance from centre | build |
| icon-field-colorize | a field of grey icons fades in, then bands of brand colour sweep and colour them all at once | 3-6 s | M | grey PNG grid + the same grid in colour revealed by `EK.wipeReveal` bands | recipe |
| stroke-segment-build | a title lit stroke by stroke in random order: unreadable until the last stroke lands | 5.5 s | L-M | needs stroke-level paths of the letters | build |
| magician-card-flourish | a flash, a card spins out toward the camera, freezes huge, sheen, copy reveals | 5.2 s | H | `EK.flash`, scale + rotation keyframes with ease-out, then `EK.blurWords` for the copy | recipe |

## Hero, camera and staging

| Card | What it does | Len | E | How we build it | Status |
|---|---|---|---|---|---|
| crash-zoom-punch | wide, then a 0.2 s accelerating push to a close-up; ends elastic (bounce) or heavy (slam + shake) | 0.5 s + holds | H | `EK.crashZoom(cam, t, scale, x, y, "bounce"/"slam")`; hold the wide ≥ 1 s before, the close-up ≥ 1.5 s after | **kit** |
| depth-layer-moves | three layers slide sideways at different speeds (parallax), the hero lifts when they settle | 4-5.5 s | M | 3 layers with `EK.slideIn` of different dx (far small, near big), then `EK.lift` | recipe |
| element-body-moves (contact-shadow-lift) | the shadow grows and fades as the object rises: proof it left the table | 5 s | L-M | `EK.shadowFor` + `EK.lift` | **kit** |
| tension-camera-moves (pull-back) | camera pulls far back to leave the subject small and alone | 5-6 s | L | `EK.kenburns(l, t0, t1, 1.4, 0.7)` with a wide background; ≤ 1 per film | recipe |
| speed-ramp-freeze | motion runs, freezes on a frame while a circle annotation draws on, then resumes | 5.3 s | M-H | footage with `layer.stretch`/time remap, a freeze still, `EK.marker`-like ring | build |
| before-after-slider-scrub | two versions stacked; a divider whips across, then scans slowly, revealing the new one | 4-5 s | M | two layers, `EK.wipeReveal(l, t, d, 0)` on the top one + a thin bar moving with it | recipe |
| cloner-depth-echo | the hero copies itself into a diagonal row of translucent clones, then they snap back into one | 4.6 s | M | 6-7 duplicates of the layer with offset position/opacity keyframes | recipe |

## Things arriving (entrances)

| Card | What it does | Len | E | How we build it | Status |
|---|---|---|---|---|---|
| deck-deal-flyin | a stack is dealt into a grid like cards, faster and faster, camera follows, full grid holds | 5 s | H | `EK.dealIn(layers, t)` then hold 0.5 s; camera `EK.push` toward the grid | **kit** |
| card-stack | cards spring up from below one by one, faster, stacking; then fan out; the middle one is pulled out | 5 s | M-H | `EK.dealIn` with dy from below and small offsets, then rotation keyframes for the fan | recipe |
| list-stack-press | list cards fly up and pile, each landing presses the pile, a counter ticks | 3 s | M | `EK.dealIn` + `EK.punch` on the pile at each landing; counter as text keyframes | recipe |
| row-embed | a row drops from above, flattens and slots in; a thin accent line flashes at the seam | 2 s | M | `EK.slideIn` (dy -) + short `EK.shape` line with opacity flash | recipe |
| list-reveal | menu items find their place one by one, slight overshoot, while the whole list drifts up | 4 s | L | `EK.spring` per item 0.33 s apart + one slow `EK.moveTo` on a parent null | recipe |
| product-card-progressive-assemble | a product card builds itself field by field: image, title, tag, old price struck, new price pops, button fills | 5.7 s | M | `EK.spring`/`EK.blurSlide` per element, a struck line drawn with `EK.marker` (thin, dark) | recipe |
| wall-reveal-moves (bento) | a bento grid lights cell by cell in place, no movement | 5 s | M | grid of PNGs, `EK.fadeIn` + `EK.punch` small, staggered | recipe |
| page-waterfall-wall | screenshots in 3-4 columns scroll at different speeds on a tilted wall: "more than you can see" | 4-6 s | M | columns as tall PNGs with linear position expressions; tilt needs 3D layers (untested) | build |
| draw-svg-trace | a pen line runs round an element, closing the circle introduces it | 4.4 s | M | needs trim paths on a shape stroke (untested in EffectCraft) | build |

## Type

| Card | What it does | Len | E | How we build it | Status |
|---|---|---|---|---|---|
| blur-slide | words rise, unblur and fade in together, 4 frames apart; the subtitle starts before the title finishes | 4 s | L | `EK.blurWords(wordLayers, t)` (adkit `caption()` gives per-word PNGs) | **kit** |
| marker-underline-title | after the title lands, a marker stroke runs under the key word | 1-1.5 s | L | `EK.marker(x, baselineY+4, w, h, t)` before the word layer; for a highlight behind the word, y = baseline - 0.35 × size | **kit** |
| paper-title-card | a breathing card between busy shots: words stamp on one by one, one word in accent italic, a short dash ends it | 1.8 s | L | cream solid, adkit `caption()` with `emphasis`, `EK.spring` per word (freq 22), short `EK.marker` dash | recipe |
| typewriter-moves (error-retype) | types a dull word, hesitates, deletes it, types the real benefit faster | 5.3 s | L-M | text animator on Source Text keyframes (character count) | recipe |
| pill-slot-cycle | a fixed sentence whose last word sits in a pill that rolls through several words like a slot machine | 5-7 s | M | the pill as a shape, words as PNGs with `EK.slideIn`/`EK.slideOut` (dy) every 0.7 s, masked to the pill | recipe |
| vertical-word-roll-blur-cycle | the last word is a vertical roll: 3 changes, fast then very slow, the new word turns accent colour | 5 s | M | as above, with `EK.blurSlide`-style blur on the moving words | recipe |
| lead-word-zoom-assemble | the first word fills the screen, then shrinks into place as the other words slide in after it | 2.8 s | M-H | scale keyframes on the first word PNG, `EK.slideIn` small for the rest | recipe |
| outline-word-fill | a hollow outlined word shrinks into place, then fills solid in one frame with a flash | 3 s | H | two PNGs (outline / solid) from adkit `text(stroke=)`, cut between them + `EK.flash` small | recipe |
| type-rhythm-sync (karaoke-fill) | words light up one by one with the narration | per line | M | adkit `caption()` words timed to narration word times | recipe |
| gradient-word-sweep | a key word charges up with a colour sweep left to right, then glows | 3 s | H | `EK.wipeReveal` of a coloured copy over the word; glow `ADBE Glo2` | recipe |
| letter-drop-physics | letters fall, bounce and stand up crooked, then straighten together | 5 s | M-H | per-letter PNGs with `EK.hop`-like drops (h negative) and `EK.wobble` | recipe |

## Rhythm devices

| Card | What it does | Len | E | How we build it | Status |
|---|---|---|---|---|---|
| beat-cut-moves | three white flashes, each a hard cut to a tighter crop of the same picture (wide → medium → close) | 4.7 s | H | 3 copies at 100/160/260 % with cuts on beats + `EK.flash` (counts as 1 whole-frame hit, R4) | recipe |
| rhythm-interrupt-moves (jump-cut punch-in) | the same framing jumps closer three times with no motion between | 4.5 s | M | `cut.py` with the same clip at zoom 1.0/1.3/1.7, `in: "cut"` on beats | recipe |
| panel-grid-moves (comic split) | the frame splits into three slanted panels of the same subject, then the last panel eats the screen | 5.2 s | M-H | three masked copies; the last scales to full | build |
| quad-split-parallel-scenes | a 2x2 grid, four small scenes running at once, their hits 3-6 frames apart | 3 s | H | four precomps scaled 50 % | recipe |
| trailer-grammar-moves (bumper) | three 9-frame fast cuts, a beat of black silence, then the title | 4.7 s | H | `cut.py` with three 0.3 s clips + 0.5 s black + title | recipe |
| sakuga-timing-shift | an element moves on threes (choppy), then at the climax switches to smooth single-frame motion | 5 s | M-H | position expression with `Math.floor(time*10)/10` before t, smooth after | recipe |
| beat-step-list-theme-cycle | a list moves up one row per beat while a fixed pill catches each word and the background colour changes on the same beat | 4.7 s | H | text column `EK.moveTo` per beat, background solids cut per beat | recipe |

## Transitions

| Card | What it does | How we build it | Status |
|---|---|---|---|
| shot-transitions | three hand-offs chosen by the energy gap: push into white, whip pan with a hard stop, wipe through a window shape | `EK.zoomCut` + `EK.flash`; `EK.whip`; `EK.iris` | **kit** |
| transition-hidden-cut | hide the cut inside a foreground wipe, a collision or a light leak (1-3 frames) | `EK.panelWipe`; a big shape passing the lens; `EK.flash` warm colour | recipe |
| circle-match-iris | an iris opens from a round thing in the old shot straight onto a round thing in the new one | `EK.iris` centred on the shared circle | **kit** |
| bottom-push-stack-wipe | each new chapter pushes up from the bottom on its own saturated colour, shoving the old one out | full-frame colour solid + content parented, `EK.slideIn` (dy +H) and `EK.slideOut` (dy -H) | recipe |
| line-carry-transition | a line from scene A runs off-frame, the camera follows it, it turns corners and draws scene B's frame | thin shapes with scale-x expressions + camera `EK.moveTo` | build |
| print-texture-transitions (ink-bleed) | ink with ragged edges spreads and swallows the old scene | an ink-blot PNG (Pillow) as an alpha matte, scaled up with keyframes | build |
| wipe-transitions (blinds) | 12 slats flip in a wave, swapping A for B | 12 strips with scale-x keyframes staggered | build |
| white-flash-logo-simplify-cut | a rich logo charges up, flashes white, and the flat logo is there when it fades | two logo PNGs + `EK.flash(t, "#FFFFFF", 0.3, 100)` | recipe |
| card-flip-reveal | cards flip on Y to reveal a big number on the back, staggered | scale-x 1 → 0 → 1 with the image swapped at 0 | recipe |

## Endings

| Card | What it does | Len | E | How we build it | Status |
|---|---|---|---|---|---|
| outro-group-photo-launch | one element from each part of the film flies in from all sides around the mark: the "group photo" finale | 4.8 s | peak | `EK.dealIn` from several directions (dx/dy per layer) around the wordmark, `EK.twinkle` sparkles, hold ≥ 1 s | recipe |
| logo-shrink-wordmark-lockup | a ring collapses into the logo, the logo slides aside, letters slide in, tagline last | 4.4 s | M | `EK.spring` logo, `EK.moveTo`, per-letter `EK.slideIn`, `EK.blurSlide` tagline | recipe |
| ui-strip-away-outro | after a final click, everything evaporates from the edges inward until one button is left, then the mark | 4.8 s | M | `EK.popOut` on elements ordered by distance from centre | recipe |
| grain-dissolve | a line of text bursts into grain and condenses into a bigger glowing mark | 2 s | M-H | particles (Particle Emitter 2D `ec.sim.ccparticlesystems2`), untested | build |
| neon-triple-marquee | three rows of huge outlined words scroll in opposite directions, lighting in turn | 4-5 s | M-H | three text rows with linear position expressions; glow | recipe |

## Skipped (web-UI specific)

Cards that only make sense for software screens, kept out of this menu: terminal-3d, cursor-flyover, collab-cursor,
type-and-filter, theme-switch, autolayout-gap-dial, chip-grid-single-select, glass-pill-dictation, voice-waveform-live,
segmented-thumb-hero, hashtag-to-pill, picker-carousel, scroll-brake, chart-live, gauge-readout, timeline-travel,
fui-hud, scan-bracket-sweep, scanline-annotate, scanline-assemble, integration-hub-map, canvas-materialize,
research-card-stack-scroll, document-typewriter-reveal, graze-face-tour, steep-tilt-glide, neon-frame-*.
Look them up in the gallery if a job ever shows a website or app.

# Craft rules: what separates a directed video from a generic one

Rules to plan with and to check against before delivery. Each rule has an ID so a self-check can report
`R1 ✓`, `S2 ✗ (shot 4, 6.2 s)`. Read with [editing-playbook.md](editing-playbook.md) (short-form ad rules and the kit)
and the style card for the job. **Order of authority:** what the user asks now > their confirmed rules > brand profile > style card > these rules.
A rule may be broken on purpose: say which one and why in the plan.

Where they come from (studied 2026-12-09, restated in our own words, adapted to EffectCraft):
- **[SC]** video-shotcraft by Vincent Wei (Apache-2.0): rules distilled from rounds of client rework on product promos.
  <https://github.com/Vincentwei1021/video-shotcraft> (`references/aesthetic-rules.md`, `sequences/`, `sound-design.md`).
- **[LO]** Lemo-Opuscar by Lemomo / LemoLab: the directing method behind its 99 style films. Its docs are
  CC BY-NC 4.0, so nothing is copied here: only the ideas, in our words. <https://github.com/lemomo-ai/lemo-opuscar> (`DIRECTOR.md`).

## A. Anti-slop: it must look made by a professional, in every frame

**No video may look like AI slop; at any moment it must look like a professional made it.** This
section outranks every other rule and every "it would be cool if". Check it on the contact sheet before each render
and on the final MP4 (A10).

- **A1 Every move has a reason.** Motion follows the story or the beat (reveal, emphasis, transition). No idle
  wobble, no bounce on everything, no random sparkles, glows, lens flares, light leaks or particles as decoration.
  One signature move per video, used with restraint, beats five effects.
- **A2 One transition language.** Pick 1-2 transition types for the whole piece (e.g. hard cuts on the beat + one
  whip). A different transition on every cut is the first sign of a template.
- **A3 Typography like a designer.** The brand fonts only; one family, two weights at most; consistent margins and a
  grid; left or centre alignment chosen once; proper quotes and apostrophes (’), no orphans, no ALL-CAPS paragraphs,
  no emoji confetti. Text never touches the product, an edge or another element.
- **A4 Copy like a person.** Short, specific, true to the product (a fact the buyer can check). Banned: "elevate",
  "unleash", "level up", "game-changer", "experience the", "crafted for those who", stacked adjectives, em-dash
  chains, generic hype. The user and the brand profile set the voice.
- **A5 Real product, real light.** The product is the real photo, never generated, morphed or redrawn. In 3D, every
  object touches the floor with a contact shadow, light comes from one consistent direction, and materials have
  texture (fabric is never glossy plastic, nothing is default grey CG). No floating cut-outs.
- **A6 No uncanny generated media.** An AI clip is used only if a viewer would not notice it is generated:
  no warped hands, faces, text or logos, no morphing, no melting edges, no character that changes between shots.
  Trim it to its clean frames or don't use it. Generated people only if the user accepted them for this job.
- **A7 Colour discipline.** The brand palette plus neutrals. No oversaturated HDR look, no rainbow gradients, no
  neon glow unless the look bible asks for it. Real photos keep their colours (view "Standard" in Blender).
- **A8 Sound like an editor.** Music cut to the phrase (starts and ends on a bar, never chopped mid-note), SFX
  only where something happens and layered low, not a whoosh on every move. Loudness -14 LUFS, no clipping.
- **A9 Finish.** No pixelated or upscaled-beyond-source images, no jagged alpha edges, no visible watermark, no
  half-frame flashes, nothing cut off by the safe zone. Holds long enough to read; the last frame clean.
- **A10 The stranger test.** Look at the contact sheet as a stranger scrolling the feed: would any frame make them
  think "AI" or "template"? If one would, fix that frame before anything else. Say in the delivery note that the
  test was run.

## D. Story and plan (before any frame)

- **D1 Benchmark first [LO].** Pick 1-2 reference works that set the bar for this topic (not the last video we made).
  Write what to learn (pacing, camera grammar, colour logic, music shape) and what not to take (characters,
  designs, melodies, shots, logos, fonts). The library's reference cards are the first place to look.
- **D2 One subject, one want, one turn [LO].** Something wants something, something changes, it ends differently.
  The ending echoes the opening (a bookend, a scale reveal, the same action done right).
- **D3 Three structures, then choose [LO].** Sketch three candidate shapes (a journey, before/after, a countdown, a
  list that turns) before picking one. The first idea for a style is usually its cliché.
- **D4 One native move at the peak [LO].** One moment only this look can do (a fold that becomes the transition, a
  colour panel that becomes the end card). Put it at the emotional peak, once.
- **D5 Feature list → shots [SC].** List what must be shown (product features, the real piece's details). Every item
  gets a shot; nothing is shown twice. "What new thing does this shot give?" If nothing, cut it.
- **D6 One technique is the hero only once [SC].** A fly-in, a stack, a page turn: each leads one shot per film.
- **D7 Not the reference again [LO].** Compare the plan with the reference on six axes: structure, opening,
  signature shot, camera path, music shape, ending. At least four must differ.
- **D8 Energy arc for a 30-60 s brand film or promo [SC].** Low open (8-12 %: the mark lands, holds ≥ 1 s) →
  one hero (12-15 %: slowest, best-looking shot) → feature climb (55-65 %: high and calm shots alternate, a short
  title card every 1-2 shots) → peak finale (13-16 %: the highest energy, then the sign-off holds ≥ 1 s).
  Put the densest information shot 2nd or 3rd from the end. For 9-15 s episodes, merge stages but keep both ends.

## R. Rhythm

- **R1 Let key information breathe [SC].** Anything the viewer should remember (a title, a number, the full grid,
  the wordmark) holds still ≥ 1 s before the next move. Give the hold to the brand moment, not to filler.
- **R2 Speed comes from acceleration [SC].** Nothing moves at constant speed. A group arrives faster and faster,
  ideally with a physical metaphor (cards dealt: `EK.dealIn`), then rests 0.5 s when complete.
- **R3 First drafts run fast [SC].** Plan one notch slower than feels right. A hero action arc (focus → push →
  lift → settle) gets ≥ 3 s in a promo. A demonstrated action (typing, choosing, trying on) runs at real human speed.
- **R4 Beat sync controls timing, not size [SC].** Cuts land on the beat, but whole-frame hits (camera punch,
  frame shake, flash, `EK.crashZoom`) are big moments: ≤ 3 per film, on the song's strongest hits, ≥ 16 beats apart.
  Every other beat moves an element (a word, a card, a sticker), never the whole frame. A beat-pump on the frame
  runs ≤ 4 beats, once per film.
- **R5 Vary the pace [LO].** At least one clear acceleration or slowdown and one breath (a held moment or long
  take). A film at one even speed has failed. Don't cut on every beat: leave time to see.
- **R6 Reading time [LO].** A caption holds ≥ 1.8 s and ≥ its spoken line + 0.6 s. After a text finishes
  animating in, hold about letters ÷ 15 + 1.5 s. A title card holds ≥ 4 s in a long film. Short ads stay fast by
  using fewer words per screen, never by cutting before people finish reading.

## Q. Look, camera and staging

- **Q1 One hero in the opening [SC].** One subject with a complete motion arc beats several things moving at once.
- **Q2 Steady camera [SC].** No handheld shake on bright product shots. Shake only as a single impact
  (`EK.shake` at a landing), never as noise.
- **Q3 Shine sparingly [SC].** A glint, sheen or sweep goes on the hero once per shot at most, never on every card,
  and stays inside the object's rounded edge (mask it). Check it at full speed: does it actually look good?
- **Q4 Nothing floats [SC].** Things that fly in land in a real place (a slot, a shelf, a hand). An object
  that lifts proves it with its shadow (`EK.shadowFor` + `EK.lift`).
- **Q5 Camera angle serves reading [SC].** Dense information is shot square-on. Tilt or orbit only where there is a
  reason, decided shot by shot, never as a global style.
- **Q6 Every camera move has a reason [LO].** Use ≥ 4 different moves in a 30-60 s film (push, pull, pan, parallax,
  crash zoom, rack focus by blur). One signature shot people remember. At key moments the subject fills ≥ 1/3 of
  the frame height.
- **Q7 Transitions from the look itself [LO].** One consistent transition grammar made of the medium (a colour panel,
  an iris on a round shape, a page, ink), not default dissolves.
- **Q8 The finale is the peak [SC].** For a multi-item promo, end with a "group photo": a representative of each item
  flies in around the mark. First drafts are usually too timid at the end.
- **Q9 Common failures to look for [LO]:** subject too small or jammed against the edge; colour on the same colour;
  captions over the subject; a gag too fast to read; blank frames inside a transition; a timed effect (iris, zoom)
  that misses the subject after the camera moved.

## T. Text on screen

- **T1 Text is either texture or readable [SC].** Decorative small text is clearly blurred or dimmed so nobody tries
  to read it. Text meant to be read is big and high-contrast. No in-between: if it can't be read, cut it.
- **T2 Minimum size, measured on the render [SC].** In 1920x1080: captions ≥ 56 px tall on screen, secondary text
  ≥ 32 px (actual pixels after every scale, not the font size). In any format: shrink a frame to 480 px wide; every
  line meant to be read must still read. The final call to action is never the smallest line.
- **T3 Rewrite the copy after picture lock [SC].** Draft copy is a placeholder. Once the edit is locked, rewrite each
  line for its shot. No animated stretch longer than 3 s without a caption (the end card excepted).
- **T4 Concrete lines [SC].** Name the thing and its benefit ("Baked at 5 am. Gone by noon.") rather than
  an abstract metaphor. Before an important reveal, a short lead-in title card helps.
- **T5 One highlighted word [SC].** A marker stroke (`EK.marker`) or the accent colour goes on the one word that
  matters, not on several.

## S. Sound

- **S1 Sound is half the film [LO].** Three layers: ambience, foley tied to actions, music. Every visible action has
  a sound that matches its material (paper, cloth, ceramic, wood).
- **S2 Real sounds, not game sounds [SC].** The cinematic vocabulary: whoosh (camera moves), impact (landings),
  riser (build-up), shimmer (a light effect), plus real foley. Avoid synthetic blips, bloops, confirmation tones and
  cartoon boings unless the story is about a notification.
- **S3 Foley before decoration [SC].** If the picture shows typing, a sip or a zip, use that sound, cut to the
  action's exact length. A generic whoosh doesn't replace a recognisable action.
- **S4 A table of cues [SC].** Keep every SFX as `time, file, gain, what it is for` in the plan. Whenever a shot's
  length or order changes, re-time the whole table: drifted sound is checked before every delivery.
- **S5 Repeated sounds without machine-gun effect [SC].** Alternate two different samples, step the gain down along
  the run (e.g. 0 → -4 dB), and tighten the spacing with the animation. When they blur together, replace the run
  with one swoosh.
- **S6 The closing phrase [SC].** Riser into the build, impact on the landing, a short shimmer on the settle.
  Only where the edit calls for it, not on every ending.
- **S7 Silence and sound transitions [LO].** At least one real near-silence before the turn or peak; the first sound
  after it should be one of the most important in the film. Use sound to cross a cut (next scene's sound early, or
  the last scene's sound running over the cut) at least twice in a 30-60 s film.
- **S8 Offer a no-music version [SC].** For ads, render a second version without music (foley kept), so music can
  be swapped on the platform.
- **S9 Check sync on the render [SC].** AAC encoding can shift the audio slightly late (video-shotcraft
  measured ~43 ms, 2048 samples at 48 kHz, in its pipeline; ours is not measured yet). On a beat-cut piece,
  check one sharp sound against its frame in the final MP4, not only in the project.

## P. Process

- **P1 Check frames before the user does [SC].** Every round: render key frames and look at them (crop and enlarge
  text edges). The user never does the first check.
- **P2 References become a technique list [SC].** Break a reference down into its moves, then decide adopt / reject
  per shot. A reference picture describes one kind of shot, not an order for the whole film.
- **P3 Vague feedback: confirm the target first [SC].** "The first title" may mean another title: ask before changing.
- **P4 One fix round, then deliver [LO].** Fix everything the checks find in one round, check once more, then
  deliver. Anything bigger left over goes in one line to the user.

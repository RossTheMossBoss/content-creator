# Looks: visual treatments a video can wear

A **style card** (`styles/`) says what kind of video it is: its length, pace, structure, hook and end card.
A **look** is the visual treatment laid over it: medium, colour logic, type, how things move, camera grammar,
sound palette. A job picks one of each, for example a mascot-ad in the Mid-century Cartoon look.
The default look is the brand profile's own. Offer another when the user wants something new, a series or a seasonal
piece, and say which one in the plan.

Source: Lemo-Opuscar's 99 film styles (Lemomo / LemoLab, <https://github.com/lemomo-ai/lemo-opuscar>), studied 2026-12-09.
Each has a demo film in the gallery: <https://lemomo-ai.github.io/lemo-opuscar/>. **Watch it there before using a look.**
Their style prompts (`STYLE.md`) are CC BY-NC 4.0 (no commercial use), so none of that text is copied here. The cards below are our own short notes on each look, written for our tools.
Never copy their demo films' characters, stories, shots or music.

## How a look is written (the "look bible")

Lemo-Opuscar describes every look with the same eleven parts. We use that checklist for any look we define
(it is also in [styles/_template.md](styles/_template.md)):

1. **Essence and what it is not**: the 3-5 rules that make it, and the neighbouring looks it must not become.
2. **Materials and rendering**: paper, ink, grain, line, shading.
3. **Colour logic**: how many colours, what each one means, what never touches what.
4. **Type and captions**: faces by role, caption card, hold times.
5. **Motion quality**: on ones or twos, easing, what never moves.
6. **Camera grammar**: a table of *move → what it expresses → what it can serve*. A vocabulary, not a route.
7. **Sound palette**: ambience, foley by material, music instruments; silences.
8. **Native moves**: the moments only this medium can do; pick one for the peak.
9. **Pitfalls**: how it usually goes wrong, and the fix.
10. **Engine**: how we build it (kit calls, Pillow, generated art).
11. **Variation space**: what changes per film, so two films in one look don't repeat each other.

## Looks our tools can build well

Brand rules and the user's confirmed rules always win. "Good for" is a starting idea, not a template. "Build" says
how far the kit gets today.

### Mid-century Cartoon (`midcentury-toon`)
- **What:** 1950s flat colour printed slightly off its broken ink line; geometric characters; a room is one colour
  plane, a floor band and one prop; the body holds still while hands and eyes act.
- **Good for:** "how to order in 3 steps", care or safety instructions, a shop notice. A calm presenter character,
  with a real close-up inside a round call-out.
- **Native moves:** numbered medallion that stamps on and the camera irises through it into the next step; round
  call-out with a leader line for a detail; colour-block wipe as the page turn; a dead-still 3 s summary frame.
- **Sound:** cool-jazz combo (flute or muted trumpet, walking bass, brushes). Silence before the key action; foley of cardboard, cloth, ceramic.
- **Build:** good. Colour planes = solids; medallions/call-outs = `EK.shape` + `EK.iris`; off-register = the same
  shape duplicated 3-5 px down-right in a second colour with a tiny jitter every 2 frames; character poses from the user's art.

### Paper Pop-up Book (`paper-popup`)
- **What:** a pop-up book on a desk; paper pieces rise back to front; a page turn changes the scene; the real world
  around the book is soft and huge.
- **Good for:** a character or place that lives in a paper world and steps out onto the desk where the real product
  lies; a pull-tab that reveals the variants.
- **Native moves:** the book opens; page turn = scene change; pull-tab before/after; the real object plays a part.
- **Sound:** paper foley is the signature (swish, fold, snap, thump). Warm acoustic (guitar, upright bass, brushes), or toy instruments for a
  playful brand.
- **Build:** medium. Pop-up = `scale-y` 0 → 100 with back-ease anchored at the base, staggered back to front;
  paper pieces as Pillow PNGs with a soft shadow; page turn needs a build.

### Risograph Print (`risograph`)
- **What:** 2-3 translucent spot inks on warm off-white paper; overlapping inks mix to a third colour; plates land
  a few px off; halftone dots and patchy ink.
- **Good for:** posters, event and drop announcements, a zine-like series in the brand's two main colours.
  Misregistration kicks on beats and snaps into register on the downbeat.
- **Native moves:** a new ink arrives at each turn; a shape made of missing ink revealed later (knockout); an
  overprint wipe into the next scene.
- **Rule:** graphics and backgrounds only. The product photo is never posterised or re-inked.
- **Build:** medium; blend modes (multiply) in EffectCraft are untested; halftone and grain via Pillow.

### Swiss Motion Graphics (`swiss-motion`)
- **What:** a strict grid, black type, light grey, one signal colour; every arrival snaps on a beat; nothing bounces;
  huge scale contrast (a giant number beside tiny notes); one element breaks the rules and becomes the character.
- **Good for:** a feature list, prices, a schedule, numbers. One playful element breaks the grid and becomes the character.
- **Caution:** its essence is a plain sans. With a serif brand font, show one frame before building.
- **Build:** good (`EK.slideIn` with no overshoot → use `EK.moveTo`; snaps on beats).

### Instruction Manual Art (`instruction-manual`)
- **What:** flat line art in one isometric angle; the new part in each step is in one signal colour and turns neutral
  once fitted; the manual's signs explain (numbers, arrows, a magnifier circle, a do/don't box).
- **Good for:** assembly, care, a recipe, a sizing guide, "what's in the box".
- **Build:** medium (Pillow line art; arrows and magnifier via `EK.shape`).

### Mascot Screencast (`living-screencast`)
- **What:** the real product interface redrawn sharp, with a low-res mascot living inside it; the cursor is the user,
  the mascot is the software.
- **Good for:** an app or online-shop walkthrough with real screenshots as the world.
- **Build:** medium (screenshots + `EK.place`, character cut-outs, `EK.push`/`EK.crashZoom`).

### Watercolor Brush (`watercolor`)
- **What:** one sheet of textured paper; everything paints itself in, stroke by stroke, structure before detail; a
  handwritten annotation layer with leader lines.
- **Good for:** a calm seasonal piece; "specimen + note": the real product photo with a hand-written label and a leader line.
- **Build:** painted scenes (the user's, or generated), revealed with `EK.wipeReveal`; labels via adkit in a handwriting font.

### Tilt-Shift Miniature (`tilt-shift`), for real footage
- **What:** high-angle footage with only a thin sharp band, saturated colour and time-lapse jitter: the world
  becomes a model.
- **Good for:** a market day, a city recap, an event from above; the "speed drop" from x40 to real speed on one detail.
- **Build:** `cut.py` (speed) + blurred copies masked top and bottom. Only if the user wants their footage altered.

### Also worth a look
- **Halftone Dossier** (`halftone-dossier`): a mock case file in dot screens: the product "on trial".
- **1920s Silent Film** (`silent-film`): intertitles, iris in/out, a short slapstick chase; piano score.
- **Pictogram Motion** (`pictogram-motion`): objects and weather as pictograms; quiet humour.
- **Silhouette Rhythm** (`silhouette-rhythm`): figures move in unison on the beat against a setting sun; the freeze
  while the sky keeps moving. A seasonal or music-led piece.
- **Harder here:** the three that need an image generator for characters (Manga Panels, Text Flash Cuts, Comic History
  Cartoon), and most data, map and screen-tech looks.

## The full catalogue (99 looks, by what the picture looks like)

- **Edit & Documentary:** Caption News, 1920s Newsreel, Live Countdown Split-screen, City Symphony, Visual
  Investigation, Constructivist Montage, Sports Telestrator, Broadcast News Package.
- **Painting & Illustration:** Crayon Picture Book, Watercolor Brush, Impasto Oil Painting, Urban Sketch (pen & wash),
  Colored-Pencil Science Illustration.
- **Sketch & Board:** One-line Drawing, Whiteboard Explainer, Chalkboard, Sketchnote, Stick-figure Explainer, Tablet
  Sketch Explainer, Marker on Paper.
- **Traditional Crafts:** Chinese Ink Wash, Shadow Puppetry, Ukiyo-e, Red Paper-cut, Paper-cut Lightbox, Stained Glass,
  Gilded Illumination.
- **Print & Printmaking:** Risograph Print, Halftone Dossier, Woodcut Print, Copperplate Engraving, Silkscreen Travel
  Poster, Scratchboard Long Take, Pop Art, Vintage Engraving Collage.
- **Graphic & Type:** Swiss Motion Graphics, 60s Spy Title Sequence, Art Deco, Pictogram Motion, Bauhaus Shapes, Scale
  Zoom Explainer, Text Flash Cuts, Silhouette Rhythm.
- **Line Diagrams:** Blueprint, Isometric Infographic, Exploded Teardown, Line-Art Cutaway, Color-Coded Mechanism,
  Instruction Manual Art, Pen Plotter, Assembly-Line Diagram.
- **Cartoons:** 1930s Rubber Hose Cartoon, 80s Cel Anime, Sci-Fi Sitcom Toon, Mid-century Cartoon, Comic History
  Cartoon, Manga Panels.
- **Games:** 16-bit Pixel RPG, 2.5D Pixel Art, Microgame Frenzy, Rhythm Game Show.
- **Film & Tape:** CRT ASCII Terminal, 1920s Silent Film, Liminal Found Footage, Scratch Film, Double Exposure.
- **Screens & Interfaces:** Dark Tech Keynote, Mascot Screencast, Sci-fi Hologram HUD, Tabletop App Flythrough,
  Spreadsheet Film, 1-bit Dither.
- **Light & Lines:** Circuit Board, Firefly Pointillism, Flow-field Wind Lines, Oscilloscope Math, Neon Tubes.
- **3D & Miniature:** Brick Toy, Paper Pop-up Book, Tilt-Shift Miniature, Low-poly Isometric Island, Glass Product
  Render, Memphis Diorama, Isometric People Scene, Crayon World 3D.
- **Instruments & Evidence:** Satellite Briefing, Engineering Briefing Board, LiDAR Survey, Under the Microscope,
  Archive Light Table, Security X-ray, Radar Sweep Documentary, Thermal Camera.
- **Data & Maps:** Data Storytelling, Projection-Mapped Model, Data Physicalization, Transit Map, 3D Map Explainer,
  Blob Simulation.

Folder names for the gallery are the look's name in kebab case, with these exceptions: Urban Sketch `urban-sketch`,
Constructivist Montage `kino-montage`, Scale Zoom Explainer `flat-space-explainer`, Line-Art Cutaway `hardcore-info`,
Color-Coded Mechanism `precise-mechanism`, Exploded Teardown `teardown`, Scratchboard Long Take `printed-long-take`,
Copperplate Engraving `engraving`, Mascot Screencast `living-screencast`, Tabletop App Flythrough `desktop-flythrough`,
CRT ASCII Terminal `ascii-crt`, Liminal Found Footage `backrooms`, 2.5D Pixel Art `hd-2d`, Microgame Frenzy
`microgame`, Rhythm Game Show `game-show`, Radar Sweep Documentary `dark-documentary`, Under the Microscope
`microscope`, Projection-Mapped Model `white-model`, Data Physicalization `data-physical`, Data Storytelling `dataviz`,
Blob Simulation `pip-simulation`, Isometric People Scene `isometric-picture-book`, Crayon World 3D `crayon-world`,
Low-poly Isometric Island `lowpoly-island`, Glass Product Render `glass-product`, 80s Cel Anime `cel-anime-80s`,
1930s Rubber Hose Cartoon `rubber-hose`, Sci-Fi Sitcom Toon `scifi-toon`, Engineering Briefing Board `briefing-board`.

## Defining a new look of our own

When a look is chosen for a series, write it as `looks/<name>.md` in the user's memory home with the eleven parts above, a style frame
rendered with our tools (not a mock-up), and one approved test. Link it from the brand profile.

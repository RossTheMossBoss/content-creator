---
title: "CEREAL! (Vancouver Film School student 2D short)"
source: "YouTube, sent by the user on 2026-12-09"
added: 2026-12-09
styles: ["mascot-ad"]
length_s: 85
shots: 24
avg_shot_s: 2.8
bpm: 0
---
# CEREAL!: a tiny want that escalates

**What it is:** an 85 s 2D comedy short (story about 68 s, then credits). A kid wants the free ring in a cereal box.

## Measured
- About 23 cuts in the story.
- About 3 s per shot in the setup, **about 2.1 s in the climax**: the cut rate speeds up with the tension.
- The title is lettered into the scene by 3 s.

## Techniques worth taking
1. **The story curve:** mundane want, then small obstacle, absurd escalation, loud button, quiet ending.
   - Here: keep it at "little things" scale. No explosions; the button is a sip or a sigh.
2. **Speed up the cuts into the climax**, then hold the ending.
   - Check it with `analyze.py`: the `cuts_per_5s_window` list should rise, then drop.
3. **Hand-lettered onomatopoeia fills the frame at the peak** ("CRACKK").
   - Here: `adkit.sfx_word("POP!")` with `EK.spring` and `EK.wobble`.
4. **The colour script carries emotion:** cool kitchen, warm fire at the climax, cool again.
   - Here: change the background solid or grade per scene: calm cream, saturated peak, calm end.
5. **Insert close-ups** of the small object after the wide shot.
   - Here: `EK.push` to 1.3x on the product, or a macro photo clip.
6. **Reaction shots** after each beat of action.

## Do not copy
- The characters, the cereal mascot, the story.

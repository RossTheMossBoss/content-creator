---
title: "ElevenLabs x Hasbro: toys with voices (30 s, 2026)"
source: "YouTube, sent by the user on 2026-12-09"
added: 2026-12-09
styles: ["mascot-ad"]
length_s: 30
shots: 7
avg_shot_s: 4.0
bpm: 0
---
# ElevenLabs x Hasbro: one character, one line

**What it is:** a 30 s partnership ad. Iconic toys come alive at toy height in golden-hour light; each says one line.

## Measured
- **No hard cuts detected**: the vignettes dissolve or rack-focus into each other, about 3-5 s each.
- The logo and line sit over a blurred last scene for the final 5 s.

## Techniques worth taking
1. **One character per vignette, one line each.** The voice carries the personality.
   - Here: narration (FilmCraft TTS, or the user's own voice), one short line per scene, on the beat.
2. **Soft transitions for a warm mood**: dissolves or a focus pull instead of hard cuts.
   - Here: `cut.py` `"in": "dissolve"`. In animation, a Gaussian blur keyframed 0 → 30 → 0 across the change.
3. **Shoot at the character's height** with shallow depth of field (blurred background layer).
4. **Logo over the blurred last scene** instead of a separate card: the world stays on screen.

## Do not copy
- Hasbro toys or characters, the ElevenLabs branding.

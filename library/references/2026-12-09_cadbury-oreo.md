---
title: "Cadbury Dairy Milk x Oreo: launch film (Saatchi & Saatchi Sydney, animation by Buck, 2016)"
source: "YouTube, sent by the user on 2026-12-09"
added: 2026-12-09
styles: ["mascot-ad"]
length_s: 78
shots: 18
avg_shot_s: 4.3
bpm: 110
---
# Cadbury x Oreo: two products as tiny characters

**What it is:** a 78 s launch film where a Dairy Milk square and an Oreo are the characters. There's no dialogue.

## Measured (browser cut detector + 30-frame contact sheet)
- 17 hard cuts. Every shot lasts **exactly 1 or 2 musical bars**: 2.17 s or 4.3 s at about 110 bpm.
- Montage of small shared moments: park, beach, tent, sandcastle, bowl, sunset.
- The end card holds about 5 s.

## Techniques worth taking
1. **Products as characters, shot from their own height.**
   - Humans appear only as feet and hands. That scale gag makes the product the hero.
   - Here: a small character next to a big real product photo; low camera (`EK.push` towards the product).
2. **Emotion in emoji bubbles, no dialogue.**
   - It works muted and in any language.
   - Here: `adkit.bubble("heart" | "question" | "exclaim")` with `EK.spring` and `EK.bob`.
3. **Cut on the bar line.** Shots of 1 or 2 bars feel inevitable.
   - Here: `cut.py` clips with `"beats": 4` or `8`. In animation, put each change on `n * 4 * 60/bpm`.
4. **A montage of little moments** is "the little things" in pictures. One small activity per bar.
5. **Merge into the product, then the packshot**, with the tagline held about 5 s.
   - Here: an end card with the real photo, wordmark and tagline, 2.5-4 s for short ads.

## Do not copy
- The two-snacks-in-love story, the purple brand world, "Free the Joy", Buck's 3D look.

## Notes
- Warm light and shallow depth of field. In cut-out animation, fake the depth with a soft blurred background
  layer (Gaussian blur effect) behind sharp characters.

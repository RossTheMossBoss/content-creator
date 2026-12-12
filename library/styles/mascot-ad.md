---
style: mascot-ad
updated: 2026-12-09
formats: ["9:16", "4:5"]
target_length_s: [9, 30]
target_avg_change_s: [1.0, 2.6]
target_first_motion_s: [0, 0.5]
target_last_shot_s: [2.5, 5.0]
target_changes_on_beat_pct: [35, 100]
---
# Style: mascot ad (character-led product ad)

**What it is:** a short "episode" where a brand character meets the real product. It is cute and funny, it reads
with the sound off, and it ends on the product.
**Use when:** ads, reels or shorts with a mascot or character: character promos, cartoon-style
product launches.
**Built with:** editkit + adkit (animation over real product photos). Add `cut.py` when real footage is mixed in.
When a pose, scene or animated move can't be made from the existing PNGs, see
[../../reference/generated-media.md](../../reference/generated-media.md).

## Structure (9-15 s; up to 30 s for a story)
1. **Hook, 0-1.5 s.** The character and the product are on screen in the first frame, with something moving by
   0.5 s. A caption builds word by word: a small want or question. Add a `?` bubble.
2. **Want, obstacle, escalation, 1.5 s to about 70 %.**
   - One new thing per beat or bar: a product swap, a bubble change (`?` → `!` → heart), a hop, a pop.
   - The camera pushes slowly toward the product.
3. **Button, about 0.5-1 s.** A small satisfaction (heart, sip, "SIP."). Hold it so it reads.
4. **Transition out on the bar line.** Iris on the character, or a panel wipe.
5. **End card, 2.5-4 s.**
   - Wordmark, the character beside it, product name, one true fact, tagline word by word.
   - Keep everything inside the safe zone.

## Rhythm
- A change every 1-2.6 s (`avg_change_s`); shots of 1 or 2 bars when there are hard cuts (Cadbury).
- Speed up into the climax (CEREAL!), then hold the ending.
- Cut or pop on beats: `changes_on_beat_pct` of 35 or more. The detector also counts the end of a whip, so 100
  is not expected.

## Look and sound
- One accent colour per frame; the background is calm (a soft brand neutral).
- Characters are cut-out PNGs with a sticker outline (`adkit.sticker`).
- Captions in the brand font, about 84-92 px on 1080 wide, emphasis word in the accent colour.
- Music builds like a real track (see the brand's sound rules). Every pop or whip gets a sound: a real foley file
  or a hit from the song.

## Techniques (each mapped to a tool)
| Technique | Why it works | How | From |
|---|---|---|---|
| Word-by-word caption on half beats | Hook that reads muted | `adkit.caption` + `EK.spring(word, t0 + i*beat/2)` | research, Max |
| Emoji bubbles for feelings | No dialogue needed | `adkit.bubble` + `EK.spring` + `EK.bob` | Cadbury |
| Product swap on the beat | One new thing per beat | `EK.whip` in, `EK.slideOut` out, real cloth swish | Max |
| Hop / wobble reactions | Character acting | `EK.hop`, `EK.wobble` after `EK.anchorBottom` | 12 principles |
| Onomatopoeia at the peak | Loud button, muted-friendly | `adkit.sfx_word` + `EK.spring` + `EK.wobble` | CEREAL! |
| Slow push to the focal point | Staging | `EK.camera` + `EK.push` | Cadbury |
| Iris close on the character | Cartoon chapter end | `EK.iris(x, y, t)` (keyframed matte) | research |
| Host beside the logo on the end card | Brand face | stand pose next to the wordmark | Max |
| Small character next to a big product | Product is the hero | scale gag, low camera | Cadbury |
| Variants dealt like cards ("Five colours.") | Speed from acceleration, then a rest | `EK.dealIn(pieces, t)` + 0.5 s hold | shotcraft deck-deal |
| Crash zoom onto a real detail | "Look at THIS": craftsmanship sells | `EK.crashZoom(cam, t, 220, x, y, "bounce")`; counts as 1 of ≤ 3 frame hits | shotcraft crash-zoom |
| Product lifted, with its shadow on the table | Nothing floats | `EK.shadowFor` + `EK.lift` | shotcraft contact-shadow |
| Marker under the one key word | One accent per frame | `EK.marker` in the accent colour under the caption word | shotcraft marker-underline |

## Craft-rule exceptions
- R3 (hero arc ≥ 3 s) and D8 (energy arc) are for 30-60 s films: episodes here are 9-15 s, so the hero beat is
  1.5-2 s and the stages merge. R1 (hold ≥ 1 s on what must be remembered) and the end-card hold still apply.
- R4 still applies: at most 3 whole-frame hits (crash zoom, frame shake, flash) per episode, usually 1.

## Lessons learned
- In a product ad, decide who the hero is. If it's the product, keep the character for the end card or a small role.
- The character leaves by walking out of frame, never by vanishing. Products rest or hang; they don't float.
- Caption words appear at their final size (rise 26 px + fade). A springy overshoot per word makes neighbours overlap.
- Bubbles and onomatopoeia never cover the character's face.
- On the end card the product is big, the character small beside it, and neither overlaps the name.
- The character must not touch the frame edge during a camera push.
- First motion by 0.5 s, with the product already on screen.
- Use curly apostrophes (’) in on-screen text.
- Playful doesn't have to mean childish: check the user's taste before using bells, toy sounds or claps.

## References
- [Cadbury x Oreo](../references/2026-12-09_cadbury-oreo.md): products as characters, cut on the bar, bubbles.
- [Max x Cartoon Network](../references/2026-12-09_max-cartoon-network.md): host character, real product in
  the cartoon, cut on the noun, ~2 s shots.
- [CEREAL!](../references/2026-12-09_cereal-vfs.md): escalation curve, cuts speeding up, lettered onomatopoeia.
- [ElevenLabs x Hasbro](../references/2026-12-09_elevenlabs-hasbro.md): one character per vignette, soft
  transitions, logo over a blurred last scene.

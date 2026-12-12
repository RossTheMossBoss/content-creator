---
style: apparel-product-short
updated: 2026-12-11
formats: ["9:16"]
target_length_s: [15, 75]
target_avg_shot_s: [1.1, 2.7]
target_first_motion_s: [0, 0.5]
---
# Style: apparel-product-short

**What it is:** a real-footage vertical Short that sells a garment by showing why it exists, proving it, or letting
someone react to it on camera. No mascot, no animation look.
**Use when:** a product video for a jacket, hoodie, tee or any garment with real people wearing it; "make a reel of
the new jacket"; "a try-on video"; "explain why our fabric is better".
**Built with:** cut.py on the user's own footage + adkit captions (+ a Blender tabletop/product shot when a clean
proof shot is needed).

Scouted 2026-12-11 ("winter jacket", "puffer jacket", last 30 days). The numbers come from three references, so they
are wide on purpose. Narrow them as more come in.

## Three formats
| Format | Length | Shots | Sound | Example |
|---|---|---|---|---|
| **Design story**: problem → "so I made these" → solution → colourway parade | 12-20 s | ~1.2 s, even | music only, one-line captions | [princess puffer](../references/2026-12-11_princess-puffer-design-story.md) |
| **Proof explainer**: two of the same, "wrong", tabletop test, rule to remember | 45-75 s | median ~1.8 s, a cut per line | two voices at ~3.7 words/s, small captions | [Renee & Tim](../references/2026-12-11_reneeandtim-fill-power-explainer.md) |
| **Try-on with a verdict**: reveal walk, detail, an honest second opinion, best piece last | 40-60 s | a change every ~2 s, jump cuts in one framing | reactions + huge captions | [sister rates](../references/2026-12-11_sister-rates-winter-jackets.md) |

## Structure (shared)
1. **Hook (0-2 s):** a visible problem or contradiction before any product name: the wrong jacket on a gown, two
   identical jackets, a disgusted reaction. Something moves by 0.5 s.
2. **Middle:** each beat = one caption or one spoken line = one shot.
3. **End:** the best colour or piece last, then one line: the name of the shop, or a rule to remember. No hard sell.

## Rhythm
- The design story keeps an even ~1.2 s, cut on the beat. In the explainer, a cut on each spoken line. The try-on
  changes outfit or reaction every ~2 s.
- The colourway parade: one colour per 1-1.5 s, the same framing every time.

## Look and sound
- Natural light, real places (a room, a snowy street, a workshop table). Full-length framing for fit, close-ups for
  zips, hoods and stitching.
- Captions: one line at a time, top third for music-only formats; word-by-word centre-low for talking formats.
  Colour names or product names are the only big text.
- Sound: a mood track for the design story. Voice first for the explainer and the try-on. Cloth and zip foley on
  details.

## Techniques (each mapped to a tool)
| Technique | Why it works | How (kit call / recipe) | From reference |
|---|---|---|---|
| Problem → made it → solution | gives the garment a reason to exist in 6 s | cut.py, adkit one-line captions | princess puffer |
| Hands-at-work inserts (sketch, scissors, needle) | "made by a person" | 3-4 shots of 0.6-1 s | princess puffer |
| Named colourway parade | "which one are you?" drives comments | same framing, hard cut on the beat, name as the only text | princess puffer |
| Two of the same, one is better | an open question in shot 1 | the user's footage, two items held up | Renee & Tim |
| Tabletop proof | explains in 3 s | footage, or Blender product-on-set (`blendkit`) | Renee & Tim |
| Corner product thumbnail | names the piece without stopping | adkit sticker, top-left in the safe zone | sister rates |
| Honest second opinion | trust | a real person's real reaction, never scripted fake reviews | sister rates |

## Craft-rule exceptions
- None yet.

## Lessons learned
- Product photos on a white background need a cut-out (`scripts/cutout.py`) before they sit on a coloured end card.
- An expression on a layer parented to a camera null works in the parent's space: use `v + offset`.

## References
- [2026-12-11_princess-puffer-design-story](../references/2026-12-11_princess-puffer-design-story.md): design story in 15 s, 2.1M views in 11 days
- [2026-12-11_reneeandtim-fill-power-explainer](../references/2026-12-11_reneeandtim-fill-power-explainer.md): proof explainer, 198k in 2 days
- [2026-12-11_sister-rates-winter-jackets](../references/2026-12-11_sister-rates-winter-jackets.md): try-on with a verdict, 1.9M in 2 weeks

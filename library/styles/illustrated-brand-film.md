---
style: illustrated-brand-film
updated: 2026-12-09
formats: ["9:16"]
target_length_s: [15, 35]
target_avg_shot_s: [2.0, 3.5]
target_first_cut_s: [1.5, 3.5]
target_last_shot_s: [3.0, 6.0]
---
# Style: illustrated brand film (the brand's world as a place)

**What it is:** a 15-35 s film of illustrated scenes (stills plus a few animated moments) that shows the brand's
world, like its HQ, its shop or the founder at work, and ends on the real product.
**Use when:** launch reels, "we're open", "about us", seasonal brand stories, anything that sells the world more
than one product.
**Built with:**
- Scenes: illustrated stills and a few animated clips from the user's artist or an AI generator
  ([../../reference/generated-media.md](../../reference/generated-media.md)), always without text.
- Edit: `cut.py`, with camera moves on the stills and cuts on the beat.
- Lettering: adkit (brand font), placed into the scene in perspective.

## Structure
1. Establishing shot of the place (sign, facade), with a gentle push-in. First cut at about 2-3 s.
2. 4-6 scenes of "life in the world": one small action each, about 2.5-3 s.
   Animated moments (a phone ringing, driving, a sip) alternate with stills that have camera moves.
3. The message appears inside the world: on a laptop screen, a billboard or a sign.
4. End: the real product photo, name and tagline, held 3-6 s.

## Rhythm
- About 2.4-3.6 s per shot, steady. This is a calm film, not a hype edit. Cuts land on the beat or half beat.

## Look and sound
- One illustration style for the whole film. Two or three brand colours carry it.
- Text is never generated inside images: it's added by us in the brand font, with a print texture.
- Music: warm, building, licensed or composed here. Light real foley: phone, engine, sip.

## Techniques (each mapped to a tool)
| Technique | Why it works | How | From |
|---|---|---|---|
| Camera move on every still | Limited animation still feels alive | `cut.py` `"move": "push-in"` / `"pan-left"` (EK.kenburns) | limited animation |
| Few animated moments | Cheap, and they become the highlights | Animated clips placed with `cut.py` | limited animation |
| Lettering inside the scene | Feels designed, avoids AI text errors | adkit text PNG placed on the sign / screen | limited animation |
| Real product at the end | Honest, sells | product photo on a calm background | brand rule |

## Lessons learned
- Compose the song first, then set every scene length in half beats: stills are free, animated clips are trimmed to
  fit. The end card lands on a bar line.
- Generated scenes add details the real product doesn't have. Compare each one with the real thing.
- Agree on one illustration style with the user, on a still frame, before making the rest.

## References
- None measured yet. Add the first one the user sends.

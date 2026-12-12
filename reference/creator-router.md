# Creator router: from any request to the right tools

**Rule zero: nothing may ever look like AI slop. Every frame must look made by a
professional** (craft-rules.md section A). Every request goes through the same five steps. The tools
are the means; the brief decides.

## 1. Read the brief (30 seconds, in your head)

- **What** is it: ad, reel/short, YouTube video, film edit, music video, explainer, thumbnail, poster, carousel,
  product shot, logo sting?
- **Where** will it play? Platform decides size, length, safe zone and sound (table below).
- **What do we have?** The user's footage, photos, product PNGs, brand assets, music, or nothing.
- **What is the one message?** One idea per short video (craft-rules D1).
- **Brand?** Read its profile first, always (`memory.py brief --brand NAME` prints the path).
- **What does this user like?** The confirmed rules in `brief` come before any default below.
- **What's the idea?** Think of three, and drop the one that looks like their last jobs.

If the request is vague, pick defaults and say what you chose. Ask only for what only the user has (ground rule 2).

## 2. Pick the format (platforms, December 2026)

| Destination | Size | Length | Notes |
|---|---|---|---|
| Instagram Reels / TikTok / YouTube Shorts | 1080x1920, 9:16, 30 fps | ads 9-15 s; organic 15-45 s; Shorts ≤ 3 min | Same master for all three. Hook in the first second, sound-off readable. |
| Instagram feed / Meta feed ads | 1080x1350, 4:5 | 6-15 s | Make a 4:5 version of every 9:16 ad (recompose, don't crop text off). |
| Stories | 1080x1920 | ≤ 60 s per card | Tap-through: one idea per card. |
| YouTube video | 1920x1080, 16:9 (or 3840x2160) | any | H.264 MP4, ~10 Mbps at 1080p (YouTube's figure), audio -14 LUFS. |
| YouTube thumbnail | 1280x720 | — | 3-4 words max, a face or the product big, high contrast. Shorts covers are 9:16. |
| Carousel / post image | 1080x1350 or 1080x1080 | — | PhotoCraft or Pillow (adkit); same brand fonts. |
| Website / store hero | 1920x1080 or the theme's size; loops 6-10 s, no audio | — | Seamless loop (`bk.loop`, or start = end frame). |

**Text safe zone for 9:16** (our tested default): keep text in y 250-1520 and nothing important in the right
120 px (Reels/TikTok buttons). For **paid Meta ads**, Meta's own guidance is stricter at the bottom (roughly the
lower third covered by the caption and CTA): check the Ads Manager preview before launch. Third-party numbers for
safe zones disagree, so trust the platform's own preview.

Audio: -14 LUFS integrated, true peak ≤ -1 dB. Music that the brand has rights to (SoundCraft or licensed).

## 3. Choose the tools, shot by shot

Plan the video as shots first (craft-rules D-rules and shot-recipes.md), then pick the cheapest tool that makes
each shot **well**. Mixed tools in one video are normal.

| Need | First choice | Why / fallback |
|---|---|---|
| Flat or 2.5D motion: type, captions, cut-outs, cards, whips, pushes, end card | **EffectCraft** + editkit + adkit | Fast (100+ fps), fully scripted, brand fonts. |
| Cutting real footage to music, recaps, vlogs, long YouTube edits | **cut.py** (EffectCraft) | FilmCraft (`fc.py`) for simple timelines and its titles. |
| Real 3D: product on a lit set, orbit, depth of field, 3D type, physics, loops | **Blender** (blendkit, reference/blender.md) | Render a layer or a shot, finish in EffectCraft (`EK.seq`). |
| Character animation (walk, sip), illustrated scenes, new poses | **An AI generator**, if the user has one (reference/generated-media.md) | Raw material only, never text or the real product. Ask before spending. |
| Music, beats, jingles | **SoundCraft** (`song.py`) | Or a licensed track the user approved. |
| Foley / SFX | Licensed recordings (the user's, or a free library whose licence allows the use) | Note the source and licence. Synthesized foley sounds fake. |
| Voice-over | FilmCraft TTS (natural `kokoro-*` voices if installed) | Or the user's own recording. |
| Thumbnails, posters, carousels, image fixes | **PhotoCraft** or Pillow (adkit) | A frame from EffectCraft/Blender as the base image. |
| Learning a style from a reference video | `analyze.py` / analyze-online.md → library | File it before copying anything. |

Rules of thumb:
- **Real product = real photo**, always (Blender places it as an unlit photo plane; never modelled or generated).
- **Speed budget:** EffectCraft seconds; Blender EEVEE minutes; Blender Cycles tens of minutes; AI generators minutes plus
  credits. Prefer the fast tool unless the slow one is visibly better for the shot.
- **3D only where it earns its place:** one or two Blender shots (the hero reveal, the end-card logo drop) lift an ad;
  a whole video in 3D costs time and rarely beats a sharp 2.5D edit.
- **Long-form YouTube:** structure (hook, promise, chapters, payoff, end screen) matters more than effects; cut.py
  for the edit, EffectCraft for titles and lower thirds, a thumbnail per video.

## 4. Build, then check (never skip)

1. Build in a job folder: scripts + project files + outputs, so every version can be rebuilt.
2. Preview: key frames as a contact sheet before any full render. Look at them.
3. Render, then measure:
   - `analyze.py <mp4> --style <card>` (rhythm targets);
   - loudness and peak.
4. Run the craft-rules self-check (one line per rule), starting with section A (anti-slop) and the stranger
   test (A10): no frame may look like AI or a template.
5. Say what you could not check (you can't hear the music).

## 5. Deliver and learn

- Show the file in the way this app allows, named `<brand>_<product>_<idea>_<ratio>.mp4`.
- Offer the other ratios (9:16 ↔ 4:5 ↔ 16:9) when it's an ad.
- Never publish, upload or schedule anything without the user's explicit OK.
- Log the job and the choices you made. When the user reacts, save it the same turn (SKILL.md, steps 5 and 6).

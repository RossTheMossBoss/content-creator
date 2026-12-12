---
style: <kebab-name>
updated: YYYY-MM-DD
formats: ["9:16"]
target_length_s: [min, max]
target_avg_shot_s: [min, max]
target_avg_change_s: [min, max]
target_first_motion_s: [0, 0.5]
target_last_shot_s: [min, max]
target_cuts_on_beat_pct: [min, 100]
---
<!-- Copy to styles/<style>.md in the user's memory home.
target_* keys must be metric names that analyze.py prints:
  length_s, shots, avg_shot_s, median_shot_s, avg_change_s, cuts_per_10s, first_cut_s, first_motion_s,
  last_shot_s, cuts_on_beat_pct, cuts_on_half_beat_pct, changes_on_beat_pct, avg_saturation, avg_brightness, bpm.
Use avg_change_s for animation without hard cuts and avg_shot_s for footage edits.
Delete any target you can't back with a measured reference. -->

# Style: <name>

**What it is:** one sentence: the kind of video and what it is for.
**Use when:** the requests that should land here.
**Built with:** editkit/adkit (animation), cut.py (footage), generated media for what can't be made locally, or a mix.

## Structure (seconds)
1. Hook (0-1 s): ...
2. ...
3. End (last 2.5-4 s): ...

## Rhythm
- Shot or change length.
- Where the pace speeds up.
- How cuts relate to the music: beat, bar or word.

## Look and sound
(Default look for the style. Another look from [../looks.md](../looks.md) can be laid over it per job.)
- Colour and light.
- Type and captions.
- Camera movement.
- Music genre and tempo, foley, voice.

## Techniques (each mapped to a tool)
| Technique | Why it works | How (kit call / recipe) | From reference |
|---|---|---|---|

## Craft-rule exceptions
- Rules from [../../reference/craft-rules.md](../../reference/craft-rules.md) this style breaks on purpose, and why
  (e.g. R3: episodes are 9-15 s, so the hero arc is 1.5-2 s, not 3 s).

## Lessons learned
- What the craft needs in this style. The user's own taste goes into memory.py with --scope style:NAME.

## References
- [YYYY-MM-DD_slug](../references/YYYY-MM-DD_slug.md): one line on what it taught

## Approved videos in this style
- what made it work, in one line

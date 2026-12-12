# Song spec for `song.py`

`python -I <skill>/scripts/song.py SPEC.json [--out DIR] [--no-master]`

Builds the song in SoundCraft (one instrument track and one MIDI clip per part), adds a master limiter, bounces
`<slug>.wav` next to the spec and saves an editable session in `<slug>/<slug>.scraft`. Prints JSON with
`wav`, `seconds`, `lufs`, `peak_db`, `notes`.

## Format

```json
{
  "title": "Night Bus",
  "bpm": 84,
  "beats_per_bar": 4,
  "target_lufs": -14,
  "tail_bars": 1,
  "sections": { "intro": {"bars": 4}, "verse": {"bars": 8}, "chorus": {"bars": 8}, "outro": {"bars": 4} },
  "structure": ["intro", "verse", "chorus", "verse", "chorus", "outro"],
  "tracks": [
    {
      "name": "Drums",
      "instrument": "drum_synth",
      "params": {"kick_decay": 380, "hat_decay": 45},
      "inserts": [{"plugin": "compressor", "params": {"threshold": -18, "ratio": 3}}],
      "volume_db": -2,
      "pan": 0,
      "transpose": 0,
      "patterns": {
        "beat": {"bars": 1, "notes": [["kick", 0, 0.5, 110], ["snare", 1, 0.5], ["kick", 2.5, 0.5], ["snare", 3, 0.5]]},
        "fill": {"bars": 1, "notes": [["tom_high", 2, 0.5], ["tom_mid", 2.5, 0.5], ["tom_low", 3, 0.5], ["crash", 3.5, 1]]}
      },
      "play": { "verse": ["beat", "beat", "beat", "fill"], "chorus": "beat", "*": null }
    }
  ]
}
```

- `sections` + `structure`: the song form. A section name can repeat in `structure`. Without them, give
  `"bars": N` and the whole song is one section called `all`.
- Each track: `instrument` is `subtractive_synth`, `drum_synth` or `sampler`; `params` set the instrument
  ([soundcraft-plugins.md](soundcraft-plugins.md)); `inserts` are effect plugins in order (EQ, compressor, reverb...).
- `patterns`: named loops. `bars` is the loop length; notes are `[note, beat, length_beats, velocity]`
  (length defaults to 1, velocity to 100), `beat` counted from 0 at the start of the pattern (0.5 = an 8th later).
- `play`: which pattern(s) each section plays. A string loops one pattern; a list plays them in turn and loops the
  list; `"*"` is the default for sections not named; missing or `null` = the part rests.
- Alternative to patterns: `"notes": [...]` with beats counted from the start of the song (for a through-composed
  melody).
- `"kind": "audio", "file": "voice.wav", "bar": 5` adds an audio file (for example narration) at a bar.

## Notes, chords, drums

- Note names: `C4` (middle C = 60), `F#3`, `Bb2`. Or MIDI numbers.
- Chord symbols (a whole chord in one event): `Am`, `C`, `Fmaj7`, `Cmaj9`, `G7`, `G7sus4`, `Dm7`, `Esus4`, `Bdim`, `Cadd9`, `Am9`,
  slash chords `C/E`, with an octave `@3` (default octave 4, root position). Example: `["Am7@3", 0, 4, 70]`.
- A list plays notes together: `[["C4","E4","G4"], 0, 2]`.
- Drum names (drum_synth, General MIDI pitches): `kick` 36, `kick2` 35, `snare` 38, `snare2` 40, `rim` 37, `clap` 39,
  `hat` 42, `pedalhat` 44, `openhat` 46, `tom_low` 41, `tom_lowmid` 45, `tom_mid` 47, `tom_high` 50, `crash` 49,
  `ride` 51. Other pitches are silent.

## Patch recipes (subtractive_synth)

Starting points; adjust by ear-logic and genre. Waves: 0 saw, 1 square, 2 sine, 3 triangle.

| Sound | params |
|---|---|
| Warm pad | `osc1_wave 0, osc2_wave 0, osc2_detune 12, cutoff 1400, resonance 10, amp_attack 600, amp_release 1500, filter_env_amount 10, level -12` + chorus + plate_reverb mix 40 |
| Soft keys / EP | `osc1_wave 3, osc2_wave 2, osc2_detune 5, cutoff 1800, amp_attack 20, amp_decay 600, amp_sustain 50, amp_release 800, level -10` + chorus mix 35 |
| Pluck | `osc1_wave 0, osc2_wave 1, cutoff 900, resonance 25, filter_env_amount 70, filter_decay 220, filter_sustain 0, amp_decay 300, amp_sustain 0, amp_release 200` + mod_delay time = 3/4 beat |
| Sub bass | `osc1_wave 2, osc2_wave 3, osc2_semitones 12, osc_mix 20, cutoff 700, amp_release 120, level -6` |
| Acid / synth bass | `osc1_wave 0, osc2_wave 1, osc2_detune 0, cutoff 500, resonance 60, filter_env_amount 60, filter_decay 180, glide 40` + saturator drive 8 |
| Lead | `osc1_wave 0, osc2_wave 0, osc2_detune 9, cutoff 3500, resonance 20, amp_attack 5, amp_release 250, glide 20` + mod_delay + plate_reverb mix 20 |
| Bell | `osc1_wave 2, osc2_wave 2, osc2_semitones 19, osc_mix 35, amp_attack 1, amp_decay 1200, amp_sustain 0, amp_release 1200` + plate_reverb |

Drum styles: lofi = drum_synth + `lofi` insert (bits 12, sample_rate 22050, mix 40), swung hats (8ths late by ~0.08
beat), velocities 50-110. House = four-on-the-floor kick, clap on 1 and 3 (beats counted from 0), open hat on the
off-beats, 120-126 bpm. Trap = 130-150 bpm half-time feel, 16th/32nd hat rolls, snare on beat 2 (counted from 0),
long `kick_decay` 900-1500 as an 808. Rock/pop = kick 0 and 2, snare 1 and 3, 8th hats, crash at section starts.

## Making it sound like a song

- Choose a key and stay in it. Common progressions: I-V-vi-IV (C G Am F), vi-IV-I-V (Am F C G),
  ii-V-I (Dm7 G7 Cmaj7), i-VI-III-VII (Am F C G in minor), lofi ii-V-I-vi with 7ths.
- Melody: mostly steps, a few leaps, notes from the chord on strong beats, a 2- or 4-bar motif repeated with
  variation, rests between phrases, the chorus melody higher than the verse.
- Arrangement: start sparse, add parts for the chorus, drop parts for a breakdown, a fill or crash into each
  section, end on the tonic. Keep the bass mostly on chord roots in octave 1-2, pads and chords in octave 3-4,
  lead in octave 4-5 so parts don't fight.
- Mix: drums and bass loudest, pads -8 to -12 dB, reverb on pads/leads not on bass and kick, pan supporting parts
  a little (±0.3). The master limiter brings the bounce to `target_lufs`.
- Length: bars x beats_per_bar x 60 / bpm seconds (8 bars of 4/4 at 120 bpm = 16 s).

## Editing afterwards

Open `<slug>/<slug>.scraft` in SoundCraft to change it by hand, or change the spec and run `song.py` again (it
rebuilds from scratch). The command scripts it ran are saved as `<slug>.sc1.txt` and `<slug>.sc.txt` (one
`command JSON` per line; run any with `soundcraft-cli script FILE --in S.scraft --in-place --save S.scraft`).

Other useful SoundCraft commands (`soundcraft-cli describe <id>` for params): `event.tempo`, `event.transpose`,
`event.quantize`, `mix.volume`, `mix.pan`, `mix.insert`, `mix.insert_params`, `mix.instrument`,
`mix.sampler_load` (load a WAV into a sampler), `file.import_audio`, `file.import_midi`, `file.export_midi`.
Positions are `bar|beat|tick` strings like `5|1|000` (plain numbers mean samples at 48 kHz). MIDI note
`start_ticks` / `length_ticks` use **960 ticks per beat** (`midi.note_add`'s default length 480 is an 8th note).

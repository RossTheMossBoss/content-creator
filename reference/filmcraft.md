# FilmCraft from the command line (verified on FilmCraft 0.21.1)

`$f = the FilmCraft path from `apps.py --json``. It edits a `.fcproj` project with no window.

## fc.py (preferred)

`python -I <skill>/scripts/fc.py PROJECT.fcproj STEPS.json [--export OUT.mp4] [--format h264|hevc|prores|gif|mp3|wav|png] [--preset NAME]`

STEPS.json is a list of `{"id": command, "params": {...}, "as": "name"}`. `"as"` keeps the step's result, and a later
param written as `"$name.items[0]"` or `"$name.clips[0]"` uses it. Relative media paths are relative to STEPS.json.
The project is created if missing and saved after each step. A failing step stops with its error.

```json
[
  {"id": "file.newSequence", "params": {"name": "Main", "width": 1920, "height": 1080, "fps": 30}},
  {"id": "file.import", "params": {"paths": ["a.mp4", "b.mp4", "song.wav"]}, "as": "media"},
  {"id": "timeline.place", "params": {"item": "$media.items[0]", "track": "V1", "seconds": 0, "insert": false}, "as": "c1"},
  {"id": "timeline.place", "params": {"item": "$media.items[1]", "track": "V1", "seconds": 5, "insert": false, "sourceIn": {"seconds": 2}, "duration": {"seconds": 4}}, "as": "c2"},
  {"id": "sequence.applyVideoTransition", "params": {"clip": "$c2.clips[0]", "effect": "cross_dissolve", "frames": 15, "edge": "in", "align": "center"}},
  {"id": "timeline.place", "params": {"item": "$media.items[2]", "track": "A2", "seconds": 0, "insert": false, "duration": {"seconds": 9}}},
  {"id": "graphics.newText", "params": {"text": "Summer 2026", "size": 90, "seconds": 3, "time": 254016000000, "position": [160, 960]}}
]
```

## Verified commands

| Command | Params (short) | Result |
|---|---|---|
| `file.newSequence` | `name, width, height, fps` | `{sequence}` |
| `file.import` | `paths: [..]` | `{items: [ids]}` |
| `timeline.place` | `item` (id), `track` `"V1"`/`"A1"`/`"new"`, `seconds` (or `frame`, `time` ticks), `insert` bool, `sourceIn`, `duration` (`{"seconds": n}`), `audio`/`video` bool | `{clips: [ids]}` |
| `sequence.applyVideoTransition` | `clip`, `effect` (`cross_dissolve`...), `frames`, `edge` in/out, `align` | `{transition}` |
| `graphics.newText` | `text, size, seconds (duration), time (ticks), position [x,y] (baseline-left), box [w,h], font` | `{clip}` |
| `tts.create` | `text, voice, pitch, pace 0.5-2, time (ticks), track "A2", dir` | `{clip, item, path, duration}` |
| `tts.voices` | — | voices + whether natural voices are installed |

Time: **254016000000 ticks per second** (`time` params). Most commands also take `seconds=`.
Find more with `& $f commands <filter>` and `& $f describe <id>` (params, shortcut, enabled now). Useful ids:
`timeline.razor`, `clip.audioGain`, `clip.speed...`, `effects.apply` (e.g. `{"effect":"Gaussian Blur"}`),
`captions.import` (SRT), `captions.add`, `sequence.addTracks`, `clip.automateToSequence`, `file.saveAs`.

## Inspect, preview, export

```powershell
& $f --project "C:\job\edit.fcproj" --compact inspect sequence          # tracks, clips, starts, durations (JSON)
& $f --project "C:\job\edit.fcproj" render --seconds 4.5 --out f.png --scale 0.5
& $f --project "C:\job\edit.fcproj" export final.mp4 --format h264       # waits until done; prints frames, seconds
& $f --project "C:\job\edit.fcproj" export song.mp3 --format mp3         # audio-only sequence -> MP3
& $f export --list-presets                                                # e.g. YouTube / vertical presets
```

Give `--project` an **absolute path**. If export lists `offlineMedia`, a file is missing: fix the path.

## Narration (text to speech)

`tts.create` needs a project with a sequence: it synthesizes the WAV (in `dir`) and places it on the timeline.

```json
[
  {"id": "file.newSequence", "params": {"name": "VO", "width": 1920, "height": 1080, "fps": 30}},
  {"id": "tts.create", "params": {"text": "Welcome to the channel. [pause 1s] Let's begin.", "voice": "kokoro-heart", "pace": 1.0, "track": "A1", "dir": "vo"}, "as": "vo"}
]
```

The result's `path` is the WAV, ready for EffectCraft (`importFile`) or `song.py` (`"kind": "audio"`). `[pause 1s]`
inserts a pause. Voices: run `tts.voices`; natural voices `kokoro-heart` (warm F), `kokoro-bella` (bright F),
`kokoro-nicole` (soft F), `kokoro-michael`, `kokoro-fenrir` (deep M), `kokoro-puck` (lively M) when installed,
else `basic-female` / `basic-male`. English (US) only. For one WAV per line (lyric/beat timing), make one
`tts.create` step per line.

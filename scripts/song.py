"""Build and bounce a song in SoundCraft from a JSON song spec.

Usage:
    python -I song.py SPEC.json [--out DIR] [--no-master]

Writes into DIR (default: the spec's folder):
    <slug>/<slug>.scraft   the SoundCraft session (open it in SoundCraft to keep editing)
    <slug>.wav             the bounced mix
    <slug>.sc.txt          the SoundCraft command script that built it

See ../reference/song-spec.md for the spec format.
"""

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apps

PPQ = 960  # SoundCraft MIDI ticks per quarter note (verified by measuring hit times in a bounce)
SR = 48000

DRUMS = {
    "kick": 36, "kick2": 35, "bd": 36,
    "snare": 38, "sd": 38, "snare2": 40, "rim": 37, "clap": 39,
    "hat": 42, "hh": 42, "closedhat": 42, "pedalhat": 44, "openhat": 46, "oh": 46,
    "tom_low": 41, "tom_lowmid": 45, "tom_mid": 47, "tom_high": 50, "tom": 47,
    "crash": 49, "ride": 51,
}

NOTE_RE = re.compile(r"^([A-Ga-g])([#b]?)(-?\d)$")
CHORD_RE = re.compile(r"^([A-G])([#b]?)(maj9|maj7|m7b5|m7|maj|min|dim7|dim|aug|sus2|sus4|add9|m9|9|7sus4|7|6|m6|m|5)?(?:/([A-G][#b]?))?(?:@(-?\d))?$")
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
CHORDS = {
    None: [0, 4, 7], "maj": [0, 4, 7], "m": [0, 3, 7], "min": [0, 3, 7], "5": [0, 7, 12],
    "dim": [0, 3, 6], "aug": [0, 4, 8], "sus2": [0, 2, 7], "sus4": [0, 5, 7],
    "7": [0, 4, 7, 10], "maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10], "m7b5": [0, 3, 6, 10],
    "dim7": [0, 3, 6, 9], "6": [0, 4, 7, 9], "m6": [0, 3, 7, 9], "add9": [0, 4, 7, 14],
    "9": [0, 4, 7, 10, 14], "m9": [0, 3, 7, 10, 14], "maj9": [0, 4, 7, 11, 14], "7sus4": [0, 5, 7, 10],
}


def pitch_class(letter, acc):
    v = PC[letter.upper()]
    return v + (1 if acc == "#" else -1 if acc == "b" else 0)


def to_pitches(n):
    """int | 'C4' | drum name | chord symbol like 'Am7', 'F/C', 'G@3' -> list of MIDI pitches."""
    if isinstance(n, int):
        return [n]
    if isinstance(n, list):
        return [p for x in n for p in to_pitches(x)]
    s = str(n).strip()
    if s.lower() in DRUMS:
        return [DRUMS[s.lower()]]
    m = NOTE_RE.match(s)
    if m:
        return [12 * (int(m.group(3)) + 1) + pitch_class(m.group(1), m.group(2))]
    m = CHORD_RE.match(s)
    if m:
        root, acc, qual, bass, octv = m.groups()
        octv = int(octv) if octv is not None else 4
        r = 12 * (octv + 1) + pitch_class(root, acc)
        ps = [r + i for i in CHORDS[qual]]
        if bass:
            b = 12 * octv + pitch_class(bass[0], bass[1:] or "")
            while b >= ps[0]:
                b -= 12
            ps = [b] + ps
        return ps
    raise ValueError(f"cannot read note/chord {n!r}")


def norm_note(ev):
    """[note, beat, len_beats?, velocity?] or {note, beat, len, vel} -> (pitches, beat, len, vel)."""
    if isinstance(ev, dict):
        return to_pitches(ev["note"]), float(ev["beat"]), float(ev.get("len", 1)), int(ev.get("vel", 100))
    note, beat = ev[0], float(ev[1])
    ln = float(ev[2]) if len(ev) > 2 else 1.0
    vel = int(ev[3]) if len(ev) > 3 else 100
    return to_pitches(note), beat, ln, vel


def bbt(bar):
    return f"{bar}|1|000"


def cmd(cid, params):
    return f"{cid} {json.dumps(params)}"


def run_script(lines, path, extra):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    r = subprocess.run([apps.find("soundcraft"), "script", path] + extra, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-4000:] + "\n" + r.stderr[-4000:] + "\n")
        raise SystemExit(f"SoundCraft script failed: {path}")
    return r.stdout


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    spec_path = os.path.abspath(args[0])
    out_dir = os.path.dirname(spec_path)
    if "--out" in args:
        out_dir = os.path.abspath(args[args.index("--out") + 1])
    use_master = "--no-master" not in args
    spec = json.load(open(spec_path, encoding="utf-8"))

    title = spec.get("title", "song")
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", title).strip("-").lower() or "song"
    bpm = float(spec.get("bpm", 100))
    bpb = int(spec.get("beats_per_bar", 4))

    # Sections -> bar ranges
    sections = spec.get("sections", {})
    structure = spec.get("structure") or list(sections.keys())
    timeline = []  # (section name, first bar, bars)
    bar = 1
    for name in structure:
        n = int(sections[name]["bars"])
        timeline.append((name, bar, n))
        bar += n
    total_bars = bar - 1 if timeline else int(spec.get("bars", 8))
    if not timeline:
        timeline = [("all", 1, total_bars)]
    tail_bars = int(spec.get("tail_bars", 1))  # room for reverb tails

    os.makedirs(os.path.join(out_dir, slug), exist_ok=True)
    session = os.path.join(out_dir, slug, f"{slug}.scraft")
    wav = os.path.join(out_dir, f"{slug}.wav")
    script1 = os.path.join(out_dir, f"{slug}.sc1.txt")
    script2 = os.path.join(out_dir, f"{slug}.sc.txt")

    # ---- pass 1: tempo, buses, tracks, instruments, inserts, mix, one MIDI clip per track
    l1 = [cmd("event.tempo", {"bpm": bpm})]
    names = []
    for t in spec["tracks"]:
        name = t["name"]
        kind = t.get("kind", "instrument")
        if kind != "audio":
            names.append(name)
        if kind == "audio":
            l1.append(cmd("file.import_audio", {"path": os.path.abspath(os.path.join(os.path.dirname(spec_path), t["file"])),
                                                 "at": bbt(int(t.get("bar", 1)))}))
            continue
        l1.append(cmd("track.new", {"kind": "instrument", "name": name, "instrument": t["instrument"]}))
        if t.get("params"):
            l1.append(cmd("mix.instrument", {"track": name, "plugin": t["instrument"], "params": t["params"]}))
        for slot, ins in enumerate(t.get("inserts", [])):
            l1.append(cmd("mix.insert", {"track": name, "slot": slot, "plugin": ins["plugin"], "params": ins.get("params", {})}))
        l1.append(cmd("midi.new_clip", {"track": name, "start": bbt(1), "end": bbt(total_bars + 1 + tail_bars)}))
    if use_master:
        l1.append(cmd("track.new", {"kind": "master"}))
    l1_extra = ["--save", session, "--inspect", "--compact"]
    out1 = run_script(l1, script1, l1_extra)
    inspect = next(json.loads(l) for l in reversed(out1.splitlines()) if l.startswith("{") and '"tracks"' in l)
    clip_of = {}
    for tr in inspect["tracks"]:
        if tr["name"] in names and tr.get("clips"):
            clip_of[tr["name"]] = tr["clips"][0]["id"]
    audio_tracks = [tr["name"] for tr in inspect["tracks"] if tr.get("kind") == "audio"]
    master_id = next((tr["id"] for tr in inspect["tracks"] if tr.get("kind") == "master"), None)
    use_master = use_master and master_id is not None

    # Mix (track names work where ids are asked for)
    l2 = []
    for t in spec["tracks"]:
        if t.get("kind") == "audio":
            continue
        if "volume_db" in t:
            l2.append(cmd("mix.volume", {"tracks": [t["name"]], "db": t["volume_db"]}))
        if "pan" in t:  # stereo tracks: narrow the image toward one side, keeping the other edge
            p = max(-1.0, min(1.0, float(t["pan"])))
            left, right = (-1.0 + 2 * p, 1.0) if p > 0 else (-1.0, 1.0 + 2 * p)
            l2.append(cmd("mix.pan", {"tracks": [t["name"]], "pan": round(left, 3), "index": 0}))
            l2.append(cmd("mix.pan", {"tracks": [t["name"]], "pan": round(right, 3), "index": 1}))

    # ---- pass 2: notes
    beat_ticks = PPQ
    bar_ticks = PPQ * bpb
    note_count = 0
    for t in spec["tracks"]:
        if t.get("kind") == "audio":
            continue
        clip = clip_of[t["name"]]
        patterns = t.get("patterns", {})
        play = t.get("play", {})
        evs = []
        if "notes" in t:  # absolute notes: beats counted from the start of the song
            evs = [(0, norm_note(ev)) for ev in t["notes"]]
        else:
            for sec, first, nbars in timeline:
                pats = play.get(sec, play.get("*"))
                if not pats:
                    continue
                if isinstance(pats, str):
                    pats = [pats]
                # play the listed patterns in order, looping, until the section is full
                b, i = 0, 0
                while b < nbars:
                    pat = patterns[pats[i % len(pats)]]
                    pb = int(pat.get("bars", 1))
                    for ev in pat["notes"]:
                        ps, beat, ln, vel = norm_note(ev)
                        if (b * bpb + beat) < nbars * bpb:
                            evs.append(((first - 1 + b) * bar_ticks, (ps, beat, ln, vel)))
                    b += pb
                    i += 1
        transpose = int(t.get("transpose", 0))
        for base, (ps, beat, ln, vel) in evs:
            for p in ps:
                l2.append(cmd("midi.note_add", {"clip": clip, "pitch": p + transpose,
                                                "start_ticks": int(round(base + beat * beat_ticks)),
                                                "length_ticks": max(1, int(round(ln * beat_ticks))),
                                                "velocity": max(1, min(127, vel))}))
                note_count += 1

    # Master: a master fader with a maximizer for loudness
    target = float(spec.get("target_lufs", -14))
    if use_master:
        l2.append(cmd("mix.insert", {"track": master_id, "slot": 0, "plugin": "maximizer",
                                     "params": {"threshold": 0, "ceiling": -1.0, "release": 60}}))

    end = (total_bars + tail_bars) * bpb * 60.0 / bpm
    extra = ["--in", session, "--in-place", "--save", session, "--bounce", wav, "--start", "0", "--end", f"{end:.3f}"]
    out2 = run_script(l2, script2, extra)
    lufs = None
    for line in out2.splitlines():
        if line.startswith("{") and '"lufs"' in line:
            lufs = json.loads(line)
    # Loudness pass: lower the maximizer threshold to reach the target
    if use_master and lufs and lufs.get("lufs") is not None and lufs["lufs"] < target - 1:
        gain = min(24.0, target - lufs["lufs"])
        l3 = [cmd("mix.insert_params", {"track": master_id, "slot": 0, "params": {"threshold": -min(30.0, gain)}})]
        out3 = run_script(l3, script2 + ".loud.txt", ["--in", session, "--in-place", "--save", session,
                                                     "--bounce", wav, "--start", "0", "--end", f"{end:.3f}"])
        for line in out3.splitlines():
            if line.startswith("{") and '"lufs"' in line:
                lufs = json.loads(line)
    # Self-check: loudness of each section in the bounce (catches silent or missing parts)
    sec_db, warnings = {}, []
    try:
        import math
        import wave
        w = wave.open(wav)
        sr, n, raw = w.getframerate(), w.getnframes(), w.readframes(w.getnframes())
        step, sw = w.getsampwidth() * w.getnchannels(), w.getsampwidth()
        full = float(1 << (8 * sw - 1))
        bar_s = bpb * 60.0 / bpm
        for i, (sec, first, nbars) in enumerate(timeline):
            a, b = int((first - 1) * bar_s * sr), min(n, int((first - 1 + nbars) * bar_s * sr))
            acc = cnt = 0
            for k in range(a, b, 16):
                v = int.from_bytes(raw[k * step:k * step + sw], "little", signed=True) / full
                acc += v * v
                cnt += 1
            db = round(20 * math.log10(math.sqrt(acc / max(cnt, 1)) + 1e-9), 1)
            sec_db[f"{i + 1}. {sec} (bars {first}-{first + nbars - 1})"] = db
            if db < -40:
                warnings.append(f"section {sec} at bar {first} is nearly silent ({db} dB RMS)")
    except Exception as ex:  # the report is a check, never a reason to fail the build
        warnings.append(f"section check skipped: {ex}")
    print(json.dumps({"wav": wav, "session": session, "seconds": round(end, 2), "bars": total_bars,
                      "bpm": bpm, "tracks": names + audio_tracks, "notes": note_count,
                      "lufs": lufs and round(lufs["lufs"], 1), "peak_db": lufs and round(lufs["peak_db"], 1),
                      "section_rms_db": sec_db, "warnings": warnings}, indent=1))


if __name__ == "__main__":
    main()

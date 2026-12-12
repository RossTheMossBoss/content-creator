"""analyze.py: measure how a video (or a song) is edited, so a reference becomes numbers you can copy.

    python -I analyze.py VIDEO_OR_AUDIO [--out DIR] [--style STYLE] [--start S] [--end S] [--sheet N]

Works on reference videos the user sends, the user's own raw footage, and our own renders (QA against a style).
Writes to DIR (default: <file>_analysis/ next to the file):
  analysis.json   shots (start, length, motion, brightness, saturation, colours, sharpness), pace, audio
                  (tempo, beats, loudness curve) and how many cuts land on a beat
  shots.jpg       one frame per shot with its time and length, plus a timeline strip (cuts, beats, energy)
  frames.jpg      N evenly spaced frames (default 24): what the viewer sees second by second
Prints a short summary. With --style NAME it compares the numbers with the targets in
library/styles/NAME.md (front matter lines `target_<key>: [min, max]`) and prints PASS/MISS per target.

Cut detection = colour-histogram change + pixel change on a small thumbnail (catches hard cuts; dissolves show
as `soft` changes). Tempo/beats = spectral-flux onsets + autocorrelation + dynamic-programming beat tracker.
Numbers are estimates: always look at shots.jpg before trusting them.
"""
import argparse, json, math, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apps, memory
AUDIO_EXT = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"}


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


# ---------------------------------------------------------------- audio
def load_audio(path, sr=22050, start=0.0, end=None):
    cmd = [ffmpeg(), "-v", "error", "-protocol_whitelist", "file,pipe", "-ss", str(start)]   # local files only
    if end:
        cmd += ["-t", str(end - start)]
    cmd += ["-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode or not r.stdout:
        return None
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def onset_env(y, sr, hop=256, n_fft=2048):
    if len(y) < n_fft:
        return np.zeros(1), sr / hop
    win = np.hanning(n_fft).astype(np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(y, n_fft)[::hop] * win
    mag = np.abs(np.fft.rfft(frames, axis=1))
    logm = np.log1p(100 * mag)
    flux = np.maximum(0, np.diff(logm, axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux = flux - np.convolve(flux, np.ones(16) / 16, mode="same")   # remove slow trend
    flux = np.maximum(flux, 0)
    return flux / (flux.max() + 1e-9), sr / hop


def tempo(env, fr, lo=60, hi=200):
    e = env - env.mean()
    ac = np.correlate(e, e, mode="full")[len(e) - 1:]
    best, cands = None, []
    for bpm in np.arange(lo, hi + 0.25, 0.25):
        lag = 60 * fr / bpm
        if 2 * lag + 1 >= len(ac):
            continue
        at = lambda x: np.interp(x, np.arange(len(ac)), ac)          # fractional lag: exact bpm, not rounded
        v = at(lag) + 0.5 * at(2 * lag) + 0.25 * at(4 * lag) if 4 * lag + 1 < len(ac) else at(lag) + 0.5 * at(2 * lag)
        w = math.exp(-0.5 * (math.log2(bpm / 115) / 0.9) ** 2)      # prefer the usual 80-160 range
        cands.append((v * w, bpm))
    if not cands:
        return None, []
    cands.sort(reverse=True)
    best = cands[0][1]
    alts = []
    for _, b in cands:
        if all(abs(b - a) > 4 for a in [best] + alts):
            alts.append(b)
        if len(alts) == 2:
            break
    return float(best), [float(a) for a in alts]


def track_beats(env, fr, bpm, tight=100):
    """Ellis (2007) dynamic-programming beat tracker."""
    p = 60 * fr / bpm
    n = len(env)
    score = env.astype(float).copy()
    back = -np.ones(n, dtype=int)
    lo, hi = int(round(p / 2)), int(round(2 * p))
    for t in range(n):
        a, b = max(0, t - hi), t - lo
        if b <= a:
            continue
        prev = np.arange(a, b)
        pen = -tight * (np.log((t - prev) / p)) ** 2
        cand = score[prev] + pen
        k = int(np.argmax(cand))
        score[t] = env[t] + cand[k]
        back[t] = prev[k]
    tail = max(0, n - int(round(p)))
    t = tail + int(np.argmax(score[tail:]))
    beats = []
    while t >= 0:
        beats.append(t)
        t = back[t]
    return np.array(beats[::-1]) / fr


ONSET_DELAY = 0.077      # the 93 ms analysis window reacts before the hit reaches its centre (measured on a click track)


def analyze_audio(path, start=0.0, end=None):
    y = load_audio(path, start=start, end=end)
    if y is None or len(y) < 22050:
        return None
    sr = 22050
    env, fr = onset_env(y, sr)
    bpm, alts = tempo(env, fr)
    beats = track_beats(env, fr, bpm) if bpm else np.array([])
    sec = int(len(y) / sr)
    rms = [float(20 * np.log10(np.sqrt(np.mean(y[i * sr:(i + 1) * sr] ** 2)) + 1e-9)) for i in range(max(1, sec))]
    peak = float(20 * np.log10(np.abs(y).max() + 1e-9))
    overall = float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9))
    # beat strength: how clearly the onsets line up with the grid (0..1)
    strength = 0.0
    if len(beats) > 4:
        idx = np.clip((beats * fr).astype(int), 0, len(env) - 1)
        strength = float(np.clip(env[idx].mean() / (env.mean() + 1e-9) / 4, 0, 1))
    return {"seconds": round(len(y) / sr, 2), "bpm": round(bpm, 1) if bpm else None,
            "bpm_alternatives": [round(a, 1) for a in alts], "beat_clarity": round(strength, 2),
            "beats": [round(float(b) + start + ONSET_DELAY, 3) for b in beats],
            "rms_db_overall": round(overall, 1), "peak_db": round(peak, 1),
            "rms_db_per_second": [round(v, 1) for v in rms]}


# ---------------------------------------------------------------- video
def read_frames(path, start=0.0, end=None, w=96):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    dur = n / fps if n else 0
    end = min(end or dur, dur) if dur else end
    step = max(1, int(round(fps / 30)))                      # analyse at most 30 frames per second
    if dur and (end - start) > 240:                           # long video: ~10 per second
        step = max(step, int(round(fps / 10)))
    if start:
        cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
    h = max(2, int(round(w * H / max(W, 1))))
    small, times, i = [], [], int(round(start * fps))
    while True:
        ok = cap.grab()
        if not ok:
            break
        t = i / fps
        if end and t > end:
            break
        if (i - int(round(start * fps))) % step == 0:
            ok, f = cap.retrieve()
            if not ok:
                break
            small.append(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA))
            times.append(t)
        i += 1
    cap.release()
    return {"fps": fps, "w": W, "h": H, "duration": round(dur, 2), "small": small, "times": np.array(times), "step": step}


def grab(path, t, maxw=320):
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0, t) * 1000)
    ok, f = cap.read()
    cap.release()
    if not ok:
        return None
    h, w = f.shape[:2]
    s = maxw / max(w, h) if max(w, h) > maxw else 1
    f = cv2.resize(f, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    return Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))


def detect_cuts(small, times):
    hsv = [cv2.cvtColor(f, cv2.COLOR_BGR2HSV) for f in small]
    hists = []
    for x in hsv:
        hh = cv2.calcHist([x], [0, 1, 2], None, [16, 4, 4], [0, 180, 0, 256, 0, 256])
        hists.append(cv2.normalize(hh, hh).flatten())
    gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in small]
    hd = np.zeros(len(small)); pd = np.zeros(len(small))
    for i in range(1, len(small)):
        hd[i] = cv2.compareHist(hists[i - 1], hists[i], cv2.HISTCMP_BHATTACHARYYA)
        pd[i] = np.abs(gray[i] - gray[i - 1]).mean()
    score = hd / 0.5 + pd / 40.0                          # ~1 per metric at a typical hard cut
    med = np.median(score[1:]) if len(score) > 2 else 0
    cuts, soft = [], []
    min_gap = 0.25
    for i in range(1, len(score)):
        lo, hi = max(1, i - 3), min(len(score), i + 4)
        local = score[i] >= score[lo:hi].max()
        if local and score[i] > max(1.0, 4 * med) and (hd[i] > 0.25 or pd[i] > 35):
            if not cuts or times[i] - cuts[-1] >= min_gap:
                cuts.append(float(times[i]))
        elif local and score[i] > max(0.55, 3 * med):
            soft.append(float(times[i]))
    motion = pd
    return cuts, soft, motion


def shot_stats(path, small, times, motion, a, b):
    idx = np.where((times >= a) & (times < b))[0]
    if len(idx) == 0:
        return {}
    mid = small[idx[len(idx) // 2]]
    hsv = cv2.cvtColor(mid, cv2.COLOR_BGR2HSV)
    m = motion[idx[1:]] if len(idx) > 1 else np.array([0.0])
    Z = mid.reshape(-1, 3).astype(np.float32)
    k = 3
    _, lab, cen = cv2.kmeans(Z, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0), 2, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(lab.flatten(), minlength=k)
    order = np.argsort(-counts)
    cols = ["#%02X%02X%02X" % (int(cen[j][2]), int(cen[j][1]), int(cen[j][0])) for j in order]
    sharp = float(cv2.Laplacian(cv2.cvtColor(mid, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
    return {"motion": round(float(m.mean()), 1), "brightness": round(float(hsv[..., 2].mean() / 2.55), 0),
            "saturation": round(float(hsv[..., 1].mean() / 2.55), 0), "colours": cols, "sharpness": round(sharp, 0)}


def font(size, bold=True):
    return ImageFont.truetype(apps.default_font(bold), size)


def shots_sheet(path, shots, dur, audio, out, cols=8, maxw=220):
    pick = shots if len(shots) <= 48 else [shots[int(i * len(shots) / 48)] for i in range(48)]
    thumbs = [grab(path, s["start"] + min(s["length"] / 2, 0.6 if s["length"] > 1.2 else s["length"] / 2), maxw) for s in pick]
    thumbs = [t for t in thumbs if t is not None]
    if not thumbs:
        return
    tw, th = max(t.width for t in thumbs), max(t.height for t in thumbs)
    rows = (len(thumbs) + cols - 1) // cols
    strip_h = 70
    sheet = Image.new("RGB", (cols * (tw + 6) + 6, strip_h + 20 + rows * (th + 26)), "white")
    d = ImageDraw.Draw(sheet)
    # timeline strip: grey energy, black cut lines, green beat ticks
    W = sheet.width - 12
    x0, y0 = 6, 10
    d.rectangle([x0, y0, x0 + W, y0 + strip_h - 20], fill="#EEEEEE")
    if audio and audio.get("rms_db_per_second"):
        r = audio["rms_db_per_second"]
        for i, v in enumerate(r):
            hgt = max(0, min(1, (v + 50) / 45)) * (strip_h - 24)
            xa = x0 + W * i / max(dur, 1e-6); xb = x0 + W * (i + 1) / max(dur, 1e-6)
            d.rectangle([xa, y0 + strip_h - 22 - hgt, xb, y0 + strip_h - 22], fill="#C9C9C9")
        for b in audio.get("beats", []):
            x = x0 + W * b / max(dur, 1e-6)
            d.line([x, y0 + strip_h - 22, x, y0 + strip_h - 14], fill="#3A9A3A")
    for s in shots[1:]:
        x = x0 + W * s["start"] / max(dur, 1e-6)
        d.line([x, y0, x, y0 + strip_h - 22], fill="black", width=2)
    d.text((x0, y0 + strip_h - 12), f"0s  |  cuts = black, beats = green, grey = loudness  |  {dur:.1f}s", fill="black", font=font(11, False))
    f = font(12)
    for i, (s, t) in enumerate(zip(pick, thumbs)):
        x = 6 + (i % cols) * (tw + 6); y = strip_h + 20 + (i // cols) * (th + 26)
        sheet.paste(t, (x, y))
        d.text((x + 2, y + t.height + 4), f"#{s['n']}  {s['start']:.2f}s  ({s['length']:.2f}s)", fill="black", font=f)
    sheet.save(out, quality=86)


def frames_sheet(path, dur, n, out, maxw=220, cols=8):
    ts = [dur * (i + 0.5) / n for i in range(n)]
    ims = [(t, grab(path, t, maxw)) for t in ts]
    ims = [(t, im) for t, im in ims if im is not None]
    if not ims:
        return
    tw, th = max(i.width for _, i in ims), max(i.height for _, i in ims)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 6) + 6, rows * (th + 22) + 6), "white")
    d = ImageDraw.Draw(sheet)
    for k, (t, im) in enumerate(ims):
        x = 6 + (k % cols) * (tw + 6); y = 6 + (k // cols) * (th + 22)
        sheet.paste(im, (x, y)); d.text((x + 2, y + im.height + 3), f"{t:.2f}s", fill="black", font=font(12))
    sheet.save(out, quality=86)


# ---------------------------------------------------------------- style targets
def read_meta(md):
    """Front matter `key: value` lines between --- markers; values parsed as JSON when possible."""
    meta = {}
    if not os.path.exists(md):
        return meta
    lines = open(md, encoding="utf-8").read().splitlines()
    if not lines or lines[0].strip() != "---":
        return meta
    for ln in lines[1:]:
        if ln.strip() == "---":
            break
        if ":" in ln and not ln.startswith(" "):
            k, v = ln.split(":", 1)
            v = v.strip()
            try:
                meta[k.strip()] = json.loads(v)
            except Exception:
                meta[k.strip()] = v.strip('"')
    return meta


def check_style(style, rep):
    path = memory.card("styles", style)
    meta = read_meta(path) if path else {}
    if not meta:
        return [f"style '{style}' not found in the user's memory or the skill library"]
    m = rep["metrics"]
    out = []
    for k, v in meta.items():
        if not k.startswith("target_"):
            continue
        key = k[7:]
        val = m.get(key)
        if val is None:
            out.append(f"  ?    {key}: not measured")
            continue
        lo, hi = (v if isinstance(v, list) else [v, None])
        ok = (lo is None or val >= lo) and (hi is None or val <= hi)
        out.append(f"  {'PASS' if ok else 'MISS'} {key} = {val}  (target {lo}..{hi})")
    return out


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out")
    ap.add_argument("--style")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float)
    ap.add_argument("--sheet", type=int, default=24)
    a = ap.parse_args()
    src = os.path.abspath(a.src)
    base = os.path.splitext(src)[0]
    out = a.out or base + "_analysis"
    os.makedirs(out, exist_ok=True)
    rep = {"file": src}

    if os.path.splitext(src)[1].lower() in AUDIO_EXT:
        rep["audio"] = analyze_audio(src, a.start, a.end)
        au = rep["audio"] or {}
        rep["metrics"] = {"length_s": au.get("seconds"), "bpm": au.get("bpm")}
    else:
        v = read_frames(src, a.start, a.end)
        times, small = v["times"], v["small"]
        if len(small) < 2:
            sys.exit("could not read video frames")
        cuts, soft, motion = detect_cuts(small, times)
        t0, t1 = float(times[0]), float(times[-1]) + 1 / v["fps"] * v["step"]
        bounds = [t0] + cuts + [t1]
        shots = []
        for i in range(len(bounds) - 1):
            s = {"n": i + 1, "start": round(bounds[i], 3), "length": round(bounds[i + 1] - bounds[i], 3)}
            s.update(shot_stats(src, small, times, motion, bounds[i], bounds[i + 1]))
            shots.append(s)
        audio = analyze_audio(src, a.start, a.end)
        dur = t1 - t0
        lens = np.array([s["length"] for s in shots])
        on_beat = None
        if audio and audio["beats"] and cuts:
            bt = np.array(audio["beats"])
            per = 60 / audio["bpm"] if audio["bpm"] else 0.5
            tol = max(0.07, 2 / v["fps"])
            near = [min(abs(bt - c)) for c in cuts]
            half = [min(min(abs(bt - c)), min(abs(bt + per / 2 - c))) for c in cuts]
            on_beat = {"cuts_on_beat_pct": round(100 * np.mean(np.array(near) <= tol), 0),
                       "cuts_on_half_beat_pct": round(100 * np.mean(np.array(half) <= tol), 0),
                       "shot_length_in_beats_median": round(float(np.median(lens / per)), 2)}
        changes = []                                   # every visual change: hard cuts + soft ones (whips, wipes)
        for c in sorted(cuts + soft):
            if not changes or c - changes[-1] >= 0.3:
                changes.append(c)
        ch_beat = None
        if audio and audio["beats"] and changes:
            bt = np.array(audio["beats"])
            ch_beat = round(100 * np.mean([min(abs(bt - c)) <= max(0.07, 2 / v["fps"]) for c in changes]), 0)
        first_motion = None
        for i in range(1, len(motion)):
            if motion[i] > 3:
                first_motion = round(float(times[i] - t0), 2)
                break
        pace = []                                      # cuts per 5 s window: does it speed up?
        for w0 in np.arange(t0, t1, 5.0):
            pace.append(int(sum(1 for c in cuts if w0 <= c < w0 + 5)))
        rep.update({
            "video": {"width": v["w"], "height": v["h"], "fps": round(v["fps"], 2), "duration_s": v["duration"],
                      "aspect": f"{v['w'] / math.gcd(v['w'], v['h']):.0f}:{v['h'] / math.gcd(v['w'], v['h']):.0f}" if v["h"] else "?"},
            "cuts": [round(c, 3) for c in cuts], "soft_changes": [round(c, 3) for c in soft], "changes": [round(c, 3) for c in changes],
            "shots": shots, "audio": audio,
            "metrics": {
                "length_s": round(dur, 2), "shots": len(shots),
                "avg_shot_s": round(float(lens.mean()), 2), "median_shot_s": round(float(np.median(lens)), 2),
                "shortest_shot_s": round(float(lens.min()), 2), "longest_shot_s": round(float(lens.max()), 2),
                "cuts_per_10s": round(10 * len(cuts) / max(dur, 1e-6), 1),
                "changes": len(changes),
                "avg_change_s": round(dur / (len(changes) + 1), 2),
                "changes_on_beat_pct": ch_beat,
                "first_cut_s": round(cuts[0] - t0, 2) if cuts else None,
                "first_motion_s": first_motion,
                "last_shot_s": round(float(lens[-1]), 2),
                "cuts_per_5s_window": pace,
                "avg_motion": round(float(np.mean([s.get('motion', 0) for s in shots])), 1),
                "avg_brightness": round(float(np.mean([s.get('brightness', 0) for s in shots])), 0),
                "avg_saturation": round(float(np.mean([s.get('saturation', 0) for s in shots])), 0),
                "bpm": audio["bpm"] if audio else None,
                **(on_beat or {}),
            }})
        shots_sheet(src, shots, dur, audio and {**audio, "beats": [b - t0 for b in audio["beats"]]}, os.path.join(out, "shots.jpg"))
        frames_sheet(src, v["duration"] or dur, a.sheet, os.path.join(out, "frames.jpg"))

    json.dump(rep, open(os.path.join(out, "analysis.json"), "w", encoding="utf-8"), indent=1)
    summary = {"out": out, **rep.get("metrics", {})}
    if rep.get("video"):
        summary["video"] = rep["video"]
    if rep.get("audio"):
        summary["audio"] = {k: rep["audio"][k] for k in ("seconds", "bpm", "bpm_alternatives", "beat_clarity", "rms_db_overall", "peak_db")}
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    if a.style:
        print(f"style check: {a.style}")
        print("\n".join(check_style(a.style, rep)))


if __name__ == "__main__":
    main()

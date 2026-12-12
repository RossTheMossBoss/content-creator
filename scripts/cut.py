"""cut.py: edit real footage (the user's clips and photos) from one JSON edit list, rendered by EffectCraft.

    python -I cut.py edit.json [--frames-only] [--style STYLE]

The JSON (all times in seconds; paths absolute or relative to the JSON file):
{
  "name": "summer-recap",                 output names: <name>.jsx/.ecproj/.mp4 + <name>_frames.jpg, next to the JSON
  "size": [1080, 1920], "fps": 30, "bg": "#000000",
  "brand": "my-brand",                    optional: font, axes and colours from the brand profile in the user's memory
  "font": "C:/Windows/Fonts/arialbd.ttf" (default: a bold system font), "axes": null, "text_color": "#FFFFFF", "stroke_color": "#000000",
  "music": {"src": "song.wav", "from": 0, "db": 0, "fade_out": 1.0, "bpm": "auto" | 110, "first_beat": null},
  "clips": [                              played one after another, in order
    {"src": "a.mp4", "from": 3.2, "dur": 1.6,       or "beats": 2 (needs music: snaps to the detected beat grid)
     "speed": 1, "fit": "cover" | "contain", "fx": 0.5, "fy": 0.5,           focus point kept when cropping
     "audio_db": null,                    null = mute the clip; a number keeps its own sound at that gain
     "move": "push-in" | "pull-out" | "pan-left" | "pan-right" | "drift-up" | "none", "move_amt": 8,
     "in": "cut" | "flash" | "whip-left" | "whip-right" | "zoom" | "dissolve" | "dip" | "iris" | "wipe",
     "punch": "beats" | [0.4, 1.2]        scale hits on every beat inside the clip, or at these clip-relative times
    }
  ],
  "texts": [{"text": "Nobody reads the label.", "at": 0.3, "dur": 2.5, "kind": "caption" | "title" | "sfx" | "label",
             "y": 330, "size": 84, "color": null, "stroke": 6, "emphasis": ["label"], "by_word": true,
             "anim": "spring" | "fade" | "slide"}],
  "images": [{"src": "logo.png", "at": 9.0, "dur": 3, "x": 540, "y": 900, "width": 600,
              "anim": "spring" | "fade" | "wipe" | "none", "sticker": false, "bob": false}],
  "sfx": [{"src": "whoosh.wav", "at": 1.2, "peak": 0.3, "dur": 1.0, "db": 0}],    peak = where it is loudest in the file
  "frames": [0.2, 1.5]                    preview times (default: middle of every clip + every text)
}
It writes the EffectCraft script (editkit inlined), renders preview frames into one contact sheet, then the MP4
(unless --frames-only). Look at <name>_frames.jpg before sending anything. --style NAME runs analyze.py on the
result and checks it against the style card NAME.
"""
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adkit, analyze, apps, memory

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def P(base, p):
    p = p if os.path.isabs(p) else os.path.join(base, p)
    return os.path.abspath(p).replace("\\", "/")


def js(v):
    return json.dumps(v)


# Edit-list fields that end up in the generated EffectCraft script. They must be plain numbers, so an edit list from
# someone else can't smuggle code into it.
NUMERIC = {"from", "dur", "beats", "speed", "fx", "fy", "audio_db", "move_amt", "at", "x", "y", "size", "stroke", "width",
           "border", "peak", "db", "fade_out", "first_beat", "fps", "tail"}


def check_numbers(v, where="edit list"):
    if isinstance(v, dict):
        for k, x in v.items():
            if k in NUMERIC and x is not None:
                for n in (x if k == "size" and isinstance(x, list) else [x]):
                    if isinstance(n, bool) or not isinstance(n, (int, float)) or not math.isfinite(n):
                        sys.exit(f"{where}: \"{k}\" must be a number, not {x!r}")
            check_numbers(x, f"{where} > {k}")
    elif isinstance(v, list):
        for i, x in enumerate(v):
            check_numbers(x, f"{where}[{i}]")


def media_info(path):
    if os.path.splitext(path)[1].lower() in IMG_EXT:
        return {"image": True, "duration": 1e9}
    import cv2
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0
    cap.release()
    return {"image": False, "duration": n / fps if n else 0}


def main():
    spec_path = os.path.abspath(sys.argv[1])
    base = os.path.dirname(spec_path)
    S = json.load(open(spec_path, encoding="utf-8"))
    check_numbers(S)
    name = S.get("name") or os.path.splitext(os.path.basename(spec_path))[0]
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", str(name)).strip(". -") or "edit"     # a file name, never a path
    W, H = S.get("size", [1080, 1920]); FPS = S.get("fps", 30)
    EC = apps.find("effectcraft")
    brand = {}
    if S.get("brand"):
        bp = memory.card("brands", S["brand"])
        if not bp:
            sys.exit(f"brand profile '{S['brand']}' not found: create it with memory.py brand {S['brand']}")
        brand = analyze.read_meta(bp)
    font = S.get("font") or brand.get("font") or apps.default_font()
    axes = S.get("axes", brand.get("axes"))
    tcol = S.get("text_color") or brand.get("text_color") or "#FFFFFF"
    scol = S.get("stroke_color") or brand.get("stroke_color") or "#000000"
    accent = brand.get("accent") or "#E2B43C"
    kit = adkit.Kit(base, font=P(base, font), axes=axes)

    # ---- music and beat grid
    music = S.get("music")
    beats = []
    if music:
        music["src"] = P(base, music["src"])
        if any("beats" in c for c in S["clips"]) or music.get("bpm") == "auto":
            au = analyze.analyze_audio(music["src"], music.get("from", 0))
            beats = [b - music.get("from", 0) for b in au["beats"]] if au else []
            if isinstance(music.get("bpm"), (int, float)) and au:
                per = 60 / music["bpm"]; b0 = music.get("first_beat", beats[0] if beats else 0)
                beats = [b0 + i * per for i in range(int(au["seconds"] / per) + 2)]
            print(f"music: {au and au['bpm']} bpm, {len(beats)} beats")

    # ---- timeline
    t = 0.0; bi = 0; timeline = []
    for c in S["clips"]:
        c["src"] = P(base, c["src"])
        info = media_info(c["src"])
        if "beats" in c:
            while bi < len(beats) and beats[bi] < t - 0.05:
                bi += 1
            end_i = min(len(beats) - 1, bi + int(c["beats"]))
            dur = (beats[end_i] - t) if end_i > bi else c["beats"] * 0.5
            bi = end_i
        else:
            dur = float(c["dur"])
        frm = float(c.get("from", 0)); speed = float(c.get("speed", 1))
        if not info["image"] and frm + dur * speed > info["duration"] + 0.01:
            print(f"WARNING: {os.path.basename(c['src'])} is {info['duration']:.2f}s; from {frm} + {dur * speed:.2f}s runs past the end")
        timeline.append({**c, "at": t, "dur": dur, "image": info["image"]})
        t += dur
    total = t
    if S.get("tail"):
        total += S["tail"]

    L = [open(os.path.join(HERE, "editkit.jsx"), encoding="utf-8").read(),
         f'var comp = EK.init(app.project.items.addComp("Main", {W}, {H}, 1, {total:.4f}, {FPS}));',
         f'var bg = EK.solid({js(S.get("bg", "#000000"))}, "bg");', "var C = [];"]
    for i, c in enumerate(timeline):
        at, dur = c["at"], c["dur"]
        tin = c.get("in", "cut")
        extra = 0.3 if (i + 1 < len(timeline) and timeline[i + 1].get("in") in ("dissolve",)) else 0
        o = {"speed": c.get("speed", 1), "fit": c.get("fit", "cover"), "fx": c.get("fx", 0.5), "fy": c.get("fy", 0.5),
             "audioDb": c.get("audio_db"), "name": "clip"}
        if c["image"]:
            L.append(f'var c{i} = EK.place({js(c["src"])}, {W / 2}, {H / 2}, 100, {at:.4f}, {at + dur + extra:.4f}, "photo");'
                     f' (function(l){{ var s = Math.{"min" if o["fit"] == "contain" else "max"}({W}/l.source.width, {H}/l.source.height)*100; EK.tr(l,"Scale").setValue([s,s]); }})(c{i});')
        else:
            L.append(f'var c{i} = EK.clip({js(c["src"])}, {at:.4f}, {float(c.get("from", 0)):.4f}, {dur + extra:.4f}, {js(o)});')
        L.append(f"C.push(c{i});")
        mv, amt = c.get("move", "push-in" if c["image"] else "none"), float(c.get("move_amt", 8))
        k = amt / 100
        moves = {"push-in": (1, 1 + k, 0, 0), "pull-out": (1 + k, 1, 0, 0), "pan-left": (1 + k, 1 + k, -W * k, 0),
                 "pan-right": (1 + k, 1 + k, W * k, 0), "drift-up": (1 + k, 1 + k, 0, -H * k)}
        if mv in moves:
            s0, s1, dx, dy = moves[mv]
            L.append(f"EK.kenburns(c{i}, {at:.4f}, {at + dur:.4f}, {s0}, {s1}, {dx:.1f}, {dy:.1f});")
        if i > 0:
            prev = f"c{i - 1}"
            if tin == "flash":
                L.append(f'EK.flash({at:.4f}, "#FFFFFF", 0.16, 85);')
            elif tin in ("whip-left", "whip-right"):
                d = -1 if tin == "whip-left" else 1
                L.append(f"EK.whip(c{i}, {at:.4f}, {d * W}, 0.22); EK.slideOut({prev}, {at - 0.2:.4f}, {-d * W}, 0, 0.2);")
            elif tin == "zoom":
                L.append(f"EK.zoomCut({prev}, c{i}, {at:.4f}, 0.22);")
            elif tin == "dissolve":
                L.append(f"EK.fadeIn(c{i}, {at:.4f}, 0.3);")
            elif tin == "dip":
                L.append(f'(function(){{ var d = EK.solid("#000000", "dip", {at - 0.2:.4f}, {at + 0.2:.4f}); var o = EK.tr(d,"Opacity"); o.setValueAtTime({at - 0.2:.4f},0); o.setValueAtTime({at:.4f},100); o.setValueAtTime({at + 0.2:.4f},0); }})();')
            elif tin == "iris":
                L.append(f'EK.iris({W / 2}, {H / 2}, {at:.4f}, "#000000", 0.4, 0.08);')
            elif tin == "wipe":
                L.append(f"EK.panelWipe({at:.4f}, {js(accent)}, 1, 0.4);")
        p = c.get("punch")
        hits = []
        if p == "beats" and beats:
            hits = [b for b in beats if at + 0.05 < b < at + dur - 0.05]
        elif isinstance(p, list):
            hits = [at + x for x in p]
        for h in hits:
            L.append(f"EK.punch(c{i}, {h:.4f}, 0.04);")

    # ---- texts and images (on top of the footage)
    stagger = (60 / 110 / 2)
    if beats and len(beats) > 2:
        stagger = (beats[1] - beats[0]) / 2
    for j, tx in enumerate(S.get("texts", [])):
        at, dur = float(tx["at"]), float(tx.get("dur", 2.0))
        kind = tx.get("kind", "caption"); size = tx.get("size", {"caption": 84, "title": 120, "sfx": 150, "label": 54}[kind])
        col = tx.get("color") or tcol; st = tx.get("stroke", 6 if kind != "sfx" else 0)
        y = tx.get("y", int(H * 0.17)); x = tx.get("x", W / 2)
        anim = tx.get("anim", "spring")
        if kind == "sfx":
            g = kit.sfx_word(tx["text"], size, fill=tx.get("color") or accent)
            items = [{"path": g["path"], "x": x, "y": y}]
        elif kind == "caption" and tx.get("by_word", True):
            items = kit.caption(tx["text"], size, cx=x, y=y, max_w=W * 0.86, color=col, stroke=st, stroke_color=scol,
                                emphasis={e.lower() for e in tx.get("emphasis", [])}, emphasis_color=accent)
        else:
            g = kit.text(tx["text"], size, color=col, stroke=st, stroke_color=scol)
            items = [{"path": g["path"], "x": x, "y": y + g["h"] / 2}]
        for k_, it in enumerate(items):
            ti = at + (k_ * stagger if len(items) > 1 else 0)
            v = f"t{j}_{k_}"
            L.append(f'var {v} = EK.place({js(it["path"])}, {it["x"]:.1f}, {it["y"]:.1f}, 100, {at:.4f}, {at + dur:.4f}, "text");')
            if anim == "spring":
                L.append(f"EK.spring({v}, {ti:.4f}, 20, 10);" + (f" EK.wobble({v}, {ti:.4f}, 0.5, 6);" if kind == "sfx" else ""))
            elif anim == "slide":
                L.append(f"EK.slideIn({v}, {ti:.4f}, 0, 60, 0.4); EK.fadeIn({v}, {ti:.4f}, 0.2);")
            else:
                L.append(f"EK.fadeIn({v}, {ti:.4f}, 0.25);")
            L.append(f"EK.fadeOut({v}, {at + dur - 0.15:.4f}, 0.15);")
    for j, im in enumerate(S.get("images", [])):
        src = P(base, im["src"])
        if im.get("sticker"):
            src = kit.sticker(src, border=int(im.get("border", 30)))["path"]
        at, dur = float(im["at"]), float(im.get("dur", 2))
        v = f"i{j}"
        L.append(f'var {v} = EK.place({js(src)}, {im.get("x", W / 2)}, {im.get("y", H / 2)}, 100, {at:.4f}, {at + dur:.4f}, "image");')
        if im.get("width"):
            L.append(f"EK.fitWidth({v}, {im['width']});")
        a = im.get("anim", "spring")
        L.append({"spring": f"EK.spring({v}, {at:.4f}, 16, 8);", "fade": f"EK.fadeIn({v}, {at:.4f}, 0.3);",
                  "wipe": f"EK.wipeReveal({v}, {at:.4f}, 0.5, 90);", "none": ""}[a])
        if im.get("bob"):
            L.append(f"EK.bob({v}, 8, 1.6);")

    # ---- sound
    L.append("function sfx(path, t, peak, len, db) { var l = comp.layers.add(EK.item(path)); l.name = EK.uid('sfx');"
             " l.startTime = t - peak; l.inPoint = Math.max(0, t - 0.05); l.outPoint = Math.min(comp.duration, t + len);"
             " if (db) l.property('Audio').property('Audio Levels').setValue([db, db]); return l; }")
    for s in S.get("sfx", []):
        L.append(f"sfx({js(P(base, s['src']))}, {float(s['at']):.4f}, {float(s.get('peak', 0)):.4f}, {float(s.get('dur', 1)):.4f}, {float(s.get('db', 0))});")
    if music:
        fo = float(music.get("fade_out", 1.0))
        L.append(f"var mu = comp.layers.add(EK.item({js(music['src'])})); mu.name = 'music'; mu.startTime = {-float(music.get('from', 0)):.4f};"
                 f" mu.inPoint = 0; mu.outPoint = {total:.4f}; var lv = mu.property('Audio').property('Audio Levels');"
                 f" lv.setValueAtTime({max(0, total - fo):.4f}, [{music.get('db', 0)}, {music.get('db', 0)}]); lv.setValueAtTime({total:.4f}, [-60, -60]); mu.moveToEnd();")
    L.append("bg.moveToEnd();")
    L.append('writeLn("built");')

    jsx = os.path.join(base, name + ".jsx"); proj = os.path.join(base, name + ".ecproj")
    open(jsx, "w", encoding="utf-8").write("\n".join(L))
    r = subprocess.run([EC, "script", jsx, "--empty", "--save-as", proj], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip()[-600:])
    if r.returncode:
        sys.exit(1)

    # ---- preview sheet
    times = S.get("frames") or sorted({round(c["at"] + c["dur"] / 2, 2) for c in timeline} |
                                      {round(float(tx["at"]) + 0.6, 2) for tx in S.get("texts", [])})
    times = [x for x in times if x < total]
    fdir = os.path.join(base, name + "_frames"); os.makedirs(fdir, exist_ok=True)
    from PIL import Image, ImageDraw
    ims = []
    for x in times:
        f = os.path.join(fdir, f"{x:06.2f}.png")
        subprocess.run([EC, "render-frame", "--project", proj, "--comp", "Main", "--time", str(x), "--out", f, "--max-side", "480"], capture_output=True)
        if os.path.exists(f):
            ims.append((x, Image.open(f).convert("RGB")))
    if ims:
        tw, th = ims[0][1].size; cols = min(8, len(ims)); rows = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (cols * (tw + 6), rows * (th + 22)), "white"); d = ImageDraw.Draw(sh)
        for k_, (x, im) in enumerate(ims):
            px, py = (k_ % cols) * (tw + 6), (k_ // cols) * (th + 22)
            sh.paste(im, (px, py)); d.text((px + 3, py + th + 4), f"{x:.2f}s", fill="black")
        sh.save(os.path.join(base, name + "_frames.jpg"), quality=85)
    print(f"timeline {total:.2f}s, {len(timeline)} clips; preview: {os.path.join(base, name + '_frames.jpg')}")
    if "--frames-only" in sys.argv:
        return
    mp4 = os.path.join(base, name + ".mp4")
    r = subprocess.run([EC, "render", "--project", proj, "--comp", "Main", "--out", mp4, "--format", "h264", "--audio", "on"],
                       capture_output=True, text=True)
    print("rendered " + mp4 if r.returncode == 0 else r.stderr[-600:])
    if r.returncode == 0:
        import imageio_ffmpeg
        e = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostats", "-i", mp4, "-vn", "-af", "ebur128=peak=true",
                            "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
        pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e); lu = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
        if pk and lu:
            print(f"sound: {lu[-1]} LUFS, peak {pk[-1]} dB")
            if float(pk[-1]) > -0.5:
                print(f"WARNING: the sound is too hot and can distort. Lower \"db\" of the music and sfx by about {float(pk[-1]) + 1.5:.0f} dB and render again.")
    if "--style" in sys.argv and r.returncode == 0:
        st = sys.argv[sys.argv.index("--style") + 1]
        subprocess.run([sys.executable, "-I", os.path.join(HERE, "analyze.py"), mp4, "--style", st])


if __name__ == "__main__":
    main()

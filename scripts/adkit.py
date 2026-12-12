"""adkit: Pillow-made graphics for EffectCraft videos (fonts EffectCraft lacks, captions, bubbles, stickers).

Import from a video generator script:
    import sys; sys.path.insert(0, r"<skill>/scripts")
    import adkit
    k = adkit.Kit(out_dir, font=r"C:\\...\\BrandFont-Variable.ttf", axes=[72, 600, 50, 0])
    title = k.text("Nobody reads the label.", 76)                 # -> {"path", "w", "h"}
    words = k.caption("Five colours. One small box.", 84, cx=540, y=420, max_w=900)  # per-word PNGs + positions
    bub   = k.bubble("heart")                               # thought bubble with an icon (sound-off emotion)
    pow_  = k.sfx_word("POP!", 120)                         # comic onomatopoeia with a thick outline
    star  = k.sparkle()                                     # 4-point star
Every function returns dicts with absolute PNG paths (forward slashes, ready for JSX) and pixel sizes.
"""
import math, os, re
from PIL import Image, ImageDraw, ImageFont

# Neutral defaults. Pass the brand's own colours (cut.py does this from the brand profile).
INK, PAPER, ACCENT = "#111111", "#FFFFFF", "#E2B43C"


def _rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "x"


class Kit:
    def __init__(self, out_dir, font, axes=None, sans=None):
        self.out = os.path.join(out_dir, "gfx"); os.makedirs(self.out, exist_ok=True)
        self.font_path, self.axes, self.sans = font, axes, sans or font
        self.n = 0

    # -- fonts --------------------------------------------------------------------------------------
    def font(self, size, axes=None, path=None):
        f = ImageFont.truetype(path or self.font_path, size)
        ax = axes if axes is not None else self.axes
        if ax:
            try:
                f.set_variation_by_axes(ax)
            except Exception:
                pass
        return f

    def _save(self, im, name):
        self.n += 1
        p = os.path.join(self.out, f"{self.n:03d}_{_slug(name)}.png")
        im.save(p)
        return {"path": p.replace("\\", "/"), "w": im.width, "h": im.height}

    # -- text ---------------------------------------------------------------------------------------
    def text(self, s, size, color=INK, axes=None, stroke=0, stroke_color=PAPER, path=None):
        """One line of text as a tight transparent PNG. stroke>0 adds an outline (readability on busy art)."""
        f = self.font(size, axes, path)
        l, t, r, b = f.getbbox(s, stroke_width=stroke)
        pad = int(size * 0.15) + stroke
        im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=_rgb(color) + (255,),
                                stroke_width=stroke, stroke_fill=_rgb(stroke_color) + (255,))
        return self._save(im, s)

    def caption(self, s, size, cx, y, max_w, color=INK, axes=None, line_gap=1.15, stroke=0, emphasis=None,
                emphasis_color=ACCENT, stroke_color=PAPER):
        """Word-by-word caption: one PNG per word plus its centre (x, y), wrapped to max_w, centred on cx, y = top of line 1.
        Pop the words in one at a time (EK.spring at each word's time) for a kinetic, sound-off friendly caption.
        emphasis: set of words (lower case, no punctuation) drawn in emphasis_color."""
        f = self.font(size, axes)
        space = f.getlength(" ")
        words = s.split()
        lines, cur, cur_w = [], [], 0.0
        for w in words:
            ww = f.getlength(w)
            if cur and cur_w + space + ww > max_w:
                lines.append(cur); cur, cur_w = [], 0.0
            cur_w = cur_w + (space if cur else 0) + ww; cur.append(w)
        if cur: lines.append(cur)
        asc, desc = f.getmetrics()
        lh = (asc + desc) * line_gap
        out = []
        for li, ln in enumerate(lines):
            total = sum(f.getlength(w) for w in ln) + space * (len(ln) - 1)
            x = cx - total / 2
            for w in ln:
                ww = f.getlength(w)
                key = re.sub(r"[^a-z0-9']", "", w.lower())
                col = emphasis_color if emphasis and key in emphasis else color
                d = self.text(w, size, col, axes, stroke, stroke_color)
                pad = int(size * 0.15) + stroke
                # text() pads by `pad` and crops to the glyph box: centre = left edge + glyph width / 2
                l0, t0, _, b0 = f.getbbox(w)          # keep the baseline: centre y from the glyph's own box
                d.update({"word": w, "x": round(x + l0 + (d["w"] - 2 * pad) / 2 - stroke, 1), "y": round(y + li * lh + (t0 + b0) / 2, 1)})
                out.append(d)
                x += ww + space
        return out

    def sfx_word(self, s, size, fill=ACCENT, outline=INK, tilt=-8, path=None, axes=(144, 900, 100, 1)):
        """Comic onomatopoeia (POP!, SIP., CRUNCH): heavy weight, thick outline, a little tilt."""
        f = self.font(size, list(axes) if axes else None, path)
        sw = max(6, size // 10)
        l, t, r, b = f.getbbox(s, stroke_width=sw)
        pad = sw * 2
        im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=_rgb(fill) + (255,), stroke_width=sw,
                                stroke_fill=_rgb(outline) + (255,))
        im = im.rotate(-tilt, resample=Image.BICUBIC, expand=True)
        return self._save(im, "sfx-" + s)

    # -- shapes -------------------------------------------------------------------------------------
    def sparkle(self, size=120, color=ACCENT, outline=INK):
        """4-point star for a highlight."""
        S = size * 4
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        c, R, r = S / 2, S * 0.46, S * 0.1
        pts = []
        for i in range(8):
            a = -math.pi / 2 + i * math.pi / 4
            rad = R if i % 2 == 0 else r
            pts.append((c + rad * math.cos(a), c + rad * math.sin(a)))
        d.polygon(pts, fill=_rgb(color) + (255,), outline=_rgb(outline) + (255,), width=max(4, S // 60))
        return self._save(im.resize((size, size), Image.LANCZOS), "sparkle")

    def bubble(self, icon="heart", size=260, fill="#FFFFFF", outline=INK, icon_color=None, tail="left"):
        """Thought bubble with an icon: heart | question | exclaim | note | sparkle | text:<word>.
        Emotion without words, readable with the sound off, in any language."""
        S = size * 3
        W, H = int(S * 1.25), int(S * 1.2)
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        lw = max(6, S // 40)
        box = (lw, lw, S - lw, int(S * 0.82))
        d.ellipse(box, fill=_rgb(fill) + (255,), outline=_rgb(outline) + (255,), width=lw)
        # tail: two small circles towards the speaker
        sx = S * 0.18 if tail == "left" else S * 0.82
        for (dx, dy, r) in ((0.0, 0.88, 0.07), (-0.07 if tail == "left" else 0.07, 1.02, 0.045)):
            cx, cy, rr = sx + dx * S, dy * S, r * S
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=_rgb(fill) + (255,), outline=_rgb(outline) + (255,), width=lw)
        cx, cy, R = S / 2, S * 0.41, S * 0.2
        col = _rgb(icon_color or {"heart": "#D9534F", "sparkle": ACCENT}.get(icon, INK)) + (255,)
        if icon == "heart":
            pts = []
            for i in range(200):
                tt = i / 200 * 2 * math.pi
                x = 16 * math.sin(tt) ** 3
                y = 13 * math.cos(tt) - 5 * math.cos(2 * tt) - 2 * math.cos(3 * tt) - math.cos(4 * tt)
                pts.append((cx + x * R / 16, cy - y * R / 16))
            d.polygon(pts, fill=col)
        elif icon == "sparkle":
            st = Image.open(self.sparkle(int(R * 2.2), ACCENT)["path"])
            im.alpha_composite(st, (int(cx - st.width / 2), int(cy - st.height / 2)))
        else:
            glyph = {"question": "?", "exclaim": "!", "note": "\u266a"}.get(icon, icon.split(":", 1)[-1])
            f = self.font(int(R * 1.9), [144, 800, 100, 0])
            l, t, r, b = f.getbbox(glyph)
            d.text((cx - (l + r) / 2, cy - (t + b) / 2), glyph, font=f, fill=col)
        return self._save(im.resize((int(W / 3), int(H / 3)), Image.LANCZOS), "bubble-" + icon)

    def sticker(self, src, border=18, color=PAPER, shadow=True):
        """Die-cut sticker outline around a transparent PNG (mascot, product), optional soft drop shadow."""
        from PIL import ImageFilter
        im = Image.open(src).convert("RGBA")
        pad = border * 3
        base = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        base.alpha_composite(im, (pad, pad))
        a = base.getchannel("A").point(lambda v: 255 if v > 20 else 0)
        grown = a.filter(ImageFilter.MaxFilter(border * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
        out = Image.new("RGBA", base.size, (0, 0, 0, 0))
        if shadow:
            sh = grown.filter(ImageFilter.GaussianBlur(border)).point(lambda v: int(v * 0.25))
            out.paste(Image.new("RGBA", base.size, _rgb(INK) + (255,)), (0, int(border * 0.6)), sh)
        out.paste(Image.new("RGBA", base.size, _rgb(color) + (255,)), (0, 0), grown)
        out.alpha_composite(base)
        return self._save(out, "sticker-" + os.path.basename(src))


def beats(bpm, n, start=0.0, every=1.0):
    """Times (s) of n beats: cut and pop on these. every=4 gives bar lines in 4/4."""
    b = 60.0 / bpm
    return [round(start + i * every * b, 4) for i in range(n)]

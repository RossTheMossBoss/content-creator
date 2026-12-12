"""Cut a product photo out of a plain white studio background (store mockups, packshots) -> RGBA PNG, cropped.
    python -I cutout.py in.jpg out.png [--thresh 14]
Flood fill from the border over near-white pixels (>= 240) only, so light garments (cream, white-ish) that do not
touch the border stay intact; 1 px erode + 1.2 px feather on the edge; the product pixels themselves are unaltered.
Tested on white-background product mockups, including a cream garment. Check light products at
the edge anyway: a garment the same white as the background, touching the border, would be cut into."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

def cutout(src_path, out_path, thresh=14):
    src = Image.open(src_path).convert("RGB"); w, h = src.size; tmp = src.copy()
    seeds = [(x, 0) for x in range(0, w, 50)] + [(x, h - 1) for x in range(0, w, 50)] + \
            [(0, y) for y in range(0, h, 50)] + [(w - 1, y) for y in range(0, h, 50)]
    for s in seeds:
        if min(tmp.getpixel(s)) >= 240:
            ImageDraw.floodfill(tmp, s, (255, 0, 255), thresh=thresh)
    r, g, b = tmp.split()
    bg = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v == 255 else 0), b.point(lambda v: 255 if v == 255 else 0)),
                             g.point(lambda v: 255 if v == 0 else 0))
    alpha = ImageChops.invert(bg).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = src.copy(); out.putalpha(alpha)
    out = out.crop(alpha.point(lambda v: 255 if v > 8 else 0).getbbox()); out.save(out_path)
    return out.size

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    t = int(a[a.index("--thresh") + 1]) if "--thresh" in a else 14
    print(cutout(a[0], a[1], t))

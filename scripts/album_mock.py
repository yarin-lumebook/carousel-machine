"""The product picture of an album carousel: the store's open album, with this carousel's own photos on its pages.

Yarin, 29 Dec 2026: "if you show the product, the product needs to be updated related to the context of the content itself".
Free and on this Mac: no new picture is generated. A product slide may name the three photos in "album_pages"
(left page, right top, right bottom); without it they are taken from the carousel's slides, cover first.
"""
from __future__ import annotations

import hashlib
import json

from PIL import Image, ImageDraw, ImageFilter, ImageOps

BASE = "store/album-hero-in-hands.png"
S = 1600   # the points below are measured on the base photo at this size
# (photo corners TL TR BR BL, the part of it that shows)
PAGES = [
    (((166, 244), (900, 326), (816, 1178), (84, 1074)),
     [(168, 273), (330, 277), (500, 297), (650, 318), (752, 337), (835, 362), (893, 391), (813, 1173), (86, 1072)]),
    (((988, 381), (1532, 460), (1503, 846), (944, 778)), None),
    (((941, 786), (1500, 846), (1463, 1283), (902, 1191)), None),
]
THUMB = [(38, 712), (82, 729), (108, 732), (122, 750), (125, 774), (113, 800), (96, 832), (84, 874), (60, 905), (38, 905)]   # stays over the page


def _coeffs(dst, src):
    """Perspective coefficients PIL needs: from a point on the output to a point on the photo."""
    import numpy as np
    a, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b += [u, v]
    return np.linalg.solve(np.array(a, float), np.array(b, float)).tolist()


def photo_refs(car):
    """The carousel's own photos in slide order: "pic:NAME" and the shared photos, not the product slide."""
    out = []
    for s in car["slides"]:
        if s.get("t") == "product":
            continue
        for v in [s.get("img"), *(s.get("imgs") or []), *((s.get(k) or {}).get("img") for k in ("a", "b"))]:
            if isinstance(v, str) and v.startswith(("pic:", "lib:photos/")) and v not in out:
                out.append(v)
    return out


def pages_of(car, slide):
    named = [n if ":" in n else f"pic:{n}" for n in slide.get("album_pages") or []]
    refs = named or photo_refs(car)
    if not refs:
        return []
    if not named and len(refs) > 3:
        refs = [refs[0], refs[len(refs) // 2], refs[-1]]
    return [refs[i % len(refs)] for i in range(3)]


def build(base_dir, files, out):
    """Draw the album with `files` (3 paths, or None for a picture not made yet) on its pages. Redrawn only on a change."""
    stamp = hashlib.sha1(json.dumps([[str(f), f.stat().st_mtime] if f else None for f in files] + [PAGES, THUMB]).encode()).hexdigest()
    mark = out.with_suffix(".stamp")
    if out.exists() and mark.exists() and mark.read_text() == stamp:
        return out
    base = Image.open(base_dir / BASE).convert("RGB").resize((S, S), Image.LANCZOS)
    art = base.copy()
    for (quad, shape), f in zip(PAGES, files):
        w = round((quad[1][0] - quad[0][0] + quad[2][0] - quad[3][0]) / 2)
        h = round((quad[3][1] - quad[0][1] + quad[2][1] - quad[1][1]) / 2)
        photo = ImageOps.fit(Image.open(f).convert("RGB"), (w, h), Image.LANCZOS, centering=(.5, .3)) if f else Image.new("RGB", (w, h), "#C9CED6")
        warped = photo.transform((S, S), Image.PERSPECTIVE, _coeffs(quad, ((0, 0), (w, 0), (w, h), (0, h))), Image.BICUBIC)
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).polygon(shape or list(quad), fill=255)
        art.paste(warped, (0, 0), mask.filter(ImageFilter.GaussianBlur(.8)))
    # the pages bend into the spine: a soft shade there
    shade = Image.new("L", (S, S), 0)
    ImageDraw.Draw(shade).line([(912, 360), (822, 1215)], fill=80, width=60)
    art = Image.composite(Image.new("RGB", (S, S), "#3a3128"), art, shade.filter(ImageFilter.GaussianBlur(34)))
    hand = Image.new("L", (S, S), 0)
    ImageDraw.Draw(hand).polygon(THUMB, fill=255)
    art.paste(base, (0, 0), hand.filter(ImageFilter.GaussianBlur(1.6)))
    out.parent.mkdir(parents=True, exist_ok=True)
    art.save(out, quality=93)
    mark.write_text(stamp)
    return out

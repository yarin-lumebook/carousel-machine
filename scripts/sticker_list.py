#!/usr/bin/env python3
"""The Sticker List carousels in Carousel Machine (docs/carousel-format-sticker-list.md).

Yarin, 11 Dec 2026: "i want the carousel machine to contain 3 carousel variations for every other day (monday, wedensday
and frinday) starting from the 14.12.26, let me choose, and produce and schedule exactly like the other behave, also i
want it in the same screen of the regular carousels".

Three options (a, b, c) on every Monday, Wednesday and Friday from 14 / 12 / 2026, between the child-voice days (Sun, Tue,
Thu). They show among the regular carousels of the month's batch, on their own days (studio.state). Grading, the produce
switch, the picks panel, production and the Postiz box work as for every carousel.

Everything lives in sticker-list/2026-12/ (README there):
  plan.json                the days and their posting time (the content calendar's kid time of that weekday)
  carousels/DATE-OPT.json  one carousel: the copy and a sticker brief per picture
  slides/DATE-OPT/         the draft slides (dashed placeholders where a sticker is not made yet)
  runs/DATE-OPT/           a production: generated-assets/ (the made stickers), stickers/ (lifted onto transparent),
                           final/ (NN.png and NN.mp4 per slide, caption, ZIP), facebook/facebook.txt, postiz.json
  versions/DATE-OPT/       the carousel file before every saved edit

Pictures (Yarin, 11 Dec 2026: "use chatgpt in chrome for it"): every carousel has its own sticker sheet of 12 objects made
in ChatGPT through Claude in Chrome, a new chat per sheet, words only (chatgpt_prompt). The sheet's cells become the hero,
the number object (in place of the glitter star), the why-now object, one object per item and small topic accents (in
place of the sparkles). The paper, the tape and the four share icons stay the POC's kit
(media/projects/2026-12-11-yuvi-style-carousel-poc/src/chatgpt/parts), used where they are. ChatGPT costs nothing per
picture, so there is no budget step: pressing produce queues the carousel, it waits in "מחכה למדבקות" until a Claude
session makes the sheet (`sticker_list.py prompt KEY`, then `sticker_list.py import KEY SHEET.png`), and pressing produce
again records the slides.

  python3 scripts/sticker_list.py status
  python3 scripts/sticker_list.py lint [KEY ...]
  python3 scripts/sticker_list.py render [KEY ...]      the draft slides (stills, free)
  python3 scripts/sticker_list.py prompt KEY            the ChatGPT prompt of its sheet
  python3 scripts/sticker_list.py import KEY SHEET.png  cut a downloaded sheet into the stickers
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import carousel_lib as lib  # noqa: E402

ID = "sticker-2026-12"
HOME = lib.PIPELINE / "sticker-list" / "2026-12"
PLAN = HOME / "plan.json"
CARS = HOME / "carousels"
SLIDES = HOME / "slides"
RUNS = HOME / "runs"
VERSIONS = HOME / "versions"
KIT = lib.PIPELINE / "assets" / "sticker-kit"   # paper pieces (parts/paper-0N.png), the share icons (parts/save-0N.png), bg-mat, bg-paper
RECORDER = HERE / "sticker_record.mjs"
LIFT = HERE / "lift_sticker.swift"
FORMAT = "sticker_list"

KEY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[abc]$")
OPTION_HE = {"a": "אפשרות א", "b": "אפשרות ב", "c": "אפשרות ג"}
WEEKDAYS_HE = ("שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון")
TYPE_HE = "קרוסלת מדבקות"
ABOUT_HE = ("רשימה ממוספרת עם מדבקות תלת ממד על נייר קרוע, כל שקופית זזה בלופ של 4 שניות. הבטחה אחת בשער, פריט אחד בכל שקופית, "
            "ובקשה אחת בסוף: לשלוח להורה אחר.")
MOTIONS = ("rise", "breathe", "twinkle", "sparkle", "pop", "glow", "wobble", "tilt", "beat", "hop", "sway", "float", "fly", "bounce", "spin")
MIN_ITEMS, MAX_ITEMS = 4, 7          # cover + why now + items + share <= 10 (Postiz sends at most 10)
ITEM_LINE_MAX = 34                    # characters: 2 lines at 100 px, 3 at 84 px (the format's rule)
INTRO_ROW_MAX = 26
LABEL_MAX_WORDS = 3
SHARE_ICONS = ("שמרו", "שתפו", "הגיבו", "עשו לייק")
FB_LINK = "https://lumebook.com/IL/he?utm_source=facebook&utm_medium=post"   # campaign and day are added at sending (links.tag_text)
TEXT_PATHS = re.compile(r"^(title|caption|fb_text|cover\.line1|cover\.line2|intro\.title|intro\.body|intro\.rows\.[0-2]|share\.title|share\.sub|"
                        r"items\.\d+\.(line|label|body))$")


# ---------------------------------------------------------------- files

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def plan():
    return read(PLAN) if PLAN.exists() else {"days": []}


def keys():
    return sorted(p.stem for p in CARS.glob("*.json") if KEY_RE.match(p.stem)) if CARS.exists() else []


def car_path(key):
    return CARS / f"{key}.json"


def load(key):
    return read(car_path(key))


def day_of(date):
    return next((d for d in plan().get("days", []) if d["date"] == date), None)


def weekday_he(date):
    import datetime as dt
    return WEEKDAYS_HE[dt.date.fromisoformat(date).weekday()]


def post_time(date):
    d = day_of(date)
    return (d or {}).get("time") or "18:30"


# ---------------------------------------------------------------- the stickers (ChatGPT in Chrome)

# Yarin, 11 Dec 2026: "i want new stickers created for every carousel based on the topic, use chatgpt in chrome for it
# except for the paper, tape and last slide interaction icons, they can stay consistent; stars should be changed to other
# objects based on the topic of the carousel". So every carousel has one sticker sheet of 12 objects, made in ChatGPT
# (Claude in Chrome, Yarin signed in, a new chat per sheet, words only, no picture attached), in this fixed order on a
# 4 x 3 grid: the hero, the number object (where the numbers sit, in place of the glitter star), the why-now object, one
# object per item, then small topic accents (in place of the sparkles and small stars) to fill the 12 cells.
SHEET_COLS, SHEET_ROWS = 4, 3
SHEET_CELLS = SHEET_COLS * SHEET_ROWS
SHEET_STYLE = ("3D animated feature film style puffy stickers, soft rounded chunky shapes, warm cinematic lighting, rich tactile textures "
               "you can almost touch (felt, glitter, soft plastic, fabric, clay), saturated but soft colours, high detail, cute and friendly, "
               "never photo realistic. Every object complete and separate, with plenty of empty space around it, nothing cropped, "
               "nothing overlapping, no shadows on the background. Transparent background PNG. No text, no letters, no numbers, no logos.")


def sheet_slots(car):
    """[(name, brief)] in sheet order: hero, number, intro, item-1 .. item-N, accent-1 .. (to 12 cells)."""
    out = [("hero", car["cover"].get("sticker") or {}), ("number", car.get("number_object") or {}),
           ("intro", car["intro"].get("sticker") or {})]
    out += [(f"item-{i}", it.get("sticker") or {}) for i, it in enumerate(car.get("items") or [], start=1)]
    accents = car.get("accents") or []
    out += [(f"accent-{i}", a) for i, a in enumerate(accents[: SHEET_CELLS - len(out)], start=1)]
    return out


def chatgpt_prompt(car):
    """The one prompt for this carousel's sheet, pasted into a new ChatGPT chat."""
    slots = sheet_slots(car)
    lines = [f"Create one landscape image (3:2): a sticker sheet of exactly {len(slots)} separate objects arranged in a neat grid of "
             f"{SHEET_COLS} columns and {SHEET_ROWS} rows, one object centred in each cell, read left to right, top row first:"]
    for i, (name, b) in enumerate(slots, start=1):
        lines.append(f"{i}. {b.get('prompt', '').strip()}")
    lines.append(SHEET_STYLE)
    return "\n".join(lines)


def stickers_dir(key):
    return RUNS / key / "stickers"


def stickers_ready(key, car=None):
    car = car or load(key)
    return all((stickers_dir(key) / f"{n}.png").exists() for n, _ in sheet_slots(car))


def _trim(im):
    box = im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
    return im.crop(box) if box else None


def _largest_blob(im):
    """Keep only the biggest object of a cell (a neighbour's edge that crept in is dropped)."""
    import numpy as np
    from scipy import ndimage
    from PIL import Image
    a = np.array(im)
    solid = a[:, :, 3] > 24
    grown = ndimage.binary_dilation(solid, iterations=5)
    lab, n = ndimage.label(grown)
    if not n:
        return None
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    keep = lab == (int(np.argmax(sizes)) + 1)
    a[~keep, 3] = 0
    return _trim(Image.fromarray(a))


def _objects_by_cell(sheet, min_px=2500):
    """{cell index: the whole object whose middle is in that cell} for a transparent sheet. Every separate shape on the
    sheet is found by its outline; small bits (a drop, a steam curl) go with the object they sit next to. A cell whose
    object is joined to a neighbour's (two objects touching) is left out, and the cell cut is used for it instead."""
    import numpy as np
    from scipy import ndimage
    from PIL import Image
    a = np.array(sheet)
    solid = a[:, :, 3] > 24
    lab, n = ndimage.label(ndimage.binary_dilation(solid, iterations=3))
    if not n:
        return {}
    # two objects that touch: shrink the shape until it falls apart, then give every pixel back to the nearest part
    cw0, ch0 = sheet.width / SHEET_COLS, sheet.height / SHEET_ROWS
    for k, box in enumerate(ndimage.find_objects(lab)):
        if box is None or ((box[1].stop - box[1].start) <= 1.5 * cw0 and (box[0].stop - box[0].start) <= 1.5 * ch0):
            continue
        shape = (lab == k + 1) & solid
        for it in range(4, 80, 4):
            core, m = ndimage.label(ndimage.binary_erosion(shape, iterations=it))
            parts = [j for j in range(1, m + 1) if (core == j).sum() > 400]
            if len(parts) >= 2:
                seeds = np.isin(core, parts) * core
                _, (iy, ix) = ndimage.distance_transform_edt(seeds == 0, return_indices=True)
                near = seeds[iy, ix]
                for j in parts[1:]:
                    n += 1
                    lab[shape & (near == j)] = n
                lab[(lab == k + 1) & ~shape] = 0
                break
    idx = range(1, n + 1)
    sizes = ndimage.sum(solid, lab, idx)
    cents = ndimage.center_of_mass(solid, lab, idx)
    cw, ch = sheet.width / SHEET_COLS, sheet.height / SHEET_ROWS
    cell_of = lambda cy, cx: min(int(cy // ch), SHEET_ROWS - 1) * SHEET_COLS + min(int(cx // cw), SHEET_COLS - 1)
    big = [k for k in range(n) if sizes[k] >= min_px]
    by_cell = {}
    for k in big:
        by_cell.setdefault(cell_of(*cents[k]), []).append(k)
    # a shape wider or taller than about one and a half cells is two objects joined: not used
    boxes = ndimage.find_objects(lab)
    joined = {k for k in big if (boxes[k][1].stop - boxes[k][1].start) > 1.5 * cw or (boxes[k][0].stop - boxes[k][0].start) > 1.5 * ch}
    out = {}
    for cell, ks in by_cell.items():
        main = max(ks, key=lambda k: sizes[k])
        if main in joined:
            continue
        keep = [main]
        my, mx = cents[main]
        for k in range(n):   # small bits within reach of the main shape belong to it
            if k != main and sizes[k] < min_px and cell_of(*cents[k]) == cell and \
                    abs(cents[k][0] - my) < ch * .6 and abs(cents[k][1] - mx) < cw * .6:
                keep.append(k)
        b = a.copy()
        b[~np.isin(lab, [k + 1 for k in keep]), 3] = 0
        out[cell] = _trim(Image.fromarray(b))
    return out


def lift(src, dst):
    """A picture on a plain background -> its one object on transparent: Apple Vision (lift_sticker.swift), else a key of
    the plain background from the edges inwards."""
    from PIL import Image
    dst.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(["swift", str(LIFT), str(src), str(dst)], capture_output=True, text=True, timeout=180)
    if p.returncode != 0 or not dst.exists():
        import numpy as np
        from scipy import ndimage
        a = np.array(Image.open(src).convert("RGBA")).astype(int)
        corner = np.median(np.concatenate([a[:8, :8, :3].reshape(-1, 3), a[-8:, -8:, :3].reshape(-1, 3),
                                           a[:8, -8:, :3].reshape(-1, 3), a[-8:, :8, :3].reshape(-1, 3)]), axis=0)
        near = np.abs(a[:, :, :3] - corner).sum(axis=2) < 40
        lab, _ = ndimage.label(near)
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        a[np.isin(lab, list(edge)), 3] = 0
        Image.fromarray(a.astype("uint8")).save(dst)
    return dst


def import_sheet(key, sheet_path):
    """Cut a ChatGPT sheet into the carousel's stickers (runs/KEY/stickers/NAME.png), cell by cell in sheet order.
    A sheet without transparency is lifted with Apple Vision cell by cell. Writes stickers/index.jpg to check by eye.
    Returns the names written."""
    from PIL import Image
    car = load(key)
    slots = sheet_slots(car)
    out = stickers_dir(key)
    out.mkdir(parents=True, exist_ok=True)
    keep = RUNS / key / "chatgpt"
    keep.mkdir(parents=True, exist_ok=True)
    if Path(sheet_path).resolve().parent == keep.resolve():   # cutting again from the sheet already kept: no second copy
        src = Path(sheet_path)
    else:
        src = keep / f"sheet-{lib.now_local().strftime('%Y%m%d-%H%M%S')}{Path(sheet_path).suffix or '.png'}"
        shutil.copy2(sheet_path, src)
    sheet = Image.open(src).convert("RGBA")
    transparent = sheet.getchannel("A").getextrema()[0] < 200
    cw, ch = sheet.width / SHEET_COLS, sheet.height / SHEET_ROWS
    # ChatGPT does not keep every object inside its square (11 Dec 2026: 4 to 10 of 12 crossed a line in 7 of 8 sheets, and
    # cutting along the lines cut them): on a transparent sheet each object is taken whole by its outline, by where it sits
    whole = _objects_by_cell(sheet) if transparent else {}
    written = []
    for i, (name, _) in enumerate(slots):
        r, c = divmod(i, SHEET_COLS)
        cell = sheet.crop((round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch)))
        if not transparent:
            tmp = out / f"_{name}-cell.png"
            cell.convert("RGB").save(tmp)
            lift(tmp, tmp)
            cell = Image.open(tmp).convert("RGBA")
            tmp.unlink()
        part = whole.get(i) or _largest_blob(cell)
        if part is None:
            raise RuntimeError(f"cell {i + 1} ({name}) is empty: the sheet does not have {len(slots)} objects in a {SHEET_COLS} x {SHEET_ROWS} grid")
        part.save(out / f"{name}.png")
        written.append(name)
    # a strip to check that every sticker landed in the right place
    W = 200
    idx = Image.new("RGB", (W * SHEET_COLS, (W + 28) * SHEET_ROWS), (60, 60, 70))
    from PIL import ImageDraw
    d = ImageDraw.Draw(idx)
    for i, name in enumerate(written):
        t = Image.open(out / f"{name}.png").convert("RGBA")
        t.thumbnail((W - 10, W - 10))
        x, y = (i % SHEET_COLS) * W, (i // SHEET_COLS) * (W + 28)
        idx.paste(t, (x + 5, y + 5), t)
        d.text((x + 6, y + W + 6), name, fill="white")
    idx.save(out / "index.jpg", quality=85)
    return written


# ---------------------------------------------------------------- checks

def _issue(level, path, message, excerpt=""):
    return lib.Issue(level, path, message, excerpt=excerpt or None)


def texts_of(car):
    """[(path, text)] of every audience text on the slides."""
    out = [("cover.line1", car["cover"].get("line1", "")), ("cover.line2", car["cover"].get("line2", "")),
           ("intro.title", car["intro"].get("title", "")), ("intro.body", car["intro"].get("body", ""))]
    out += [(f"intro.rows.{i}", r) for i, r in enumerate(car["intro"].get("rows") or [])]
    for i, it in enumerate(car.get("items") or []):
        out += [(f"items.{i}.line", it.get("line", "")), (f"items.{i}.label", it.get("label", "")), (f"items.{i}.body", it.get("body", ""))]
    out += [("share.title", car["share"].get("title", "")), ("share.sub", car["share"].get("sub", ""))]
    return out


def _produced(key):
    """Already made into a post: its cover stays as it went out. Everything else needs kids on the first slide, whatever its date."""
    import producer
    return bool(key) and f"{ID}/{key}" in producer.load()["runs"]


def lint(car, key=None):
    """The format's rules (docs/carousel-format-sticker-list.md): the house Hebrew check on every text, no periods anywhere,
    the number equals the items, sizes that fit their paper, only the last slide asks, and the caption's shape."""
    issues = []
    items = car.get("items") or []
    if not MIN_ITEMS <= len(items) <= MAX_ITEMS:
        issues.append(_issue("ERROR", "items", f"{len(items)} items; {MIN_ITEMS} to {MAX_ITEMS} (10 slides at most in Postiz)"))
    if str(car["cover"].get("number", "")).strip() != str(len(items)):
        issues.append(_issue("ERROR", "cover.number", f"the cover says {car['cover'].get('number')} but there are {len(items)} items"))
    if (str(car.get("date") or key or "")[:10] >= lib.KIDS_COVER_SINCE or not _produced(key)) and not lib.names_kids(f'{car["cover"].get("line1", "")} {car["cover"].get("line2", "")}'):
        issues.append(_issue("ERROR", "cover.line1", lib.KIDS_COVER_MESSAGE))
    if len(car["intro"].get("rows") or []) != 3:
        issues.append(_issue("ERROR", "intro.rows", "the why-now slide has exactly 3 reasons"))
    for path, text in texts_of(car):
        for i in lib.audience_text_issues(path, text):
            if i.level == "ERROR" or "emoji" in i.message:
                issues.append(i)
        if "." in text:
            issues.append(_issue("ERROR", path, "no periods anywhere (Yarin, 11 Dec 2026)", text[:40]))
        if lib.EMOJI_RE.search(text):
            issues.append(_issue("ERROR", path, "no emoji on the slides"))
    for i, it in enumerate(items):
        line = it.get("line", "")
        if len(line) > ITEM_LINE_MAX:
            issues.append(_issue("ERROR", f"items.{i}.line", f"{len(line)} characters; at most {ITEM_LINE_MAX} so it fits 2 to 3 lines", line))
        if '"' in line or "״" in line:
            issues.append(_issue("ERROR", f"items.{i}.line", "write the line without quotes; the slide adds ״ ״ around it"))
        if len((it.get("body") or "").strip().split("\n")) != 2:
            issues.append(_issue("ERROR", f"items.{i}.body", "the body is exactly 2 lines"))
        if len(lib.words(it.get("label", ""))) > LABEL_MAX_WORDS:
            issues.append(_issue("ERROR", f"items.{i}.label", f"the yellow label is {LABEL_MAX_WORDS} words at most"))
        for ln in (it.get("body") or "").split("\n"):
            if len(ln) > 40:
                issues.append(_issue("WARN", f"items.{i}.body", f"a body line of {len(ln)} characters may not fit the card", ln))
    for i, r in enumerate(car["intro"].get("rows") or []):
        if len(r) > INTRO_ROW_MAX:
            issues.append(_issue("ERROR", f"intro.rows.{i}", f"{len(r)} characters; at most {INTRO_ROW_MAX} on one line", r))
    if len(car["cover"].get("line2", "")) > 22:
        issues.append(_issue("ERROR", "cover.line2", "the purple strip holds about 22 characters on one line"))
    if len(car["share"].get("sub", "")) > 34:
        issues.append(_issue("ERROR", "share.sub", "the yellow strip holds about 34 characters on one line"))
    # only the last slide asks (the format's copy rule): no save, follow, comment or shop line before it
    ask = re.compile(r"(?<![א-ת])(שמרו|תשמרו|שתפו|תשתפו|שלחו|תשלחו|עקבו|תעקבו|הגיבו|כתבו|תכתבו|לינק|קישור|בביו|בפרופיל)(?![א-ת])")
    for path, text in texts_of(car):
        if not path.startswith("share.") and ask.search(text):
            issues.append(_issue("ERROR", path, "only the last slide asks", ask.search(text).group(0)))
    if not re.search(r"(שלחו|תשלחו)", car["share"].get("title", "")):
        issues.append(_issue("ERROR", "share.title", "the last slide's headline asks to send it to a person (שלחו ...)"))
    for name, s in sheet_slots(car):
        if len((s.get("prompt") or "").strip()) < 30:
            issues.append(_issue("ERROR", f"sticker.{name}", "each sticker needs an English description of the object (30+ characters)"))
        if not s.get("what_he"):
            issues.append(_issue("ERROR", f"sticker.{name}", "each sticker needs what_he, a few Hebrew words"))
        if s.get("motion") and s["motion"] not in MOTIONS:
            issues.append(_issue("ERROR", f"sticker.{name}", f"motion must be one of {', '.join(MOTIONS)}"))
        if re.search(r"\b(child|kid|boy|girl|baby|person|people|face of a|star|stars|sparkle|sparkles)\b", s.get("prompt", ""), re.I):
            issues.append(_issue("WARN", f"sticker.{name}", "stickers are topic objects: no people, and no stars or sparkles (Yarin, 11 Dec 2026)"))
    if not (car.get("number_object") or {}).get("prompt"):
        issues.append(_issue("ERROR", "number_object", "the object the numbers sit on (in place of the star): what_he and prompt"))
    if len(sheet_slots(car)) != SHEET_CELLS:
        issues.append(_issue("ERROR", "accents", f"hero + number + why-now + items + accents must fill the {SHEET_CELLS} cells of the sheet"))
    cap = car.get("caption", "")
    for i in lib.audience_text_issues("caption", cap):
        if i.level == "ERROR":
            issues.append(i)
    if "." in cap:
        issues.append(_issue("ERROR", "caption", "no periods in the caption (numbered lines are 1 ..., not 1. ...)"))
    lines = [l for l in cap.split("\n") if l.strip()]
    if lines:
        if not lines[-1].lstrip().startswith("#"):
            issues.append(_issue("ERROR", "caption", "the hashtag line is the caption's last line"))
        if len(lib.EMOJI_RE.findall(cap)) != 2 or not lib.EMOJI_RE.search(lines[0]) or len(lines) < 2 or not lib.EMOJI_RE.search(lines[-2]):
            issues.append(_issue("ERROR", "caption", "one emoji on the first line and one on the last line before the hashtags"))
        for i, it in enumerate(items, start=1):
            if f"{i} {it.get('line', '').strip()}" not in cap:
                issues.append(_issue("ERROR", "caption", f"the caption lists every item as \"{i} <line>\"", it.get("line", "")))
    fb = car.get("fb_text", "")
    if fb:
        for i in lib.audience_text_issues("fb_text", fb):
            if i.level == "ERROR":
                issues.append(i)
        if "." in fb:
            issues.append(_issue("ERROR", "fb_text", "no periods"))
    if re.search(r"לומבוק", json.dumps(car, ensure_ascii=False)):
        issues.append(_issue("ERROR", "car", "the brand is לומיבוק"))
    return issues


def issue_dicts(issues):
    return [{"level": i.level, "path": str(i.path), "message": i.message, "excerpt": getattr(i, "excerpt", "") or ""} for i in issues]


# ---------------------------------------------------------------- drawing

def _file_url(p):
    return Path(p).resolve().as_uri()


def deck(key, car=None, stickers_dir=None):
    """What sticker_slides.html draws: the copy, the kit and this carousel's stickers (a missing one is a placeholder)."""
    car = car or load(key)
    sdir = Path(stickers_dir) if stickers_dir else RUNS / key / "stickers"
    st = dict(sheet_slots(car))
    acc = [n for n in st if n.startswith("accent-")]

    def one(name, brief):
        p = sdir / f"{name}.png"
        return {"src": _file_url(p) + f"?v={int(p.stat().st_mtime)}" if p.exists() else None,
                "what_he": brief.get("what_he", ""), "motion": brief.get("motion") or "float"}

    return {"kit": _file_url(KIT) + "/",
            "stickers": {"hero": one("hero", st["hero"]), "intro": one("intro", st["intro"]), "number": one("number", st["number"]),
                         "accents": [one(n, st[n]) for n in acc],
                         "items": [one(f"item-{i}", st[f"item-{i}"]) for i in range(1, len(car["items"]) + 1)]},
            "copy": {"cover": {"number": str(car["cover"]["number"]), "line1": car["cover"]["line1"], "line2": car["cover"]["line2"]},
                     "intro": {k: car["intro"][k] for k in ("title", "rows", "body")},
                     "items": [{k: it[k] for k in ("line", "label", "body")} for it in car["items"]],
                     "share": {"title": car["share"]["title"], "sub": car["share"]["sub"]}}}


def render(key, out_dir=None, video=False):
    """Draw the slides (out_dir/NN.png, and NN.mp4 with video) and a contact sheet; returns the problems found."""
    out = Path(out_dir) if out_dir else SLIDES / key
    out.mkdir(parents=True, exist_ok=True)
    for old in list(out.glob("[0-9][0-9].png")) + list(out.glob("[0-9][0-9].mp4")):
        old.unlink()
    d = deck(key)
    (out / "deck.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    p = subprocess.run(["node", str(RECORDER), str(out / "deck.json"), str(out)] + (["--video"] if video else []),
                       capture_output=True, text=True, timeout=1800 if video else 300)
    try:
        res = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        res = {"problems": [f"the slides were not drawn: {(p.stderr or p.stdout).strip()[-300:]}"]}
    problems = res.get("problems", [])
    contact_sheet(out)
    lib.write_json(out / "render-report.json", {"problems": problems, "at": lib.now_local().isoformat(timespec="seconds"), "video": video})
    return problems


def contact_sheet(out):
    from PIL import Image
    pngs = sorted(Path(out).glob("[0-9][0-9].png"))
    if not pngs:
        return
    w, h, cols = 270, 338, 5
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 12, rows * h + (rows + 1) * 12), (30, 30, 30))
    for i, p in enumerate(pngs):
        im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
        sheet.paste(im, (12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 12)))
    sheet.save(Path(out) / "contact-sheet.png")


# ---------------------------------------------------------------- Carousel Machine

def _url(path):
    return "/" + Path(path).resolve().relative_to(lib.PIPELINE.resolve()).as_posix()


def slide_rows(car):
    """The slides as the page lists them: number, role and the editable fields (path, Hebrew name, text)."""
    rows = [{"n": 1, "role": "שער", "fields": [["cover.line1", "המשפט על הכרטיס", car["cover"]["line1"]],
                                                ["cover.line2", "הפס הסגול", car["cover"]["line2"]]],
             "sticker": car["cover"].get("sticker", {}).get("what_he", "")},
            {"n": 2, "role": "למה עכשיו", "fields": [["intro.title", "כותרת", car["intro"]["title"]]]
             + [[f"intro.rows.{i}", f"סיבה {i + 1}", r] for i, r in enumerate(car["intro"]["rows"])]
             + [["intro.body", "שתי שורות למטה", car["intro"]["body"]]],
             "sticker": car["intro"].get("sticker", {}).get("what_he", "")}]
    for i, it in enumerate(car["items"]):
        rows.append({"n": i + 3, "role": f"פריט {i + 1}", "fields": [[f"items.{i}.line", "המשפט (בלי מירכאות)", it["line"]],
                                                                     [f"items.{i}.label", "התווית הצהובה", it["label"]],
                                                                     [f"items.{i}.body", "שתי שורות", it["body"]]],
                     "sticker": it.get("sticker", {}).get("what_he", "")})
    rows.append({"n": len(car["items"]) + 3, "role": "שליחה", "fields": [["share.title", "הכותרת", car["share"]["title"]],
                                                                       ["share.sub", "הפס הצהוב", car["share"]["sub"]]],
                 "sticker": car["cover"].get("sticker", {}).get("what_he", "")})
    return rows


def items():
    """Every sticker list carousel as a Carousel Machine item (kind "sticker"), in day order, a before b before c."""
    import caption_sync
    days = {d["date"]: d for d in plan().get("days", [])}
    out = []
    for key in keys():
        car = load(key)
        date = car["date"]
        n = len(car["items"]) + 3
        sdir = SLIDES / key
        images = [f"{_url(p)}?v={int(p.stat().st_mtime)}" for p in (sdir / f"{i:02d}.png" for i in range(1, n + 1)) if p.exists()]
        rep = sdir / "render-report.json"
        render_problems = read(rep).get("problems", []) if rep.exists() else ["עוד לא צוירו שקופיות"]
        issues = lint(caption_sync.with_repeats(f"{ID}/{key}", car, texts_of(car)), key)   # an edited item is no error: Produce puts it in the caption's list
        cover = lib.collapse(f'{car["cover"]["number"]} {car["cover"]["line1"]} {car["cover"]["line2"]}')
        out.append({
            "batch": ID, "key": f"{ID}/{key}", "kind": "sticker", "format": FORMAT, "id": key, "date": date, "option": car["option"],
            "option_he": OPTION_HE[car["option"]], "type_he": TYPE_HE, "topic_he": car.get("title", ""), "topic_id": car.get("topic_id", ""),
            "title": car.get("title", ""), "angle_he": car.get("angle_he", ""), "about_he": ABOUT_HE,
            "post_time": (days.get(date) or {}).get("time") or post_time(date), "weekday_he": weekday_he(date),
            "when_he": f'{weekday_he(date)} {(days.get(date) or {}).get("time") or post_time(date)}',
            "cover": cover, "headlines": [cover] + [lib.collapse(it["line"]) for it in car["items"]],
            "slides": [{"n": r["n"], "headline": " ".join(f[2] for f in r["fields"][:1])} for r in slide_rows(car)],
            "rows": slide_rows(car), "images": images, "caption": car.get("caption", ""), "fb_text": car.get("fb_text", ""),
            "stickers_ready": stickers_ready(key, car), "prompt": chatgpt_prompt(car), "lint": issue_dicts([i for i in issues if i.level in ("ERROR", "WARN")]),
            "render_problems": render_problems,
        })
    out.sort(key=lambda x: (x["date"], x["option"]))
    return out


def items_between(first, last):
    """The items whose day falls inside a batch's dates (studio.state puts them on the same screen)."""
    return [i for i in items() if first <= i["date"] <= last]


def item(key):
    """The item behind a production key "sticker-2026-12/DATE-OPT"."""
    k = str(key).split("/", 1)[-1]
    return next((i for i in items() if i["id"] == k), None)


def _get(car, path):
    cur = car
    for part in path.split("."):
        cur = cur[int(part)] if part.isdigit() else cur[part]
    return cur


def _set(car, path, value):
    parts = path.split(".")
    cur = car
    for part in parts[:-1]:
        cur = cur[int(part)] if part.isdigit() else cur[part]
    last = parts[-1]
    if last.isdigit():
        cur[int(last)] = value
    else:
        cur[last] = value


def apply_edits(car, edits):
    changes = []
    for e in edits:
        field, value = str(e.get("field", "")), str(e.get("value", "")).replace("\r", "").strip()
        if not TEXT_PATHS.match(field):
            raise ValueError(f"field {field} cannot be edited")
        if field.startswith("items.") and int(field.split(".")[1]) >= len(car["items"]):
            raise ValueError(f"no item {field}")
        if field.endswith(".line"):
            value = value.strip('"״')
        before = _get(car, field)
        if before != value:
            _set(car, field, value)
            changes.append({"field": field, "before": before, "after": value})
    return changes


def backup(key):
    """versions/KEY/vN.json: the carousel before a change."""
    vdir = VERSIONS / key
    vdir.mkdir(parents=True, exist_ok=True)
    k = 1
    while (vdir / f"v{k}.json").exists():
        k += 1
    shutil.copy2(car_path(key), vdir / f"v{k}.json")
    return f"versions/{key}/v{k}.json"


def save(key, edits, render_png=True):
    """Edits from Carousel Machine: back up, apply, log the voice edits, lint, draw the draft slides again."""
    path = car_path(key)
    car = read(path)
    try:
        changes = apply_edits(car, edits)
    except (ValueError, IndexError, KeyError) as exc:
        return {"error": str(exc)}
    if not changes:
        return {"changed": 0, "errors": [], "warnings": []}
    kept = backup(key)
    lib.write_json(path, car)
    import caption_sync   # Produce brings the caption in line with the edited slides (27 Dec 2026)
    caption_sync.note(f"{ID}/{key}", [(c["field"], c["before"]) for c in changes if c["field"] not in ("title", "caption", "fb_text")])
    records = [{"at": lib.now_local().isoformat(timespec="seconds"), "pack_date": car["date"], "direction": "sticker-list",
                "option": key, "field": c["field"], "slide": None, "role": "", "child_gender": None, "addressee": "parents",
                "kind": lib.edit_kind(c["before"], c["after"]), "before": c["before"], "after": c["after"]}
               for c in changes if c["field"] != "title"]
    try:
        lib.log_voice_edits(records)
    except Exception:  # noqa: BLE001 - the edit is saved; the voice log is a bonus
        pass
    issues = lint(caption_sync.with_repeats(f"{ID}/{key}", car, texts_of(car)), key)
    problems = render(key) if render_png else []
    return {"changed": len(changes), "valid": not any(i.level == "ERROR" for i in issues),
            "errors": [{"path": str(i.path), "message": i.message} for i in issues if i.level == "ERROR"],
            "warnings": [{"path": str(i.path), "message": i.message} for i in issues if i.level == "WARN"],
            "render_problems": problems, "backup": kept}


# ---------------------------------------------------------------- production

def fb_text(car):
    """Facebook's own text: the carousel's fb_text, or the caption without its hashtag line; the site link goes last."""
    t = (car.get("fb_text") or "").strip()
    if not t:
        lines = car.get("caption", "").strip().split("\n")
        if lines and lines[-1].lstrip().startswith("#"):
            lines = lines[:-1]
        t = "\n".join(lines).strip()
    return t


class NeedsStickers(Exception):
    """The carousel's ChatGPT sheet is not made yet (producer.py shows "מחכה למדבקות")."""


def produce(key, update, sh=None):
    """Make the carousel ready to post once its stickers are in (import_sheet): the slides as stills and 4 second MP4s,
    the texts and the ZIP, in runs/KEY. Without stickers it raises NeedsStickers (nothing is made or paid).
    update(**fields) writes productions.json. Returns the run folder."""
    car = load(key)
    errors = [i for i in lint(car, key) if i.level == "ERROR"]
    if errors:
        raise RuntimeError("לתקן קודם: " + "; ".join(f"{i.path}: {i.message}" for i in errors[:4]))
    run = RUNS / key
    run.mkdir(parents=True, exist_ok=True)
    (run / "chatgpt-prompt.txt").write_text(chatgpt_prompt(car) + "\n", encoding="utf-8")
    if not stickers_ready(key, car):
        raise NeedsStickers(key)
    final = run / "final"
    if final.exists():
        old = run / "versions" / lib.now_local().strftime("%Y%m%d-%H%M%S")
        old.mkdir(parents=True, exist_ok=True)
        shutil.move(str(final), str(old / "final"))
    final.mkdir(parents=True)
    update(status="composing", status_he="מקליט את השקופיות הזזות")
    d = deck(key, car)
    (final / "deck.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    p = subprocess.run(["node", str(RECORDER), str(final / "deck.json"), str(final), "--video"], capture_output=True, text=True, timeout=3600)
    try:
        problems = json.loads(p.stdout.strip().splitlines()[-1]).get("problems", [])
    except (ValueError, IndexError):
        raise RuntimeError("השקופיות לא הוקלטו:\n" + (p.stderr or p.stdout).strip()[-400:])
    (final / "deck.json").unlink()
    contact_sheet(final)
    (SLIDES / key).mkdir(parents=True, exist_ok=True)   # the drafts show the made stickers too (the stills)
    for png in list(final.glob("[0-9][0-9].png")) + [final / "contact-sheet.png"]:
        if png.exists():
            shutil.copy2(png, SLIDES / key / png.name)
    lib.write_json(SLIDES / key / "render-report.json", {"problems": problems, "at": lib.now_local().isoformat(timespec="seconds"), "video": False})
    update(status="exporting", status_he="כיתוב ו-ZIP")
    rows = slide_rows(car)
    slides = [{"number": r["n"], "headline": r["fields"][0][2], "body": " ".join(f[2] for f in r["fields"][1:]).replace("\n", " ")} for r in rows]
    caption = car["caption"].strip()
    option = {"id": key, "title": car.get("title", ""), "slides": slides, "caption": caption, "cta": car["share"]["title"].replace("\n", " "),
              "topic_id": car.get("topic_id", "")}
    lib.write_json(run / "approved.json", {"date": car["date"], "format": FORMAT, "sticker_batch": ID, "type": "sticker",
                                           "topic": car.get("topic_id", ""), "post_time": post_time(car["date"]),
                                           "option": option, "option_id": key, "frozen_at": lib.now_local().isoformat(timespec="seconds")})
    (final / "caption.txt").write_text(caption + "\n", encoding="utf-8")
    lib.write_json(final / "postiz-text.json", {"caption": caption})
    fb = run / "facebook"
    fb.mkdir(exist_ok=True)
    (fb / "facebook.txt").write_text(fb_text(car) + "\n\n" + FB_LINK + "\n", encoding="utf-8")
    (final / "alt-text.txt").write_text("\n".join(f'{s["number"]}: {lib.collapse(s["headline"] + " " + s["body"])}' for s in slides) + "\n", encoding="utf-8")
    src = [f"# Sticker List · {key} · {car.get('title', '')}", "", "## Pictures", ""]
    for n, b in sheet_slots(car):
        src.append(f"- {n}: {b.get('what_he', '')} · from this carousel's ChatGPT sheet (runs/{key}/chatgpt/)")
    src.append(f"- paper, tape, share icons: the sticker kit, {KIT.relative_to(lib.PIPELINE)}")
    (final / "sources.md").write_text("\n".join(src) + "\n", encoding="utf-8")
    zip_path = final / f"{key}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(final.glob("[0-9][0-9].mp4")) + sorted(final.glob("[0-9][0-9].png")):
            z.write(f, f"slides/{f.name}")
        for name in ("caption.txt", "alt-text.txt", "sources.md", "contact-sheet.png"):
            if (final / name).exists():
                z.write(final / name, name)
        z.write(fb / "facebook.txt", "facebook.txt")
    if problems:
        update(warning="בדיקת השקופיות: " + "; ".join(problems[:3]))
    return run


def is_sticker_run(run_dir):
    try:
        return (lib.read_json(Path(run_dir) / "approved.json") or {}).get("format") == FORMAT
    except Exception:  # noqa: BLE001
        return False


def final_videos(run_dir):
    """The slides Instagram gets for a sticker run: NN.mp4 for every slide of the frozen option, or [] when one is missing."""
    final = Path(run_dir) / "final"
    try:
        count = len(lib.read_json(Path(run_dir) / "approved.json")["option"]["slides"])
    except (KeyError, TypeError, ValueError, OSError):
        return []
    vids = [final / f"{i:02d}.mp4" for i in range(1, count + 1)]
    return vids if all(v.exists() for v in vids) else []


# ---------------------------------------------------------------- command line

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    for name in ("lint", "render"):
        p = sub.add_parser(name)
        p.add_argument("keys", nargs="*")
    p = sub.add_parser("prompt")
    p.add_argument("key")
    p = sub.add_parser("import")
    p.add_argument("key")
    p.add_argument("sheet")
    args = ap.parse_args()
    if args.cmd == "status":
        for key in keys():
            car = load(key)
            errs = [i for i in lint(car, key) if i.level == "ERROR"]
            print(f'{key}  {post_time(car["date"]):5}  {len(car["items"]) + 3} slides  {"drawn" if (SLIDES / key / "01.png").exists() else "not drawn"}  '
                  f'{len(errs)} errors  {"stickers in" if stickers_ready(key, car) else "no stickers"}  {car.get("title", "")}')
    elif args.cmd == "lint":
        bad = 0
        for key in args.keys or keys():
            issues = lint(load(key), key)
            for i in issues:
                print(f"{key} {i.level:5} {i.path}: {i.message}" + (f" «{i.excerpt}»" if getattr(i, "excerpt", "") else ""))
            bad += sum(1 for i in issues if i.level == "ERROR")
        print(f"{bad} errors")
        sys.exit(1 if bad else 0)
    elif args.cmd == "render":
        todo = args.keys or keys()
        for key in todo:
            problems = render(key)
            print(f"{key}" + (f"  {'; '.join(problems)}" if problems else "  ok"), flush=True)
    elif args.cmd == "prompt":
        print(chatgpt_prompt(load(args.key)))
    elif args.cmd == "import":
        names = import_sheet(args.key, args.sheet)
        print(f"{len(names)} stickers in {stickers_dir(args.key)} (check {stickers_dir(args.key) / 'index.jpg'})")
        problems = render(args.key)
        print("draft slides drawn" + (": " + "; ".join(problems) if problems else ""))

if __name__ == "__main__":
    main()

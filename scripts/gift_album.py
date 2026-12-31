#!/usr/bin/env python3
"""Gift books for adults and photo albums in Carousel Machine (gift-album/README.md).

Yarin, 25 Dec 2026: "i need the carousel machine to host all 3 options and give me as many different options for each day they
are supposed to be uploaded", "i like the text in the sticker ones, but prefer the diverse design and realistic pictures of
the 5 i told you about". So: no stickers here. Looks: printed photos, big photos, a photo in a phone, sample covers, story and
dictionary pages, then and now. The week (2 kids, 2 gift books, 1 album) is week_mix.py.

gift-album/
  carousels/ID.json    one carousel: product (gift or album), the slides with their words, what each picture shows, the caption
  pictures/ID/NAME.jpg the pictures made for it; pictures/library/ store photos, sample covers and earlier pictures
  sheets/NAME.json     which 4 pictures a ChatGPT sheet holds; sheets/NAME.png the sheet
  slides/ID/           the draft slides (a picture not made yet is a grey card that says what will be there)
  runs/ID/             a production: final/ (NN.png, caption, ZIP), facebook/facebook.txt, postiz.json
  versions/ID/         the carousel before every saved edit

Text first, like the kids' books (Yarin, 26 Dec 2026: "you made high fidelity examples unlike the kids books which first give me
the text and then spends the time and chatgpt tokens for production, fix that"). A new option is words only: the page shows it as
text cards, each with a line on what its picture will show. No picture is made before Yarin picks it: `sheets` plans pictures only
for the carousels he picked ("להפקה" or a production in "מחכה לתמונות מ-ChatGPT"). Pictures come from ChatGPT in Chrome, 4 to a
sheet, no cost, and their English prompts are written after the pick too.

  python3 scripts/gift_album.py status
  python3 scripts/gift_album.py lint [ID ...]
  python3 scripts/gift_album.py render [ID ...]
  python3 scripts/gift_album.py check [ID ...]                do the words fit the slides (drawn in a scratch folder, nothing kept)
  python3 scripts/gift_album.py sheets [ID ...]               plan the sheets of the picked carousels' missing pictures, print each prompt
  python3 scripts/gift_album.py import SHEET FILE.png         cut a downloaded sheet into its pictures
  python3 scripts/gift_album.py ideas                         one line per idea made so far, to read before writing new ones
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import album_mock  # noqa: E402
import carousel_lib as lib  # noqa: E402

ID = "gift-album"
HOME = Path(os.environ.get("CM_GIFT_ALBUM") or lib.PIPELINE / "gift-album")
CARS, PICS, SHEETS, SLIDES, RUNS, VERSIONS = (HOME / n for n in ("carousels", "pictures", "sheets", "slides", "runs", "versions"))
TEMPLATE, DRAW = HERE / "gift_album_slides.html", HERE / "gift_album_draw.mjs"
KIT = lib.PIPELINE / "assets" / "sticker-kit"   # only its tape and paper plane pictures
FORMAT = "gift_album"
KEY_RE = re.compile(r"^\d{1,3}-[a-z0-9-]+$")
PRODUCT_HE = {"gift": "ספר מתנה", "album": "אלבום תמונות"}
LANDING = {"gift": "gift-books", "album": "albums"}
MAX_SLIDES = 10   # Postiz
ROLE_HE = {"coverPrints": "שער", "photo": "שער", "coverBooks": "שער", "coverSplit": "שער", "art": "שער", "product": "המוצר", "share": "שליחה",
           "shareBooks": "שליחה", "page": "עמוד בספר", "split": "זה מול זה", "book": "כריכה לדוגמה", "spread": "האלבום"}
FIELD_HE = {"head": "כותרת", "pill": "הפס הקטן", "chiptext": "הפס הקטן", "label": "התווית הצהובה", "line": "השורות למטה", "text": "הטקסט", "num": "המספר", "running": "שם הספר למעלה"}
FIELD_RE = re.compile(r"^(title|caption|fb_text|slides\.\d+\.(head|pill|chiptext|label|line|text|num|running)|slides\.\d+\.[ab]\.(who|text)|slides\.\d+\.talk\.\d+\.1)$")
STYLE = ("They look like real photographs, natural light, realistic, warm, slightly imperfect candid framing, natural skin, nobody posing unless described. "
         "Each photograph fills its cell to the edges, the main subject near the middle. Ordinary modern Israeli homes, streets and people (made up people, not celebrities), "
         "everyone fully dressed in everyday clothes. No text, no letters, no numbers, no logos, no flags, no weapons, no religious items, no illustration.")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def keys():
    return sorted((p.stem for p in CARS.glob("*.json") if KEY_RE.match(p.stem)), key=lambda k: int(k.split("-")[0])) if CARS.exists() else []


def car_path(key):
    return CARS / f"{key}.json"


def load(key):
    return read(car_path(key))


# ---------------------------------------------------------------- pictures

def picture_path(key, name):
    return PICS / key / f"{name}.jpg"


def missing_pictures(key, car=None):
    return [n for n in ((car or load(key)).get("pictures") or {}) if not picture_path(key, n).exists()]


def _placeholder(what):
    """A grey card in place of a picture that is not made yet, with what will be in it."""
    ws, rows, cur = str(what).split(), [], ""
    for w in ws:
        if len(cur) + len(w) > 18 and cur:
            rows.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    rows.append(cur)
    esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")  # noqa: E731
    tx = "".join(f'<text x="400" y="{430 + i * 48}" text-anchor="middle" direction="rtl" font-family="Heebo,Arial" font-weight="700" font-size="40" fill="#3b4350">{esc(r)}</text>' for i, r in enumerate(rows[:3]))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 900" width="800" height="900"><rect width="800" height="900" fill="#C9CED6"/>'
           '<g fill="none" stroke="#5b6472" stroke-width="12" stroke-linejoin="round"><path d="M330 285h36l20-30h48l20 30h16a14 14 0 0 1 14 14v72a14 14 0 0 1-14 14H330a14 14 0 0 1-14-14v-72a14 14 0 0 1 14-14z"/><circle cx="400" cy="334" r="26"/></g>'
           + tx + '</svg>')
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe="")


def src_of(car, ref):
    """The address a slide draws for "pic:NAME" (this carousel's own picture) or "lib:PATH" (the shared pictures)."""
    if ref.startswith("lib:"):
        return (PICS / "library" / ref[4:]).as_uri()
    if ref.startswith("pic:"):
        p = picture_path(car["id"], ref[4:])
        return p.as_uri() + f"?v={int(p.stat().st_mtime)}" if p.exists() else _placeholder((car.get("pictures") or {}).get(ref[4:], {}).get("what_he", ""))
    return ref


def _resolve(car, o):
    if isinstance(o, dict):
        return {k: _resolve(car, v) for k, v in o.items()}
    if isinstance(o, list):
        return [_resolve(car, v) for v in o]
    return src_of(car, o) if isinstance(o, str) and o.startswith(("pic:", "lib:")) else o


def album_product(car):
    """The album slides' product picture, with this carousel's photos in it (album_mock.py). The carousel to draw."""
    if car.get("product") != "album":
        return car["slides"]
    out = []
    for s in car["slides"]:
        refs = album_mock.pages_of(car, s) if s.get("t") == "product" else []
        if refs:
            files = [picture_path(car["id"], r[4:]) if r.startswith("pic:") else PICS / "library" / r[4:] for r in refs]
            made = album_mock.build(PICS / "library", [f if f.exists() else None for f in files], picture_path(car["id"], "album-product"))
            s = dict(s, img=made.as_uri() + f"?v={int(made.stat().st_mtime)}")
        out.append(s)
    return out


def sheet_prompt(slots):
    where = ("Top left", "Top right", "Bottom left", "Bottom right")
    body = " ".join(f"{w}: {s['prompt'].strip()}." for w, s in zip(where, slots))
    return ("Create one portrait image: a contact sheet of exactly 4 separate photographs in a 2 by 2 grid, equal size, with thin plain white gaps between them "
            f"and no other border. The four photographs are unrelated. {STYLE} {body}")


def picked():
    """The carousels Yarin picked and that are not finished: "להפקה" is on, or a production waits for its pictures."""
    import grades
    import producer
    runs, marks = producer.load()["runs"], grades.load()["grades"]
    on = {k for k, r in runs.items() if r.get("status") != "done"} | {k for k, g in marks.items() if g.get("produce") and (runs.get(k) or {}).get("status") != "done"}
    return [k for k in keys() if f"{ID}/{k}" in on]


def plan_sheets(todo=None):
    """Group the missing pictures of the picked carousels into sheets of 4 (sheets/NAME.json) and return [(name, prompt)].
    A picture already waiting in a planned sheet is not planned twice. A carousel Yarin did not pick is refused."""
    chosen = picked()
    not_picked = [k for k in todo or [] if k not in chosen]
    if not_picked:
        raise SystemExit("not picked yet, so no pictures (text first, Yarin, 26 Dec 2026): " + ", ".join(not_picked))
    todo = todo or chosen
    bare = [f"{k}/{n}" for k in todo for n in missing_pictures(k) if not load(k)["pictures"][n].get("prompt")]
    if bare:
        raise SystemExit('write "prompt" (English, what the photo shows) for: ' + ", ".join(bare))
    SHEETS.mkdir(parents=True, exist_ok=True)
    plans = [read(p) for p in SHEETS.glob("*.json")]   # a sheet planned before the pick (25 Dec 2026) and never made does not count
    planned = {(s["id"], s["pic"]) for m in plans if (SHEETS / f"{m['name']}.png").exists() or all(s["id"] in chosen for s in m["slots"]) for s in m["slots"]}
    slots = []
    for key in todo:
        car = load(key)
        for n in missing_pictures(key, car):
            if (key, n) in planned:
                continue
            slots.append({"id": key, "pic": n, "prompt": car["pictures"][n]["prompt"]})
    out, k = [], len(list(SHEETS.glob("*.json")))
    for i in range(0, len(slots), 4):
        part = slots[i:i + 4]
        while len(part) < 4:   # a sheet is always 4: the last one repeats its first pictures as spares
            part = part + [dict(part[len(part) % len(slots[i:i + 4])], spare=True)]
        k += 1
        name = f"s{k:03d}"
        lib.write_json(SHEETS / f"{name}.json", {"name": name, "slots": part})
        out.append((name, sheet_prompt(part)))
    return out


def import_sheet(name, png):
    """Cut a 2 x 2 sheet along its white gaps into pictures/ID/NAME.jpg. Returns the pictures written."""
    import numpy as np
    from PIL import Image
    meta = read(SHEETS / f"{name}.json")
    keep = SHEETS / f"{name}.png"
    if Path(png).resolve() != keep.resolve():
        shutil.copy2(png, keep)
    im = Image.open(keep).convert("RGB")
    a = np.asarray(im).astype(int)
    w, h = im.size
    white = a.min(2) > 232

    def gap(frac, n):
        hit = [i for i in range(int(n * .42), int(n * .58)) if frac[i] > .9]
        return (hit[0], hit[-1] + 1) if hit else (n // 2, n // 2)

    def edge(frac, n):   # a white border around the whole sheet
        lo = next((i for i in range(n // 10) if frac[i] < .9), 0)
        hi = next((n - i for i in range(n // 10) if frac[n - 1 - i] < .9), n)
        return lo, hi

    cx, cy = gap(white.mean(0), w), gap(white.mean(1), h)
    (x0, x1), (y0, y1) = edge(white.mean(0), w), edge(white.mean(1), h)
    q = 7
    boxes = [(x0 + q, y0 + q, cx[0] - q, cy[0] - q), (cx[1] + q, y0 + q, x1 - q, cy[0] - q),
             (x0 + q, cy[1] + q, cx[0] - q, y1 - q), (cx[1] + q, cy[1] + q, x1 - q, y1 - q)]
    done = []
    for box, s in zip(boxes, meta["slots"]):
        if s.get("spare"):
            continue
        p = picture_path(s["id"], s["pic"])
        p.parent.mkdir(parents=True, exist_ok=True)
        im.crop(box).save(p, quality=94)
        done.append(f"{s['id']}/{s['pic']}")
    return done


# ---------------------------------------------------------------- the words

def slide_fields(s):
    """[(path inside the slide, Hebrew name, text)] of one slide's editable words."""
    out = [(k, FIELD_HE[k], s[k]) for k in ("running", "num", "head", "chiptext", "pill", "label", "line", "text") if isinstance(s.get(k), str) and (s[k] or k in ("chiptext",))]
    for side in ("a", "b"):
        if isinstance(s.get(side), dict):
            out.append((f"{side}.who", "למעלה" if side == "a" else "למטה", s[side].get("who", "")))
            if "text" in s[side]:
                out.append((f"{side}.text", "הטקסט " + ("למעלה" if side == "a" else "למטה"), s[side]["text"]))
    for i, t in enumerate(s.get("talk") or []):
        out.append((f"talk.{i}.1", f"משפט {i + 1}", t[1]))
    return out


def texts_of(car):
    return [(f"slides.{i}.{p}", t) for i, s in enumerate(car["slides"]) for p, _, t in slide_fields(s) if not p.endswith("num")]


ASK = re.compile(r"(?<![א-ת])(שמרו|תשמרו|שתפו|תשתפו|שלחו|תשלחו|שלחי|תשלחי|עקבו|תעקבו|הגיבו|תכתבו|לינק|קישור|בביו|בפרופיל)(?![א-ת])")
QUOTED = re.compile(r"״[^״]*״")

# Who the carousel talks to, taken from what it is about and who the pictures show (Yarin, 28 Dec 2026: "if the post is about a
# women its supposed to write in feminine form"). "she": one woman, "he": one man, "all": anyone (the mixed plural).
READERS = ("she", "he", "all")


def _words(list_):
    return re.compile(rf"(?<![א-ת])[וש]?({list_})(?![א-ת])")


PLURAL = "אתם|לכם|שלכם|אתכם|איתכם|עליכם|אצלכם|בשבילכם|מכם|שלחו|תשלחו|ותשאלו|תשאלו|תבקשו|תחליטו|תראו|נחשו|תגללו"
FEMALE = "שלחי|תשלחי|תשאלי|תבקשי|תחליטי|תראי|נחשי|תגללי|שאת(?! ה)|עלייך|אלייך|בלעדייך"
MALE = "אתה"
WRONG_FOR = {"she": _words(PLURAL + "|" + MALE), "he": _words(PLURAL + "|" + FEMALE), "all": _words(FEMALE + "|" + MALE)}

# Words said to one person on the slide (״תיקחי לדרך״): the picture decides if it is a man or a woman (Yarin, 30 Dec 2026, on
# ״תיקח לדרך״ under a photo of a granddaughter: "text and visual creative always go hand in hand and be aware of each other").
# The picture says who hears them: "hears": "she" or "he". A form after היא or הוא speaks about someone and is left alone.
TO_HER = re.compile(r"(?<![א-ת])(?<!היא )[וש]?(ת[א-ת]{2,6}י|קחי|בואי|שבי|תני|חכי|לכי|עזבי|שימי|אכלי|את(?= (?!ה)[א-ת]+ת(?![א-ת]))|עלייך|אלייך|בלעדייך)(?![א-ת])")
TO_HIM = re.compile(r"(?<![א-ת])(?<!היא )[וש]?(אתה|קח|בוא|שב|תן|חכה|עזוב|שים|תיקח|תבוא|תשב|תיתן|תחכה|תשים|תאכל|תשתה|תגיד|תספר|תשלח|תתקשר|תכתוב|תרשום|"
                    r"תחזור|תזמין|תזכיר|תביא|תראה|תשמע|תוציא|תזיז|תעביר|תלבש|תישן|תנוח|תפסיק|תנסה|תעשה|תקנה|תשאיר|תיזהר|תמות|תגיע|תצא|תיכנס|תרד|תעלה|תחזיר|תסתכל|תקשיב)(?![א-ת])")


def gender_issues(car):
    """Words that talk to the reader in another gender than the carousel's `reader`. Quoted speech is left alone (picture_issues
    checks it), and so are story pages, where the storyteller talks to the people in the story."""
    reader = car.get("reader")
    if reader not in READERS:
        return [_issue("ERROR", "reader", 'say who it talks to, by what the pictures show: "she", "he" or "all"')]
    out = []
    for path, text in [("title", car.get("title", ""))] + texts_of(car) + [("caption", car.get("caption", "")), ("fb_text", car.get("fb_text") or "")]:
        if path.startswith("slides.") and car["slides"][int(path.split(".")[1])].get("t") == "page":
            continue
        found = WRONG_FOR[reader].search(QUOTED.sub("", text.replace("==", "")))
        if found:
            out.append(_issue("ERROR", path, {"she": "this carousel talks to a woman: write it in the feminine singular (את, לך, שלחי)",
                                              "he": "this carousel talks to a man: write it in the masculine singular (אתה, לך, שלח)",
                                              "all": "this carousel talks to everyone: the plural (אתם, שלחו), not the feminine"}[reader], found.group(1)))
    return out


def _said_to(quote):
    """"she" or "he" when the quoted words talk to one woman or one man, else None (both forms, or neither)."""
    her, him = TO_HER.search(quote), TO_HIM.search(quote)
    return "she" if her and not him else "he" if him and not her else None


def picture_issues(car):
    """Words said to someone beside a picture that shows someone else. Each half of a then / now slide has its own picture. A
    picture that does not say who hears the words ("hears") is a warning: look at it and write it down."""
    out, he_of = [], {"she": "a woman", "he": "a man"}
    for i, s in enumerate(car["slides"]):
        for where, box in [("", {k: v for k, v in s.items() if k not in ("a", "b")})] + [(f"{x}.", s[x]) for x in ("a", "b") if isinstance(s.get(x), dict)]:
            pics = [n for n in dict.fromkeys(_pic_names(box)) if n in (car.get("pictures") or {})]
            if len(pics) != 1:   # no picture of its own (a store photo), or a pile of several
                continue
            hears = car["pictures"][pics[0]].get("hears")
            for field in ("head", "text", "line", "label", "pill"):
                for quote in QUOTED.findall(" ".join(str(box.get(field) or "").replace("==", "").split())):
                    to, path = _said_to(quote), f"slides.{i}.{where}{field}"
                    if to and not hears:
                        out.append(_issue("WARN", path, f'said to {he_of[to]}: look at the picture and write who hears it, pictures.{pics[0]}.hears ("she" or "he")', quote))
                    elif to and hears != to:
                        out.append(_issue("ERROR", path, f"said to {he_of[to]}, and the picture shows {he_of.get(hears, 'a group')} (Yarin, 30 Dec 2026: the words follow the picture)", quote))
    said = {w for _, t in texts_of(car) for x in re.findall("[א-ת]+", t) for w in (x, x[1:] if x[0] in "וש" else x)}
    for path in ("caption", "fb_text"):
        for quote in QUOTED.findall(car.get(path) or ""):
            for found in (TO_HER.search(quote), TO_HIM.search(quote)):
                if found and found.group(1) not in said:
                    out.append(_issue("ERROR", path, "the slides say it in another form", quote))
    return out


def _issue(level, path, message, excerpt=""):
    return lib.Issue(level, path, message, excerpt=excerpt or None)


def lint(car, key=None):
    """The house Hebrew rules on every text, no periods, no price, one ask (to share) on the last slide, 10 slides at most,
    and the caption's shape. "second CTA" of the house check is replaced by the ask check here."""
    issues = []
    n = len(car["slides"])
    if n > MAX_SLIDES:
        issues.append(_issue("ERROR", "slides", f"{n} slides; Postiz sends at most {MAX_SLIDES}"))
    for path, text in texts_of(car) + [("caption", car.get("caption", ""))] + ([("fb_text", car["fb_text"])] if car.get("fb_text") else []):
        plain = text.replace("==", "")
        if not plain.strip():
            continue
        for i in lib.audience_text_issues(path, plain, require_hebrew=False, allow_cta=True):
            if i.level == "ERROR":
                issues.append(i)
        if re.search(r"\.(?!\d)", plain):
            issues.append(_issue("ERROR", path, "no periods (Yarin, 11 Dec 2026)", plain[:40]))
        if re.search(r"(?<![א-ת])[והשלכמב]{0,2}(בנאדם|בן אדם)(?![א-ת])", plain):
            issues.append(_issue("ERROR", path, "say מישהו / מישהי, never בנאדם (Yarin, 28 Dec 2026)", plain[:40]))
        if re.search(r"₪|שקלים חדשים|ש״ח", plain):
            issues.append(_issue("ERROR", path, "no price in a carousel", plain[:40]))
        if re.search(r"(?<![א-ת])ה?קוד\s+(ה?הנחה|ה?אישי|קופון)", plain):
            issues.append(_issue("ERROR", path, "a personal link, never a code", plain[:40]))
        if path.startswith("slides.") and lib.EMOJI_RE.search(plain):
            issues.append(_issue("ERROR", path, "no emoji on the slides"))
        if path.startswith("slides.") and int(path.split(".")[1]) < n - 1 and ASK.search(QUOTED.sub("", plain)) and "קישור\n" not in plain:
            issues.append(_issue("ERROR", path, "only the last slide asks", plain[:40]))
    issues.extend(gender_issues(car))
    issues.extend(picture_issues(car))
    if not re.search(r"(שלחו|תשלחו|שלחי|תשלחי|שלח(?![א-ת]))", car["slides"][-1].get("head", "")):
        issues.append(_issue("ERROR", f"slides.{n - 1}.head", "the last slide asks to send it to a person (שלחו ...)"))
    lines = [x for x in car.get("caption", "").split("\n") if x.strip()]
    if not lines or not lines[-1].startswith("#"):
        issues.append(_issue("ERROR", "caption", "the hashtag line is the caption's last line"))
    elif len(lib.EMOJI_RE.findall(car["caption"])) < 2 or not lib.EMOJI_RE.search(lines[0]) or not lib.EMOJI_RE.search(lines[-2]):
        issues.append(_issue("WARN", "caption", "one emoji on the first line and one on the share line"))
    used = {n for s in car["slides"] for n in _pic_names(s)}
    for n in sorted(used - set(car.get("pictures") or {})) + [n for n, p in (car.get("pictures") or {}).items() if not p.get("what_he")]:
        issues.append(_issue("ERROR", f"pictures.{n}", "say what this picture shows (what_he)"))
    if re.search("לומבוק", json.dumps(car, ensure_ascii=False)):
        issues.append(_issue("ERROR", "car", "the brand is לומיבוק"))
    return issues


# ---------------------------------------------------------------- drawing

def render_many(jobs):
    """Draw [(key, out folder)] with up to 4 Chromes side by side; {key: [problems]}. Every folder gets NN.png,
    contact-sheet.png and render-report.json."""
    if not jobs:
        return {}
    tmp = Path(tempfile.mkdtemp(prefix="gift-album-"))
    page = TEMPLATE.read_text(encoding="utf-8").replace("__KIT__", KIT.as_uri() + "/").replace("__FONTS__", (lib.PIPELINE / "assets" / "fonts").as_uri() + "/")
    (tmp / "slides.html").write_text(page, encoding="utf-8")
    work = []
    for key, out in jobs:
        out = Path(out)
        out.mkdir(parents=True, exist_ok=True)
        car = load(key)
        for old in out.glob("[0-9][0-9].png"):   # a slide the carousel no longer has; the rest are drawn over
            if int(old.stem) > len(car["slides"]):
                old.unlink()
        work.append({"id": key, "slides": _resolve(car, album_product(car)), "out": str(out)})
    def lane(todo):
        f = Path(tempfile.mkstemp(dir=tmp, suffix=".json")[1])
        f.write_text(json.dumps(todo, ensure_ascii=False), encoding="utf-8")
        return subprocess.run(["node", str(DRAW), str(f), str(tmp / "slides.html")], capture_output=True, text=True, timeout=600)

    found = {k: ["the slides were not drawn"] for k, _ in jobs}
    left = work
    try:
        for lanes in (min(4, len(work)), 1):   # a Chrome that did not start gets one more go, alone
            if not left:
                break
            with ThreadPoolExecutor(lanes) as pool:
                results = list(pool.map(lane, [left[n::lanes] for n in range(lanes)]))
            for p in results:
                if p.stderr.strip():
                    print(p.stderr.strip()[:600], file=sys.stderr)
                for line in p.stdout.splitlines():
                    if line.startswith("{"):
                        r = json.loads(line)
                        found[r["id"]] = r["problems"]
            left = [w for w in left if found[w["id"]] == ["the slides were not drawn"]]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for key, out in jobs:
        contact_sheet(Path(out))
        lib.write_json(Path(out) / "render-report.json", {"problems": found[key], "at": lib.now_local().isoformat(timespec="seconds")})
    return found


def check(todo=None):
    """Do the words fit: every slide drawn in a scratch folder with a grey card for a picture not made yet. {key: [problems]}"""
    tmp = Path(tempfile.mkdtemp(prefix="gift-album-check-"))
    try:
        return render_many([(k, tmp / k) for k in todo or keys()])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def contact_sheet(out):
    from PIL import Image
    pngs = sorted(out.glob("[0-9][0-9].png"))
    if not pngs:
        return
    w, h, cols = 270, 338, 5
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 12, rows * h + (rows + 1) * 12), (30, 30, 30))
    for i, p in enumerate(pngs):
        sheet.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), (12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 12)))
    sheet.save(out / "contact-sheet.png")
    Image.open(pngs[0]).convert("RGB").resize((432, 540), Image.LANCZOS).save(out / "thumb.jpg", quality=86)   # the grid's small cover


# ---------------------------------------------------------------- Carousel Machine

def _url(path):
    try:
        return "/" + Path(path).resolve().relative_to(lib.PIPELINE.resolve()).as_posix()
    except ValueError:   # a scratch copy (tests): shown under its usual address
        return "/gift-album/" + Path(path).resolve().relative_to(HOME.resolve()).as_posix()


def _pic_names(s):
    return [x[4:] for x in re.findall(r"pic:[a-z0-9]+", json.dumps(s))]


def slide_rows(car):
    out = []
    for i, s in enumerate(car["slides"]):
        what = [car["pictures"][n]["what_he"] for n in _pic_names(s) if n in (car.get("pictures") or {})]
        out.append({"n": i + 1, "role": ROLE_HE.get(s["t"], "פריט"), "fields": [[f"slides.{i}.{p}", he, t.replace("==", "")] for p, he, t in slide_fields(s)]   # the yellow highlight is kept by save()
                    ,
                    "picture": ", ".join(dict.fromkeys(what))})
    return out


def item(key):
    """One carousel as Carousel Machine shows it (kind "gift" or "album"); its day comes from week_mix."""
    k = str(key).split("/", 1)[-1]
    if not KEY_RE.match(k) or not car_path(k).exists():
        return None
    car, sdir = load(k), SLIDES / k
    images = [f"{_url(p)}?v={int(p.stat().st_mtime)}" for p in (sdir / f"{i:02d}.png" for i in range(1, len(car["slides"]) + 1)) if p.exists()]
    rep = sdir / "render-report.json"
    miss = missing_pictures(k, car)
    text_only = bool(miss) or not images   # words until every picture is there and drawn; a cover that was already made keeps showing on the grid
    small = sdir / "thumb.jpg"
    if text_only:
        images = []
        if not small.exists() or [n for n in _pic_names(car["slides"][0]) if n in miss]:
            small = sdir / "none"
    cover = lib.collapse(car["slides"][0].get("head", "").replace("==", ""))
    return {"batch": ID, "key": f"{ID}/{k}", "kind": car["product"], "product": car["product"], "format": FORMAT, "id": k, "title": car["title"],
            "topic_he": car["title"], "topic_id": car["topic_id"], "look_he": car.get("look_he", ""), "season_he": car.get("when_he", ""), "tags": car.get("tags", []),
            "cover": cover, "headlines": [lib.collapse(s.get("head", "").replace("==", "")) for s in car["slides"] if s.get("head")],
            "slides": [{"n": i + 1, "headline": lib.collapse((s.get("head") or s.get("text") or "").replace("==", ""))} for i, s in enumerate(car["slides"])],
            "rows": slide_rows(car), "text_only": text_only, "cards": car["slides"] if text_only else [], "images": images, "thumb": f"{_url(small)}?v={int(small.stat().st_mtime)}" if small.exists() else "", "caption": car.get("caption", ""), "fb_text": car.get("fb_text", ""),
            "pictures_total": len(car.get("pictures") or {}), "pictures_missing": len(miss), "lint": issue_dicts(lint(car, k)),
            "render_problems": [] if text_only else read(rep).get("problems", []) if rep.exists() else ["עוד לא צוירו שקופיות"], "errors": []}


def issue_dicts(issues):
    return [{"level": i.level, "path": str(i.path), "message": i.message, "excerpt": getattr(i, "excerpt", "") or ""} for i in issues]


def items():
    return [item(k) for k in keys()]


def _at(car, path):
    parts = path.split(".")
    cur = car
    for p in parts[:-1]:
        cur = cur[int(p)] if p.isdigit() else cur[p]
    return cur, int(parts[-1]) if parts[-1].isdigit() else parts[-1]


def backup(key):
    """versions/ID/vN.json: the carousel before a change."""
    vdir = VERSIONS / key
    vdir.mkdir(parents=True, exist_ok=True)
    k = 1 + max([int(p.stem[1:]) for p in vdir.glob("v*.json")] or [0])
    shutil.copy2(car_path(key), vdir / f"v{k}.json")
    return f"versions/{key}/v{k}.json"


def save(key, edits, render_png=True):
    """Edits from Carousel Machine: back up, apply, log the voice edits, lint, draw the draft slides again."""
    path = car_path(key)
    car = read(path)
    changes = []
    try:
        for e in edits:
            field, value = str(e.get("field", "")), str(e.get("value", "")).replace("\r", "").strip()
            if not FIELD_RE.match(field):
                raise ValueError(f"field {field} cannot be edited")
            box, last = _at(car, field)
            before = box[last]
            shown = before.replace("==", "")
            if shown == value.replace("==", ""):
                continue
            if "==" in before and "==" not in value:   # the yellow highlight stays on the lines that had it
                marked = [i for i, x in enumerate(before.split("\n")) if "==" in x]
                value = "\n".join(f"=={x}==" if i in marked and x else x for i, x in enumerate(value.split("\n")))
            box[last] = value
            changes.append({"field": field, "before": shown, "after": value.replace("==", "")})
    except (ValueError, IndexError, KeyError, TypeError) as exc:
        return {"error": str(exc)}
    if not changes:
        return {"changed": 0, "errors": [], "warnings": []}
    kept = backup(key)
    lib.write_json(path, car)
    import caption_sync   # Produce brings the caption in line with the edited slides (27 Dec 2026)
    caption_sync.note(f"{ID}/{key}", [(c["field"], c["before"]) for c in changes if c["field"].startswith("slides.")])
    try:
        lib.log_voice_edits([{"at": lib.now_local().isoformat(timespec="seconds"), "pack_date": lib.now_local().date().isoformat(), "direction": FORMAT, "option": key,
                              "field": c["field"], "slide": None, "role": "", "child_gender": None, "addressee": "adults", "kind": lib.edit_kind(c["before"], c["after"]),
                              "before": c["before"], "after": c["after"]} for c in changes if c["field"] != "title"])
    except Exception:  # noqa: BLE001 - the edit is saved; the voice log is a bonus
        pass
    issues = lint(car, key)
    waiting = missing_pictures(key, car)
    problems = [] if not render_png else check([key])[key] if waiting and not (SLIDES / key / "thumb.jpg").exists() else render_many([(key, SLIDES / key)])[key]   # words only: checked, nothing kept
    return {"changed": len(changes), "valid": not any(i.level == "ERROR" for i in issues),
            "errors": [{"path": str(i.path), "message": i.message} for i in issues if i.level == "ERROR"],
            "warnings": [{"path": str(i.path), "message": i.message} for i in issues if i.level == "WARN"],
            "render_problems": problems, "backup": kept}


# ---------------------------------------------------------------- production

class NeedsPictures(Exception):
    """Some of the carousel's pictures are not made yet (producer.py shows "מחכה לתמונות מ-ChatGPT")."""


def fb_text(car):
    t = (car.get("fb_text") or "").strip()
    if not t:
        lines = car.get("caption", "").strip().split("\n")
        t = "\n".join(lines[:-1] if lines[-1].lstrip().startswith("#") else lines).strip()
    return t


def produce(key, update, sh=None):
    """The finished carousel in runs/ID: slides, caption, the Facebook text with its link, alt text and the ZIP. Free."""
    car = load(key)
    errors = [i for i in lint(car, key) if i.level == "ERROR"]
    if errors:
        raise RuntimeError("לתקן קודם: " + "; ".join(f"{i.path}: {i.message}" for i in errors[:4]))
    if missing_pictures(key, car):
        raise NeedsPictures(key)
    run, final = RUNS / key, RUNS / key / "final"
    if final.exists():
        old = run / "versions" / lib.now_local().strftime("%Y%m%d-%H%M%S")
        old.mkdir(parents=True, exist_ok=True)
        shutil.move(str(final), str(old / "final"))
    update(status="composing", status_he="מצייר את השקופיות")
    problems = render_many([(key, final)])[key]
    if len(list(final.glob("[0-9][0-9].png"))) != len(car["slides"]):
        raise RuntimeError("השקופיות לא צוירו: " + "; ".join(problems[:3]))
    (SLIDES / key).mkdir(parents=True, exist_ok=True)
    for f in list(final.glob("*.png")) + [final / "render-report.json", final / "thumb.jpg"]:
        shutil.copy2(f, SLIDES / key / f.name)
    update(status="exporting", status_he="כיתוב ו-ZIP")
    slides = [{"number": i + 1, "headline": lib.collapse((s.get("head") or s.get("text") or "").replace("==", "")),
               "body": lib.collapse(" ".join(t for p, _, t in slide_fields(s) if p not in ("head", "num", "running")).replace("==", ""))} for i, s in enumerate(car["slides"])]
    caption = car["caption"].strip()
    lib.write_json(run / "approved.json", {"date": lib.now_local().date().isoformat(), "format": FORMAT, "product": car["product"], "topic": car["topic_id"], "option_id": key,
                                           "option": {"id": key, "title": car["title"], "slides": slides, "caption": caption, "cta": lib.collapse(car["slides"][-1]["head"]), "topic_id": car["topic_id"]},
                                           "frozen_at": lib.now_local().isoformat(timespec="seconds")})
    (final / "caption.txt").write_text(caption + "\n", encoding="utf-8")
    lib.write_json(final / "postiz-text.json", {"caption": caption})
    (run / "facebook").mkdir(exist_ok=True)
    link = f"https://lumebook.com/IL/he/{LANDING[car['product']]}?utm_source=facebook&utm_medium=post"   # campaign and day are added at sending (links.tag_text)
    (run / "facebook" / "facebook.txt").write_text(fb_text(car) + "\n\n" + link + "\n", encoding="utf-8")
    (final / "alt-text.txt").write_text("\n".join(f'{s["number"]}: {lib.collapse(s["headline"] + " " + s["body"])}' for s in slides) + "\n", encoding="utf-8")
    (final / "sources.md").write_text(f"# {key} · {car['title']}\n\n" + "\n".join(f"- {n}: {p['what_he']} · ChatGPT picture, made up people" for n, p in (car.get("pictures") or {}).items()) + "\n- store photos and sample covers: gift-album/pictures/library\n", encoding="utf-8")
    with zipfile.ZipFile(final / f"{key}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(final.glob("[0-9][0-9].png")):
            z.write(f, f"slides/{f.name}")
        for name in ("caption.txt", "alt-text.txt", "sources.md", "contact-sheet.png"):
            z.write(final / name, name)
        z.write(run / "facebook" / "facebook.txt", "facebook.txt")
    if problems:
        update(warning="בדיקת השקופיות: " + "; ".join(problems[:3]))
    return run


def is_run(run_dir):
    try:
        return (lib.read_json(Path(run_dir) / "approved.json") or {}).get("format") == FORMAT
    except Exception:  # noqa: BLE001
        return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("ideas")
    for name in ("lint", "check", "render", "sheets"):
        p = sub.add_parser(name)
        p.add_argument("keys", nargs="*")
    p = sub.add_parser("import")
    p.add_argument("sheet")
    p.add_argument("file")
    a = ap.parse_args()
    if a.cmd in ("status", "ideas"):
        for k in keys():
            c = load(k)
            if a.cmd == "ideas":
                print(f"{PRODUCT_HE[c['product']]}: {c['title']} ({', '.join(lib.collapse(s.get('head', '').replace('==', '')) for s in c['slides'][1:-2] if s.get('head'))[:150]})")
            else:
                errs = sum(i.level == "ERROR" for i in lint(c, k))
                print(f"{k:28} {c['product']:5} {len(c['slides']):2} slides  {len(missing_pictures(k, c)):2} of {len(c['pictures']):2} pictures missing  {errs} errors  {c['title']}")
    elif a.cmd == "lint":
        bad = 0
        for k in a.keys or keys():
            for i in lint(load(k), k):
                print(f"{k} {i.level:5} {i.path}: {i.message}" + (f" «{i.excerpt}»" if getattr(i, "excerpt", "") else ""))
                bad += i.level == "ERROR"
        print(f"{bad} errors")
        sys.exit(1 if bad else 0)
    elif a.cmd == "check":
        found = check(a.keys)
        for k, probs in found.items():
            print(k, "; ".join(probs) or "ok")
        sys.exit(1 if any(found.values()) else 0)
    elif a.cmd == "render":
        for k in a.keys or [k for k in keys() if not missing_pictures(k)]:
            if missing_pictures(k):
                sys.exit(f"{k} has no pictures yet; its words show on the page. To see if they fit: gift_album.py check {k}")
        for k, probs in render_many([(k, SLIDES / k) for k in a.keys or keys() if not missing_pictures(k)]).items():
            print(k, "; ".join(probs) or "ok")
    elif a.cmd == "sheets":
        for name, prompt in plan_sheets(a.keys):
            print(f"=== {name}\n{prompt}\n")
    elif a.cmd == "import":
        print("\n".join(import_sheet(a.sheet, a.file)))


if __name__ == "__main__":
    main()

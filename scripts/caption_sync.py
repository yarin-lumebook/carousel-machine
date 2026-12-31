#!/usr/bin/env python3
"""The post's caption follows the slides when Yarin presses Produce (Yarin, 27 Dec 2026: "if I change anything in the text of
the slides, it should automatically change in the text of the caption of the post when I hit produce", "also mind feminine and
[masculine] forms in hebrew and respect them when writing").

    python3 scripts/caption_sync.py status                 # slide edits whose caption was not updated yet
    python3 scripts/caption_sync.py run gift-album/ID      # update one caption now, print what changed

How it works, for kid carousels, Sticker List, gift books and albums:
1. Every save of a slide text notes what the slide said before (note(), caption-edits.json). Nothing else happens on save.
2. Produce ("להפיק", "להמשיך", "ייצוא מחדש אחרי עריכה") compares the slides with those notes (producer._work calls run()):
   a. a caption line that repeats the old slide text gets the new text, word for word, with its list number, emoji and commas
   b. Claude (`claude -p`, this Mac's login, no tools, no cost) reads the whole caption against the edits and rewrites only the
      lines the edits made wrong: a line in other words, a number, a masculine or feminine form (lib.HEBREW_GENDER_RULES)
   c. the result has to pass the carousel's own checks, or it is not used
3. The caption is saved with a backup of the carousel, like a page save, but is not logged as Yarin's own words for the voice skill.
Lines the edits did not touch, the call to action and the link never change. If Claude does not answer, the lines of
(a) are still saved, the page says the rest was not checked, and the edits stay noted, so the next Produce tries again.
The texts: the caption, the Facebook text when the carousel has its own, and a kid carousel's facebook/facebook.txt.
"""

import argparse
import copy
import json
import os
import re
import shutil
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import carousel_lib as lib  # noqa: E402

EDITS = Path(os.environ.get("CM_CAPTION_EDITS") or lib.PIPELINE / "caption-edits.json")
ABOUT = ("Slide texts Yarin edited since the caption was last written or updated (caption_sync.py): per carousel, the field and what it "
         "said before. Produce updates the caption from it and removes the entry.")
CLAUDE_TIMEOUT = 150
ROUNDS = 2          # Claude's answer, and one more go with the checks it failed
NAME_HE = {"caption": "כיתוב", "fb_text": "פייסבוק"}
NUMBER_RE = re.compile(r"^\s*\d+\s+")
_lock = threading.RLock()


# ---------------------------------------------------------------- what was edited

def _load():
    data = lib.read_json(EDITS) if EDITS.exists() else {}
    data.setdefault("_about", ABOUT)
    data.setdefault("edits", {})
    return data


def _write(data):
    data["edits"] = {k: v for k, v in data["edits"].items() if v}
    if data["edits"] or EDITS.exists():
        lib.write_json(EDITS, data)


def note(key, changes):
    """Remember what each edited slide text said: [(path, text before)]. The oldest text wins, since the caption was written for it."""
    changes = list(changes)
    if not changes:
        return
    with _lock:
        data = _load()
        old = data["edits"].setdefault(key, {})
        for path, before in changes:
            old.setdefault(path, before)
        _write(data)


def _flat(text):
    return " ".join(str(text or "").split())


def waiting(key):
    """True when slide texts of this carousel were edited since its caption was last updated."""
    return bool(_load()["edits"].get(key))


def edits_of(key, texts):
    """{path: (before, now)} of the slide texts that say something else than when the caption was written (a line break is no change)."""
    old = _load()["edits"].get(key) or {}
    return {p: (old[p], now) for p, now in texts if p in old and _flat(old[p]) != _flat(now)}


def _settle(key, used, texts_now):
    """The edits in `used` ({path: text the caption now matches}) are done. A slide edited again meanwhile is noted from there."""
    now = dict(texts_now)
    with _lock:
        data = _load()
        old = data["edits"].get(key) or {}
        for path in list(old):
            if path in used and _flat(now.get(path)) != _flat(used[path]):
                old[path] = used[path]
            else:
                del old[path]
        _write(data)


# ---------------------------------------------------------------- a. the lines that repeat a slide

def _joins(texts):
    """[(paths, text)]: each text alone, and the neighbouring texts of one slide read as one line (a sticker cover's two lines)."""
    out, groups = [], {}
    for path, text in texts:
        groups.setdefault(_slide_of(path), []).append((path, text))
    for fields in groups.values():
        for i in range(len(fields)):
            for j in range(i + 1, len(fields) + 1):
                out.append((tuple(p for p, _ in fields[i:j]), " ".join(_flat(t) for _, t in fields[i:j] if _flat(t))))
    return out


def _slide_of(path):
    m = re.match(r"(slides\.\d+|items\.\d+|slide-\d+|[a-z]+)", path)
    return m.group(1) if m else path


def repeat_lines(lines, fixed, texts, edits):
    """Caption lines that say exactly what an edited slide said, now saying what it says. {line number: new line}"""
    before = [(p, edits[p][0] if p in edits else t) for p, t in texts]
    new_of, same = {}, set()
    for (_, old), (_, new) in zip(_joins(before), _joins(texts)):
        words = tuple(lib.post_words(old))
        if not words:
            continue
        if _flat(old) == _flat(new):
            same.add(words)
        else:
            new_of.setdefault(words, set()).add((old, new))
    out = {}
    for n, line in enumerate(lines):
        if n in fixed or not line.strip():
            continue
        tail = re.search(r"(?:\s*" + lib._POST_EMOJI_RE.pattern + r")*\s*$", line).group(0)
        core = line[:len(line) - len(tail)] if tail else line
        num = NUMBER_RE.match(core)
        for head in ("", num.group(0) if num else ""):   # "7 תמונות של 2026" is a cover, "3 משהו" is item 3 of the list
            body = core[len(head):]
            hit = new_of.get(tuple(lib.post_words(body)), set())
            if len(hit) != 1 or tuple(lib.post_words(body)) in same:   # two slides said the same: Claude tells which one it is
                continue
            old, new = next(iter(hit))
            if new:
                out[n] = head + (new if _flat(body) == old else lib.carry_punctuation(new, body)) + tail
            break
    return {n: t for n, t in out.items() if t != lines[n]}


# ---------------------------------------------------------------- b. Claude reads the rest

def _prompt(car, lines, fixed, edits, texts, errors):
    rules = lib.ROOT / "creators/creator-research/src/hebrew-rules.md"   # grammar only: the voice guide invites rewriting lines that are fine
    ref = rules.read_text(encoding="utf-8") if rules.exists() else ""
    changed = [{"slide_text": p, "before": b, "now": n} for p, (b, n) in edits.items()]
    numbered = [{"n": n, "line": t, **({"keep": True} if n in fixed else {})} for n, t in enumerate(lines) if t.strip()]
    again = ("\nYour last answer failed these checks. Answer again, with these fixed:\n" + json.dumps(errors, ensure_ascii=False, indent=1) + "\n") if errors else ""
    return f"""Yarin edited the slides of a Hebrew Instagram carousel for LumeBook. The post's written text (the caption, and a Facebook text
when it has one) was written for the slides as they were BEFORE. Update it so it matches the slides as they are NOW.

What to change: only a line that the edits made wrong: it repeats or paraphrases words he replaced, says a fact, number or name he
changed, uses a masculine, feminine, singular or plural form he changed, or promises something the slides no longer say.
What to leave: every other line, word for word, even if you could write it better. If nothing became wrong, change nothing.
- Use Yarin's new words where a line speaks of the thing he edited. Never correct or improve his wording, never bring back his old wording
- A line marked "keep" is fixed (his exact slide words, the call to action or the link): never change it, but make the other lines agree with it
- Keep each line's place in the list, its number and its emoji. One line stays one line, about the same length, and the text keeps its style: {car.brief()}
- Hashtags: change one only when it names something he took out of the slides (#אבא when the carousel is now about אמא), as many as before
- Do not add anything the slides do not say. Do not mention AI, prices or codes. No dashes (- – —), no semicolons. The brand is לומיבוק

{lib.HEBREW_GENDER_RULES}

Before you answer, read the whole text once more from the top beside the slides, and check every verb, adjective and pronoun about each person.

The edits:
{json.dumps(changed, ensure_ascii=False, indent=1)}

All the slide texts now:
{json.dumps([{"slide_text": p, "text": t} for p, t in texts if str(t).strip()], ensure_ascii=False, indent=1)}

What the slides' pictures show (the words agree with who is in them):
{json.dumps(car.pictures(), ensure_ascii=False, indent=1)}

The post's text, line by line:
{json.dumps(numbered, ensure_ascii=False, indent=1)}
{again}
Reference rules for the Hebrew:
{ref}

Answer with ONLY one JSON object, no other text. "lines" holds only the lines you change, and is empty when none has to change:
{{"lines": [{{"n": <line number>, "text": "<the whole new line>"}}]}}"""


def _take(answer, lines, fixed):
    """Claude's line changes that may be used: a known line that is not fixed, still one line, its number and emoji kept."""
    out = {}
    for x in answer.get("lines") or []:
        n, text = x.get("n"), _flat(x.get("text"))
        if not isinstance(n, int) or not 0 <= n < len(lines) or n in fixed or not lines[n].strip() or not text:
            continue
        tags = lines[n].split()
        if tags[0].startswith("#") and not (len(text.split()) == len(tags) and all(t.startswith("#") for t in text.split())):
            continue
        num = NUMBER_RE.match(lines[n])
        if num and not NUMBER_RE.match(text):
            text = num.group(0) + text
        emojis = lib._POST_EMOJI_RE.findall(lines[n])
        if lib._POST_EMOJI_RE.findall(text) != emojis:
            text = " ".join([_flat(lib._POST_EMOJI_RE.sub("", text))] + emojis)
        if text != lines[n]:
            out[n] = text
    return out


# ---------------------------------------------------------------- the carousels

class _Car:
    """What run() needs from a carousel: texts() [(path, text)] of the slides, captions() {name: text}, fixed(name, lines) the
    lines that never change, errors(captions) the checks it would fail, write(captions) and brief() for the prompt."""

    def fixed(self, name, lines):
        return {n for n, line in enumerate(lines) if re.search(r"https?://", line)}

    def pictures(self):
        """[{"slide": n, "picture_shows": words}], so the text agrees with who is in the picture (30 Dec 2026)."""
        return []


class _File(_Car):
    """A gift book, album or Sticker List carousel: one JSON file with its own lint (gift_album.py, sticker_list.py)."""

    def __init__(self, module, cid):
        self.m, self.id = module, cid
        self.car = module.load(cid)

    def texts(self):
        return [(p, str(t).replace("==", "")) for p, t in self.m.texts_of(self.car)]

    def captions(self):
        return {k: self.car[k] for k in ("caption", "fb_text") if str(self.car.get(k) or "").strip()}

    def errors(self, captions):
        return [f"{i.path}: {i.message}" + (f" «{i.excerpt}»" if getattr(i, "excerpt", "") else "")
                for i in self.m.lint({**self.car, **captions}, self.id) if i.level == "ERROR"]

    def write(self, captions):
        now = self.m.load(self.id)   # Yarin may have saved while Claude was reading
        if any(now.get(k) != self.car.get(k) for k in captions):
            return False
        self.m.backup(self.id)
        lib.write_json(self.m.car_path(self.id), {**now, **captions})
        self.car = {**now, **captions}
        return True

    def reload(self):
        self.car = self.m.load(self.id)

    def pictures(self):
        shown = [(r["n"], r.get("picture") or r.get("sticker")) for r in self.m.slide_rows(self.car)]
        return [{"slide": n, "picture_shows": what} for n, what in shown if what]

    def brief(self):
        who = {"gift": "a gift book for adults", "album": "a photo album"}.get(self.car.get("product"), "a tip list for parents of small children")
        return (f"{who}, everyday spoken Israeli Hebrew, no periods; the first line is the cover's promise with one emoji, then the list, "
                "then one line that asks to send the post to someone, then the hashtags. The readers are addressed in the plural")


class _Option(_Car):
    """A kid carousel: one option of drafts/DATE/pack.json, and the run's own Facebook post when it was written already."""

    def __init__(self, date, oid):
        self.date, self.id = date, oid
        self.path = lib.DRAFTS / date / "pack.json"
        self.fb = lib.fb_post_path(lib.APPROVED / f"{date}-{oid}")
        self.reload()

    def reload(self):
        self.pack = lib.read_json(self.path)
        self.v = self._option(self.pack)
        self.own_fb = self.fb.read_text(encoding="utf-8").strip() if self.fb.exists() else ""

    def _option(self, pack):
        return next(v for d in pack["directions"] for v in d["versions"] if v["id"] == self.id)

    def texts(self):
        import story_lib
        clean = story_lib.strip_markup if self.v.get("structure") else (lambda t: t)
        return [(f"slide-{n}.{f}", clean(s.get(f, ""))) for n, s in enumerate(self.v["slides"], 1) for f in ("label", "headline", "body") if s.get(f)]

    def _body(self):
        lines = lib.lines_of(self.v.get("caption", ""))
        cta = {lib.collapse(self.v.get("cta", ""))} | {lib.collapse(x) for x in lib.lines_of(self.v.get("cta", ""))}
        return lines, {n for n, x in enumerate(lines) if lib.collapse(x) in cta}

    def fixed(self, name, lines):
        return super().fixed(name, lines) | (self._body()[1] if name == "caption" else set())

    def captions(self):
        out = {"caption": "\n".join(self._body()[0])}
        if self.own_fb:
            out["fb_text"] = self.own_fb
        return {k: v for k, v in out.items() if v}

    def _with(self, pack, caption):
        import review_server
        changes = review_server.apply_edits(pack, [{"option": self.id, "field": "caption", "value": caption}])
        review_server.refresh_post_text(pack, changes)
        return pack

    def errors(self, captions):
        import validate_pack
        out = []
        if "caption" in captions:
            pack = self._with(copy.deepcopy(self.pack), captions["caption"])
            out += [f"{i.path}: {i.message}" for i in validate_pack.option_errors(pack, self.id, history=None)]
        if "fb_text" in captions:
            out += [f"facebook: {i.message}" for i in lib.fb_post_issues(lib.FB_POST_FILE, captions["fb_text"]) if i.level == "ERROR"]
        return out

    def write(self, captions):
        import autofix
        now, was = self._option(lib.read_json(self.path)), self.v
        fb = self.fb.read_text(encoding="utf-8").strip() if self.fb.exists() else ""
        if now.get("caption") != was.get("caption") or fb != self.own_fb:
            return False
        if "caption" in captions:
            autofix.save(self.date, [{"option": self.id, "field": "caption", "value": captions["caption"]}], "caption follows the slides")
        if "fb_text" in captions and captions["fb_text"] != self.own_fb:
            shutil.copy2(self.fb, self.fb.with_name(f"before-{lib.now_local():%Y%m%d-%H%M%S}.txt"))
            self.fb.write_text(captions["fb_text"] + "\n", encoding="utf-8")
        self.reload()
        return True

    def brief(self):
        child = {"boy": "a boy (masculine: אני רוצה, אני עייף, הוא)", "girl": "a girl (feminine: אני רוצה, אני עייפה, היא)"}.get(self.v.get("child_gender"), "a child")
        to = {"mom": "the mother (feminine singular: תגידי, תני, שלך)"}.get(self.v.get("addressee"), "both parents (plural: תגידו, תנו, שלכם)")
        speaker = f"the child of the carousel, {child}, speaks to {to}" if self.id.startswith("kid-") else f"it is about {child} and speaks to {to}"
        return (f"{speaker}, never to the father alone; everyday spoken Israeli Hebrew. The caption's first line says the cover's idea in other "
                "words, it is never a copy of the cover. A Facebook text has a hook line, short lines, a call to action and the link")


def car_of(key):
    """The carousel behind a production key, or None for the kinds that are not made any more (test batch, games and books)."""
    import gift_album
    import sticker_list
    batch, _, cid = str(key).partition("/")
    for m in (gift_album, sticker_list):
        if batch == m.ID:
            return _File(m, cid)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", batch) and re.fullmatch(r"(kid|expert)-\d+", cid):
        return _Option(batch, cid)
    return None


def _split(captions):
    """All the texts as one list of lines, so Claude reads them together: (lines, [(name, first line, count)])."""
    lines, parts = [], []
    for name, text in captions.items():
        own = text.split("\n")
        parts.append((name, len(lines), len(own)))
        lines += own
    return lines, parts


def _join(lines, parts):
    return {name: "\n".join(lines[a:a + n]) for name, a, n in parts}


def with_repeats(key, car, texts):
    """The caption as Produce will make it from the repeated lines alone, for a page check before Produce. No Claude."""
    edits = edits_of(key, texts)
    if not edits or not car.get("caption"):
        return car
    lines = car["caption"].split("\n")
    for n, t in repeat_lines(lines, set(), texts, edits).items():
        lines[n] = t
    return {**car, "caption": "\n".join(lines)}


def run(key, ask=None):
    """Update the caption of one carousel from the slide edits noted since it was written. Returns None when no slide text changed,
    else {"changes": [{where, before, after}], "problem": what was not checked, or None}."""
    car = car_of(key)
    if not car:
        return None
    texts = car.texts()
    edits, captions = edits_of(key, texts), car.captions()
    if not edits or not captions:
        _settle(key, dict(texts), texts)
        return None
    import autofix
    ask = ask or (lambda prompt: autofix.claude_json(prompt, CLAUDE_TIMEOUT))
    lines, parts = _split(captions)
    fixed = {a + n for name, a, count in parts for n in car.fixed(name, lines[a:a + count])}
    known = set(car.errors(captions))
    new_errors = lambda ls: [e for e in car.errors(_join(ls, parts)) if e not in known]  # noqa: E731

    base = list(lines)
    copied = repeat_lines(lines, fixed, texts, edits)
    for n, t in copied.items():
        base[n] = t
    if copied and new_errors(base):   # his words do not fit there as they are (a kid caption never copies the cover): Claude rewrites it
        base, copied = list(lines), {}
    result, problem, errors = base, None, []
    try:
        for _ in range(ROUNDS):
            tried = list(base)
            for n, t in _take(ask(_prompt(car, base, fixed | set(copied), edits, texts, errors)), base, fixed | set(copied)).items():
                tried[n] = t
            errors = new_errors(tried)
            if not errors:
                result = tried
                break
        else:
            problem = "הניסוח שהתקבל לא עבר את הבדיקות"
    except Exception as exc:  # noqa: BLE001 - the production goes on; the page says the caption was not checked
        problem = str(exc).split("\n")[0][:200] or type(exc).__name__
    done = {k: v for k, v in _join(result, parts).items() if v != captions[k]}
    if done and not car.write(done):
        return {"changes": [], "problem": "הכיתוב נערך בזמן העדכון, אז הוא נשאר כמו שכתבת"}
    if not problem:
        car.reload()
        _settle(key, dict(texts), car.texts())
    changes = [{"where": NAME_HE[name], "before": lines[a + n], "after": result[a + n]}
               for name, a, count in parts for n in range(count) if lines[a + n] != result[a + n]]
    return {"changes": changes, "problem": problem}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    p = sub.add_parser("run")
    p.add_argument("key")
    a = ap.parse_args()
    if a.cmd == "status":
        for key in _load()["edits"]:
            for path, (before, now) in edits_of(key, car_of(key).texts()).items():
                print(f"{key}  {path}: {_flat(before)} -> {_flat(now)}")
    else:
        print(json.dumps(run(a.key), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

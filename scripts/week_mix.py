#!/usr/bin/env python3
"""The three products in one week (Yarin, 25 Dec 2026): "kid book carousels 40% of the week, adult books 40% of the week and
photo albums 20%", "as many different options for each day they are supposed to be uploaded".

One carousel a day, Sunday to Thursday: Sunday kids, Monday gift book, Tuesday album, Wednesday gift book, Thursday kids.
week-mix/mix-YYYY-MM.json is a month: its days (date, product, time) and the options each day starts with.

The shelf. An option sits on one day only, so nothing shows up twice. Once a day has its carousel (an option was sent to
production) or has passed, the options nobody picked move to the next open day of the same product. They stop moving when
Yarin graded them 1 or 2, when their season is over ("until" in the carousel's file), or, for a kid topic, when that topic's
day was filled (two carousels about the same tooth in a week is one too many).

  python3 scripts/week_mix.py status [mix-YYYY-MM]    the days, their options, and what is left on the shelf
  python3 scripts/week_mix.py repeats [mix-YYYY-MM]   options whose topic already went up, or is on the month twice, with no new_take
  python3 scripts/week_mix.py new YYYY-MM             an empty month with the right days, for new options
"""
from __future__ import annotations

import calendar
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch  # noqa: E402
import carousel_lib as lib  # noqa: E402
import gift_album  # noqa: E402
import grades  # noqa: E402
import sticker_list  # noqa: E402

HOME = lib.PIPELINE / "week-mix"
ID_RE = re.compile(r"^mix-\d{4}-\d{2}$")
WEEK = {6: "kid", 0: "gift", 1: "album", 2: "gift", 3: "kid"}   # datetime.weekday(): Sunday to Thursday
PRODUCT_HE = {"kid": "ספרי ילדים", "gift": "ספרי מתנה", "album": "אלבומי תמונות"}
MAX_OPTIONS = 8   # more than this on one day is a list nobody reads; the rest wait for the next day
WEAK = (1, 2)


def path(plan_id):
    return HOME / f"{plan_id}.json"


def ids():
    return sorted((p.stem for p in HOME.glob("mix-*.json") if ID_RE.match(p.stem)), reverse=True) if HOME.exists() else []


def load(plan_id):
    return lib.read_json(path(plan_id)) if ID_RE.match(str(plan_id or "")) and path(plan_id).exists() else None


def current(today=None):
    """The month the page opens on: the oldest one that still has days ahead, else the newest."""
    today = today or lib.now_local().date().isoformat()
    open_ = [i for i in reversed(ids()) if any(d["date"] >= today for d in load(i)["days"])]
    return open_[0] if open_ else (ids() or [None])[0]


def product_of(key):
    if str(key).startswith(gift_album.ID + "/"):
        k = key.split("/", 1)[1]
        return gift_album.load(k)["product"] if gift_album.car_path(k).exists() else None
    return "kid"


def _until(key):
    if str(key).startswith(gift_album.ID + "/"):
        k = key.split("/", 1)[1]
        return gift_album.load(k).get("until") if gift_album.car_path(k).exists() else None
    if str(key).startswith(sticker_list.ID + "/"):
        k = key.split("/", 1)[1]
        return sticker_list.load(k).get("until") if sticker_list.car_path(k).exists() else None
    return None


def _kid_topic(key):
    """The day a child-voice option was written for: its options are one topic."""
    return key.split("/")[0] if re.match(r"^\d{4}-\d{2}-\d{2}/", str(key)) else None


def layout(plan, runs=None, marks=None, today=None):
    """([day, ...], shelf): every day with "options" (keys), "moved" {key: the day it came from} and "decided" (its keys that
    have a production). shelf: keys left with no day. Computed each time from the productions and the grades, never stored."""
    if runs is None:
        import producer
        runs = producer.load()["runs"]
    marks = grades.load()["grades"] if marks is None else marks
    today = today or lib.now_local().date().isoformat()
    base = {k: d["date"] for d in plan["days"] for k in d["options"]}
    placed = {k: (r.get("plan_date") or base.get(k)) for k, r in runs.items() if r.get("plan_date") or k in base}
    pool = {p: [] for p in PRODUCT_HE}   # [(key, the day it came from)]
    out = []
    for d in sorted(plan["days"], key=lambda x: x["date"]):
        day, p = d["date"], d["product"]
        decided = [k for k, at in placed.items() if at == day]
        mine = [(k, None) for k in d["options"] if k not in placed]
        if decided or day < today:
            topics = {_kid_topic(k) for k in decided} - {None}
            pool[p] += [(k, day) for k, _ in mine if (marks.get(k) or {}).get("score") not in WEAK and _kid_topic(k) not in topics]
            out.append({**d, "options": decided, "moved": {}, "decided": decided, "past": day < today})
            continue
        fits = [(k, frm) for k, frm in pool[p] if k not in placed and (marks.get(k) or {}).get("score") not in WEAK and not (_until(k) and _until(k) < day)]
        room = max(0, MAX_OPTIONS - len(mine))
        pool[p] = fits[room:]
        came = fits[:room]
        out.append({**d, "options": [k for k, _ in mine + came], "moved": {k: frm for k, frm in came}, "decided": [], "past": False})
    return out, [k for p in pool.values() for k, _ in p]


def day_of(key, plan_id=None):
    """The day an option sits on now, over every month (None: on no day)."""
    for i in [plan_id] if plan_id else ids():
        plan = load(i)
        for d in (layout(plan)[0] if plan else []):
            if key in d["options"]:
                return d
    return None


# ---------------------------------------------------------------- what the page and the server show

def _originals(keys):
    """{key: its item as its own module gives it}: grades.items for the child-voice packs, sticker_list, gift_album."""
    out, plans = {}, {}
    for k in keys:
        if k.startswith(gift_album.ID + "/"):
            out[k] = gift_album.item(k)
        elif k.startswith(sticker_list.ID + "/"):
            out[k] = sticker_list.item(k)
        elif _kid_topic(k):
            plan = batch.plan_for_date(_kid_topic(k))[0]
            if plan and plan["id"] not in plans:
                plans[plan["id"]] = {i["key"]: i for i in grades.items(plan)}
            out[k] = plans.get((plan or {}).get("id"), {}).get(k)
    return {k: v for k, v in out.items() if v}


def original(key):
    """One option for a grade or a production: a gift book or album carries the day it sits on now as its date; a kid option
    keeps the date of its own pack (its files are kept by it) and gets its new day as plan_date (plan_date_of)."""
    it = _originals([key]).get(key)
    if it and not it.get("date"):
        d = day_of(key)
        it = {**it, "date": d["date"] if d else lib.now_local().date().isoformat()}
    return it


def plan_date_of(key):
    """The new day of an option in this plan, for its production's record; None for a carousel that is not in one."""
    d = day_of(key)
    return d["date"] if d else None


def items(plan, prepare=None):
    """Every option in day order as Carousel Machine shows it: date is the day in the plan, src_date the pack's own (kid
    options are saved by it). prepare(items): what the page adds while the items still carry their own dates."""
    days, _ = layout(plan)
    src = _originals([k for d in days for k in d["options"]])
    if prepare:
        prepare([i for i in src.values() if _kid_topic(i["key"])])
    out = []
    for n, d in enumerate(days, start=1):
        for k in d["options"]:
            if k not in src:
                continue
            it = dict(src[k])
            for gone in ("day_topics", "lane", "event"):
                it.pop(gone, None)
            it.update(src_date=it.get("date"), date=d["date"], slot=n, post_time=d["time"],
                      mix={"product": d["product"], "product_he": PRODUCT_HE[d["product"]], "about": d.get("about", ""), "from": d["moved"].get(k),
                           "n": len(d["options"]), "decided": bool(d["decided"])})
            it.setdefault("errors", [])
            out.append(it)
    return out


# ---------------------------------------------------------------- no idea twice (Yarin, 29 Dec 2026)

def idea_of(key):
    """(topic_id, new_take) of a carousel. new_take: one line in its file on what is different this time (another angle,
    information, inspiration or source), written when the topic already went up."""
    if str(key).startswith((gift_album.ID + "/", sticker_list.ID + "/")):
        m = gift_album if str(key).startswith(gift_album.ID + "/") else sticker_list
        k = key.split("/", 1)[1]
        car = m.load(k) if m.car_path(k).exists() else {}
        return car.get("topic_id"), car.get("new_take")
    day, _, opt = str(key).partition("/")
    pack = lib.PIPELINE / "drafts" / day / "pack.json"
    if not _kid_topic(key) or not pack.exists():
        return None, None
    pack = lib.read_json(pack)
    v = next((v for d in pack.get("directions", []) for v in d.get("versions", []) if v.get("id") == opt), {})
    return v.get("topic_id") or (pack.get("topic") or {}).get("id"), v.get("new_take")


def repeats(plan, runs=None, today=None):
    """[(key, day, topic, the other key)]: options on days still open whose topic was already produced, or sits on the plan
    twice, and that do not say what is new this time. The child-voice options of one pack share their topic on purpose."""
    if runs is None:
        import producer
        runs = producer.load()["runs"]
    done = [k for k, r in runs.items() if r.get("status") == "done"]
    seen, out = {}, []
    for k in done:
        seen.setdefault(idea_of(k)[0], k)
    for d in layout(plan, runs=runs, today=today)[0]:
        if d["decided"] or d["past"]:
            continue
        for k in d["options"]:
            topic, take = idea_of(k)
            other = seen.get(topic)
            if topic and other and not take and not (_kid_topic(k) and _kid_topic(k) == _kid_topic(other)):
                out.append((k, d["date"], topic, other))
            if topic:
                seen.setdefault(topic, k)
    return out


def share(plan):
    """{product: percent of the month's days}."""
    n = len(plan["days"]) or 1
    return {p: round(100 * sum(d["product"] == p for d in plan["days"]) / n) for p in PRODUCT_HE}


# ---------------------------------------------------------------- a new month

def month_days(month, time=None):
    y, m = map(int, month.split("-"))
    hours = (lib.read_json(lib.ROOT / "sites" / "content-calendar" / "posting-hours.json") or {}).get("plan") or {}
    out = []
    for n in range(1, calendar.monthrange(y, m)[1] + 1):
        day = dt.date(y, m, n)
        if day.weekday() in WEEK:
            out.append({"date": day.isoformat(), "product": WEEK[day.weekday()], "time": time or (hours.get(str((day.weekday() + 1) % 7)) or {}).get("kid") or "18:30", "options": []})
    return out


def main(argv):
    if argv[:1] == ["new"] and len(argv) == 2 and re.match(r"^\d{4}-\d{2}$", argv[1]):
        pid = "mix-" + argv[1]
        if path(pid).exists():
            sys.exit(f"{pid} exists already")
        HOME.mkdir(exist_ok=True)
        lib.write_json(path(pid), {"id": pid, "title_he": f"{argv[1][5:]} / {argv[1][:4]} · שלושת המוצרים", "days": month_days(argv[1])})
        print(f"week-mix/{pid}.json")
        return
    plan = load(argv[1] if len(argv) > 1 else current())
    if not plan:
        sys.exit("no month yet: week_mix.py new YYYY-MM")
    if argv[:1] == ["repeats"]:
        found = repeats(plan)
        for k, day, topic, other in found:
            print(f"{day}  {k}  topic {topic}, like {other}")
        print(f"{len(found)} repeated ideas (a same topic by name only: also read the covers of what went up)")
        return
    days, shelf = layout(plan)
    print(plan["id"], json.dumps(share(plan)))
    for d in days:
        print(f"{d['date']} {d['time']} {d['product']:5} {len(d['options']):2} options{'  DONE' if d['decided'] else ''}{'  passed' if d['past'] else ''}  " + ", ".join(k.split('/', 1)[-1] if k.startswith(gift_album.ID) else k for k in d["options"]))
    print(f"on the shelf without a day: {len(shelf)} {shelf}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["status"])

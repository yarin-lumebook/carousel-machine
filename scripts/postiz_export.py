"""Send a finished carousel to Postiz (Yarin, 26 Oct 2026).

Instagram gets all the slides with caption.txt. Facebook gets slide 1 with its own text since 31 Oct 2026 (Yarin:
"engaging and converting facebook posts ... also the cta should just refer people to the link"; slide 1 keeps its text,
"add the text back to the facebook images"): RUN_DIR/facebook/facebook.txt. A run without facebook.txt keeps the old
post: slide 1 with the text of slides 2 to the last written out. Neither ends with the caption disclaimer any more
(26 Nov 2026; an old one in a run's files is taken off). Both go in one Postiz post, scheduled for the date and time Yarin picks in Carousel Machine, or
saved as a draft (then it waits in Postiz until she schedules it there). Without a time it is the carousel's own day at
default_hour (shared/facts.json postiz).

    python3 scripts/postiz_export.py approved/DATE-ID --dry-run                    # show what would be sent
    python3 scripts/postiz_export.py approved/DATE-ID --at 2026-10-27T20:30         # schedule it
    python3 scripts/postiz_export.py approved/DATE-ID --draft                      # a draft only

The words always come from caption.txt and the slides; their punctuation and the two emojis (hook, and 🔖 on the CTA; Yarin,
26 Oct 2026) from the option's post_text, which the pipeline writes since 26 Oct 2026, or a hand written
RUN_DIR/final/postiz-text.json ({"caption": ..., "fb_text": ...}), so a later edit keeps them (carousel_lib.post_texts).

    python3 scripts/postiz_export.py approved/DATE-ID --replace                    # send it again at the same time, then delete the old post

Carousel Machine calls send() from its "לתזמן" and "טיוטה בלבד" buttons (review_server.py /api/production/postiz).
The result is kept in RUN_DIR/postiz.json, with a stamp of the slides it uploaded: changed slides are uploaded again.
--replace is for a post already in Postiz whose slides or texts changed: Postiz has no text edit, so it creates the post
again with the old date and status and then deletes the old one (only with Yarin's OK). Needs the postiz CLI signed in
(`postiz auth:status`).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import carousel_lib as lib  # noqa: E402
import compose_slides  # noqa: E402  (story copy: is_story, plain_text)
import drive_export  # noqa: E402  (final_slides: this carousel's own slide count)
sys.path.append(str(lib.ROOT / "tools"))
import links  # noqa: E402  (tools/links.py: the one link scheme, tags filled in at sending)

CLI_DIRS = (Path.home() / ".local" / "bin", Path("/usr/local/bin"), Path("/opt/homebrew/bin"))


def config():
    return lib.read_json(lib.ROOT / "shared" / "facts.json").get("postiz") or {}


def slides_of(run_dir):
    return drive_export.final_slides(run_dir)


def media_of(run_dir):
    """What Instagram gets: the slides, or for a Sticker List carousel its 4 second NN.mp4 per slide (sticker_list.py,
    11 Dec 2026; Instagram carousels take video slides). Facebook keeps slide 1 as a picture."""
    import sticker_list
    if sticker_list.is_sticker_run(run_dir):
        vids = sticker_list.final_videos(run_dir)
        if not vids:
            raise ValueError("חסרים סרטוני השקופיות של קרוסלת המדבקות: לייצא מחדש")
        return vids
    return slides_of(run_dir)


def _plain(frozen):
    """The option as a parent reads it: a story option's slides without the ## label, > card and **emphasis** markup
    (story-format.md section 3), so the Facebook text never shows the asterisks. Other options are returned as they are."""
    option = frozen["option"]
    if not compose_slides.is_story(frozen):
        return option
    return {**option, "slides": [dict(s, headline=compose_slides.plain_text(s.get("headline", "")),
                                         body=compose_slides.plain_text(s.get("body", ""))) for s in option.get("slides", [])]}


def texts(run_dir):
    """The Instagram caption and the Facebook text from the current caption and slides, punctuated and with the hook
    and save emojis as in postiz-text.json (hand written) or the option's post_text (the pipeline's, since 26 Oct 2026).
    The Facebook text is facebook/facebook.txt when the run has one. No caption disclaimer since 26 Nov 2026: an old one is taken off."""
    run_dir = Path(run_dir)
    import sticker_list
    import gift_album
    if sticker_list.is_sticker_run(run_dir) or gift_album.is_run(run_dir):   # written whole, emojis included; no period, so no disclaimer (the format's rule)
        cap = (run_dir / "final" / "caption.txt").read_text(encoding="utf-8").strip()
        fb = lib.fb_post_path(run_dir)
        return {"caption": cap, "fb_text": fb.read_text(encoding="utf-8").strip() if fb.exists() else cap}
    option = _plain(lib.read_json(run_dir / "approved.json"))
    own = run_dir / "final" / "postiz-text.json"
    caption = lib.strip_disclaimer((run_dir / "final" / "caption.txt").read_text(encoding="utf-8")).strip()
    option = {**option, "caption": caption or option.get("caption", "")}
    out = lib.post_texts(option, lib.read_json(own) if own.exists() else None)
    fb = lib.fb_post_path(run_dir)
    if fb.exists():
        out["fb_text"] = fb.read_text(encoding="utf-8").strip()
    out = {k: lib.strip_disclaimer(v) for k, v in out.items()}
    out["caption"] = lib.with_disclaimer(out["caption"])   # the Instagram caption carries the disclaimer since 03 Dec 2026, not the slides
    return out


def fb_text(run_dir):
    return lib.fb_source(_plain(lib.read_json(Path(run_dir) / "approved.json")))


def plan_time(day, role="kid"):
    """The planned posting time of a role on a date (the content calendar's weekly plan, sites/content-calendar/posting-hours.json,
    11 Nov 2026: four posts a day), as a dt.time, or None when there is no plan. day: a date; role: kid, test, reel_a, reel_b."""
    plan = (lib.read_json(lib.ROOT / "sites" / "content-calendar" / "posting-hours.json") or {}).get("plan") or {}
    t = (plan.get(str((day.weekday() + 1) % 7)) or {}).get(role)   # weekday 0 = Sunday in the plan
    try:
        return dt.time(int(t[:2]), int(t[3:5]))
    except (TypeError, ValueError):
        return None


def default_date(run_dir, now=None):
    """The carousel's day at its planned time (kid carousel: plan_time), else default_hour, Israel time; a day already past moves to an hour from now."""
    now = now or lib.now_local()
    day = dt.date.fromisoformat(lib.read_json(Path(run_dir) / "approved.json")["date"])
    when = dt.datetime.combine(day, plan_time(day, "kid") or dt.time(int(config().get("default_hour", 6))), tzinfo=now.tzinfo)
    if when < now + dt.timedelta(minutes=30):
        when = (now + dt.timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    return when


def slots(count, first=None, every=2, hour=None):
    """The next `count` posting times (Yarin, 28 Oct 2026: "every other day starting friday morning and skipping every
    saturday"): `first` (a date, default the next Friday on or after today), then every `every` days at default_hour,
    Israel time. A slot that lands on a Saturday moves to the Sunday and the count restarts there (Fri 30 Oct, Sun 1,
    Tue 3, Thu 5, Sun 8, Tue 10, Thu 12, Sun 15, ...). Only a plan: nothing is sent or changed in Postiz by this."""
    now = lib.now_local()
    day = first or now.date() + dt.timedelta(days=(4 - now.date().weekday()) % 7)   # Monday 0, Friday 4
    hour = int(config().get("default_hour", 6)) if hour is None else hour
    out = []
    while len(out) < count:
        if day.weekday() == 5:
            day += dt.timedelta(days=1)
        out.append(dt.datetime.combine(day, dt.time(hour), tzinfo=now.tzinfo))
        day += dt.timedelta(days=every)
    return out


def parse_when(text, now=None):
    """A time from the page's picker (2026-10-27T20:30, this Mac's time zone). A scheduled time has to be ahead."""
    now = now or lib.now_local()
    try:
        when = dt.datetime.fromisoformat(str(text))
    except ValueError:
        raise ValueError("תאריך ושעה לא תקינים")
    return when if when.tzinfo else when.replace(tzinfo=now.tzinfo)


def _env():
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join([str(d) for d in CLI_DIRS] + [env.get("PATH", "")])
    return env


def _cli(*args, timeout=120):
    exe = shutil.which("postiz", path=_env()["PATH"])
    if not exe:
        raise RuntimeError("הכלי postiz לא מותקן במחשב (npm install -g --prefix ~/.local postiz)")
    p = subprocess.run([exe, *args], capture_output=True, text=True, timeout=timeout, env=_env())
    out = p.stdout.strip()
    if p.returncode != 0:
        raise RuntimeError(f"Postiz: {(p.stderr or out).strip()[-600:]}")
    start = min((i for i in (out.find("{"), out.find("[")) if i >= 0), default=-1)
    if start < 0:
        raise RuntimeError(f"Postiz: unexpected answer: {out[-300:]}")
    return json.loads(out[start:])


def _repeats(body):
    """Posts already in Postiz that this posts:create body would repeat: same channel, same minute, same text, not failed. Asked of
    Postiz itself before the create (22 Nov 2026, after five story slots were made twice by sends seconds apart); mirrors
    tools/content_calendar.py pz_repeats. If Postiz cannot be asked, nothing is sent."""
    try:
        when = dt.datetime.fromisoformat(str(body.get("date")).replace("Z", "+00:00"))
    except ValueError:
        return []
    when = (when if when.tzinfo else when.astimezone()).astimezone(dt.timezone.utc)
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    try:
        listed = _cli("posts:list", "--startDate", (when - dt.timedelta(hours=1)).strftime(fmt), "--endDate", (when + dt.timedelta(hours=1)).strftime(fmt))
    except RuntimeError:
        raise ValueError("לא הצלחתי לבדוק בפוסטיז אם הפוסט כבר קיים, אז הוא לא נשלח. לנסות שוב עוד רגע")
    norm = lambda t: " ".join(str(t or "").split())  # noqa: E731
    wanted = {(p.get("integration") or {}).get("id"): norm((p.get("value") or [{}])[0].get("content")) for p in body.get("posts") or []}
    minute = when.strftime("%Y-%m-%dT%H:%M")
    return [x["id"] for x in (listed.get("posts") or [])
            if x.get("state") != "ERROR" and str(x.get("publishDate", ""))[:16] == minute
            and wanted.get((x.get("integration") or {}).get("id")) == norm(x.get("content"))]


def _upload(path, tries=4):
    """postiz upload, again after a pause when Postiz answers 502 (26 Oct 2026: two runs in a row failed that way)."""
    for n in range(tries):
        try:
            return _cli("upload", str(path))["path"]
        except RuntimeError as exc:
            if n == tries - 1 or "502" not in str(exc):
                raise
            time.sleep(15 * (n + 1))


def payload(run_dir, paths, when=None, draft=False, now=None, fb_path=None):
    """The posts:create body: one post with an Instagram carousel and a Facebook post (slide 1 with its own text, or
    with the written slides on an older run)."""
    run_dir = Path(run_dir)
    cfg = config()
    text = texts(run_dir)
    when = when or default_date(run_dir, now)
    # facebook.txt ends with the plain facebook_link; the carousel's campaign, the day and the option are added here, and a
    # link that still cannot be counted stops the send (shared/tracking/README.md, 24 Nov 2026)
    campaign, option = campaign_of(run_dir)
    text["fb_text"], checks = links.tag_text(text["fb_text"], campaign, when, place="post", source="facebook", option=option)
    why = links.refuse_reason(checks + links.check_text(text["caption"]))
    if why:
        raise ValueError(why)
    image = lambda p, i: {"id": f"s{i + 1:02d}", "path": p}  # noqa: E731
    return {
        "type": "draft" if draft else "schedule",
        "date": when.isoformat(),
        "shortLink": False,
        "tags": [],
        "posts": [
            {"integration": {"id": cfg["instagram"]},
             "value": [{"content": text["caption"], "image": [image(p, i) for i, p in enumerate(paths)]}],
             "settings": {"__type": "instagram", "post_type": "post"}},
            {"integration": {"id": cfg["facebook"]},
             "value": [{"content": text["fb_text"], "image": [image(fb_path or paths[0], 0)]}],
             "settings": {"__type": "facebook", "post_type": "post"}},
        ],
    }


def campaign_of(run_dir):
    """(utm_campaign, option) of a run: car-<topic> for a kid carousel, test-<type> for the test batch (shared/tracking)."""
    a = lib.read_json(Path(run_dir) / "approved.json") or {}
    opt = a.get("option") or {}
    if a.get("test_batch"):
        return "test-" + str(a.get("type") or "carousel"), None
    if a.get("product") in ("gift", "album"):   # gift-<topic> or album-<topic>, as the link scheme asks (shared/tracking/taxonomy.json)
        return f'{a["product"]}-{a.get("topic") or "carousel"}', None
    if a.get("sticker_batch"):
        return "sticker-" + str(a.get("topic") or "list"), a.get("option_id")
    t = a.get("topic")
    topic = opt.get("topic_id") or (t.get("id") if isinstance(t, dict) else t)
    return ("car-" + str(topic)) if topic else ("car-" + str(a.get("date", ""))), a.get("option_id") or opt.get("id")


def preview(run_dir):
    """What Carousel Machine's preview shows: the slides as page addresses, the Instagram caption and the Facebook text."""
    run_dir = Path(run_dir).resolve()
    avatar = next((c for c in (lib.PIPELINE / "assets").rglob("*") if c.suffix.lower() in (".png", ".jpg") and "logo" in c.name.lower()), None)
    base = "/" + run_dir.relative_to(lib.PIPELINE.resolve()).as_posix() if lib.PIPELINE.resolve() in run_dir.parents else f"/approved/{run_dir.name}"
    return {"slides": [f"{base}/final/{p.name}?v={int(p.stat().st_mtime)}" for p in slides_of(run_dir)],   # approved/ or test-batch/ runs
            "fb_own": lib.fb_post_path(run_dir).exists(), **texts(run_dir), "avatar": "/" + str(avatar.relative_to(lib.PIPELINE)) if avatar else ""}


def stamp(paths):
    """A short hash of the files' bytes, so a re-exported slide or picture is uploaded again."""
    h = hashlib.sha1()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()[:16]


_inflight = set()
_inflight_lock = threading.Lock()


def send(run_dir, when=None, draft=False, dry_run=False, again=False, replacing=()):
    """One send per carousel (Yarin, 22 Nov 2026: "dont let me send to postiz twice to prevent duplicates"): a second click while the
    first is still uploading is refused, and so is a send for a carousel that already has a post in Postiz (postiz.json "result"),
    unless again=True, which only replace() sets (it deletes the old post right after, so `replacing` lists its ids and the Postiz
    repeat check ignores them). Raises ValueError with the reason."""
    run_dir = Path(run_dir).resolve()
    if dry_run:
        return _send(run_dir, when, draft, dry_run)
    if not again and (run_dir / "postiz.json").exists() and (lib.read_json(run_dir / "postiz.json") or {}).get("result"):
        raise ValueError("הקרוסלה הזאת כבר בפוסטיז. שליחה נוספת תיצור פוסט כפול, לכן היא חסומה. להחלפה: postiz_export.py --replace, באישור שלך")
    with _inflight_lock:
        if str(run_dir) in _inflight:
            raise ValueError("השליחה לפוסטיז כבר מתבצעת, לא ללחוץ שוב")
        _inflight.add(str(run_dir))
    try:
        return _send(run_dir, when, draft, dry_run, replacing)
    finally:
        with _inflight_lock:
            _inflight.discard(str(run_dir))


def _send(run_dir, when=None, draft=False, dry_run=False, replacing=()):
    run_dir = Path(run_dir).resolve()
    slides = media_of(run_dir)
    fb_still = slides_of(run_dir)[0] if slides and slides[0].suffix == ".mp4" else None   # a sticker carousel: Facebook gets slide 1 as a picture
    if not slides or not (run_dir / "final" / "caption.txt").exists():
        raise ValueError("אין עדיין שקופיות וכיתוב לקרוסלה הזאת")
    when = parse_when(when) if when else None
    if when and not draft and when < lib.now_local() + dt.timedelta(minutes=5):
        raise ValueError("השעה שנבחרה כבר עברה או קרובה מדי. בחרו שעה מאוחרת יותר")
    if dry_run:
        return payload(run_dir, [str(p) for p in slides], when, draft, fb_path=str(fb_still) if fb_still else None)
    old = lib.read_json(run_dir / "postiz.json") if (run_dir / "postiz.json").exists() else {}
    slides_stamp = stamp(slides + ([fb_still] if fb_still else []))
    same = old.get("media_stamp") == slides_stamp and len(old.get("media") or []) == len(slides) and (not fb_still or old.get("fb_media"))
    paths = old["media"] if same else [_upload(p) for p in slides]
    fb_media = (old.get("fb_media") if same else _upload(fb_still)) if fb_still else None
    body = payload(run_dir, paths, when, draft, fb_path=fb_media)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(body, f, ensure_ascii=False)
    try:
        why = links.body_refuse_reason(body)   # the same last check as tools/content_calendar.py pz_cli (26 Nov 2026)
        if why:
            raise ValueError(why)
        same = [i for i in _repeats(body) if i not in replacing]
        if same:
            raise ValueError("פוסט זהה כבר נמצא בפוסטיז (אותו ערוץ, אותה דקה ואותו טקסט), אז לא נשלח עוד אחד. אם זה מכוון, לשנות דקה")
        created = _cli("posts:create", "--json", f.name)
    finally:
        os.unlink(f.name)
    record = {"sent_at": lib.now_local().isoformat(timespec="seconds"), "date": body["date"], "status": body["type"],
              "slides": len(paths), "media": paths, "media_stamp": slides_stamp, "result": created}
    if fb_media:
        record["fb_media"] = fb_media
    if old.get("result"):
        # a second send makes a second post in Postiz: keep the earlier sends, so their post ids are not lost and the
        # extra post can still be found and deleted (audit of 08 Nov 2026: the old record used to be overwritten)
        record["previous"] = (old.get("previous") or []) + [{k: old.get(k) for k in ("sent_at", "date", "status", "result", "replaced") if old.get(k)}]
    lib.write_json(run_dir / "postiz.json", record)
    return record


def replace(run_dir, at=None, when=None, draft=None):
    """Send the carousel again with the date and status of the post already in Postiz (at: "HH:MM" keeps the day and gives it a new
    time, 11 Nov 2026: the weekly plan of the content calendar), then delete the old post (Postiz cannot edit a post's text or
    pictures). The old record is kept in postiz.json under "replaced"."""
    run_dir = Path(run_dir).resolve()
    old = lib.read_json(run_dir / "postiz.json")
    old_ids = sorted({r["postId"] for r in (old.get("result") or []) if isinstance(r, dict) and r.get("postId")})
    if old.get("status") != "draft" and dt.datetime.fromisoformat(old["date"]) <= lib.now_local():
        raise ValueError("הפוסט כבר אמור היה לעלות, אז לא מחליפים אותו (הפוסט המקורי נשאר). לתזמן קרוסלה חדשה במקומו")
    if when:   # a new date and time (the reschedule button in Carousel Machine and in the content calendar, 03 Dec 2026)
        new_when = parse_when(when)
    else:
        new_when = dt.datetime.fromisoformat(old["date"])
        if at:
            new_when = new_when.replace(hour=int(at[:2]), minute=int(at[3:5]), second=0, microsecond=0)
    as_draft = (old.get("status") == "draft") if draft is None else bool(draft)
    record = send(run_dir, when=new_when.isoformat(), draft=as_draft, again=True, replacing=old_ids)
    deleted = []
    for pid in old_ids:
        exe = shutil.which("postiz", path=_env()["PATH"])
        p = subprocess.run([exe, "posts:delete", pid], capture_output=True, text=True, timeout=120, env=_env())
        deleted.append({"postId": pid, "ok": p.returncode == 0, "answer": (p.stdout or p.stderr).strip()[-200:]})
    record["replaced"] = {"date": old.get("date"), "status": old.get("status"), "result": old.get("result"), "deleted": deleted}
    lib.write_json(run_dir / "postiz.json", record)
    return record


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run_dir", nargs="?", help="approved/DATE-ID")
    ap.add_argument("--slots", type=int, help="print the next N posting times (every other day from Friday 06:00, Saturdays skipped) and exit; sends nothing")
    ap.add_argument("--at", help="date and time to publish, e.g. 2026-10-27T20:30 (default: the carousel's day at default_hour)")
    ap.add_argument("--draft", action="store_true", help="save as a draft in Postiz instead of scheduling")
    ap.add_argument("--dry-run", action="store_true", help="print what would be sent without uploading anything")
    ap.add_argument("--replace", action="store_true", help="send again at the date and status in postiz.json (with --at HH:MM: at that time of the same day), then delete the old post (Yarin's OK first)")
    args = ap.parse_args()
    if args.slots:
        print("\n".join(w.strftime("%a %Y-%m-%d %H:%M") for w in slots(args.slots)))
        return
    if not args.run_dir:
        ap.error("run_dir is needed unless --slots is given")
    run_dir = Path(args.run_dir)
    if not run_dir.is_absolute() and not run_dir.exists():
        run_dir = lib.PIPELINE / run_dir
    if args.replace and args.dry_run:   # 15 Dec 2026: --replace used to ignore --dry-run and really send (and delete the old post)
        old = lib.read_json(Path(run_dir).resolve() / "postiz.json")   # the preview shows the date and status a replace keeps
        when = dt.datetime.fromisoformat(old["date"])
        if args.at and len(args.at) == 5:
            when = when.replace(hour=int(args.at[:2]), minute=int(args.at[3:5]), second=0, microsecond=0)
        print(json.dumps(send(run_dir, when=when.isoformat(), draft=old.get("status") == "draft", dry_run=True),
                         ensure_ascii=False, indent=2))
        return
    if args.replace:
        print(json.dumps(replace(run_dir, at=args.at if args.at and len(args.at) == 5 else None), ensure_ascii=False, indent=2))
        return
    print(json.dumps(send(run_dir, when=args.at, draft=args.draft, dry_run=args.dry_run), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

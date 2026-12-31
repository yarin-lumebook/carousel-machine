#!/usr/bin/env python3
"""Kid and expert carousel pictures made in ChatGPT in Chrome, free (Yarin, 30 Dec 2026: "make it in chatgpt in chrome, thats
how we make carousels from now on, no api"). Claude makes them through Claude in Chrome; this script only prints what to ask for
and files the finished picture. It never opens a page and never calls anything.

    python3 scripts/chrome_pictures.py RUN status              # which pictures are missing
    python3 scripts/chrome_pictures.py RUN prompt slide-01     # the request, on one line (a line break would send it early)
    python3 scripts/chrome_pictures.py RUN import slide-01 ~/Downloads/x.png     # after looking at it at full size
    python3 scripts/chrome_pictures.py RUN redo slide-04 --note "mom is asleep"  # drop a picture that is wrong

RUN is approved/DATE-ID, or DATE-ID alone. Make the cover first, then every other slide in the same chat, so the people stay
the same. Import only a picture you looked at next to its slide's words: importing marks it as checked."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import carousel_lib as lib  # noqa: E402
import openai_pictures as op  # noqa: E402  (only its crop: normalize)


class NeedsPictures(Exception):
    """A production is waiting for pictures from ChatGPT; .missing holds their names."""

    def __init__(self, missing):
        super().__init__("missing pictures: " + ", ".join(missing))
        self.missing = list(missing)


def run_path(raw):
    p = Path(raw)
    return p.resolve() if (p / "jobs.json").exists() else lib.APPROVED / p.name


def _read(run_dir):
    return lib.read_json(Path(run_dir) / "jobs.json"), lib.read_json(Path(run_dir) / "state.json")


def missing(run_dir):
    jobs, state = _read(run_dir)
    gen = Path(run_dir) / "generated-assets"
    return [n for n in jobs["order"] if (state["jobs"].get(n) or {}).get("status") != "done" or not (gen / f"{n}.png").exists()]


def prompt(run_dir, name):
    jobs, state = _read(run_dir)
    notes = " ".join((state["jobs"].get(name) or {}).get("notes") or [])
    text = "Create one image, vertical 4:5 portrait. " + jobs["jobs"][name]["input"]["prompt"] + (f" Fix from the last try: {notes}" if notes else "")
    return " ".join(text.split())


def import_picture(run_dir, name, src):
    run_dir, src = Path(run_dir), Path(src).expanduser()
    jobs, state = _read(run_dir)
    if name not in jobs["jobs"]:
        raise SystemExit(f"unknown picture {name}; choose one of " + ", ".join(jobs["order"]))
    if not src.exists():
        raise SystemExit(f"no such file: {src}")
    st = state["jobs"].setdefault(name, {"status": "pending", "attempts": 0, "replacements": 0, "qa": None, "notes": []})
    gen = run_dir / "generated-assets"
    out = gen / f"{name}.png"
    if out.exists():
        _reject(gen, name, st)
    originals = gen / "chatgpt-originals"
    originals.mkdir(parents=True, exist_ok=True)
    st["attempts"] += 1
    raw = originals / f"{name}-attempt{st['attempts']}{src.suffix.lower()}"
    raw.write_bytes(src.read_bytes())
    op.normalize(raw, out)
    st.update(status="done", qa="pass", source="chatgpt")
    lib.write_json(run_dir / "state.json", state)
    return out


def _reject(gen, name, st):
    (gen / "rejected").mkdir(parents=True, exist_ok=True)
    (gen / f"{name}.png").replace(gen / "rejected" / f"{name}-attempt{st['attempts']}.png")


def redo(run_dir, name, note):
    run_dir = Path(run_dir)
    _, state = _read(run_dir)
    st, gen = state["jobs"][name], run_dir / "generated-assets"
    if (gen / f"{name}.png").exists():
        _reject(gen, name, st)
    st.update(status="pending", qa=None, replacements=st.get("replacements", 0) + 1)
    st["notes"].append(note)
    lib.write_json(run_dir / "state.json", state)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("prompt").add_argument("name")
    i = sub.add_parser("import")
    i.add_argument("name")
    i.add_argument("file")
    r = sub.add_parser("redo")
    r.add_argument("name")
    r.add_argument("--note", required=True)
    a = ap.parse_args()
    run_dir = run_path(a.run)
    if a.cmd == "status":
        print("missing: " + (", ".join(missing(run_dir)) or "none"))
    elif a.cmd == "prompt":
        print(prompt(run_dir, a.name))
    elif a.cmd == "import":
        print(import_picture(run_dir, a.name, a.file))
    else:
        redo(run_dir, a.name, a.note)
        print(f"{a.name} waits for a new picture")


if __name__ == "__main__":
    main()

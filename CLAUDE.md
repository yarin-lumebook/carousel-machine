# Carousel Machine

The LumeBook carousel engine (Hebrew, RTL): child-voice carousels and the Sticker List (torn paper, stickers) for kid books, and gift books for adults and photo albums (realistic photos). Own git repo, split out of the LumeBook project on 17 Dec 2026. Yarin (solo SMM) is not an engineer: explain problems and choices in everyday words. The manual is `README.md`; the Claude skill is `.claude/skills/lumebook-carousel` (the Hebrew voice skill stays in the LumeBook project).

## Where things are

- Code `scripts/` (standard library Python, Google Chrome renders). Tests: `python3 -m unittest discover -s tests -p "test_*.py"` (all pass since 17 Dec 2026; a test that encodes an old rule is updated to Yarin's newer decision, with its date, never the other way round without asking).
- Data: `drafts/DATE/` (packs), `approved/DATE-OPTION/` (production runs), `sticker-list/2026-12/`, `test-batch/`, `seasonal/`, `gift-album/` (gift books and albums, README there), `week-mix/` (the 40 / 40 / 20 week of the three products and its options per day, README there), `grades.json`, `history.json`, `productions.json`, `caption-edits.json` (slide edits the caption has not followed yet).
- The app: http://localhost:8777/ , a login item (`python3 scripts/hook_studio_login.py status|restart`, label `com.yarinbruner.hook-studio`). Restart it after editing any script. Never start a second copy.
- **LumeBook is read from, not part of this repo**: `carousel_lib.ROOT` is the LumeBook folder (`$LUMEBOOK_ROOT`, default `../Lumebook`); `carousel_lib.PIPELINE` is this repo. Use `lib.ROOT` only for LumeBook files (facts, brand, design, posting hours, `tools/links.py`, other projects' media) and `lib.PIPELINE` for everything of this repo (incl. git commands).

## Rules

- Pictures, video and ZIPs are never in git (`.gitignore`; they stay on disk, finals go to Drive with the Sunday upload). Exceptions: `assets/` and `tests/fixtures/`.
- **Every carousel picture comes from ChatGPT in Chrome, free, never an API** (Yarin, 30 Dec 2026: "make it in chatgpt in chrome, thats how we make carousels from now on, no api"): kid carousels (`scripts/chrome_pictures.py`), stickers, gift book and album photos. The OpenAI runner refuses to run (`carousel_lib.PICTURE_BACKEND`). Every new option of any product is text first: no picture before Yarin picks it (26 Dec 2026).
- Audience copy: no em dashes, brand LumeBook / לומיבוק, never mention AI, delivery "כ7 ימי עסקים", the Hebrew voice rules in the LumeBook skill `lumebook-hebrew-voice`. `carousel_lib.audience_text_issues` enforces them.
- The caption follows the slides: Produce updates it from the slide texts Yarin edited (`scripts/caption_sync.py`, 27 Dec 2026). When you edit slide texts in a file yourself, update the caption in the same step; only page saves are noted.
- Hebrew keeps masculine and feminine right: verbs, adjectives and pronouns follow the person on the slide. Every prompt that writes Hebrew carries `lib.HEBREW_GENDER_RULES` (27 Dec 2026).
- **Words and picture always agree** (Yarin, 30 Dec 2026, on ״תיקח לדרך״ under a photo of a granddaughter: "make sure text and visual creative always go hand in hand and be aware of each other"). Never write a slide without knowing who its picture shows, and never order or pick a picture without reading its slide. Who is in it (man, woman, child, how many), what they do and what they hold match the words, also inside quotation marks and in the caption. When one changes, check the other in the same step. Before showing Yarin anything, open every drawn slide and read its words against its picture. Gift books and albums: `gift_album.py lint` checks the form through `hears` (README there).
- Ask Yarin before posting anything to Postiz and never send twice; register every send in the LumeBook content calendar. Links come from LumeBook's `links.make`, never hand-built.
- Never delete files: move them with LumeBook's tool pointed at this repo, from this folder: `LUMEBOOK_SAFE_DELETE_ROOT="$PWD" python3 ../Lumebook/tools/safe_delete.py move PATH --why "..."` (they go to `_to-delete/`, not in git, listed in its README; only when GitHub has the file).
- Commit or push only when Yarin asks; LumeBook's midnight job (`tools/nightly_commit.py`) also commits and pushes this repo every night. The repo signs as `yarin-lumebook` (`348252277+yarin-lumebook@users.noreply.github.com`); never use the personal `yarinbruner` identity. The repo is never linked to Vercel.

## This repo is public (since 17 Dec 2026)

Anyone can read every file and every past commit. Never commit keys or tokens, real children's or customers' names, creators' personal details, phone numbers or emails, or internal sales figures. Real people in assets get a role, not a name (sapir-son, ellinore-girl).

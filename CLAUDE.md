# Carousel Machine

The LumeBook carousel engine (Hebrew, RTL): child-voice carousels and the Sticker List (torn paper, stickers). Own git repo, split out of the LumeBook project on 17 Dec 2026. Yarin (solo SMM) is not an engineer: explain problems and choices in everyday words. The manual is `README.md`; the Claude skill is `.claude/skills/lumebook-carousel` (the Hebrew voice skill stays in the LumeBook project).

## Where things are

- Code `scripts/` (standard library Python, Google Chrome renders). Tests: `python3 -m unittest discover -s tests -p "test_*.py"` (458 tests; 13 failed before the split and still do: `test_facebook_post` 4, `test_story` 7, `test_mix_format`, `test_openai_pictures`, `test_spend_log` one each).
- Data: `drafts/DATE/` (packs), `approved/DATE-OPTION/` (production runs), `sticker-list/2026-12/`, `test-batch/`, `seasonal/`, `grades.json`, `history.json`, `productions.json`.
- The app: http://localhost:8777/ , a login item (`python3 scripts/hook_studio_login.py status|restart`, label `com.yarinbruner.hook-studio`). Restart it after editing any script. Never start a second copy.
- **LumeBook is read from, not part of this repo**: `carousel_lib.ROOT` is the LumeBook folder (`$LUMEBOOK_ROOT`, default `../Lumebook`); `carousel_lib.PIPELINE` is this repo. Use `lib.ROOT` only for LumeBook files (facts, brand, design, posting hours, `tools/links.py`, other projects' media) and `lib.PIPELINE` for everything of this repo (incl. git commands).

## Rules

- Pictures, video and ZIPs are never in git (`.gitignore`; they stay on disk, finals go to Drive with the Sunday upload). Exceptions: `assets/` and `tests/fixtures/`.
- Pictures come only from the OpenAI Images API, under Yarin's budget and yes (estimate first, nothing generated without his yes for that stage). Sticker pictures come from ChatGPT in Chrome. Never print the API key.
- Audience copy: no em dashes, brand LumeBook / לומיבוק, never mention AI, delivery "כ7 ימי עסקים", the Hebrew voice rules in the LumeBook skill `lumebook-hebrew-voice`. `carousel_lib.audience_text_issues` enforces them.
- Ask Yarin before posting anything to Postiz and never send twice; register every send in the LumeBook content calendar. Links come from LumeBook's `links.make`, never hand-built.
- Never delete files: move them with LumeBook's `python3 ../Lumebook/tools/safe_delete.py move PATH --why "..."`.
- Commit or push only when Yarin asks; LumeBook's midnight job (`tools/nightly_commit.py`) also commits and pushes this repo every night. The repo signs as `yarin-lumebook` (`348252277+yarin-lumebook@users.noreply.github.com`); never use the personal `yarinbruner` identity. The repo is never linked to Vercel.

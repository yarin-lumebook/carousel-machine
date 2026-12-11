# Sticker List carousels, December 2026

Yarin, 11 / 12 / 2026: "i want the carousel machine to contain 3 carousel variations for every other day (monday, wedensday and frinday) starting from the 14.12.26, let me choose, and produce and schedule exactly like the other behave, also i want it in the same screen of the regular carousels". Then: "i want new stickers created for every carousel based on the topic, use chatgpt in chrome for it, except for the paper, tape and last slide interaction icons, they can stay consistent; stars should be changed to other objects based on the topic of the carousel".

The format: `docs/carousel-format-sticker-list.md`. Code: `scripts/sticker_list.py`, `scripts/sticker_slides.html` (the slides), `scripts/sticker_record.mjs` (stills and 4 second MP4s), `scripts/lift_sticker.swift` (Apple Vision lifts an object off a plain background).

## Days

Mon, Wed, Fri from 14 to 30 / 12 / 2026 (8 days, 24 carousels), options a, b, c, at the content calendar's kid time of that weekday (Mon and Wed 18:30, Fri 15:00; `plan.json`). The child-voice carousels keep Sun, Tue, Thu.

## Where they show

- **Carousel Machine**, the month's batch (2026-12-mix): each sticker day is its own card between the child-voice days, "קרוסלת מדבקות · 3 אפשרויות". Grade, "+ להפקה", the picks panel, the sheet (every text editable, saved through `/api/save-sticker`, slides redrawn), production and the Postiz box work as for every carousel.
- **Content calendar**: one piece per day (kind `sticker`), its options, grades, production and Postiz state; the button opens it in Carousel Machine.

## Producing (no API cost)

1. Yarin presses להפיק עכשיו. With no stickers yet it waits in "מחכה למדבקות מ-ChatGPT"; the box shows the prompt.
2. In a Claude session: "תכין מדבקות ל-2026-12-14-a". Claude runs `python3 carousel/carousel-pipeline/scripts/sticker_list.py prompt KEY`, pastes it into a new ChatGPT chat through Claude in Chrome (Yarin signed in; words only, no picture attached), downloads the sheet (with Yarin's yes for the download), then `sticker_list.py import KEY SHEET.png`. The sheet is a 4 x 3 grid of 12 objects in a fixed order: hero, number object (the numbers sit on it, in place of the POC's star), why-now object, one per item, topic accents (in place of the sparkles). Check `runs/KEY/stickers/index.jpg` and the redrawn draft.
3. Yarin presses "להמשיך: להקליט את השקופיות" (or Claude starts it): every slide becomes `final/NN.png` and `final/NN.mp4` (1080 x 1350, 30 fps, 4 s loop), plus the caption, `facebook/facebook.txt`, alt text and the ZIP.
4. The Postiz box: Instagram gets the 9 MP4s as the carousel, Facebook gets slide 1 as a picture with its own text and the UTM link (`postiz_export.media_of`).

Kept the same across carousels: the torn paper, the tape and the four share icons (the POC kit, `media/projects/2026-12-11-yuvi-style-carousel-poc/src/chatgpt/parts`, used where they are). No disclaimer is added to these captions: the format has no periods and the disclaimer has three.

## Files

| Path | What |
|---|---|
| `plan.json` | the days and times |
| `carousels/DATE-OPT.json` | one carousel: cover, number_object, intro, items, accents, share, caption, fb_text (empty = the caption without hashtags) |
| `slides/DATE-OPT/` | the draft stills (dashed circles until the stickers are in) and contact-sheet.png |
| `runs/DATE-OPT/` | `chatgpt/` (the sheet as downloaded), `stickers/` (cut), `final/`, `facebook/`, `postiz.json` |
| `versions/DATE-OPT/` | the carousel file before every saved edit |

## Commands

```bash
python3 carousel/carousel-pipeline/scripts/sticker_list.py status
python3 carousel/carousel-pipeline/scripts/sticker_list.py lint 2026-12-14-a
python3 carousel/carousel-pipeline/scripts/sticker_list.py render 2026-12-14-a
python3 carousel/carousel-pipeline/scripts/sticker_list.py prompt 2026-12-14-a
python3 carousel/carousel-pipeline/scripts/sticker_list.py import 2026-12-14-a ~/Downloads/sheet.png
```

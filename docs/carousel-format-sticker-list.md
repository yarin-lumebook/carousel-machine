# Sticker List carousel (קרוסלת מדבקות)

A numbered list carousel with puffy 3D stickers on a collage of torn paper, graph paper and a cutting mat, every slide moving gently in a 4 second loop. One promise on the cover ("6 שאלות..."), one item per slide, and one ask at the very end: send it to another parent.

Set on 11 / 12 / 2026 from the POC `media/projects/2026-12-11-yuvi-style-carousel-poc/` (Yarin's decisions that day), after studying @yuvi_gabay's latest 12 carousels (`research/yuvi-gabay-carousels-2026-12/README.md`). The POC is the reference build: `src/slides.html`, `src/copy.json`, `src/record.mjs`.

In the Carousel Machine since 11 / 12 / 2026: three options every Monday, Wednesday and Friday from 14 / 12 / 2026, on the same screen as the child-voice carousels (Sun, Tue, Thu), produced and scheduled the same way. How: `sticker-list/2026-12/README.md`.

## Structure

| Slide | What it is | Background |
|---|---|---|
| 1 Cover | The number on a 3D object (the carousel's own number object) right next to the sentence it counts, on a torn card; a second line on a purple torn strip; one centred hero picture above (the POC: a sleepy moon over an open book) | Very pale purple cutting mat with the same grid (`bg-mat-light.png`; Yarin, 30 Dec 2026, was dark grey) |
| 2 Why now | A centred title question, 3 short reasons each with a star number, 2 calm lines under them | Cream graph paper |
| 3 to N-1 Items | One item per slide: star number beside the item's line (big, purple), a torn card with a yellow label and 2 body lines, one 3D sticker object centred below | Cream graph paper |
| N Share | Headline that asks to send it to someone, one supporting line on a yellow strip, the four icons שמרו / שתפו / הגיבו / עשו לייק with שתפו bigger and glowing | Deep purple |

- 4 to 7 items, a random number per carousel, so 7 to 10 slides (Yarin, 11 / 12 / 2026: "randomized between 4-7 examples per carousel"). The cover number, the title and the caption's list follow the count. Never more than 10 (Postiz). The sheet always fills its 12 cells: fewer items means more accents, 7 items means 2 accents.
- Fewer items after the sheet is cut: the dropped items' stickers become accents. Never import the sheet again after the count changes (the cells move); `sticker_list.py` cuts by the slot order of the moment.
- No product slide in the middle. Yarin removed the book slide on 11 / 12 / 2026; the carousel gives value only.

## Copy rules

- **The cover says it is about kids** (Yarin, 29 / 12 / 2026: "crystal clear that the content is talking about kids, not too repetitive even just the first slide"). "6 משפטים שמרגיעים ילדים שמפחדים בלילה", never "כשהם מפחדים בלילה". Once, on slide 1; the other slides may say הם. `lint` stops a cover without a kid word from 01 / 01 / 2027.
- **No idea twice** (same day: "even if it talks about something we already uploaded have a different take, info, inspiration, source etc"). Read what went up before writing. A topic that already went up needs something new (facts with a source, a game, the kids asking, humour), said in one line in the file's `new_take`; `week_mix.py repeats` lists the ones that have none. Vary the promise too: not every cover is "6 משפטים".
- **No periods anywhere**, slides or caption. Question marks and commas are fine. Numbered lists in the caption are "1 ..." not "1. ..." (Yarin, 11 / 12 / 2026).
- **Only the last slide asks.** No save, follow, comment or shop line on the cover or the middle slides. The last slide's headline asks to send it to a person ("שלחו להורה שיתחבר"); the four icons sit under it, share first among them.
- **The caption** repeats the cover promise, the one-line tip, the full list, then a last line that matches the last slide's headline ("שלחו את הפוסט להורה שיתחבר 💌"), then the hashtag line. No book line in the caption. One emoji on the first line and one on the last line.
- Item lines are what a parent actually says, in quotes (״...״), short enough for 2 lines at about 100 px (3 lines at about 84 px for the long ones).
- Body: 2 lines, warm and plain, each line a full thought.
- Everything in the house rules still applies: Hebrew lint `carousel_lib.audience_text_issues` passes; no dashes, no semicolons, no AI, no price, לומיבוק spelled right; kids in the plural ("הילדים", "להם"); gender-free when speaking about another parent ("שגם להם").

## Design rules

Since 11 / 12 / 2026 (Yarin: "make all text bigger and give more weight to the visuals", POC on 14-c, approved): bigger type (cover 124, quotes one size per carousel from 104 down, body 54, share title 148 with each line kept whole), a layered cover (big hero, the title paper and number cookie in front of it), number stickers 236 on items, the item object about twice the old size, text centred on the paper's visible part, strips one line when they fit at 78% or more. The old look is kept in `scripts/sticker_slides_v1.html`.


- **Centred imagery.** Pictures sit on the slide's middle line, decorations in matching pairs left and right.
- **Numbers live on 3D objects**, never as plain text or flat boxes, and always right next to the sentence they belong to (to its right, so Hebrew reads number first).
- **Headroom.** Text sits only inside the solid part of a paper piece, with clear space on every side. A torn strip is only about 60% solid in height, so headlines go on the bigger torn card. If text crowds, make the paper bigger before making the text smaller; headlines stay about 84 to 120 px.
- **Stickers**: puffy 3D, soft Pixar-like style with texture (felt, glitter, plastic), made in ChatGPT in Chrome from words only, one sheet of 12 per carousel in a new chat, cut with `sticker_list.py import`. Never photo-real. New stickers for every carousel, on its topic (Yarin, 11 / 12 / 2026); the stars and sparkles are topic objects too: the numbers sit on a topic object, and small topic accents take the sparkles' places. Only the paper, the tape and the four share icons stay the same.
- **Paper**: torn cream card, purple and yellow torn strips, yellow and purple tape; never moved or stretched out of shape.
- **Colours**: deep purple, bright yellow, cream, near black. Text purple on cream, white on purple. The cover's mat is very pale purple, never dark grey (30 Dec 2026). Heebo.
- **Handle** @lumebook.il small at the bottom centre. No logo.

## Motion

- Every slide is a 4 second loop (30 fps, 1080 x 1350 MP4) plus a still PNG and JPG.
- Each sticker gets one small motion that suits it (the moon rises, stars twinkle, the teddy's heart beats, the dino hops, the plane flies). Text and paper never move.
- Record with `node record.mjs` in the build's `src/`; check a frame strip before sending.

## Checklist before showing Yarin

1. Lint passes on `copy.json`; no periods.
2. Sheet of all slides viewed: nothing overlaps, every text has room inside its paper, the number touches its sentence.
3. One slide checked at full size.
4. MP4s recorded after the last text change.

# Story format (Carousel Machine, from 29 Oct 2026)

Yarin, 29 Oct 2026, after the five Lotem-format carousels (`media/projects/2026-10-29-lotem-format-carousels/`, `runs/<id>/final-v4/` is the reference): "i like the new content, change the entire carousel machine and November batch to match it". Before that, the same evening: "too little text so the slides are not coherent enough and the format is too repetitive" and "why is it always 8 things? why always lists?".

A pack is in the story format when it has `"copy_style": "story"` at the top level. Packs without it keep every older rule (10 slides, numbered examples, one picture). Everything below applies only to story packs.

## The cover names kids, and no idea twice (Yarin, 29 Dec 2026)

- Slide 1 says it is about a child: a kid word (ילד, ילדה, בגן, בת 5) or the child calling אמא or אבא. "תפסיקי להעיר אותה לפיפי" alone does not say who "she" is. `validate_pack.py` stops packs from 01 / 01 / 2027 without it.
- A topic that already went up needs another angle, information, inspiration or source, in one line as `new_take` on the option.

## What stays the same

- `format: "two_topics"`, two topics, kid-1 to kid-3 on topics[0] and kid-4 to kid-6 on topics[1], `topic_id` on each option, books, sources, product_facts, hook_slate, `voice_style: "to_parents"`, `cta_style: "save_for_later"`.
- The child talks to the parents everywhere (slides, caption). Addressee mom (feminine singular) or both parents (plural), never dad alone; names from `names.md`; 3 girls and 3 boys per pack as `nightly.py start` assigns them.
- Hebrew voice rules (lumebook-hebrew-voice skill): no dash of any kind, no semicolon, no hyphen or maqaf; no jargon or diagnosis words; no fake certainty; never "כל הילדים"; no brand, no book title, no AI mention.
- Cover (slide 1): the loud true hook, headline up to 3 lines of up to 18 characters, the child faces the viewer with an exaggerated expression (`image` on the option, as now).
- Last slide: the save CTA exactly as now (packs with `cta_style` `save_for_later`; since 30 Oct 2026 new packs use the book link CTA, section 7): headline `תשמרי את הפוסט` / `תשמרו את הפוסט`, body `לפעם הבאה ש...` about the child (הוא/היא), up to 5 words.
- Caption: the child's voice, line 1 restates the hook, value lines ask the parents for something, the bridge line `ובערב אפשר להמשיך עם סיפור שבו אני הגיבור/ה`, last line = the CTA word for word. `post_text` follows the caption with one emoji on the hook line and one on the CTA line only.

## What changes

### 1. Each option has a structure, not a list of 8

`option.structure` is one of:

| structure | how it reads | labels (`label` on slides) |
|---|---|---|
| `before_after` | "פעם" (2 to 3 slides of how it was), "ואז" (the change), "ומאז" (3 to 5 slides of what the child does now and why), one slide of what brings back "פעם", a turn back to the parents | `פעם`, `ואז`, `ומאז`, free text |
| `letter` | a letter from the child: slide 2 headline `אמא שלי,` or `אמא ואבא שלי,`, the following slides have no headline (body only), the last letter slide ends with the signature line `**אוהב, NAME**` / `**אוהבת, NAME**`. Rendered on a cream sheet | none |
| `thoughts_answers` | slide 2 sets up ("אני רואה איך אתם מסתכלים עליי..."), then each slide: NO label (since 03 Dec 2026, Yarin: no `אתם חושבים:` / `את חושבת:` / `## אני עונה:`), headline = the parent's thought in ״...״, body = the child's answer, then `## מה יעזור לי:` (the only label kept); no `ואחרונה:` either (03 Dec 2026) | as described |
| `one_minute` | one hard moment slowed down, second by second, then what helps after | `הדקה מתחילה`, `עשר שניות`, `עשרים שניות`, ..., `בערב` |
| `one_day` | one day of the child by the clock, morning to bed | `07:30, בבוקר`, `13:30, בדלת`, ..., `20:00, במיטה` |
| `short_list` | a short list, 3 to 5 points only, each point slide with label `N: short title` and a monologue body; neighbouring point slides use different shapes (see 3) | `1: ...` to `5: ...` |

Per pack (6 options): at least 4 different structures, none more than twice, `short_list` at most once, and the three options of one topic use three different structures. The cover never promises "N דברים" unless the structure is `short_list`.

### 2. Slides

- 9 or 10 slides per option: cover, 7 or 8 story slides, the CTA (30 Oct 2026: Instagram through Postiz takes at most 10 images; packs written before then may have up to 12, and one story slide is dropped when such an option is produced). Roles: `hook` (slide 1), `beat` (story slides), `turn` (optional, the slide that turns back to the parents just before the CTA), `story_cta` (last).
- Slide fields: `number`, `role`, `headline` (may be `""` only on `letter` body slides), `body`, optional `label` (up to 28 characters), and `scene` on every slide from 2 to the last (the picture brief for that slide, see 4).
- Slide 1 `body` is the cover pill: up to 34 characters (for example `מה היה פעם, ומה קורה לי עכשיו`).
- Story slides carry 15 to 50 words (headline + body, markup not counted). This replaces the 25-word cap for story packs.
- Lines are broken by hand: every body line at most 38 characters and 12 words (markup not counted), so the renderer never wraps a line itself. Headlines up to 2 lines of up to 26 characters.

### 3. Body markup and slide shapes

- `## text` alone on a line: a small gold label (up to 26 characters), for example `## מה יעזור לי:`, `## מה אתם רואים:`, `## מה קורה לי בפנים:`, `## אני עונה:`.
- `> ״...״` alone on a line: a cream card with a sentence the parent can say. At most one per slide.
- `**word**`: gold emphasis, at most 2 per slide (her heavy-bold words).
- An empty line: a paragraph gap.

Shapes to rotate inside a carousel so no two neighbouring story slides look alike: a short monologue; short beats on their own lines ("אתמול הוא היה פה. / היום הוא איננו."); `## מה אתם רואים:` then `## מה קורה לי בפנים:`; a sentence to say on a card; the parent's question as the headline.

### 4. One picture per slide

- `option.image` stays the cover brief (slide 1) and `option.character_anchor` stays the characters. Every slide from 2 to the last has `scene`: `{"action": "...", "setting": "..."}` in English, one concrete moment that matches that slide (same characters, same home, 3D animated). The CTA slide's scene is a calm, warm resolution.
- Every scene keeps the upper third of the frame calm (a wall or soft background, no faces or hands there) and asks for no words, letters or numbers anywhere.
- **Since 30 Dec 2026 the pictures are made in ChatGPT in Chrome, free, never the API** (README 2b); mentions of the OpenAI API below are history.
- Production makes the cover first and every other slide from the approved cover as the reference image (same characters). Since 03 Nov 2026 the OpenAI Images API makes them and is the only picture source (README section 2b, `scripts/openai_generate.py`, settings in `scripts/openai_models.json`): the cover by text-to-image, the other slides as edits of it. Every stage that spends first shows its estimated tokens and cost and waits for Yarin's budget and yes.

### 5. Facts

- Every "מה יעזור לי" (or `## אני עונה:`) action and every statement about why a child does something is listed in `claims` with its slide number and source ids, as now.
- The child's story lines (what happened at 13:30, what the room looked like, how it felt) are the imagined voice of this one child: no claim needed, but never a statement about children in general.

### 6. The look

`compose_slides.py --look story` (the default for story packs): Lotem's text treatment in lumebook.com's palette and font: an ink #0B0518 veil over each slide's picture, cream #F8F0E1 type in Varela Round (the site's font, `assets/fonts/VarelaRound-*.woff2`), gold #E6B762 tags, labels, emphasis and save button, soft gold #F3D9A1 for quoted speech, a cream card for `> ` lines, the cover pill in gold, the letter structure on a cream sheet in ink. No logo, handle or swipe arrow. Reference implementation: `media/projects/2026-10-29-lotem-format-carousels/render.py`.

### 7. The book link CTA over the booklet (Yarin, 30 Oct 2026)

Yarin, after the Lotem CTA and caption study (`research/lotem-lerner-carousels/README.md`): "i want the cta to point to a book that might help them with x problem and then theyll get a link to the website"; the wording and the look the same afternoon ("אפשר גם לעזור להם עם X בעזרת ספר מותאם אישית / תכתבו X ואשלח לכם קישור להכנת הספר", an open booklet "with a realistic image of the kid inside a small circle in the corner", "straight short arrows", "bigger, add a thin black outline"), then "great implement in novembers batch". The approved reference: `approved/2026-12-06-kid-1/final/09.png`.

A pack has it with `"cta_style": "book_link"` at the top level, or one option with its own `"cta_style": "book_link"` (the 14 produced November carousels were moved one by one; the other options of their packs keep the save CTA). The validator then replaces the save for later and save and share rules with these.

- `cta`: two sentences on two lines, `carousel_lib.book_link_cta(problem, word, addressee)`: `אפשר גם לעזור להם עם הגמילה מהמוצץ בעזרת ספר מותאם אישית.` then `תכתבו "מוצץ" ואשלח לכם קישור להכנת הספר` (mom: `תכתבי`, `ואשלח לך`). The problem is the topic's everyday problem in 1 to 3 words, one headline line of 26 characters at most with `עם`.
- The caption ends with both lines (one line each); post_text ends the CTA line with 📖 instead of 🔖.
- Slide 10 is only the CTA: headline `אפשר גם לעזור להם / עם <problem> / בעזרת ספר מותאם אישית.`, body `תכתבו "<word>" / ואשלח לכם קישור להכנת הספר` (`book_link_slide`), the word in gold.
- `code_word`: the topic's own word (מוצץ, אח, עוגה), one word, never `ספר` (MeBook uses it) or `לומי`, the same on every book link option of a topic.
- Nothing of it before slide 10 or before the caption's last two lines. No brand, no catalogue title, no web address: the link to the website goes in the DM Yarin (or an automation he sets up) sends to each commenter. Nothing sends DMs yet.

**The booklet** (`option.booklet`, made at production, not in the pack):

- `RUN_DIR/booklet/booklet.png`: an OpenAI image edit (`openai_models.json` model, wide 1536x1024), the run's cover picture as the reference: an open picture book from above, the pages edge to edge, the left page a 3D illustration of the same child in the topic's scene with the face turned to the viewer, the right page blank. `RUN_DIR/booklet/kid.png`: the same model, square 1024x1024, a realistic close-up photo of a child who looks like the cover's child. Prompts: `booklet_cta.py --prompts "<scene>"`. Both cost money like any picture: ask Yarin for a budget and show the estimate first (Yarin's rules for the key, 03 Nov 2026).
- `booklet`: `page_text` (up to 3 lines of 21 characters, set by Claude in Varela Round on the blank page, never asked of the model), `crop` ([x, y, w, h] of the two pages inside booklet.png, the spine in the middle), `face` ([x, y] of the child's face in that crop, 0 to 1, and an optional arrow scale, 0.5 for a small face). Look at the picture with a grid to set them.
- The slide (`compose_slides.booklet_html`): the last slide's own picture behind, a soft dark band above the booklet, the booklet in 3D since 31 Oct 2026 (Yarin: "the booklet in the last slides should look more 3D like but not like a book, its a booklet"): the crop of booklet.png lies open and tilted back, about 950 px wide from y 620, each page cut into strips that bend down into the fold (`BOOK_STRIPS`), the far edge narrower than the near one, two thin sheet edges and the soft cover under the pages and a soft shadow, all drawn from the same picture (CSS matrix3d, no new picture). The page text sits on the white page and bends with it, the photo in a 230 px white ringed circle over the booklet's top right corner, and two straight yellow arrows (#FFC21A, thin black outline): one at the child's face in the illustration, one up at the photo's chin. The CTA text shrinks to fit above the circle (66 to 50 px).
- One command per produced carousel: `python3 scripts/booklet_cta.py RUN_DIR --problem ... --word ... --page "a|b|c" --crop x,y,w,h --face x,y[,k]` or `--spec booklets-YYYY-MM.json`. It backs up to `versions/booklet-N/`, writes approved.json and the pack option, validates the pack and re-exports only the last slide. It never touches Postiz.
- In Carousel Machine (31 Oct 2026: "add it all to the carousel machine, let me edit the text inside the book as well"): the carousel's last slide shows at its real layout, with "הטקסט בתוך הספר" editable beside it (one line per page line, live preview); the CTA field edits the problem and the word. Save, then "ייצוא מחדש אחרי עריכה" rebuilds the slides (no new pictures). The booklet pictures themselves are still made by Claude with fal.
- Checks: `lib.book_link_cta_issues`, `lib.booklet_issues`, `tests/test_book_link.py`, `tests/test_facebook_post.py` (the 3D geometry).

### 8. Disclaimers and the Facebook post (Yarin, 31 Oct 2026)

"also add in the captions this: *לא מהווה ייעוץ רפואי/תחליף לייעוץ רפואי ולא מהווה המלצה לפעולה כלשהי. בכל ספק יש לפנות לגורם רפואי מוסמך / and on the slides whats written in the attached picture", and "i need the facebook posts to be written more like engaging and converting facebook posts, their image without text on them and the right aspect ratio. also the cta should just refer people to the link https://lumebook.com/IL/he?utm_source=facebook&utm_medium=social".

- **On every slide from slide 2** (Yarin, the same day: "i want the disclaimer only from the second slide"; slide 1 is the thumbnail): `lib.SLIDE_DISCLAIMER` ("אין במוצג או באמור כדי להוות תחליף לייעוץ רפואי או המלצה לפעולה...") in small Varela Round at the foot of the slide over a soft dark band. Fixed wording, added by `compose_slides`, never written in a pack.
- **No disclaimer after the written caption since 26 Nov 2026** (Yarin: "remove the disclaimer ... from all future posts"). From 31 Oct to 26 Nov 2026 `lib.CAPTION_DISCLAIMER` went after a blank line in `final/caption.txt` and in both Postiz texts; now `final/caption.txt` and both Postiz texts go out without it, and `lib.strip_disclaimer` takes it off any text written before then (old caption.txt, postiz-text.json, facebook.txt).
- **The Facebook post** is its own text, written by Claude at production (not in the pack): `RUN_DIR/facebook/facebook.txt`. The shape: a hook line that stops the scroll (the moment, often the child's line) ending with one emoji; two lines on what is going on; "כמה דברים שאפשר לנסות:" with 3 to 5 tips taken from the carousel's own sourced lines; the bridge in the slide CTA's words ("ואפשר גם לעזור להם עם X / בעזרת ספר מותאם אישית, שבו הם הגיבורים. / עם השם שלהם, ודמות שנראית כמוהם. / התצוגה המקדימה בחינם, ומשלמים רק אם אהבתם." as checked on lumebook.com/IL/he); then "להכנת הספר 👇" and the link alone on the last line (`shared/facts.json` postiz.facebook_link). 45 to 160 words, the voice rules of the carousels, two emojis (hook and CTA), no comment word, no brand name. Check: `lib.fb_post_issues`.
- **Its picture** is slide 1 as exported, with its text, 1080 x 1350 (Yarin first asked for the picture without text, then the same day: "add the text back to the facebook images"). The facebook/ folder sits beside final/, so a re-export keeps the text.
- Carousel Machine: the Facebook card in "איך זה ייראה" shows slide 1 and the text, and the text is editable there (saved after the same check). A run without facebook.txt keeps the old Facebook post (slide 1 with the slides written out).
- Postiz: `postiz_export.py` sends the Facebook text over slide 1 with the Instagram slides; changed slides are uploaded again (a stamp in postiz.json). A post already in Postiz is changed only with Yarin's OK: `postiz_export.py RUN_DIR --replace` sends it again at the same date and status, then deletes the old post.

### 9. December 2026: one topic, five versions, save only (`format: "one_topic_mix"`)

Yarin, 30 Nov 2026: "i want a months worth of content for december, 3 times a week, 5 different versions for each / dont forget carousel structure, hooks, ctas. if we have new rules for that read it. dont forget RTM and awerness for lumebook, i want the cta to be save and nothing else, educational, informative". Asked the same day, he chose: a mix of voices (3 versions in the child's voice, 2 informative), the brand on the save slide only, and Sunday, Tuesday and Thursday (the evening slot of `sites/content-calendar/posting-hours.json`). The theme of the month, from the November results ("lets focus on new things in the kids lives"): **a new thing in the child's life**, one per day (`topic-bank.md`, the 14 rows added on 1 Dec 2026).

Posting days and topics (one pack each, `drafts/DATE/pack.json`):

| date | topic id | RTM / calendar tie-in |
|---|---|---|
| Tue 01 / 12 | `first-hanukkah` | Hanukkah starts the evening of 04 / 12 / 2026 (`shared/facts.json` key_dates) |
| Thu 03 / 12 | `hanukkah-break-home` | the Hanukkah break from gan and school (RTM opportunity "חופשת חנוכה בגנים ובבתי הספר") |
| Sun 06 / 12 | `first-gan-party` | Hanukkah parties at gan, the first week of Hanukkah |
| Tue 08 / 12 | `big-kid-bed` | none needed |
| Thu 10 / 12 | `first-thunderstorm` | the start of winter (RTM opportunity "תחילת החורף", 07 to 21 / 12) |
| Sun 13 / 12 | `back-after-break` | back to gan after Hanukkah, which ends 12 / 12 / 2026 |
| Tue 15 / 12 | `first-haircut` | none needed |
| Thu 17 / 12 | `new-babysitter` | none needed |
| Sun 20 / 12 | `moving-home` | none needed |
| Tue 22 / 12 | `first-night-grandparents` | none needed |
| Thu 24 / 12 | `new-sibling-first-meeting` | none needed (new-sibling topics reached the most people in October and November) |
| Sun 27 / 12 | `first-loose-tooth` | none needed |
| Tue 29 / 12 | `first-playdate-away` | none needed |
| Thu 31 / 12 | `first-dry-nights` | none needed |

The pack (everything in sections 1 to 6 holds unless said here):

- Top level: `schema_version` 3, `format: "one_topic_mix"`, `copy_style: "story"`, `cta_style: "save_for_later"`, `voice_style: "to_parents"`, `cast: "mom_child"`, one `topic` (id from the table, `title_he`, `reason` naming the RTM tie-in), no `topics`. `product_facts`: at least one fact checked on lumebook.com that day (the brand line on the save slide rests on it).
- Directions (since 1 Dec 2026, Yarin: "3 child + 3 expert"; six versions a day): `kid` with kid-1, kid-2, kid-3 (the child tells mom, every rule of the child's voice) and `expert` with expert-1, expert-2, expert-3 (an informative voice to mom: what is going on and what helps, every "what helps" line and every statement about children a `sourced_fact`, `expert_frame` `evidence_based_take`).
- **Cast: the mother and one child, no names (Yarin, 2 Dec 2026: "dont use spesific name / mother and boy/girl (randomize)"; `cast: "mom_child"`).** `child_name` is empty: the copy never names the child, not in a quoted sentence, the letter's signature (`אוהב, הבן שלך` / `אוהבת, הבת שלך`) or the caption; say בן 3, בת 4, הילד, הילדה, or nothing (a sentence for mom to say starts without a name: ״הנרות דולקים, ואנחנו איתם״). `addressee` is always `mom` (feminine singular: את, תני, תשמרי; the thought label `את חושבת:`, the letter opens `אמא שלי,`); never אתם, אמא ואבא or אבא. The pictures show the mother and the child only: `character_anchor.parent` is the mother, and no scene names a father, dad or the parents (grandparents and other children stay where the topic needs them). The validator checks all of it (`validate_pack.cast_issues`; any names.md name in the copy is a warning to look at).
- Educational first: every option teaches. Each one gives at least three concrete things to do or say (a sentence on a `> ` card, a ten second action, a number), each mapped to a source with a verbatim quote. No fake certainty, no diagnosis words.
- Structures: three different ones in each direction and at least five different ones across the six. The informative three use only `short_list`, `before_after`, `one_minute` or `one_day` (the letter and the answers belong to the child). At most one `short_list` in the pack.
- Children: each option's child is a boy or a girl drawn at random (`lib.random_genders`, 2 Dec 2026: "randomize"); no 50/50 split and no girl and boy in each direction any more.
- **Fear is the hook (1 Dec 2026, Yarin: "on all carousels use fear as the main motivator of the hook to continue reading", tried first on 01 / 12 expert-1 and kid-2).** Every cover opens with a real worry about the child's moment that makes the parent swipe to see how to handle it: a danger within reach (״החנוכייה שלכם / בגובה של היד / של בן 3?״), what the child does not yet know (״אני לא נוגע בנר / כדי לעצבן אתכם / לא יודע שזה שורף״), what can go wrong in the first minute. Guardrails that stay: the fear is true (a fact on the cover is a sourced_fact on slide 1 or 2), it is about the child's situation and never the parent's failing (no shame, no "you are doing it wrong", nothing from HOOK_BANNED such as «לפני שיהיה מאוחר» or «אם את לא»), it is never invented or exaggerated, and the carousel answers it by the payoff slide. Caption line 1 restates the fear in other words. This replaces "the parent is never scared" (hook-bank.md) for these packs.
- Hooks: the slate is `hook_slate.kid` (k1 to k4) and `hook_slate.expert` (e1 to e4), each candidate scored as in hook-bank.md, exactly one candidate `used_by` each option, kid formulas for kid, expert or both formulas for expert. The cover is the loudest true thing the topic allows and says what the viewer gets.
- CTA: the save for later CTA and nothing else (Yarin: "i want the cta to be save and nothing else"): `תשמרי את הפוסט לפעם הבאה ש...` (mom; `תשמרו` only in packs before 2 Dec 2026), the moment about the child (הוא / היא), up to 5 words, the same line for every option of that gender. No comment word, no link, no share, no follow, no booklet. No story bridge line in the caption either (`ובערב אפשר להמשיך עם סיפור...`, which the story packs of November carried): the line before the CTA is a value line, and the validator rejects the bridge in these packs.
- Awareness: `brand_on_cta: true` on every option. The export draws לומיבוק under the save button (`compose_slides.py`, `lib.BRAND_HE`); the brand is never written in a slide, the caption or post_text.
- Check: `python3 scripts/validate_pack.py drafts/DATE/pack.json --no-history` until VALID (writers in parallel never run `finish`, which writes `history.json`); Claude then runs `nightly.py finish` date by date.

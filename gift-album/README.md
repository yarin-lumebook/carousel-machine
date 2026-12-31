# Gift books for adults and photo albums

Carousels for LumeBook's two other products (25 / 12 / 2026). Yarin picked the look from 18 drafts ("i like these ones the most, no sticker ones"), then asked for the sticker drafts' texts in "the diverse design and realistic pictures" of those five, and for the machine to host all three products.

## The rules

- **Masculine and feminine** (Yarin, 28 / 12 / 2026). Each carousel says who it talks to in `reader`, decided by what it is about and who its pictures show: `she` (a woman or a daughter: את, לך, שלחי), `he`, or `all` (anyone: אתם, שלחו). A person in a picture gets their own gender in the words beside it (a woman taking the photo is מי שתמיד מצלמת), and the picture's prompt must show the gender the words use. `lint` stops words that talk to the reader in another form
- **Words and picture always agree** (Yarin, 30 / 12 / 2026: "make sure text and visual creative always go hand in hand and be aware of each other"). Grandma hands the bag to her granddaughter, so she says ״תיקחי לדרך״
  - Words said to one person in quotation marks (״תיקחי״, ״תתקשר״, ״את זוכרת?״): the slide's picture says who hears them, `"hears": "she"` or `"he"` in `pictures`. `lint` stops words in the other form, in the caption too, and warns when `hears` is missing. Zero warnings before Yarin sees it
  - `what_he` and `prompt` name who is in the picture (בחורה, אח, הבת), never "someone", whenever the words are about or to that person
  - The last slide too: "שלחו למי שאוגרת" beside a photo of a woman, "למי שאוגר" beside a man
  - `lint` reads words, it cannot see. After `render`, open every slide and read its words against its picture: who, how many, doing what, holding which book
- **Never cut the characters** (Yarin, 30 Dec 2026): ask for pictures from further away (knees up, space above every head), and match the slide's frame shape where you can (`say` slides: landscape 3:2). The slide page resizes each frame to its picture's own shape (`whole()` in `scripts/gift_album_slides.html`); never crop a person and never fill with a blur.
- **Clear without reading** (Yarin, 30 / 12 / 2026: "i need the text for the carousels to be extremely clear and the images to be crystal clear so you wont even need to read anything to understand"). Each picture shows the people doing the thing the slide says, never an object standing in for it (a bag alone, a stack of boxes alone) and never a joke the picture cannot show ("a different version for mom"). The words say who does what in one reading. Cover the words and say what happens; if you can't, change the picture. `what_he` describes that action
- **Casual and funny** (Yarin, 28 / 12 / 2026). Write like a friend talking, with a real joke on the slide, never like an AI: say מישהו / מישהי, never בנאדם (`lint` stops it).
- Realistic photos of made up people, never stickers, never a cartoon. Looks (one per carousel, `look_he`): printed photos, "which type are you" with sample covers, storybook pages, one big photo, then vs now, inside a phone, a WhatsApp chat, a dictionary, notes.
- **The product shown belongs to the carousel** (Yarin, 29 / 12 / 2026: "if you show the product, the product needs to be updated related to the context of the content itself"). Never the same stock family on every album.
  - Album: the product slide is drawn automatically as the open album with this carousel's own photos on its pages (`scripts/album_mock.py`, free). `"album_pages": ["c", "p5", "p3"]` on the slide picks which three (left page, right top, right bottom)
  - Gift book: the cover and title in the picture must be about the person or group the carousel is about. Check it by eye; a store photo of someone else's book does not count
- 10 slides at most (Postiz). No periods, no price, no code, no word about AI, no "order by" date. Only the last slide asks, and it asks to send it to a person.
- The caption: the title and an emoji, the list, the 💌 line, hashtags last. It follows slide edits when Yarin presses Produce (`scripts/caption_sync.py`). Facebook gets slide 1 with the same text and a link to the product's page (tagged when it is sent).
- `python3 scripts/gift_album.py lint` checks all of it.

## Files

| Path | What |
|---|---|
| `carousels/ID.json` | One carousel: product (`gift` or `album`), title, look, season, tags, slides, caption, its pictures and what each one shows. `until`: the last day it still makes sense |
| `pictures/ID/NAME.jpg` | Its photos; `pictures/library/` is shared (store photos, sample covers). On disk only |
| `sheets/sNNN.json` | What each ChatGPT sheet asks for; four photos in a 2 by 2 grid, the PNG next to it |
| `slides/ID/` | The drawn slides, once the pictures exist. `runs/ID/` is a production: slides, captions, ZIP |

## A new carousel, start to end

**Text first, like the kids' books** (Yarin, 26 / 12 / 2026: "you made high fidelity examples unlike the kids books which first give me the text and then spends the time and chatgpt tokens for production, fix that"). No picture is made for an option he has not picked.

1. Write `carousels/ID.json` (copy one with the look you want; `ID` is a number and a few words). Each picture gets only `what_he`, a few Hebrew words on what it shows. Read `gift_album.py ideas` first, so no idea repeats
   - Read every cover aloud, alone, with no context: "קבוצת המתנה" is also a waiting group, "בצל" is also an onion, "בישיבה" is also a meeting
   - One child, one parent or one friend keeps the same gender and number through the whole carousel
   - The joke must not already be in another carousel here (parking, being late, the bag of bags were used up on 26 / 12 / 2026)
   - A baby is never shown asleep on or beside a sleeping adult, and never next to a hot drink
2. `gift_album.py lint ID` (the house rules) and `gift_album.py check ID` (do the words fit the slides; nothing is kept)
3. Put `gift-album/ID` in a day's `options` in `week-mix/mix-YYYY-MM.json`. The page shows it as text cards, editable, marked "טקסט". Stop here
4. **Yarin picks it** ("להפיק" on the page). It waits in "מחכה לתמונות מ-ChatGPT"
5. Write the English `prompt` of each picture with its slide's words open beside you (the same man, woman or group the words speak to), then `gift_album.py sheets`: it plans only the picked carousels, four photos to a sheet, and refuses the rest. Make each sheet in ChatGPT in Chrome (free, Yarin's account; about 45 sheets in a row use up its quota for some hours), save it as a PNG, then `gift_album.py import sNNN FILE.png`
6. `gift_album.py render ID`, and look at every slide, words against picture. Then "להמשיך" on the page finishes it: slides, captions, ZIP. Free

The first 39 (25 / 12 / 2026) were made before this rule: 26 have all their pictures, 13 only a cover and show as text. 40 to 75 (26 / 12 / 2026) are words only.

In ChatGPT: its message box sometimes shows a suggested message of its own. Clear the box before typing, and check that the picture really started before waiting for it.

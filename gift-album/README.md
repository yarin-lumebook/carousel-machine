# Gift books for adults and photo albums

Carousels for LumeBook's two other products (25 / 12 / 2026). Yarin picked the look from 18 drafts ("i like these ones the most, no sticker ones"), then asked for the sticker drafts' texts in "the diverse design and realistic pictures" of those five, and for the machine to host all three products.

## The rules

- Realistic photos of made up people, never stickers, never a cartoon. Looks (one per carousel, `look_he`): printed photos, "which type are you" with sample covers, storybook pages, one big photo, then vs now, inside a phone, a WhatsApp chat, a dictionary, notes.
- 10 slides at most (Postiz). No periods, no price, no code, no word about AI, no "order by" date. Only the last slide asks, and it asks to send it to a person.
- The caption: the title and an emoji, the list, the 💌 line, hashtags last. Facebook gets slide 1 with the same text and a link to the product's page (tagged when it is sent).
- `python3 scripts/gift_album.py lint` checks all of it.

## Files

| Path | What |
|---|---|
| `carousels/ID.json` | One carousel: product (`gift` or `album`), title, look, season, tags, slides, caption, its pictures and what each one shows. `until`: the last day it still makes sense |
| `pictures/ID/NAME.jpg` | Its photos; `pictures/library/` is shared (store photos, sample covers). On disk only |
| `sheets/sNNN.json` | What each ChatGPT sheet asks for; four photos in a 2 by 2 grid, the PNG next to it |
| `slides/ID/` | The drawn draft the page shows. `runs/ID/` is a production: slides, captions, ZIP |

## A new carousel, start to end

1. Write `carousels/ID.json` (copy one with the look you want; `ID` is a number and a few words), then `gift_album.py lint`
2. Put `gift-album/ID` in a day's `options` in `week-mix/mix-YYYY-MM.json`
3. `gift_album.py sheets` plans the missing photos, four to a sheet. Make each in ChatGPT in Chrome (free, Yarin's account), save it as a PNG, then `gift_album.py import sNNN FILE.png` cuts it into the carousel's photos
4. `gift_album.py render ID` draws it, and look at every slide
5. Yarin grades and picks on the page. Producing is free

In ChatGPT: its message box sometimes shows a suggested message of its own. Clear the box before typing, and check that the picture really started before waiting for it.

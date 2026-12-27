# The three products in one week

Yarin, 25 / 12 / 2026: "kid book carousels 40% of the week, adult books 40% of the week and photo albums 20%", with "as many different options for each day they are supposed to be uploaded".

One carousel a day, Sunday to Thursday: Sunday kids, Monday gift book, Tuesday album, Wednesday gift book, Thursday kids. `mix-YYYY-MM.json` is one month: the days, the product, the hour and the options each day starts with. The page opens on it (the month menu still has the older batches), and the content calendar shows each day.

- **Pick one, the rest move on.** Once a day has its carousel, or has passed, what was not picked moves to the next open day of the same product, up to 8 on a day. What Yarin graded 1 or 2 stays behind, and so does a kid topic that already went up and a carousel whose `until` has passed
- Nothing here is stored twice: the moves are worked out each time from the grades and the productions (`scripts/week_mix.py`)
- `python3 scripts/week_mix.py status` shows the days; `new YYYY-MM` makes the next month's days, empty, ready for options
- A kid option keeps its own files under the date of its pack; the day in this plan is its production's `plan_date`
- Aim for 6 options on every gift book and album day, all of them text only until one is picked (`gift-album/README.md`)

# Approval sheet · kid-3 · 2026-12-03

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
אני לא נתלה עלייך  
כדי להציק לך,  
אני אבוד בלי הגן  
ומה עוזר לי בשבוע של חופש חנוכה  

**2 · beat**  
שבוע בלי גן,  
רק את ואני  
אני רואה איך את מסתכלת עליי  
כשאני נתלה עלייך כל חמש דקות.  
את עייפה, ואני מבין.  
אבל אני לא מציק בשביל להציק.  
בלי הגן, אני פשוט לא יודע מה עושים.  

**3 · beat**  
״הוא ישתעמם בלי הגן״  
החופש לא משעמם לי.  
מה שקשה לי זה יום בלי סדר.  
## מה יעזור לי:  
שתגידי לי כבר בבוקר מה התוכנית,  
ואז אני יודע מה מחכה לי.  

**4 · beat**  
״קצת מסך לא יזיק לו״  
קצת זה באמת בסדר.  
אבל אחרי הרבה מסך, קשה לי לקום.  
## מה יעזור לי:  
> ״עד שעה של מסך, ואז יוצאים החוצה״  
ואז באמת יוצאים.  

**5 · beat**  
״הוא צריך להירגע בבית״  
אני דווקא נרגע אחרי שרצתי בחוץ.  
## מה יעזור לי:  
לצאת החוצה כל יום, גם לקצת זמן,  
ולרוץ, לקפוץ ולטפס כמה שיותר.  

**6 · beat**  
״זה חופש, שיישן מאוחר״  
אני נרדם מאוחר, אבל קם מוקדם כרגיל.  
ואז כל היום אני עייף ועצבני.  
## מה יעזור לי:  
ללכת לישון קרוב לשעה של הגן,  
לא יותר משעה אחרי.  

**7 · beat**  
״אני צריכה למלא לו  
כל רגע ביום״  
לא צריך, אני גם אוהב לשחק לבד.  
רק תהיי קרובה, במטבח או על הספה,  
ותני לי לבחור דבר אחד  
שנעשה ביחד היום.  

**8 · turn**  
אמא, אני לא מחפש  
עוד משחק  
אני מחפש לדעת מה עכשיו, ושאת קרובה.  
כשיש לי את שני הדברים האלה,  
אני כבר פחות נתלה עלייך,  
ויותר **משחק לידך**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהוא בחופש בבית  

**כיתוב**  
אמא, אני לא נתלה עלייך כדי להציק. בלי הגן אני פשוט אבוד.  
אני לא יודע מה עושים היום.  
תגידי לי בבוקר מה התוכנית, ותוציאי אותי לרוץ כל יום.  
עד שעה של מסך, ובלילה מיטה קרוב לשעה של הגן.  
תשמרי את הפוסט לפעם הבאה שהוא בחופש בבית  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **25,087** (9,407 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.24** if every image passes QA first time
- Estimated maximum: **$0.71** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-03-kid-3/README.md` for the exact commands.

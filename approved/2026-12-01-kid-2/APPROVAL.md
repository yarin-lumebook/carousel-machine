# Approval sheet · kid-2 · 2026-12-01

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
אני לא נוגע בנר  
כדי לעצבן אותך  
אני פשוט לא יודע שזה שורף  

**2 · beat**  
השנה אני כבר גדול  
אני רואה איך את מסתכלת עליי  
כשאני מתקרב לחנוכייה.  
את מתוחה, ואני מבין למה.  
אבל השנה אני יודע מה זה חנוכה,  
ואני רוצה להיות חלק מזה, באמת.  

**3 · beat**  
״הוא קטן מדי בשביל זה״  
לגפרורים אני קטן, זה נכון.  
אבל לא קטן מדי לעזור.  
## מה יעזור לי:  
תני לי לסדר את הנרות לפני ההדלקה,  
והגפרורים יישארו אצלך, למעלה.  

**4 · beat**  
״אם הוא קרוב, הוא ייגע״  
אם אני יודע איפה לעמוד, אני לא נוגע.  
## מה יעזור לי:  
מקום קבוע שלי, צעד אחורה מהשולחן.  
והחנוכייה על משהו יציב,  
רחוק מהווילון ומהקצה.  

**5 · beat**  
״למה הוא לא יושב בשקט?״  
כי לחכות ליד נר זה המון זמן בשבילי.  
## מה יעזור לי:  
> ״הנרות דולקים, ואנחנו איתם.״  
ובינתיים שרים, או מסובבים סביבון.  

**6 · beat**  
״הוא יהיה עייף מחר״  
את צודקת. ערב ארוך,  
ובבוקר אני על הקצה.  
## מה יעזור לי:  
ללכת לישון קרוב לשעה הרגילה,  
לא יותר משעה אחרי.  

**7 · beat**  
״הוא עוד לא מבין  
מה זה חנוכה״  
אני מבין יותר ממה שנראה.  
תספרי לי בקצרה למה מדליקים,  
ומה יקרה בכל ערב, מי בא ומתי.  
ככה אני יודע **למה לחכות**.  

**8 · turn**  
תני לי מקום ליד האור  
תפקיד קטן לפני ההדלקה, מקום קבוע,  
מבוגר ליד הנרות עד הסוף,  
ושינה קרוב לשעה הרגילה.  
ככה אני לא ״השובב של החנוכייה״,  
אני **חלק מהחג**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שמדליקים איתו נרות  

**כיתוב**  
אמא, הנר מושך אותי, ואני לא יודע כמה הוא חם.  
אני רוצה להיות חלק מהחג, באמת.  
תני לי לסדר את הנרות, והגפרורים יישארו אצלך.  
תני לי מקום קבוע, ותישארי ליד הנרות עד הסוף.  
תשמרי את הפוסט לפעם הבאה שמדליקים איתו נרות  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **25,065** (9,385 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.24** if every image passes QA first time
- Estimated maximum: **$0.71** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-01-kid-2/README.md` for the exact commands.

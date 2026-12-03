# Approval sheet · kid-1 · 2026-12-13

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
אמא, אחרי חנוכה  
אני לא בוכה בגן  
כי רע לי שם  
רק שכחתי איך נפרדים. מה יעזור לי  

**2 · beat**  
הבוקר הראשון אחרי חנוכה  
שבוע שלם היינו ביחד בבית.  
סופגניות, פיג׳מות, בלי למהר לשום מקום.  
והיום, ליד השער של הגן,  
אני נצמדת לך לרגל.  
אני רואה איך את מסתכלת עליי,  
ואני יודעת מה את **חושבת**.  

**3 · beat**  
״היא כבר הייתה רגילה לגן״  
הייתי. ואז היה לי שבוע שלם איתך.  
## מה יעזור לי:  
שנדבר בערב על הבוקר של מחר,  
מי מחכה לי בגן, ובמה אני **אשחק**.  

**4 · beat**  
״עוד חיבוק אחד, ואז אלך״  
בכל חיבוק נוסף, הפרידה מתחילה לי מחדש.  
## מה יעזור לי:  
חיבוק אחד, נשיקה, ״ביי״,  
ואז את **הולכת**.  

**5 · beat**  
״אולי אחזור להציץ בה״  
כשאת חוזרת, אני מתחילה לבכות שוב.  
## מה יעזור לי:  
שתלכי כשאמרת שאת הולכת,  
ושתחזרי בדיוק **כשהבטחת**.  

**6 · beat**  
״אני אבוא בשלוש וחצי״  
אני לא יודעת מתי זה שלוש וחצי.  
## מה יעזור לי:  
משפט שאני מבינה:  
> ״אני באה אחרי המנוחה, לפני הגינה.״  

**7 · beat**  
״אולי היא לא מוכנה לחזור״  
אני רק צריכה כמה בקרים.  
אל תוותרי לי על הגן בגלל הבכי,  
ותספרי לגננת שקשה לי הבוקר,  
ככה היא תדע לעזור לי **להיכנס**.  

**8 · turn**  
אמא, אני אוהבת את הגן שלי  
אחרי שבוע שלם איתך, קשה לי להתחיל שוב.  
אני רק צריכה כמה בקרים  
לזכור איך **נפרדים**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהיא חוזרת לגן מחופש  

**כיתוב**  
אמא, אחרי חנוכה אני בוכה בשער, ולא כי רע לי בגן.  
פשוט שכחתי איך נפרדים.  
תדברי איתי בערב על מי מחכה לי מחר בגן.  
בבוקר תני לי חיבוק אחד, ואז תלכי.  
ותגידי לי מתי את באה, במילים שאני מבינה.  
תשמרי את הפוסט לפעם הבאה שהיא חוזרת לגן מחופש  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **25,538** (9,858 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.24** if every image passes QA first time
- Estimated maximum: **$0.71** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-13-kid-1/README.md` for the exact commands.

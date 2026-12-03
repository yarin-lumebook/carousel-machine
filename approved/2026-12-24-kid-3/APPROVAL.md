# Approval sheet · kid-3 · 2026-12-24

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
חיכיתי 9 חודשים  
לפגוש את אח שלי  
אמא, מה עוזר לי להתקרב אליו  

**2 · beat**  
פעם הייתי  
הכי קטנה בבית  
כולם שאלו אותי מה שלומי.  
סבתא הביאה לי במבה,  
ואת הקראת לי סיפור כל ערב.  
לא היה לי עם מי **להתחלק**.  

**3 · beat**  
וחיכיתי לתינוק  
המון זמן  
ציירתי לו ציור, ובחרתי לו בגד.  
אמרת לי שהוא יבכה הרבה,  
ושיהיה לך פחות זמן בשבילי.  
ואמרת שתאהבי אותי **כמו קודם**.  

**4 · beat**  
ואז נכנסתי לחדר שלך  
בבית החולים  
היו שם סבתא, דודה והמון קולות.  
כולם רכנו על התינוק.  
עמדתי ליד הדלת עם הציור,  
ואף אחד לא ראה **אותי**.  

**5 · beat**  
אני רוצה לגעת בתינוק,  
אבל מפחדת  
## מה את רואה:  
ילדה שעומדת רחוק מהעריסה.  
## מה קורה לי בפנים:  
אני רוצה לגעת, ולא יודעת איך.  
## מה יעזור לי:  
שתגידי לי מתי אפשר, ותראי לי איך.  

**6 · beat**  
כולם שואלים רק על התינוק  
כל מי שבא, מסתכל רק עליו.  
## מה יעזור לי:  
שתבקשי מהאורחים לשחק גם איתי,  
ולשאול אותי על הגן שלי.  

**7 · beat**  
כשאת מאכילה אותו,  
אני מחכה בצד  
אני יושבת רחוק ומסתכלת.  
## מה יעזור לי:  
שתקראי לי לשבת צמוד אלייך,  
ואולי גם סיפור בזמן שהוא אוכל.  
> ״בואי, יש פה מקום בשבילך״  

**8 · beat**  
כמה דקות כל יום,  
רק שלנו  
בלי טלפון, ובלי התינוק.  
אני בוחרת: פאזל, ציור או סיפור.  
ואז אני שוב הכי **שלך**,  
גם אם רק לרגע.  

**9 · turn**  
אני לא רחוקה ממנו, אמא  
אני רק צריכה עוד קצת זמן.  
תני לי להתקרב בקצב שלי,  
ותראי אותי גם כשהוא בחדר.  

**10 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהיא פוגשת תינוק חדש  

**כיתוב**  
אמא, חיכיתי לאח שלי חודשים, ובבית החולים לא הצלחתי להתקרב אליו.  
תגידי לי מתי אפשר לגעת בו, ותראי לי איך.  
תבקשי מהאורחים לשחק גם איתי.  
ותני לי כמה דקות כל יום, רק איתך.  
תשמרי את הפוסט לפעם הבאה שהיא פוגשת תינוק חדש  

</div>

## Images

- Images: **10**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 9 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **27,938** (10,338 prompt, 14,400 reference picture, 3,200 picture output)
- Estimated cost: about **$0.26** if every image passes QA first time
- Estimated maximum: **$0.79** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-24-kid-3/README.md` for the exact commands.

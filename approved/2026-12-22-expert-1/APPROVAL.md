# Approval sheet · expert-1 · 2026-12-22

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
לילה ראשון שלה  
אצל סבא וסבתא  
ואת לא שם לידה  
4 דברים קטנים לעשות כבר השבוע  

**2 · beat**  
הלילה הראשון שלה  
בלעדייך  
היא אוהבת את סבא וסבתא מאוד,  
ומכירה אותם טוב ביום.  
אבל לישון שם, במיטה אחרת ובחושך,  
זה **החלק החדש**.  
הנה ארבעה דברים קטנים לעשות לפני.  

**3 · beat**  
קודם צהריים,  
ורק אחר כך לילה  
לפני הלילה, תביאי אותה כמה פעמים  
לביקור קצר אצלם, בלעדייך.  
שעה אחת, אחר כך אחר צהריים שלם.  
ככה היא מתרגלת להיות **רחוק ממך**.  

**4 · beat**  
מה היא אורזת לתיק לילה?  
השמיכה שלה, הבובה שהיא ישנה איתה,  
ואם היא רגילה, גם אור לילה קטן.  
תני לה לבחור ולארוז אותם **בעצמה**.  

**5 · beat**  
אותו ערב, גם אצל סבתא  
מקלחת.  
פיג׳מה.  
צחצוח שיניים.  
אותו ספר מהבית.  
תשלחי לסבתא את הסדר, **בדיוק ככה**.  

**6 · beat**  
להגיד מתי את חוזרת,  
במילים שהיא מבינה  
״מחר״ זה רחוק לילדה קטנה.  
עדיף זמן שהיא מבינה:  
> ״אני באה בבוקר, אחרי שתישני.״  
ואז לבוא בדיוק **כמו שאמרת**.  

**7 · beat**  
פרידה קצרה, בלי לחזור  
חיבוק, נשיקה, ״להתראות״, ויוצאים.  
גם אם היא בוכה בדלת.  
כל חזרה לעוד חיבוק מאריכה את הפרידה.  
וסבא וסבתא יודעים להחזיק את **הרגע**.  

**8 · turn**  
ובבוקר, את בדלת  
כמו שאמרת  
כשאת חוזרת בזמן שהבטחת,  
היא לומדת שאפשר לישון שם בלעדייך,  
כי אמא **חוזרת**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהיא ישנה אצל סבא וסבתא  

**כיתוב**  
לילה ראשון שלה אצל סבא וסבתא, בלעדייך? יש 4 דברים לעשות לפני.  
קודם כמה ביקורים קצרים בלעדייך, ורק אחר כך לילה.  
השמיכה, הבובה ואור הלילה נכנסים איתה לתיק.  
אותו סדר ערב גם אצל סבתא.  
ומשפט שהיא מבינה: ״אני באה בבוקר, אחרי שתישני״.  
תשמרי את הפוסט לפעם הבאה שהיא ישנה אצל סבא וסבתא  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **25,287** (9,607 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.24** if every image passes QA first time
- Estimated maximum: **$0.71** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-22-expert-1/README.md` for the exact commands.

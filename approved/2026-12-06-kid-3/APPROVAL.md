# Approval sheet · kid-3 · 2026-12-06

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
״אמא, ואם אשכח  
את השיר במסיבה בגן  
מול כולם?״  
ומה עוזר לי כשכל העיניים עליי  

**2 · beat**  
אני שואלת אותך  
את זה כל ערב  
לפני השינה, במקלחת, באוטו.  
ואת בטח חושבת שאני סתם מתרגשת.  
אבל מסיבת החנוכה בגן מפחידה אותי,  
אז הנה מה שעובר לי בראש.  

**3 · beat**  
״היא תהיה בסדר,  
היא ילדה גדולה״  
בגן אני מסתדרת יופי.  
אבל במה זה משהו חדש לגמרי.  
## מה יעזור לי:  
שתגידי לי מה בדיוק יקרה שם,  
מי עולה ראשון ואיפה את יושבת.  

**4 · beat**  
״למה היא נבהלת  
מסתם שיר?״  
זה לא השיר, זה הרגע שאני עומדת מקדימה  
וכל העיניים עליי.  
## מה יעזור לי:  
שנתאמן בבית על 3 נשימות,  
פנימה עד 3, החוצה עד 3.  

**5 · beat**  
״למה היא לא אומרת  
מה מפחיד אותה?״  
אני עוד לא יודעת איך להגיד את זה.  
## מה יעזור לי:  
שתשאלי בשקט, בלי למהר,  
ותקשיבי לי עד הסוף.  

**6 · beat**  
״אולי פשוט  
לא נלך השנה״  
אני רוצה להיות שם, גם אם רק קצת.  
## מה יעזור לי:  
צעד קטן, אולי רק לעמוד בשורה  
ולשיר בשקט. וזה מספיק לשנה הזאת.  

**7 · beat**  
״את ביישנית  
בדיוק כמוני״  
כשאומרים עליי ״ביישנית״,  
אני מתחילה להאמין שזאת אני.  
## מה יעזור לי:  
שתספרי לי על פעם שגם את פחדת,  
ומה עשית אז.  

**8 · turn**  
ביום המסיבה,  
פשוט תהיי שם  
גם אם שכחתי מילה, וגם אם רק עמדתי.  
אני אחפש אותך בשורה השנייה,  
ואם תחייכי אליי,  
אני אחייך **רק אלייך**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שיש לה מסיבה בגן  

**כיתוב**  
אמא, אני מפחדת לשכוח את השיר במסיבה בגן, מול כולם.  
תגידי לי מה בדיוק יקרה, ותנשמי איתי עד 3.  
תשאלי מה מפחיד אותי, ותקשיבי עד הסוף.  
ואל תקראי לי ביישנית, גם לא בצחוק.  
תשמרי את הפוסט לפעם הבאה שיש לה מסיבה בגן  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,968** (9,288 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.24** if every image passes QA first time
- Estimated maximum: **$0.71** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-06-kid-3/README.md` for the exact commands.

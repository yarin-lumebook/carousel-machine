# Approval sheet · kid-3 · 2026-12-08

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
אמא, רציתי לספר לך  
למה אני קם בלילה  
מהמיטה של גדולים  
ומה עוזר לי להישאר בה עד הבוקר  

**2 · beat**  
אמא שלי,  
עברתי למיטה של גדולים.  
היא נמוכה, ואין לה סורגים בכלל.  
ביום היא הכי כיפית בעולם.  
אבל בלילה, כשהאור כבה,  
היא פתאום נראית לי **ענקית**.  

**3 · beat**  
אז אני קם ממנה ובא אלייך לסלון.  
לא כי אני לא עייף,  
אני פשוט בודק שאת עדיין שם.  
## מה יעזור לי:  
שתגידי לי שתבואי לבדוק מה שלומי,  
ושתבואי באמת.  

**4 · beat**  
ואם אני בכל זאת יוצא מהמיטה,  
אל תכעסי, ואל תתחילי לדבר איתי.  
## מה יעזור לי:  
שתחזירי אותי למיטה בשקט,  
עם משפט אחד:  
> ״לילה טוב, נשארים במיטה״  

**5 · beat**  
אני יודע שבא לי לבוא אלייך למיטה.  
אבל אם תיתני לי פעם אחת,  
אני ארצה את זה גם מחר.  
## מה יעזור לי:  
שתחזירי אותי למיטה שלי,  
גם כשאני מבקש **ממש יפה**.  

**6 · beat**  
ותגידי לי גם מה עושים בבוקר.  
מתי מותר לי לצאת מהחדר?  
## מה יעזור לי:  
לדעת מראש אם את באה להעיר אותי,  
או שאני בא אלייך כשאני מתעורר.  

**7 · beat**  
ואם בבוקר אני עדיין במיטה,  
תגידי לי שאת **גאה** בי.  
זה הרגע שאני הכי מחכה לו.  

**8 · beat**  
אני עוד לומד לישון במיטה של גדולים,  
וזה ייקח לי כמה לילות.  
תודה שאת מחזירה אותי כל פעם מחדש.  
**אוהב, הבן שלך**  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהוא יוצא מהמיטה בלילה  

**כיתוב**  
אמא, עברתי למיטה של גדולים, ובלילה אני קם לבדוק שאת עדיין כאן.  
תגידי לי שתבואי לבדוק מה שלומי, ותבואי באמת.  
ואם אני יוצא, תחזירי אותי למיטה שלי בשקט, עם משפט אחד.  
ותגידי לי מראש מתי מותר לי לצאת מהחדר בבוקר.  
תשמרי את הפוסט לפעם הבאה שהוא יוצא מהמיטה בלילה  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,558** (8,878 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.23** if every image passes QA first time
- Estimated maximum: **$0.70** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-08-kid-3/README.md` for the exact commands.

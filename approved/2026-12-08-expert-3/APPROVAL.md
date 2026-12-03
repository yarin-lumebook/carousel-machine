# Approval sheet · expert-3 · 2026-12-08

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
״ואם היא תיפול  
מהמיטה החדשה  
בלי הסורגים?״  
מה עושים בחדר לפני הלילה הראשון  

**2 · beat**  
היא טיפסה מעל המעקה  
בת שנתיים וחצי גילתה איך  
מטפסים החוצה ממיטת התינוק.  
לפי קליבלנד קליניק,  
נפילה מהמעקה העליון של מיטת תינוק  
היא בערך מטר ושלושים וחמישה.  

**3 · beat**  
ערב אחד, חבטה מהחדר  
רצת לחדר, והיא ישבה על השטיח וצחקה.  
לפי האקדמיה האמריקאית לרפואת ילדים,  
כשפעוט יודע לטפס החוצה מהמיטה,  
אולי הגיע הזמן **למיטה של גדולים**.  

**4 · beat**  
בינתיים, המזרן על הרצפה  
עד שהמיטה החדשה מגיעה,  
המזרן של מיטת התינוק יורד לרצפה.  
ואז מיטה נמוכה, בלי סורגים.  
וגם אם היא מתגלגלת החוצה ממיטה כזאת,  
זה בערך 60 סנטימטר, לא **מטר ושלושים**.  

**5 · beat**  
בודקים את החדר מהגובה שלה  
יורדים על הברכיים באמצע החדר,  
ומסתכלים מה היא רואה מלמטה.  
## מה בודקים:  
שקעים פתוחים,  
וילונות וחוטים שהיא יכולה להסתבך בהם,  
וחלון שלא נעול.  

**6 · beat**  
ומה עם השידה והארון?  
מחברים לקיר את השידה והארון,  
ושמים נעילת ילדים על המגירות,  
כדי שלא תטפס עליהן כמו על מדרגות.  
## ועוד דבר:  
מפנים רהיטים וצעצועים גדולים  
שהיא יכולה ליפול עליהם.  

**7 · beat**  
שער בראש המדרגות  
אם היא קמה בלילה ויוצאת מהחדר,  
צריך שער בראש המדרגות.  
ויש משפחות ששמות שער גם בדלת החדר.  
> ״בלילה נשארים בחדר שלך״  

**8 · beat**  
כל מה שאפשר לטפס עליו  
כיסא קטן ליד החלון, ארגז צעצועים,  
ערימת כריות.  
כל אחד מהם הוא כמו המעקה של פעם.  
## מה עוזר:  
בכל פעם שמשהו זז בחדר,  
לרדת שוב על הברכיים ולבדוק.  

**9 · turn**  
בלי סורגים  
השמירה עוברת לחדר  
מה שהמעקה עשה פעם,  
עושים עכשיו מיטה נמוכה  
וחדר שבדקת מהגובה **שלה**.  

**10 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהיא יוצאת מהמיטה בלילה  

**כיתוב**  
את חוששת שהיא תיפול מהמיטה, עכשיו כשאין לה סורגים?  
בינתיים המזרן על הרצפה, ואז מיטה נמוכה.  
שידה וארון מחוברים לקיר, ושער בראש המדרגות.  
ולבדוק את החדר מהגובה שלה, על הברכיים.  
תשמרי את הפוסט לפעם הבאה שהיא יוצאת מהמיטה בלילה  

</div>

## Images

- Images: **10**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 9 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **28,086** (10,486 prompt, 14,400 reference picture, 3,200 picture output)
- Estimated cost: about **$0.26** if every image passes QA first time
- Estimated maximum: **$0.79** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-08-expert-3/README.md` for the exact commands.

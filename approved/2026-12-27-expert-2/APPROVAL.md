# Approval sheet · expert-2 · 2026-12-27

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
תפסיקי למשוך לו  
את השן שמתנדנדת  
יש סיכון לזיהום  
3 דברים שעובדים יותר טוב  

**2 · beat**  
בן 6, והשן הראשונה שלו  
מתחילה לזוז  
בא לך לגמור עם זה מהר, נכון?  
חוט, משיכה קטנה, וזהו.  
אבל הכי טוב שהשן תיפול לבד,  
כשהשן הקבועה מתחת דוחפת אותה.  
הנה מה שכן **עוזר**.  

**3 · beat**  
לתת לשן ליפול לבד  
מותר לו לנדנד אותה עם הלשון.  
משיכה יכולה לגרום לזיהום.  
זה יכול לקחת עד כמה שבועות,  
וזה בסדר גמור.  

**4 · beat**  
להגיד לו את האמת מראש  
אולי דגדוג, אולי טיפה דם,  
וזה נגמר מהר.  
וכשהיא נופלת: מים לשטוף את הפה,  
ומגבת קרה על המקום, בעדינות.  
> ״זה נגמר עוד רגע, אני פה״  

**5 · beat**  
מתי הולכים לרופא השיניים?  
חניכיים אדומות או נפוחות מסביב.  
שן שנפלה אחרי מכה או נפילה.  
שן מאחור שזזה לפני הקדמיות.  
דם או כאב שלא נעצרים אחרי בערך שעה.  

**6 · beat**  
לשמוח איתו בגדול  
השן הראשונה היא רגע מרגש,  
גם לו וגם לך.  
תגידי לו שזה חלק מלגדול.  
והוא ממשיך לצחצח כרגיל,  
פעמיים ביום, שתי דקות.  

**7 · beat**  
שן שנבלעה זה לא נורא  
השן פשוט עוברת בגוף.  
והשן הקבועה תתחיל להופיע  
תוך כמה שבועות,  
ותגדל עד הסוף רק בעוד כמה חודשים.  

**8 · turn**  
פחות למשוך, יותר להכין  
הוא לא צריך שמישהו יוציא לו את השן.  
הוא צריך לדעת מה הולך לקרות,  
ושאת **לידו** כשזה קורה.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שיש לו שן מתנדנדת  

**כיתוב**  
משיכה של שן שמתנדנדת יכולה לגרום לזיהום.  
יש 3 דברים שעובדים יותר טוב.  
לנדנד כן, למשוך לא, ולתת לה ליפול לבד.  
להגיד לו מראש שאולי תהיה טיפה דם, ושזה נגמר מהר.  
ולדעת מתי הולכים לרופא השיניים.  
תשמרי את הפוסט לפעם הבאה שיש לו שן מתנדנדת  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,591** (8,911 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.23** if every image passes QA first time
- Estimated maximum: **$0.70** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-27-expert-2/README.md` for the exact commands.

# Approval sheet · expert-3 · 2026-12-15

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
מה שלא מספרים לך  
על תספורת ראשונה  
של בת 3  
הרעש והאורות יכולים להלחיץ אותה  

**2 · beat**  
בתספורת הראשונה  
היא בכתה כבר בדלת  
מכונה מזמזמת, אור חזק מעל המראה,  
וריח חריף של ספריי לשיער.  
לפי שירות הבריאות הבריטי,  
יש ילדים שהמספרה עצמה **קשה להם**:  
הרעש, האורות החזקים והריחות.  

**3 · beat**  
בכיסא היא רק רצתה לרדת  
הסינר מגרד, השערות נופלות על הצוואר,  
ומישהי שהיא לא מכירה  
נוגעת לה בראש מאחורה.  
היא לא יודעת **כמה זמן** זה עוד ייקח,  
אז היא זזה ובוכה.  

**4 · beat**  
לפני התספורת השנייה  
אמא שלה התחילה להכין אותה שבוע לפני,  
עם כמה עצות קטנות  
של שירות הבריאות הבריטי.  
והפעם, היא כבר **ידעה** מה מחכה לה.  

**5 · beat**  
קודם מכירים את המספרה  
מצלמים את המספרה ואת הספרית,  
ומסתכלים בתמונות בבית בערב.  
ויום לפני עוברים שם, רק להציץ.  
ככה מחר זה כבר **מקום מוכר**.  

**6 · beat**  
אוזניות עם שיר שהיא אוהבת  
ככה הרעש של המכונה ושל המייבש  
מגיע אליה חלש יותר.  
> ״שמים אוזניות. איזה שיר?״  
והזמזום נבלע **בשיר שלה**.  

**7 · beat**  
שעון חול ליד המראה  
שעון חול קטן על השיש  
מראה לה כמה זמן לוקח כל חלק.  
היא רואה את החול יורד,  
ויודעת **כמה נשאר**.  

**8 · beat**  
מה יכול להחזיר את הבכי?  
אצלה זה חזר כשהפתיעו אותה מאחורה.  
אז לפני כל כלי אומרים לה:  
> ״עכשיו מסרק, ועכשיו מספריים.״  
ואם היא בכל זאת זזה,  
עוצרים רגע, והיא קמה **לזוז** קצת.  

**9 · turn**  
את לא צריכה הכול בפעם אחת  
תבחרי מכאן דבר אחד,  
את מה שהכי קל לך,  
ותתחילי איתו בתספורת הבאה **שלה**.  

**10 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהיא מסתפרת  

**כיתוב**  
רעש, אור חזק וריח חריף, ובת 3 בוכה כבר בדלת של המספרה.  
מצלמים את המספרה ואת הספרית, ומציצים שם יום לפני.  
אוזניות עם שיר שהיא אוהבת, נגד הרעש של המכונה.  
שעון חול ליד המראה, ומשפט קצר לפני כל כלי.  
ואם קשה לה, עוצרים רגע וקמים לזוז.  
תשמרי את הפוסט לפעם הבאה שהיא מסתפרת  

</div>

## Images

- Images: **10**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 9 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **28,140** (10,540 prompt, 14,400 reference picture, 3,200 picture output)
- Estimated cost: about **$0.26** if every image passes QA first time
- Estimated maximum: **$0.79** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3/README.md` for the exact commands.

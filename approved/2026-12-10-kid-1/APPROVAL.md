# Approval sheet · kid-1 · 2026-12-10

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
אמא, כשיש רעמים  
כל בום נשמע לי  
כאילו הבית נשבר  
4 דברים שיעזרו לי ברעם הבא  

**2 · beat**  
בלילה היה רעם ענק  
ישנתי, ופתאום החלון נהיה לבן.  
ואז בום, והכול רעד.  
רצתי אלייך בלי נעליים.  
אני יודע שזה רק רעם,  
אבל הלב שלי עדיין **דופק**.  
ויש 4 דברים שיעזרו לי.  

**3 · beat**  
תספרי לי מה זה רעם  
ביום רגיל, כשהשמיים שקטים,  
תגידי לי שרעם יכול להישמע מפחיד,  
במיוחד כשהוא קרוב,  
אבל כשאנחנו בבית, אנחנו **בטוחים**.  
ככה הבום הבא כבר פחות מפתיע אותי.  

**4 · beat**  
תראי לי איפה יושבים בסערה  
רחוק מהחלון, על השטיח בסלון.  
שם אנחנו יושבים ביחד עד שזה נגמר.  
ואם אני נבהל, תגידי לי:  
> ״אנחנו בבית. אנחנו בטוחים.״  

**5 · beat**  
מי אחראי על הפנס?  
אני! תני לי לשים פנס ליד המיטה  
ולבדוק שהוא עובד.  
כשיש לי תפקיד,  
אני מרגיש **גדול**, ולא קטן.  
ואם החשמל נופל, אני מאיר לכולם.  

**6 · beat**  
נושמים ביחד כמו בלון  
שואפים מהאף.  
הבטן מתנפחת.  
נושפים לאט.  
הבטן נהיית שטוחה.  
עוד פעם, ביחד איתך.  
ואני כבר **פחות** רועד.  

**7 · beat**  
ואל תצחקי עליי כשאני מפחד  
גם כשאת חושבת שזה כלום.  
אל תגידי לי להיות אמיץ,  
פשוט תגידי שאת רואה שאני מפחד.  
עם הזמן זה נהיה לי **קל יותר**.  

**8 · turn**  
אמא, גם אם אני עדיין מפחד  
זה בסדר. אני עוד קטן,  
והרעם עדיין גדול עליי.  
רק תחבקי אותי ותגידי שאת **פה**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהוא מפחד מרעמים  

**כיתוב**  
אמא, כשיש רעמים והחלון רועד, נדמה לי שהבית שלנו מתפרק.  
תספרי לי מה זה רעם, ותראי לי איפה יושבים כשיש סערה.  
תני לי את הפנס, ותנשמי איתי לאט, כמו בלון.  
ואל תצחקי עליי, גם כשזה נראה לך קטן.  
תשמרי את הפוסט לפעם הבאה שהוא מפחד מרעמים  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,953** (9,273 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.24** if every image passes QA first time
- Estimated maximum: **$0.71** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-10-kid-1/README.md` for the exact commands.

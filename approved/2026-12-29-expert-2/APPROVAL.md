# Approval sheet · expert-2 · 2026-12-29

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
בת 4, לבד אצל חברה  
בבית שעוד לא הכרת?  
מה עושים ביום הזה, מהבוקר  

**2 · beat**  
בבוקר, מספרים לה מה יהיה  
בארוחת הבוקר, במשפט אחד פשוט:  
> ״אחרי הגן את הולכת לחברה.״  
ותגידי לה מתי תבואי, במילים שלה:  
**לפני ארוחת ערב**, ולא בשעה.  

**3 · beat**  
שיחה קצרה עם אמא של החברה  
## מה לשאול:  
מי יהיה בבית? יש כלב? ומה עם מסכים?  
## מה לספר:  
אלרגיה, פחד מכלבים, ומה מרגיע אותה.  
וזה בסדר אם השיחה **קצת מביכה**.  

**4 · beat**  
מה החברה אוהבת לשחק?  
לבנות? לצייר? בצק משחק?  
כדאי לשאול גם את זה מראש.  
כי כשיודעים מה החברה אוהבת,  
יש לה **משהו** להתחיל איתו,  
גם כשהיא עוד ביישנית בדלת.  

**5 · beat**  
ביי אחד, ויוצאים  
חיבוק, ואותו משפט כמו בבוקר:  
> ״אני באה לפני ארוחת ערב.״  
ואז יוצאים, **בלי** להציץ שוב,  
כי חזרה להציץ רק מקשה עליה.  

**6 · beat**  
עשר דקות לפני הסוף  
תבקשי מאמא של החברה להגיד לבנות  
עשר דקות לפני שאת מגיעה.  
ביקור קצר וטוב, אפילו חצי שעה,  
עדיף על ביקור ארוך **ולא נעים**.  

**7 · beat**  
שאלה אחת בדרך הביתה  
## מה לשאול:  
> ״מה הכי אהבת שם?״  
ותני לה לספר בקצב שלה,  
גם אם היא עונה רק **״הכול״**.  

**8 · beat**  
לפני השינה, מספרות על היום  
במיטה, אפשר לספר יחד  
מה היה אצל החברה.  
לפי האקדמיה האמריקאית לרפואת ילדים,  
ביקורים כאלה עוזרים לילדים להתחבר,  
וללמוד **כישורים חברתיים**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה  
שהיא הולכת לשחק אצל חברה  

**כיתוב**  
היא בת 4, ופעם ראשונה לבד אצל חברה, בבית שעוד לא הכרת.  
בבוקר, תגידי לה במשפט אחד מה יהיה ומתי את באה.  
בטלפון, שיחה קצרה עם אמא של החברה, גם אם זה מביך.  
בדלת, חיבוק ואותו משפט, ויוצאים בלי להציץ.  
ובדרך הביתה, שאלה אחת: מה הכי אהבת שם?  
תשמרי את הפוסט לפעם הבאה שהיא הולכת לשחק אצל חברה  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,866** (9,186 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.23** if every image passes QA first time
- Estimated maximum: **$0.70** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-29-expert-2/README.md` for the exact commands.

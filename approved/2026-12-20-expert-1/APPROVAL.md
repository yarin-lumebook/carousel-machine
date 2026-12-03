# Approval sheet · expert-1 · 2026-12-20

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
איך מספרים לבן 4  
שעוברים דירה?  
4 דברים לפני המעבר ואחריו  

**2 · beat**  
במעבר, הרבה משתנה בבת אחת  
החדר, הרחוב, הריחות, הדרך לגן.  
לפי מדריך של אוניברסיטת אילינוי,  
כדאי לשמור כמה שיותר על מה **שהוא מכיר**:  
האוכל, השינה, הספרים והשירים.  
אז הנה 4 דברים, לפני ואחרי המעבר.  

**3 · beat**  
מספרים לו כמה ימים לפני  
במילים פשוטות:  
> ״כולנו עוברים ביחד לבית חדש.״  
ואם אפשר, מבקרים שם ביחד.  
ואם רחוק, מראים לו **תמונות** בטלפון.  

**4 · beat**  
נותנים לו ארגז משלו  
הוא בוחר מה נכנס לארגז,  
סוגר אותו בעצמו, ומצייר עליו.  
ככה הוא רואה שהצעצועים שלו  
לא נשארים מאחור, הם **באים איתו**.  

**5 · beat**  
מה מסדרים ראשון בבית החדש?  
את החדר שלו, עוד ביום הראשון.  
המיטה, השמיכה המוכרת, הבובה,  
והוא בוחר איפה הן יעמדו.  
ככה יש לו פינה אחת **מוכרת**.  

**6 · beat**  
אותו ערב, ולא עוד שינויים  
אותה ארוחה.  
אותו סדר במיטה.  
אותו ספר, אותו שיר.  
ועכשיו לא גמילה מטיטול,  
וגם לא מעבר **למיטה גדולה**.  

**7 · beat**  
השבועיים הראשונים  
הם בדרך כלל הכי קשים  
ואם הוא נצמד יותר, או מתנהג כמו קטן,  
זה מוכר אחרי מעבר.  
אז תגידי לו שוב ושוב  
שאת אוהבת אותו, ושאת **פה**.  

**8 · turn**  
ומה מחכה לו בשכונה החדשה?  
מספרים לו מה יש שם שהוא יאהב:  
גינה, גלידרייה, כלב של השכנים.  
ככה יש לו גם משהו **לחכות** לו.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהוא עובר דירה  

**כיתוב**  
כל הבית נכנס לארגזים, ובן 4 מסתכל. איך מספרים לו שעוברים דירה?  
מספרים לו לפני, ומראים לו את הבית החדש.  
נותנים לו ארגז משלו, ומסדרים קודם את החדר שלו.  
שומרים על אותו ערב, בלי עוד שינויים עכשיו.  
ומספרים לו מה מחכה לו בשכונה החדשה.  
תשמרי את הפוסט לפעם הבאה שהוא עובר דירה  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,696** (9,016 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.23** if every image passes QA first time
- Estimated maximum: **$0.70** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-20-expert-1/README.md` for the exact commands.

# Approval sheet · expert-1 · 2026-12-31

Nothing has been generated and nothing has been paid for. Generation starts only after Yarin approves a budget for this carousel (Carousel Machine asks; by hand, openai_generate.py --max-usd).

## Selected copy (frozen)

<div dir="rtl" lang="he">

**1 · פתיח**  
תפסיקי להעיר אותה  
לפיפי בשתיים בלילה  
מה כן עוזר בלילות בלי טיטול  

**2 · beat**  
להעיר כל לילה? זה לא עוזר  
זה נשמע הגיוני:  
מעירים אותה בלילה, והמיטה יבשה.  
אבל לפי שירות הבריאות הבריטי,  
להעיר או לסחוב ילד לשירותים כל לילה  
**לא יעזור** לאורך זמן.  

**3 · beat**  
מים ביום, פחות בערב  
בקבוק בגן, כוס בצהריים, כוס בארבע.  
ובערב, קצת פחות.  
ובלי קולה, תה וקפה,  
כי לפי שירות הבריאות הבריטי,  
הם גורמים **לעוד פיפי**.  

**4 · beat**  
רגע לפני המיטה, לשירותים  
גם אם היא אומרת שלא בא לה,  
אפשר להגיד בחיוך:  
> ״רק לנסות, ואז סיפור.״  
ומנורת לילה קטנה בחדר,  
למקרה שהיא **מתעוררת** בלילה.  

**5 · beat**  
מה עושים עם הסדין הרטוב?  
מתחת לסדין, כיסוי עמיד למים.  
ואם היה פספוס, היא עוזרת להחליף.  
לא כעונש, אלא כחלק **מהתהליך**.  
ככה בבוקר, זה סתם סדין רטוב.  

**6 · beat**  
מחמאה, מדבקה, ובלי כעס  
לילה יבש? מחמאה.  
פיפי לפני המיטה? מדבקה.  
עזרה עם הסדין? גם מדבקה.  
ולילה רטוב? **בלי** כעס.  

**7 · beat**  
לילה יבש לוקח זמן  
ללמוד להישאר יבשה בלילה  
יכול לקחת חודשים, ולפעמים אפילו שנים.  
ולפי שירות הבריאות הבריטי,  
הרבה ילדים מתחת לגיל 5  
עוד **מרטיבים** בלילה.  

**8 · turn**  
זה לא באשמתה  
לפי האקדמיה האמריקאית לרפואת ילדים,  
על לילה רטוב צריך תמיכה, לא עונש.  
ואם משהו מדאיג אותך, או אותה,  
אפשר לדבר עם **רופא הילדים**.  

**9 · סיפור אישי וקריאה לפעולה**  
תשמרי את הפוסט  
לפעם הבאה שהיא ישנה בלי טיטול  

**כיתוב**  
מעירים אותה לפיפי כל לילה? לאורך זמן זה לא עוזר לה.  
מה שכן עוזר: מים ביום, פחות בערב, ובלי קולה ותה.  
פיפי אחרון ממש לפני המיטה, ומנורה קטנה בחדר.  
כיסוי על המזרן, ומדבקה על מה שבידיים שלה.  
תשמרי את הפוסט לפעם הבאה שהיא ישנה בלי טיטול  

</div>

## Images

- Images: **9**, one per slide (story format, 29 Oct 2026): the cover by text-to-image, then 8 slide scenes edited from the approved cover (same characters)
- Model: `gpt-image-2.5-flare` through the OpenAI Images API · quality `low` · made at 1024x1536, saved as a centred 4:5 crop at 1024 x 1280 · final export 1080 x 1350
- Estimated tokens: about **24,843** (9,163 prompt, 12,800 reference picture, 2,880 picture output)
- Estimated cost: about **$0.23** if every image passes QA first time
- Estimated maximum: **$0.70** if every image needs the maximum 2 replacements
- The estimate is deliberately high (see scripts/openai_models.json); the real cost of each call is logged from the usage OpenAI returns
- The runner refuses any call that would pass the budget Yarin approves, and asks for a bigger one first

## Order

- The cover first. It is approved (qa slide-01 pass) or replaced with a note, at most twice.
- Then every other slide in parallel, each an edit of the approved cover from its slide's scene, the upper third kept calm for the words.
- Only a failed image is regenerated, with a short fix note added to its prompt.

## After approval

See `/Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-31-expert-1/README.md` for the exact commands.

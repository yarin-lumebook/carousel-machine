# Production run (pictures from ChatGPT in Chrome, free)

1. `python3 /Users/yarinbruner/Claude/Projects/CarouselMachine/scripts/chrome_pictures.py /Users/yarinbruner/Claude/Projects/CarouselMachine/approved/2026-12-17-kid-1 status`: which of the 9 pictures are missing
2. `python3 /Users/yarinbruner/Claude/Projects/CarouselMachine/scripts/chrome_pictures.py /Users/yarinbruner/Claude/Projects/CarouselMachine/approved/2026-12-17-kid-1 prompt slide-01`: the request, on one line. Paste it into a new ChatGPT chat in Chrome, then every other picture in the same chat
3. Look at each picture at full size next to its slide's words, then `python3 /Users/yarinbruner/Claude/Projects/CarouselMachine/scripts/chrome_pictures.py /Users/yarinbruner/Claude/Projects/CarouselMachine/approved/2026-12-17-kid-1 import NAME FILE.png`; a wrong one: `redo NAME --note "..."`
4. Press produce again in Carousel Machine, or `python3 /Users/yarinbruner/Claude/Projects/CarouselMachine/scripts/compose_slides.py /Users/yarinbruner/Claude/Projects/CarouselMachine/approved/2026-12-17-kid-1`: slides, caption, contact sheet and ZIP in `final/`

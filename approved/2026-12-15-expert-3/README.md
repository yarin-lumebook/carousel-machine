# Production run (story format, a picture per slide)

10 slides, a picture each (story-format.md, 29 Oct 2026): `generated-assets/slide-01.png` is the cover, `slide-02.png` to `slide-10.png` are edits of the approved cover. Generated pictures land in `generated-assets/` (4:5 crops; the 2:3 originals in `generated-assets/openai-originals/`), rejected attempts in `generated-assets/rejected/`, the run log in `generated-assets/generation-log.jsonl` (model, request id, token usage, real cost, never the key), the resume point in `state.json`. OPENAI_API_KEY comes from the environment only (the Keychain through `~/.zshrc`, so run through `zsh -ic`). **Every command that makes a picture needs `--max-usd`: the budget Yarin approved for this carousel. Ask for it, show the estimate (`plan`), and wait for his yes.**

## 0 · The estimate

```bash
zsh -ic 'python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/openai_generate.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3 plan'
```

## 1 · The cover

```bash
zsh -ic 'python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/openai_generate.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3 run slide-01 --max-usd BUDGET'
```

Inspect `generated-assets/slide-01.png` at full size (the child's face to the viewer, a big expression, hands, no letters), then `python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/openai_generate.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3 qa slide-01 pass`, or replace it:

```bash
zsh -ic 'python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/openai_generate.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3 replace slide-01 --note "what is wrong" --max-usd BUDGET'
```

## 2 · The other slides, in parallel

```bash
zsh -ic 'python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/openai_generate.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3 run --max-usd BUDGET'
```

Finished slides are skipped, so the same command resumes. Inspect each and record `qa slide-NN pass` or `qa slide-NN fail --note "..."`, then `replace slide-NN --note "..." --max-usd BUDGET`.

## 3 · Final composition

```bash
python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/compose_slides.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3
```

The story look (Varela Round on an ink veil). Writes `final/01.png` to `final/10.png` at 1080 x 1350, the contact sheet, the RTL check, caption, sources, alt text and the ZIP. Layout check with no paid images: `--placeholders`. Status: `python3 /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/scripts/openai_generate.py /Users/yarinbruner/Claude/Projects/Lumebook/carousel/carousel-pipeline/approved/2026-12-15-expert-3 status`

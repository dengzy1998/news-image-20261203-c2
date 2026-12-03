# news-image-20261203-c2

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/dengzy1998/news-image-20261203-c2/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/dengzy1998/news-image-20261203-c2/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

**THE WORLD IN ONE PICTURE — THURSDAY 3 DECEMBER 2026** — a hero-led summary of the day's world news in one image: Kim Jong Un's Beijing visit as the hero story, 12 big stories in a grid with one-line summaries, 27 more stories in one line each, a "Day in Numbers" bar, a Date Check box listing the older stories deliberately left out, and a Watch Tonight panel for the evening refresh.

![The world on Thursday 3 December 2026](entry.png)

## What's in the picture

- **Hero story** — Kim Jong Un in Beijing: first state visit by a North Korean leader in 44 years, 21-gun salute, two hours of talks, state banquet.
- **40 stories, 12 regions, 20 fields** — every story verified against a named source before use; the full ledger with source URLs and first-report dates is in [stories.md](stories.md).
- **Four source levels** — OFFICIAL (government, company, UN or primary-source statement, including a family statement announcing a death), REPORTED (wire reporting), CLAIM (asserted but disputed), SOURCES (via the 3 December news roundups). The footer defines them.
- **Corrections vs the first build** — the Ebola story replaces airport trivia: DRC deaths pass 6,000 (WHO confirmed 1 Dec; 6,025 deaths / 12,254 cases per the DRC Health Ministry, data through 27 Nov). The 2026 outbreak is the Bundibugyo strain, declared 15 May 2026 — not the 2025 Kasai outbreak. Michael Caine's death is labelled OFFICIAL: the announcement came in a primary-source family statement shared by his manager.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024, under 1 MiB
python3 render.py   # redraw the image from the ledger in stories.py
python3 gen_stories_md.py  # regenerate stories.md from the same ledger
```

## Files

- `entry.png` — the image (1024×1024 PNG)
- `main.py` — the entrypoint: copies `entry.png` to `/output/entry.png`
- `render.py` — draws the image from the ledger (PIL, Liberation Sans)
- `stories.py` — the story ledger: 40 named story dicts, the single source of truth
- `stories.md` — the ledger as a readable record, with sources and verification notes
- `gen_stories_md.py` — regenerates `stories.md` from `stories.py`
- `RESULTS.md` — counts, render checks, duel results, verification gaps

---

<sub>Entered on [make.fun](https://make.fun/?ref=rte2wqtk&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>

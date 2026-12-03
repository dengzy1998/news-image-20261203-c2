# route-c2 duels — v1 (text-dense render, sha 65b7239e…)

Judge (all): z-ai/glm-5.3-flash via hcnsec (RULES.txt verbatim prompt, both orders, 2 games/pair, score 0.5±margin/10). Run 2026-12-03 ~06:1x–06:33 UTC. Result JSONs in ~/workspace/makefun/judge-duel/results/c2-vs-*.json.

| Opponent | Score | W-L | Mean score_a | Verdict |
|---|---|---|---|---|
| kit starter | 2-0 | 2-0 | 0.95 | PASS (M4 starter bar ≥0.75) |
| live-top-1 masderuk (0.990260) | 0-2 | 0-2 | 0.225 | FAIL |
| live-top-2 teguezz (0.989780) | 0-2 | 0-2 | 0.275 | FAIL |
| last winner mals620 (11-29, 863,287) | 0-1 (1 level) | 0-1-1 | 0.425 | FAIL |

**M4 overall: FAIL.** Never won a game vs any real opponent; means 0.225–0.425 vs the ≥0.60 bar.

## Judge diagnosis (unanimous, 12/12 calls)
Criteria 1 (date) and 2 (breadth — 40 stories / 12 regions / 20 fields) are TIED with the winners. Criteria 3 (readability) and 5 (craft) decide, and c2 loses on both:
- Winners: "a proper front page: each major story gets an illustration and a short, clear explainer", "flat vector panels, legible headlines at 300px, a world map", "each top story carries a small flat-illustration scene… clean newspaper front page legible at small size", "story rows keyed to a numbered world map".
- c2: "a wall of dense type", "almost entirely small-print text columns", "a smeared wall of small text that fails as an image", "requires reading a spreadsheet of headlines", "nothing draws the eye or tells the day visually", "the 44 YEARS badge is unexplained" / "dominates despite being one story's context".

## Note on the winner duel
Game 2 call BA errored: curl rc=28, 300 s timeout on the hcnsec gateway (70158 bytes received) — scored 0.5 by default. Genuine calls: c2 won 1, lost 2 (means of genuine calls 0.40). The loss stands with or without the errored call.

## Action
Rework round 2 of max 2 in flight (builder eb3abc15, spawned 2026-12-03 ~06:33 UTC): rewrite render.py as a visual front page — PIL-drawn flat illustration panels for top 5–6 stories, fresh-coded numbered world map, explained hero bignum, Day in Numbers kept, text density cut hard. stories.py UNCHANGED (facts verified). Re-duel vs masderuk + teguezz + winner + starter after re-render. If M4 still fails after this round → ABANDON per M9, write 复盘, do NOT submit.

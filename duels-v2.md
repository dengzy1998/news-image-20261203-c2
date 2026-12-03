# route-c2 duels — v2 (visual rebuild, sha 9fa66d0f…, after pin-badge fix)

Judge (all): z-ai/glm-5.3-flash via hcnsec (RULES.txt verbatim prompt, both orders, 2 games/pair, score 0.5±margin/10). Run 2026-12-03 ~06:36–07:0x UTC. Result JSONs in ~/workspace/makefun/judge-duel/results/c2v2-vs-*.json.

| Opponent | v1 mean | v2 score | v2 W-L | v2 mean | Verdict |
|---|---|---|---|---|---|
| kit starter | 0.95 | 2-0 | 2-0 | 0.925 | PASS (bar ≥0.75) |
| live-top-1 masderuk (0.990260) | 0.225 | 0-2 | 0-2 | 0.25 | FAIL |
| live-top-2 teguezz (0.989780) | 0.275 | 1-0 (1 level) | 1-0-1 | 0.55 | FAIL (bar 0.60) |
| last winner mals620 (11-29, 863,287) | 0.425 | 1-0 (1 level) | 1-0-1 | 0.60 | at bar, but M4 gate is the strongest opponent |

**M4 overall: FAIL.** vs strongest (masderuk) lost both games, mean 0.25 (v1: 0.225 — essentially unchanged). Two rework rounds used → ABANDON per M9, no submission.

## What the visual rebuild fixed (v1 → v2)
- Readability/craft: v1 lost on "wall of dense type… fails as an image". v2: "both are legible and well-organised", "craft is comparable / roughly even". The judge no longer docks us on criteria 3/5.
- vs teguezz: 0.275 → 0.55, won a game. Deciding factor was TEUGEZZ's own error: masthead says "Wednesday 3 December 2026" — 3 Dec 2026 is a Thursday. Criterion 1 decided it.
- vs last winner: 0.425 → 0.60, won a game. Winner is "extremely dense, with tiny, hard-to-parse text blocks… blur together at 300px"; our big panels + map + big numerals now read better.

## What still loses vs masderuk (all 4 v2 calls, margins 2–3)
The deciding criterion moved to **1/4 — the date/faithfulness framing**, and it is unanimous:
- Our top-six panels include Buffett ("dies at 96", dated 1 Dec) and Michael Caine ("dies at 93", dated 1 Dec) — two-day-old obituaries presented at banner size as the day's news. The judge: "A presents pre-day obituaries as the day's news at headline size… actively misleads at banner scale."
- Masderuk has an explicit **"not in December" quarantine box** flagging Buffett/Caine as earlier stories (it claims 26 Nov / 24 Nov) and tags rumours as unconfirmed/denied. The judge treats that box as authoritative: "B not only avoids these traps but explicitly polices them."
- Our DATE CHECK box exists but quarantines the WRONG items (LA quake 28 Nov, G20 14–15 Dec) while the risky items sit in the hero panels.
- Breadth also flipped against us: v1 tied 40 vs 44 stories; v2 shows 19 vs masderuk's 44 ("A is broader where it matters").
- Note: our 1 Dec dates are the VERIFIED ones (Berkshire statement; Caine family statement via manager). Masderuk's 26/24 Nov dates conflict with our verification and are themselves unverified. The judge sided with the entry that *shows* it checked, not the one that *was* right — it cannot verify dates independently.

## Call notes
- teguezz game 2 BA call returned an empty verdict (no error, raw "VERDICT:" with nothing after) — scored 0.5 by default. Game still won 0.6.
- No gateway timeouts in the v2 round (v1 winner duel had one 300 s curl rc=28).

#!/usr/bin/env python3
"""Regenerate stories.md from the ledger in stories.py (single source of truth).

Run: python3 gen_stories_md.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stories import HERO, CARDS, ONELINERS, DATE_CHECK, WATCH_TONIGHT


def story_block(s, hero=False):
    lines = []
    title = s.get("headline") or s.get("text", "")
    lines.append(f"### #{s['n']} {title}")
    lines.append("")
    lines.append(f"- Place: {s.get('place', s.get('region', ''))} | "
                 f"Region: {s['region']} | Field: {s['field']}")
    lines.append(f"- Label: {s['label']} | Source: {s['source']}")
    lines.append(f"- First reported: {s['first_reported']} (UTC) | "
                 f"Status: {s['status']}")
    lines.append(f"- URL: {s['url']}")
    if s.get("summary"):
        lines.append(f"- Summary: {s['summary']}")
    if s.get("subline"):
        lines.append(f"- Subline: {s['subline']}")
    if s.get("note"):
        lines.append(f"- Note: {s['note']}")
    lines.append("")
    return lines


def main():
    out = []
    out.append("# stories.md \u2014 news-image-20261203, Route C2 (hero-led)")
    out.append("")
    out.append("Ledger generated from `stories.py`. Every story was verified "
               "against at least one real source on 3 Dec 2026; URLs below "
               "are the verification trail. `first_reported` is the TRUE "
               "first-report date (UTC) \u2014 the image is the news cycle "
               "topping 3 Dec front pages, so several lead stories broke "
               "1\u20132 Dec and are still the day's top stories.")
    out.append("")
    out.append("## Hero story")
    out.append("")
    out.extend(story_block(HERO, hero=True))
    out.append("## The 12 big stories (grid cards)")
    out.append("")
    for c in CARDS:
        out.extend(story_block(c))
    out.append("## The rest of the day (27 one-liners)")
    out.append("")
    for o in ONELINERS:
        out.extend(story_block(o))
    out.append("## DATE CHECK \u2014 deliberately excluded")
    out.append("")
    for item in DATE_CHECK:
        out.append(f"- {item}")
    out.append("")
    out.append("## WATCH TONIGHT \u2014 evening refresh")
    out.append("")
    for item in WATCH_TONIGHT:
        out.append(f"- {item}")
    out.append("")
    regions = {HERO["region"]}
    fields = {HERO["field"]}
    for s in CARDS + ONELINERS:
        regions.add(s["region"])
        fields.add(s["field"])
    out.append(f"Counts: 40 stories, {len(regions)} regions, "
               f"{len(fields)} fields.")
    out.append("")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "stories.md")
    with open(path, "w") as f:
        f.write("\n".join(out))
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()

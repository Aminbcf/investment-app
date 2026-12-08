"""Memo §4 row 7, §6.1 and §6.4: how the news scorer behaves on the stored RSS items.

Opens the database read-only. Counts items above each alert threshold and keyword
matches that hit only inside a longer word ("pea" in "peaks", "gold" in "Goldman").

Usage, from the repository root so the app package is importable:
    uv run python research/strategy_audit_2026_12/rss_stats.py [DB_PATH]
DB_PATH defaults to data/runtime/investment_agent.db.
"""

import re
import sqlite3
import statistics
import sys
from pathlib import Path

from investment_agent.ingestion.rss import MACRO_CATALYST_RULES

sys.stdout.reconfigure(encoding="utf-8")
db = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/runtime/investment_agent.db")
con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
rows = con.execute("select feed_name, title, impact_score, urgency, impact_rationale, published_at from rss_items").fetchall()
scores = [r[2] for r in rows]
n = len(scores)
print("items:", n, "median score:", statistics.median(scores), "mean:", round(statistics.mean(scores), 3))
for t in (0.35, 0.55, 0.72, 0.80):
    k = sum(1 for s in scores if s >= t)
    print(f"share >= {t}: {k}/{n} = {k/n:.0%}")
print("published range:", min(r[5] for r in rows), "->", max(r[5] for r in rows))

# Substring false positives: a keyword that matched only as part of a longer word.
fp = 0
ex = []
for feed, title, s, u, why, pub in rows:
    blob = title.lower()
    for rule in MACRO_CATALYST_RULES:
        for kw in rule["keywords"]:
            if kw in blob and not re.search(rf"(?<![a-zà-ü]){re.escape(kw)}(?![a-zà-ü])", blob):
                fp += 1
                if len(ex) < 8:
                    ex.append((kw, title[:90]))
print("title-level substring-only keyword hits:", fp)
for e in ex:
    print("  ", e)
print("--- top 8 scored headlines")
for r in sorted(rows, key=lambda r: -r[2])[:8]:
    print(f"  {r[2]:.2f} {r[3]:9s} | {r[1][:80]} | {r[4][:70]}")

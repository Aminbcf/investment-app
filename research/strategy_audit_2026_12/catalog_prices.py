"""Memo §6.4 and Appendix A (A8): catalogue reference prices against the latest close.

Reads the catalogue from src/investment_agent/market/catalog.py without importing the app
and flags every line whose reference price is more than 20% away from the latest close in
DATA_DIR, the threshold of Gate 3.4.

Usage: python catalog_prices.py [DATA_DIR]
"""

import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import data_dir, init_script, read_close  # noqa: E402

CATALOG = Path(__file__).resolve().parents[2] / "src" / "investment_agent" / "market" / "catalog.py"
THRESHOLD = 0.20

init_script()
D = data_dir()
rows = []
for node in ast.walk(ast.parse(CATALOG.read_text(encoding="utf-8"))):
    if isinstance(node, ast.Dict):
        d = {k.value: (v.value if isinstance(v, ast.Constant) else None)
             for k, v in zip(node.keys, node.values) if isinstance(k, ast.Constant)}
        if "symbol" in d and "reference_price_eur" in d:
            rows.append((node.lineno, d))

print(f"## Catalogue reference prices vs latest close (flag if more than ±{THRESHOLD:.0%} away)")
print("| catalog.py line | Symbol | Catalogue name | Wrapper | Reference price | Latest close | Ratio | Check |")
print("|---:|---|---|---|---:|---:|---:|---|")
flagged = priced = 0
for lineno, d in sorted(rows, key=lambda x: x[0]):
    sym, ref = d["symbol"], float(d["reference_price_eur"])
    csv = D / f"{sym}.csv"
    if not csv.exists():
        print(f"| {lineno} | {sym} | {d.get('name')} | {d.get('wrapper')} | €{ref:,.2f} | no market series | — | — |")
        continue
    s = read_close(D, sym)
    last = float(s.iloc[-1])
    ratio = ref / last
    bad = abs(ratio - 1) > THRESHOLD
    priced += 1
    flagged += bad
    print(f"| {lineno} | {sym} | {d.get('name')} | {d.get('wrapper')} | €{ref:,.2f} | €{last:,.2f} ({s.index[-1]:%d %b %Y}) | {ratio:.2f} | {'FAIL' if bad else 'ok'} |")
print(f"\n{flagged} of {priced} market-priced lines fail the ±{THRESHOLD:.0%} check.")

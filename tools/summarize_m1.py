from __future__ import annotations

import csv
from pathlib import Path

rows = list(csv.DictReader(Path("output/m1.csv").open(encoding="utf-8")))
print("n", len(rows))
print("---TOP---")
for row in rows[:100]:
    print(f"{row['rank']}\t{row['candidate']}\t{float(row['score']):.6f}")
print("---BOTTOM---")
for row in rows[-100:]:
    print(f"{row['rank']}\t{row['candidate']}\t{float(row['score']):.6f}")
for name in ("ZQX8JKVB", "Q8VXZBKJ", "ZQXJKVB8"):
    hit = next(item for item in rows if item["candidate"] == name)
    print("LOOKUP", name, hit["rank"], f"{float(hit['score']):.6f}")

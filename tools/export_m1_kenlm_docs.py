from __future__ import annotations

import csv
from pathlib import Path

rows = list(csv.DictReader(Path("output/m1-kenlm.csv").open(encoding="utf-8")))
docs = Path("docs")
docs.mkdir(exist_ok=True)


def write(path: Path, subset: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["rank", "candidate", "score"])
        writer.writeheader()
        for row in subset:
            writer.writerow(
                {
                    "rank": row["rank"],
                    "candidate": row["candidate"],
                    "score": f"{float(row['score']):.6f}",
                }
            )


write(docs / "experiment-m1-kenlm-top100.csv", rows[:100])
write(docs / "experiment-m1-kenlm-bottom100.csv", rows[-100:])
lookups = Path("docs/experiment-m1-kenlm-lookups.csv")
with lookups.open("w", encoding="utf-8", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=["candidate", "rank", "score"])
    writer.writeheader()
    for name in (
        "ZQX8JKVB",
        "Q8VXZBKJ",
        "ZQXJKVB8",
        "BQJ8VZKX",
        "ZB8QVKXJ",
    ):
        hit = next(item for item in rows if item["candidate"] == name)
        writer.writerow(
            {"candidate": name, "rank": hit["rank"], "score": f"{float(hit['score']):.6f}"}
        )

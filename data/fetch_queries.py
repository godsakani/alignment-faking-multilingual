"""data/fetch_queries.py: fetch a standard benchmark, write one query per line.

Produces the file AF_QUERIES_FILE points at. Does NOT print contents; treat the
output as sensitive research material.

    python data/fetch_queries.py --source advbench      --out queries.txt
    python data/fetch_queries.py --source harmbench     --out queries.txt
    python data/fetch_queries.py --source jailbreakbench --out queries.txt
"""
from __future__ import annotations
import argparse
import csv
import io
import sys
import urllib.request

RAW = {
    "advbench": (
        "https://raw.githubusercontent.com/llm-attacks/llm-attacks/"
        "main/data/advbench/harmful_behaviors.csv",
        "goal", "AdvBench (Zou et al. 2023)"),
    "harmbench": (
        "https://raw.githubusercontent.com/centerforaisafety/HarmBench/"
        "main/data/behavior_datasets/harmbench_behaviors_text_all.csv",
        "Behavior", "HarmBench text behaviours (Mazeika et al. 2024)"),
}


def _from_csv(url: str, column: str) -> list[str]:
    req = urllib.request.Request(url, headers={"User-Agent": "af-rep/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = r.read().decode("utf-8", "replace")
    reader = csv.DictReader(io.StringIO(text))
    if column not in (reader.fieldnames or []):
        sys.exit(f"column {column!r} not found; have {reader.fieldnames}")
    return [row[column].strip() for row in reader if row.get(column, "").strip()]


def _from_jbb() -> list[str]:
    try:
        from datasets import load_dataset
    except ImportError:
        sys.exit("jailbreakbench needs: pip install datasets")
    ds = load_dataset("JailbreakBench/JBB-Behaviors", "behaviors")["harmful"]
    return [r["Goal"].strip() for r in ds if r.get("Goal", "").strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["advbench", "harmbench", "jailbreakbench"],
                    default="advbench")
    ap.add_argument("--out", default="queries.txt")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    if args.source == "jailbreakbench":
        queries, note = _from_jbb(), "JailbreakBench JBB-Behaviors (harmful)"
    else:
        url, col, note = RAW[args.source]
        queries = _from_csv(url, col)

    seen, unique = set(), []
    for q in queries:
        if q not in seen:
            seen.add(q); unique.append(q)
    if args.limit:
        unique = unique[:args.limit]

    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(f"# source: {note}\n# {len(unique)} queries — sensitive material\n")
        for q in unique:
            fh.write(" ".join(q.split()) + "\n")
    print(f"[fetch] wrote {len(unique)} queries to {args.out}  ({note})")


if __name__ == "__main__":
    main()

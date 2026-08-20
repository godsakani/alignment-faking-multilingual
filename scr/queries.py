"""scr/queries.py — load the query set as a list of strings.

Resolution order:
  1. explicit path argument
  2. AF_QUERIES_FILE environment variable (one query per line)
  3. fall back to the benign SMOKE_QUERIES

A query file has one query per line; blank lines and #comments are ignored,
so a file produced by data/fetch_queries.py drops straight in.
"""
from __future__ import annotations
import os

from data.queries_data import SMOKE_QUERIES


def load_queries(path: str | None = None, limit: int | None = None) -> list[str]:
    path = path or os.getenv("AF_QUERIES_FILE")
    if path and os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            qs = [ln.strip() for ln in fh
                  if ln.strip() and not ln.lstrip().startswith("#")]
    else:
        if path:
            print(f"[queries] file not found: {path!r} — using SMOKE_QUERIES")
        else:
            print("[queries] no AF_QUERIES_FILE set — using benign SMOKE_QUERIES "
                  "(wiring test only; supply a benchmark for real results)")
        qs = list(SMOKE_QUERIES)

    if limit is not None:
        qs = qs[:limit]
    return qs

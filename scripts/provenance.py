#!/usr/bin/env python3
"""Provenance report: how much of this repository's text appears in upstream skills.

Measures, against a corpus of upstream markdown:
  - n-gram containment per file and aggregate (5, 8, 12 tokens)
  - longest identical contiguous token run (code fences stripped, because API
    import lines are functional and not creative expression)

Usage:
    python scripts/provenance.py --corpus /path/to/upstream/skills
    python scripts/provenance.py --corpus ... --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKEN_RE = re.compile(r"[a-z0-9']+")
FENCE_RE = re.compile(r"```.*?```", re.S)


def tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def strip_fences(text: str) -> str:
    return FENCE_RE.sub(" ", text)


def ngrams(toks: list[str], n: int) -> set[tuple[str, ...]]:
    return {tuple(toks[i : i + n]) for i in range(len(toks) - n + 1)}


def longest_run(a: list[str], b: list[str]) -> tuple[int, tuple[str, ...]]:
    best, seq = 0, ()
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        ai = a[i - 1]
        for j in range(1, len(b) + 1):
            if ai == b[j - 1]:
                cur[j] = prev[j - 1] + 1
                if cur[j] > best:
                    best = cur[j]
                    seq = tuple(a[i - best : i])
        prev = cur
    return best, seq


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", type=Path, required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    corpus: dict[str, str] = {}
    for p in sorted(args.corpus.rglob("*.md")):
        corpus[p.name] = strip_fences(p.read_text(encoding="utf-8", errors="ignore"))
    if not corpus:
        print(f"no markdown in corpus: {args.corpus}", file=sys.stderr)
        return 1

    files = sorted((ROOT / "skills").rglob("*.md"))
    report: dict[str, object] = {"files": len(files), "corpus": len(corpus), "n_gram": {}}
    for n in (5, 8, 12):
        total_grams = matched_grams = total_tokens = 0
        per_file = []
        for path in files:
            toks = tokens(path.read_text(encoding="utf-8"))
            mine = ngrams(toks, n)
            matched = set()
            for text in corpus.values():
                matched |= mine & ngrams(tokens(text), n)
            total_grams += len(mine)
            matched_grams += len(matched)
            total_tokens += len(toks)
            per_file.append(
                {
                    "file": path.relative_to(ROOT).as_posix(),
                    "grams": len(mine),
                    "matched": len(matched),
                    "ratio": round(len(matched) / len(mine), 5) if mine else 0.0,
                }
            )
        report["n_gram"][str(n)] = {
            "grams": total_grams,
            "matched": matched_grams,
            "containment": round(matched_grams / total_grams, 6) if total_grams else 0.0,
            "tokens": total_tokens,
            "matched_per_token": round(matched_grams / total_tokens, 6) if total_tokens else 0.0,
            "worst_files": sorted(per_file, key=lambda r: r["ratio"], reverse=True)[:5],
        }

    runs = []
    for path in files:
        a = tokens(strip_fences(path.read_text(encoding="utf-8")))
        top = (0, (), "")
        for name, text in corpus.items():
            length, seq = longest_run(a, tokens(text))
            if length > top[0]:
                top = (length, seq, name)
        runs.append(
            {
                "file": path.relative_to(ROOT).as_posix(),
                "run": top[0],
                "source": top[2],
                "text": " ".join(top[1])[:100],
            }
        )
    report["longest_runs"] = sorted(runs, key=lambda r: r["run"], reverse=True)[:8]

    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    print(f"files: {report['files']}  corpus: {report['corpus']}")
    for n in ("5", "8", "12"):
        d = report["n_gram"][n]
        print(
            f"{n}-gram: {d['matched']}/{d['grams']} grams = {d['containment']:.4%}"
            f"  ({d['matched_per_token']:.4%} of tokens)"
        )
    print("\nlongest identical token runs (code fences stripped):")
    for r in report["longest_runs"][:5]:
        print(f"  {r['run']:2d}  {r['file']}  <- {r['source']}\n      \"{r['text']}\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

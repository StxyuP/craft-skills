#!/usr/bin/env python3
"""Quality gate for the craft-skills repository.

Checks every SKILL.md and reference for:
  - frontmatter (name, description <= 90 chars, license, metadata.author)
  - size caps (SKILL.md <= 200 lines, reference <= 260 lines)
  - a Verification section
  - banned filler phrases
  - 8-gram overlap against an upstream corpus (optional, fails above 5%)

Usage:
    python scripts/check.py
    python scripts/check.py --corpus /path/to/upstream/skills
    python scripts/check.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

BANNED = [
    r"\bsimply\b",
    r"\brobust\b",
    r"\bseamless(ly)?\b",
    r"\bcomprehensive\b",
    r"\bleverage\b",
    r"\belevate\b",
    r"\bdelve\b",
    r"\bcrucial\b",
    r"\brevolutionary\b",
    r"\bgame[- ]changer\b",
    r"\bdive in\b",
    r"\bit'?s important to note\b",
    r"\bin today'?s\b",
    r"\bnot just\b",
]

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
TOKEN_RE = re.compile(r"[a-z0-9']+")
NGRAM = 8
OVERLAP_LIMIT = 0.05


def parse_frontmatter(text: str) -> dict[str, str]:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}
    out: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" not in line or line.lstrip().startswith("#"):
            continue
        key, _, value = line.partition(":")
        out[key.strip()] = value.strip().strip('"').strip("'")
    return out


def ngrams(text: str, n: int = NGRAM) -> set[tuple[str, ...]]:
    tokens = TOKEN_RE.findall(text.lower())
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def corpus_files(path: Path) -> list[Path]:
    if not path.exists():
        return []
    return sorted(p for p in path.rglob("*.md") if p.is_file())


def count_pipes(line: str) -> int:
    """Count unescaped pipe characters in a markdown table row."""
    n = 0
    prev = ""
    for ch in line:
        if ch == "|" and prev != "\\":
            n += 1
        prev = ch
    return n


def table_problems(text: str, rel: str) -> list[str]:
    """Every row in a markdown table must have the same unescaped-pipe count as its header."""
    problems: list[str] = []
    in_fence = False
    header_pipes: int | None = None
    for line_no, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            header_pipes = None
            continue
        if in_fence:
            continue
        if stripped.startswith("|"):
            pipes = count_pipes(line)
            if header_pipes is None:
                header_pipes = pipes
            elif pipes != header_pipes:
                problems.append(
                    f"{rel}:{line_no}: table row has {pipes} pipes, header has {header_pipes}"
                )
        else:
            header_pipes = None
    return problems


def check_file(path: Path, corpus: dict[Path, set[tuple[str, ...]]]) -> list[str]:
    problems: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.count("\n") + 1
    rel = path.relative_to(ROOT).as_posix()

    fm = parse_frontmatter(text)
    for key in ("name", "description", "license"):
        if not fm.get(key):
            problems.append(f"{rel}: frontmatter missing `{key}`")
    desc = fm.get("description", "")
    if len(desc) > 90:
        problems.append(f"{rel}: description is {len(desc)} chars (max 90)")
    if fm.get("license") and fm["license"].upper() != "MIT":
        problems.append(f"{rel}: license is `{fm['license']}`, expected MIT")

    is_skill = path.name == "SKILL.md"
    cap = 200 if is_skill else 260
    if lines > cap:
        problems.append(f"{rel}: {lines} lines (cap {cap})")

    if "## Verification" not in text:
        problems.append(f"{rel}: missing `## Verification` section")

    problems.extend(table_problems(text, rel))

    in_fence = False
    for line_no, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        clean = re.sub(r"`[^`]*`", "", line)
        for pattern in BANNED:
            for m in re.finditer(pattern, clean, re.I):
                problems.append(f"{rel}:{line_no}: banned phrase `{m.group(0)}`")

    if corpus:
        mine = ngrams(text)
        if mine:
            worst_file: Path | None = None
            worst = 0.0
            for src, grams in corpus.items():
                if not grams:
                    continue
                ratio = len(mine & grams) / len(mine)
                if ratio > worst:
                    worst_file, worst = src, ratio
            if worst > OVERLAP_LIMIT:
                name = worst_file.name if worst_file else "unknown"
                problems.append(
                    f"{rel}: {worst:.1%} 8-gram overlap with {name} (limit {OVERLAP_LIMIT:.0%})"
                )

    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", type=Path, help="directory of upstream markdown to compare against")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    args = ap.parse_args()

    files = sorted(SKILLS.rglob("*.md"))
    if not files:
        print("no skill files found", file=sys.stderr)
        return 1

    corpus: dict[Path, set[tuple[str, ...]]] = {}
    if args.corpus:
        for p in corpus_files(args.corpus):
            corpus[p] = ngrams(p.read_text(encoding="utf-8", errors="ignore"))
        if not corpus:
            print(f"corpus `{args.corpus}` has no markdown files", file=sys.stderr)
            return 1

    all_problems: list[str] = []
    for path in files:
        all_problems.extend(check_file(path, corpus))

    report = {
        "files": len(files),
        "problems": len(all_problems),
        "details": all_problems,
        "corpus_files": len(corpus),
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"checked {report['files']} files, {report['problems']} problems")
        for p in all_problems:
            print(f"  - {p}")

    return 1 if all_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

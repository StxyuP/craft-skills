#!/usr/bin/env python3
"""Quality gate for the craft-skills repository.

Checks every SKILL.md and reference for:
  - frontmatter parsed by a real YAML parser (PyYAML; strict fallback when absent)
  - name matching the file or directory it describes
  - description caps (SKILL.md <= 60 chars for the host index, reference <= 90)
  - license MIT and metadata.author `stx`
  - unknown frontmatter keys
  - size caps (SKILL.md <= 200 lines, reference <= 260 lines)
  - a Verification section
  - banned filler phrases outside code fences
  - markdown table rows with consistent unescaped-pipe counts
  - reference links that resolve, references nothing links to, and local links on disk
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

try:
    import yaml
except ImportError:  # the fallback parser still runs; CI installs PyYAML
    yaml = None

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

FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)
TOKEN_RE = re.compile(r"[a-z0-9']+")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+?)(?:\s+\"[^\"]*\")?\)")
REF_LINK_RE = re.compile(r"references/([\w.\-]+\.md)")
FENCE_RE = re.compile(r"^```.*?^```", re.S | re.M)

NGRAM = 8
OVERLAP_LIMIT = 0.05
SKILL_DESC_CAP = 60
REF_DESC_CAP = 90
AUTHOR = "stx"
ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "metadata",
    "version",
    "author",
    "category",
    "family",
    "hermes",
    "tags",
    "aliases",
    "proof_contract",
}
ALLOWED_META = {"author", "version", "family", "category", "tags", "related_skills"}
SKILL_NAMES = ("code-craft", "deck-craft", "visual-craft", "writing-craft")


def _scalar(value: str):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    if value in ("true", "false"):
        return value == "true"
    return value


def _strict_parse(raw: str) -> tuple[dict, list[str]]:
    """Fallback parser for hosts without PyYAML: top-level scalars plus one nested map."""
    data: dict = {}
    errors: list[str] = []
    current: str | None = None
    for line_no, line in enumerate(raw.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line:
            errors.append(f"line {line_no}: tab indentation is not valid YAML")
            continue
        if line.startswith((" ", "\u00a0")):
            if current is None:
                errors.append(f"line {line_no}: nested key without a parent key")
                continue
            key, sep, value = line.strip().partition(":")
            if not sep:
                errors.append(f"line {line_no}: expected `key: value`")
                continue
            data[current][key.strip()] = _scalar(value)
            continue
        key, sep, value = line.partition(":")
        if not sep:
            errors.append(f"line {line_no}: expected `key: value`")
            continue
        key = key.strip()
        if key in data:
            errors.append(f"line {line_no}: duplicate key `{key}`")
        if value.strip():
            current = None
            data[key] = _scalar(value)
        else:
            current = key
            data[key] = {}
    return data, errors


def parse_frontmatter(text: str) -> tuple[dict, list[str]]:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}, ["no YAML frontmatter block"]
    raw = m.group(1)
    if yaml is None:
        return _strict_parse(raw)
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        first = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
        return {}, [f"frontmatter is not valid YAML: {first}"]
    if not isinstance(data, dict):
        return {}, ["frontmatter is not a mapping"]
    return data, []


def metadata_problems(data: dict, path: Path, rel: str) -> list[str]:
    problems: list[str] = []
    is_skill = path.name == "SKILL.md"
    expected = path.parent.name if is_skill else path.stem

    name = data.get("name")
    if not isinstance(name, str) or not name:
        problems.append(f"{rel}: frontmatter missing `name`")
    elif name != expected:
        problems.append(f"{rel}: name `{name}` does not match `{expected}`")
    elif not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        problems.append(f"{rel}: name `{name}` is not lowercase-hyphenated")

    desc = data.get("description")
    cap = SKILL_DESC_CAP if is_skill else REF_DESC_CAP
    if not isinstance(desc, str) or not desc.strip():
        problems.append(f"{rel}: frontmatter missing `description`")
    elif len(desc) > cap:
        problems.append(f"{rel}: description is {len(desc)} chars (max {cap})")

    license_value = data.get("license")
    if not isinstance(license_value, str) or license_value.upper() != "MIT":
        problems.append(f"{rel}: license is `{license_value}`, expected MIT")

    meta = data.get("metadata")
    if not isinstance(meta, dict):
        problems.append(f"{rel}: `metadata` is missing or not a mapping")
    else:
        author = meta.get("author")
        if author != AUTHOR:
            problems.append(f"{rel}: metadata.author is `{author}`, expected `{AUTHOR}`")
        for key in sorted(set(meta) - ALLOWED_META):
            problems.append(f"{rel}: unknown metadata key `{key}`")

    for key in sorted(set(data) - ALLOWED_KEYS):
        problems.append(f"{rel}: unknown frontmatter key `{key}`")
    return problems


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
    lines = text.splitlines()
    in_fence = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            in_fence = not in_fence
            i += 1
            continue
        if in_fence or not line.strip().startswith("|"):
            i += 1
            continue
        header_pipes = count_pipes(line)
        i += 1
        if i >= len(lines) or not re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i]):
            continue
        i += 1
        while i < len(lines) and lines[i].strip().startswith("|"):
            pipes = count_pipes(lines[i])
            if pipes != header_pipes:
                problems.append(
                    f"{rel}:{i + 1}: table row has {pipes} pipes, header has {header_pipes}"
                )
            i += 1
    return problems


def check_file(path: Path, corpus: dict[Path, set[tuple[str, ...]]]) -> list[str]:
    problems: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.count("\n") + 1
    rel = path.relative_to(ROOT).as_posix()

    data, fm_errors = parse_frontmatter(text)
    problems.extend(f"{rel}: {err}" for err in fm_errors)
    if data:
        problems.extend(metadata_problems(data, path, rel))

    cap = 200 if path.name == "SKILL.md" else 260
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


def reference_problems() -> list[str]:
    """Every reference is pointed to from its SKILL.md, and every pointer resolves.

    Pointers are validated in SKILL.md only. Reference files mention `references/...`
    as prose examples (skill-authoring.md teaches the naming convention), so scanning
    them would flag teaching text as a broken link.
    """
    problems: list[str] = []
    for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            problems.append(f"{skill_dir.name}: missing SKILL.md")
            continue
        ref_dir = skill_dir / "references"
        files = {p.name for p in ref_dir.glob("*.md")} if ref_dir.is_dir() else set()
        linked = set(REF_LINK_RE.findall(skill_md.read_text(encoding="utf-8")))
        rel_skill = skill_md.relative_to(ROOT).as_posix()
        for missing in sorted(linked - files):
            problems.append(f"{rel_skill}: points to missing references/{missing}")
        for orphan in sorted(files - linked):
            problems.append(f"{skill_dir.name}/references/{orphan}: not pointed to from SKILL.md")
    return problems


def link_problems() -> list[str]:
    """Local markdown links must resolve on disk."""
    problems: list[str] = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = FENCE_RE.sub("", md.read_text(encoding="utf-8"))
        rel = md.relative_to(ROOT).as_posix()
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip()
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:", "#", "/")):
                continue
            path = target.split("#", 1)[0]
            if not path or path.startswith("data:"):
                continue
            if not (md.parent / path).exists():
                problems.append(f"{rel}: broken link `{target}`")
    return problems


def readme_problems() -> list[str]:
    """README must name every skill in the family."""
    readme = ROOT / "README.md"
    if not readme.exists():
        return ["README.md is missing"]
    text = readme.read_text(encoding="utf-8")
    return [f"README.md: does not mention `{name}`" for name in SKILL_NAMES if name not in text]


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
    all_problems.extend(reference_problems())
    all_problems.extend(link_problems())
    all_problems.extend(readme_problems())

    report = {
        "files": len(files),
        "problems": len(all_problems),
        "details": all_problems,
        "corpus_files": len(corpus),
        "yaml_parser": "pyyaml" if yaml is not None else "fallback",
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

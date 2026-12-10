#!/usr/bin/env python3
"""Quality gate for the craft-skills repository.

Checks every SKILL.md and reference for:
  - frontmatter parsed by a real YAML parser (PyYAML; strict fallback when absent),
    with duplicate keys rejected instead of silently keeping the last value
  - name matching the file or directory it describes
  - description caps (SKILL.md <= 60 chars for the host index, reference <= 90)
  - license MIT and metadata.author `stx`
  - unknown frontmatter keys
  - every skill in SKILL_NAMES present as skills/<name>/SKILL.md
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
import os
import re
import subprocess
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
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
REF_LINK_RE = re.compile(r"references/([\w.\-]+\.md)")
FENCE_RE = re.compile(r"^```.*?^```", re.S | re.M)

NGRAM = 8
OVERLAP_LIMIT = 0.05
SKILL_DESC_CAP = 60
REF_DESC_CAP = 90
AUTHOR = "stx"
VERSION_FILE = ROOT / "VERSION"


def repo_version() -> str | None:
    """The single version number for the bundle, from the VERSION file."""
    if not VERSION_FILE.exists():
        return None
    return VERSION_FILE.read_text(encoding="utf-8").strip() or None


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

if yaml is not None:
    _ConstructorError = yaml.constructor.ConstructorError

    class StrictLoader(yaml.SafeLoader):
        """SafeLoader that refuses duplicate mapping keys.

        PyYAML keeps the last value silently, so `author: stx` written twice passes
        any check that only reads the parsed dict. A duplicated key is a typo that
        changes meaning, so the gate treats it as a parse error.
        """

    def _construct_mapping(loader, node, deep=False):
        loader.flatten_mapping(node)
        mapping: dict = {}
        first_line: dict = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if key in mapping:
                raise _ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"duplicate key `{key}` (first on line {first_line[key]})",
                    key_node.start_mark,
                )
            # start_mark counts from the first line of the frontmatter block; the
            # block begins on file line 2, after the opening `---`.
            first_line[key] = key_node.start_mark.line + 2
            mapping[key] = loader.construct_object(value_node, deep=deep)
        return mapping

    StrictLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping
    )
else:
    StrictLoader = None
    _ConstructorError = Exception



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
            key = line.strip().partition(":")[0].strip()
            if key in data[current]:
                errors.append(f"line {line_no + 1}: duplicate key `{key}` under `{current}`")
            data[current][key] = _scalar(value)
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
        data = yaml.load(raw, Loader=StrictLoader) if StrictLoader else yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        problem = getattr(exc, "problem", None)
        detail = problem or (str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__)
        return {}, [f"frontmatter is not valid YAML: {detail}"]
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
        if is_skill:
            expected_version = repo_version()
            version = meta.get("version")
            if expected_version and str(version) != expected_version:
                problems.append(
                    f"{rel}: metadata.version is `{version}`, VERSION says `{expected_version}`"
                )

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


def required_skill_problems() -> list[str]:
    """Every skill in SKILL_NAMES exists as skills/<name>/SKILL.md, and VERSION exists.

    reference_problems() walks directories that exist, so deleting a skill removed it
    from the gate instead of failing it: the four-skill family was assumed, never
    checked. README mentions are not enough — a mention survives a deleted directory.
    """
    problems: list[str] = []
    if repo_version() is None:
        problems.append("VERSION: file is missing or empty")
    for name in SKILL_NAMES:
        skill_md = SKILLS / name / "SKILL.md"
        if not skill_md.exists():
            problems.append(f"skills/{name}/SKILL.md: required skill is missing")
    return problems


def readme_problems() -> list[str]:
    """README must name every skill in the family."""
    readme = ROOT / "README.md"
    if not readme.exists():
        return ["README.md is missing"]
    text = readme.read_text(encoding="utf-8")
    return [f"README.md: does not mention `{name}`" for name in SKILL_NAMES if name not in text]


def anchor_problems() -> list[str]:
    """A local link with a `#fragment` must point at a heading that exists.

    `link_problems()` checks only the file part, so `README.md#install-script`
    survives after the `## Install script` heading is renamed or removed — the
    link still resolves, it just lands nowhere.
    """
    problems: list[str] = []
    headings_cache: dict[Path, set[str]] = {}

    def slugs(path: Path) -> set[str]:
        if path not in headings_cache:
            found: set[str] = set()
            seen: dict[str, int] = {}
            text = FENCE_RE.sub("", path.read_text(encoding="utf-8"))
            for line in text.splitlines():
                m = HEADING_RE.match(line)
                if not m:
                    continue
                raw = m.group(2).strip()
                raw = re.sub(r"`|\*|_|\[|\]|\(|\)", "", raw).lower()
                slug = re.sub(r"[^\w\s-]", "", raw).strip().replace(" ", "-")
                # GitHub disambiguates repeated headings with -1, -2, ...
                if slug in seen:
                    seen[slug] += 1
                    slug = f"{slug}-{seen[slug] - 1}"
                else:
                    seen[slug] = 0
                found.add(slug)
            headings_cache[path] = found
        return headings_cache[path]

    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = FENCE_RE.sub("", md.read_text(encoding="utf-8"))
        rel = md.relative_to(ROOT).as_posix()
        for m in LINK_RE.finditer(text):
            target = m.group(1).strip()
            if "#" not in target or target.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            path_part, fragment = target.split("#", 1)
            if not fragment or path_part.startswith(("data:", "/")):
                continue
            # A bare `#anchor` points at a heading in the same file.
            dest = md if not path_part else md.parent / path_part
            if dest.suffix.lower() != ".md" or not dest.exists():
                continue
            if fragment.lower() not in slugs(dest):
                where = path_part or rel
                problems.append(f"{rel}: anchor `#{fragment}` has no heading in `{where}`")
    return problems


def head_tags() -> list[str] | None:
    """Tags pointing at HEAD, or None when that cannot be determined.

    A tag push in CI carries the tag in GITHUB_REF, which is exact and needs no
    subprocess; otherwise ask git. None means "unknown", never "no tags", so a
    host where git cannot run does not silently disable the check on a real tag.
    """
    ref = os.environ.get("GITHUB_REF", "")
    if ref.startswith("refs/tags/"):
        return [ref[len("refs/tags/"):]]
    try:
        out = subprocess.run(
            ["git", "tag", "--points-at", "HEAD"],
            cwd=ROOT, capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return [t.strip() for t in out.stdout.splitlines() if t.strip()]


def tag_problems() -> list[str]:
    """When HEAD is tagged `v<version>`, VERSION must be that version.

    The gate already compares VERSION with each skill's metadata.version, but
    nothing tied the number to the tag a release was cut from, so `v0.3.0` could
    be tagged on a tree that still says 0.2.0.
    """
    version = repo_version()
    if version is None:
        return []
    tags = head_tags()
    if not tags:
        return []
    problems: list[str] = []
    for tag in tags:
        if not tag.startswith("v"):
            continue
        if tag[1:] != version:
            problems.append(f"VERSION: `{version}` but HEAD is tagged `{tag}`")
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
    all_problems.extend(reference_problems())
    all_problems.extend(required_skill_problems())
    all_problems.extend(link_problems())
    all_problems.extend(anchor_problems())
    all_problems.extend(tag_problems())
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

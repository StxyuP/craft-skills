#!/usr/bin/env python3
"""Tests for scripts/check.py.

Each test copies the repo into a temp directory, breaks exactly one thing, and
asserts the gate reports it. A gate that never fails is not a gate.

Usage:
    python scripts/test_gate.py
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "scripts" / "check.py"
SKILLS = ("code-craft", "deck-craft", "visual-craft", "writing-craft")
COPY = ("skills", "README.md", "docs", "LICENSE", "LICENSES", "THIRD_PARTY_NOTICES.md", "VERSION")


def make_repo(tmp: Path) -> Path:
    repo = tmp / "repo"
    repo.mkdir()
    for name in COPY:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, repo / name)
        elif src.exists():
            shutil.copy2(src, repo / name)
    (repo / "scripts").mkdir()
    shutil.copy2(CHECK, repo / "scripts" / "check.py")
    return repo


def run_gate(repo: Path, *, no_yaml: bool = False, env: dict | None = None) -> tuple[int, list[str]]:
    child_env = dict(os.environ)
    child_env.pop("GITHUB_REF", None)
    if env:
        child_env.update(env)
    if no_yaml:
        code = (
            "import sys, runpy; sys.modules['yaml'] = None; "
            f"sys.argv = ['check.py', '--json']; "
            f"runpy.run_path({str(repo / 'scripts' / 'check.py')!r}, run_name='__main__')"
        )
        cmd = [sys.executable, "-c", code]
    else:
        cmd = [sys.executable, str(repo / "scripts" / "check.py"), "--json"]
    proc = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=120, env=child_env)
    try:
        report = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return proc.returncode, [f"non-json output: {proc.stdout[-400:]}{proc.stderr[-400:]}"]
    return proc.returncode, report["details"]


def rewrite(path: Path, pattern: str, replacement: str) -> None:
    text = path.read_text(encoding="utf-8")
    new, n = re.subn(pattern, replacement, text, count=1, flags=re.M)
    assert n == 1, f"pattern not found in {path}: {pattern}"
    path.write_text(new, encoding="utf-8")


class GateTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.repo = make_repo(self.tmp)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def assert_fires(self, needle: str, *, no_yaml: bool = False, env: dict | None = None) -> None:
        code, problems = run_gate(self.repo, no_yaml=no_yaml, env=env)
        self.assertEqual(code, 1, f"gate passed but should fail: {problems}")
        self.assertTrue(
            any(needle in p for p in problems),
            f"expected a problem containing {needle!r}, got {problems}",
        )

    def test_clean_repo_passes(self) -> None:
        code, problems = run_gate(self.repo)
        self.assertEqual(code, 0, problems)
        self.assertEqual(problems, [])

    def test_clean_repo_passes_without_pyyaml(self) -> None:
        code, problems = run_gate(self.repo, no_yaml=True)
        self.assertEqual(code, 0, problems)

    def test_long_skill_description_fails(self) -> None:
        path = self.repo / "skills" / "visual-craft" / "SKILL.md"
        rewrite(path, r'^description: ".*"$', 'description: "' + "x" * 61 + '"')
        self.assert_fires("description is 61 chars (max 60)")

    def test_long_reference_description_fails(self) -> None:
        path = self.repo / "skills" / "visual-craft" / "references" / "motion.md"
        rewrite(path, r'^description: ".*"$', 'description: "' + "x" * 91 + '"')
        self.assert_fires("description is 91 chars (max 90)")

    def test_wrong_author_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "SKILL.md"
        rewrite(path, r"^  author: .*$", "  author: someone-else")
        self.assert_fires("metadata.author is `someone-else`, expected `stx`")

    def test_missing_author_fails(self) -> None:
        path = self.repo / "skills" / "deck-craft" / "SKILL.md"
        rewrite(path, r"^  author: .*\n", "")
        self.assert_fires("metadata.author is `None`")

    def test_invalid_yaml_fails(self) -> None:
        path = self.repo / "skills" / "writing-craft" / "SKILL.md"
        rewrite(path, r'^description: ".*"$', 'description: "unclosed quote')
        self.assert_fires("not valid YAML")

    def test_invalid_yaml_fails_without_pyyaml(self) -> None:
        path = self.repo / "skills" / "writing-craft" / "SKILL.md"
        rewrite(path, r"^  author: .*$", "\tauthor: stx")
        self.assert_fires("tab indentation is not valid YAML", no_yaml=True)

    def test_unknown_frontmatter_key_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "SKILL.md"
        rewrite(path, r"^license: MIT$", "license: MIT\nmystery: true")
        self.assert_fires("unknown frontmatter key `mystery`")

    def test_unknown_metadata_key_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "SKILL.md"
        rewrite(path, r"^  author: stx$", "  author: stx\n  mystery: 1")
        self.assert_fires("unknown metadata key `mystery`")

    def test_non_mit_license_fails(self) -> None:
        path = self.repo / "skills" / "visual-craft" / "SKILL.md"
        rewrite(path, r"^license: MIT$", "license: Apache-2.0")
        self.assert_fires("license is `Apache-2.0`, expected MIT")

    def test_name_mismatch_fails(self) -> None:
        path = self.repo / "skills" / "deck-craft" / "SKILL.md"
        rewrite(path, r"^name: .*$", "name: deck-crafts")
        self.assert_fires("name `deck-crafts` does not match `deck-craft`")

    def test_broken_reference_pointer_fails(self) -> None:
        path = self.repo / "skills" / "visual-craft" / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\n- `references/ghost.md` — when nothing exists.\n", encoding="utf-8")
        self.assert_fires("points to missing references/ghost.md")

    def test_orphan_reference_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "references" / "orphan.md"
        path.write_text(
            "---\nname: orphan\ndescription: \"Nothing points here.\"\nlicense: MIT\n"
            "metadata:\n  author: stx\n---\n\n# Orphan\n\n## Verification\n\nNone.\n",
            encoding="utf-8",
        )
        self.assert_fires("orphan.md: not pointed to from SKILL.md")

    def test_broken_markdown_link_fails(self) -> None:
        path = self.repo / "README.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\nSee [the missing doc](docs/NOPE.md).\n", encoding="utf-8")
        self.assert_fires("broken link `docs/NOPE.md`")

    def test_banned_phrase_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\nThis is a robust approach.\n", encoding="utf-8")
        self.assert_fires("banned phrase `robust`")

    def test_banned_phrase_inside_code_fence_is_allowed(self) -> None:
        path = self.repo / "skills" / "code-craft" / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\n```\nthis is a robust approach\n```\n", encoding="utf-8")
        code, problems = run_gate(self.repo)
        self.assertEqual(code, 0, problems)

    def test_missing_verification_section_fails(self) -> None:
        path = self.repo / "skills" / "deck-craft" / "references" / "build.md"
        text = path.read_text(encoding="utf-8").replace("## Verification", "## Verify")
        path.write_text(text, encoding="utf-8")
        self.assert_fires("missing `## Verification` section")

    def test_table_pipe_mismatch_fails(self) -> None:
        path = self.repo / "skills" / "deck-craft" / "references" / "build.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\n| a | b |\n| --- | --- |\n| only one |\n", encoding="utf-8")
        self.assert_fires("table row has")

    def test_readme_missing_skill_name_fails(self) -> None:
        path = self.repo / "README.md"
        text = path.read_text(encoding="utf-8").replace("writing-craft", "prose-thing")
        path.write_text(text, encoding="utf-8")
        self.assert_fires("does not mention `writing-craft`")

    def test_size_cap_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "references" / "debug.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\nfiller\n" * 300, encoding="utf-8")
        self.assert_fires("lines (cap 260)")

    def test_missing_skill_directory_fails(self) -> None:
        """A deleted skill used to disappear from the gate instead of failing it."""
        shutil.rmtree(self.repo / "skills" / "writing-craft")
        self.assert_fires("skills/writing-craft/SKILL.md: required skill is missing")

    def test_duplicate_yaml_key_fails(self) -> None:
        """Same value twice is still a duplicate; PyYAML keeps the last silently."""
        path = self.repo / "skills" / "deck-craft" / "SKILL.md"
        rewrite(path, r"^  author: stx$", "  author: stx\n  author: stx")
        self.assert_fires("duplicate key `author`")

    def test_duplicate_yaml_key_fails_without_pyyaml(self) -> None:
        path = self.repo / "skills" / "deck-craft" / "SKILL.md"
        rewrite(path, r"^  author: stx$", "  author: stx\n  author: stx")
        self.assert_fires("duplicate key `author`", no_yaml=True)

    def test_duplicate_key_with_another_value_fails(self) -> None:
        path = self.repo / "skills" / "code-craft" / "SKILL.md"
        rewrite(path, r"^  author: stx$", "  author: stx\n  author: intruder")
        self.assert_fires("duplicate key `author`")

    def test_version_drift_fails(self) -> None:
        path = self.repo / "skills" / "visual-craft" / "SKILL.md"
        current = (self.repo / "VERSION").read_text(encoding="utf-8").strip()
        rewrite(path, r'^  version: ".*"$', '  version: "9.9.9"')
        self.assert_fires(f"VERSION says `{current}`")

    def test_missing_version_file_fails(self) -> None:
        (self.repo / "VERSION").unlink()
        self.assert_fires("VERSION: file is missing or empty")

    def test_anchor_to_missing_heading_fails(self) -> None:
        readme = self.repo / "README.md"
        with readme.open("a", encoding="utf-8") as fh:
            fh.write("\n[nowhere](#definitely-not-a-heading)\n")
        self.assert_fires("anchor `#definitely-not-a-heading` has no heading")

    def test_anchor_to_existing_heading_passes(self) -> None:
        readme = self.repo / "README.md"
        heading = next(
            line.lstrip("#").strip() for line in readme.read_text(encoding="utf-8").splitlines()
            if line.startswith("## ")
        )
        slug = re.sub(r"[^\w\s-]", "", heading.lower()).strip().replace(" ", "-")
        with readme.open("a", encoding="utf-8") as fh:
            fh.write(f"\n[top](#{slug})\n")
        code, problems = run_gate(self.repo)
        self.assertEqual(code, 0, problems)

    def test_tag_mismatch_fails(self) -> None:
        self.assert_fires("but HEAD is tagged `v9.9.9`", env={"GITHUB_REF": "refs/tags/v9.9.9"})

    def test_tag_matching_version_passes(self) -> None:
        version = (self.repo / "VERSION").read_text(encoding="utf-8").strip()
        code, problems = run_gate(self.repo, env={"GITHUB_REF": f"refs/tags/v{version}"})
        self.assertEqual(code, 0, problems)

    def test_branch_ref_does_not_trigger_tag_gate(self) -> None:
        code, problems = run_gate(self.repo, env={"GITHUB_REF": "refs/heads/main"})
        self.assertEqual(code, 0, problems)


if __name__ == "__main__":
    unittest.main(verbosity=2)

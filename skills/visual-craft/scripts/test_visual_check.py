#!/usr/bin/env python3
"""Tests for visual_check. Each case is a page shape the tool must judge the same way twice."""

from __future__ import annotations

import io
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import visual_check as vc

PLAIN = """
:root { --bg: #ffffff; --ink: #111827; --accent: #2563eb; }
body { background: var(--bg); color: var(--ink); font-size: 16px; }
a { color: var(--accent); }
h1 { font-size: 40px; }
p { font-size: 18px; }
small { font-size: 14px; }
"""

RICH = """
:root {
  --paper: #f6f1e7; --ink: #17130e; --muted: #6b5c48;
  --ember: #c2410c; --teal: #0f4c46; --brass: #e0a21b;
}
body { background: var(--paper); color: var(--ink); font-size: 19px; }
h1 { font-size: 80px; color: var(--teal); }
.kicker { color: var(--ember); font-size: 11px; }
.plate { background: var(--teal); color: var(--brass); }
.lead { font-size: 25px; color: var(--muted); }
.cell h3 { font-size: 34px; }
"""


def run(text: str) -> dict:
    return vc.measure(text)


class ColourTests(unittest.TestCase):
    def test_one_hue_page_is_plain(self):
        report = run(PLAIN)
        self.assertEqual(report["verdict"], "PLAIN")
        self.assertTrue(any("hues:" in p for p in report["problems"]))

    def test_three_hue_page_is_rich(self):
        report = run(RICH)
        self.assertEqual(report["verdict"], "RICH", report["problems"])
        self.assertGreaterEqual(len(report["hues"]), 3)

    def test_three_hues_of_one_family_still_fail_chroma(self):
        # Three pastels in three hue families: the bins are distinct, the page still reads
        # as one washed-out surface because nothing reaches C 0.12.
        page = """
        body { background: #fdf2f8; color: #3f3f46; font-size: 16px; }
        h1 { font-size: 60px; color: #fbcfe8; }
        h2 { font-size: 34px; color: #fef3c7; }
        p { font-size: 19px; color: #a5f3fc; }
        """
        report = run(page)
        self.assertEqual(report["verdict"], "PLAIN")
        self.assertTrue(any("max chroma" in p for p in report["problems"]), report["problems"])

    def test_pure_white_behind_a_variable_is_flagged(self):
        report = run(PLAIN)
        self.assertTrue(any("pure #ffffff" in p for p in report["problems"]), report["problems"])

    def test_short_hex_is_expanded(self):
        light, chroma, _ = vc.to_oklch(vc._hex_rgb("fff"))
        self.assertAlmostEqual(light, 1.0, places=3)
        self.assertAlmostEqual(chroma, 0.0, places=3)

    def test_rgb_function_is_read(self):
        report = run(
            "body{background:rgb(246,241,231);color:rgb(23,19,14);font-size:16px}"
            "h1{font-size:80px;color:rgb(194,65,12)}"
            "h2{font-size:34px;color:rgb(15,76,70)}"
            "p{font-size:19px;color:rgb(224,162,27)}"
        )
        self.assertGreaterEqual(report["chromatic_colors"], 3, report)

    def test_rem_and_pt_are_converted(self):
        _, sizes, _ = vc.extract("a{font-size:2rem} b{font-size:12pt} c{font-size:24px}")
        self.assertEqual(sorted(sizes), [16.0, 24.0, 32.0])


class ScaleTests(unittest.TestCase):
    def test_flat_type_scale_is_plain(self):
        page = """
        body{background:#f6f1e7;color:#17130e;font-size:16px}
        h1{font-size:19px;color:#c2410c}
        h2{font-size:20px;color:#0f4c46}
        p{font-size:17px;color:#e0a21b}
        """
        report = run(page)
        self.assertEqual(report["verdict"], "PLAIN")
        self.assertTrue(any("type scale" in p for p in report["problems"]), report["problems"])

    def test_scale_steps_match_the_ratio(self):
        _, sizes, _ = vc.extract("h1{font-size:80px} p{font-size:16px}")
        self.assertEqual(sizes, [80.0, 16.0])
        self.assertAlmostEqual(vc.measure("h1{font-size:80px}")["scale_steps"], 7.21, places=2)


class CliTests(unittest.TestCase):
    def test_exit_code_is_one_for_plain(self):
        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
            fh.write(PLAIN)
            path = fh.name
        with redirect_stdout(io.StringIO()):
            self.assertEqual(vc.main([path]), 1)
            self.assertEqual(vc.main([path, "--json"]), 1)
        Path(path).unlink()

    def test_missing_file_is_an_error_not_a_verdict(self):
        import tempfile

        with redirect_stdout(io.StringIO()):
            with redirect_stderr(io.StringIO()):
                self.assertEqual(vc.main([str(Path(tempfile.gettempdir()) / "nope-does-not-exist.html")]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)

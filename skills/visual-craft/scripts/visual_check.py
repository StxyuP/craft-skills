#!/usr/bin/env python3
"""Measure whether a design is plain, so "it feels flat" becomes a number.

Reads HTML or CSS, extracts every declared color and font size, and reports the
three things that separate a rich page from a clean-but-dead one:

  hues      distinct chromatic hues, 30-degree bins in OKLCH
  chroma    the strongest color on the page, in OKLCH C
  scale     how many 1.25x steps the largest type sits above body

A page that fails any floor is PLAIN, and the report names the floor it missed.
No dependencies, no browser: this runs anywhere Python does.

    python visual_check.py page.html
    python visual_check.py styles.css --json
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

# Floors. A page below all of these is clean and forgettable; a page above them
# has somewhere for the eye to land. Changing a number here changes the skill.
MIN_HUES = 3
MIN_MAX_CHROMA = 0.12
MIN_SCALE_STEPS = 3.0
MIN_TYPE_SIZES = 4

HEX_RE = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
RGB_RE = re.compile(
    r"rgba?\(\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})"
)
FONT_RE = re.compile(r"font-size\s*:\s*([\d.]+)\s*(px|rem|em|pt)")
COMMENT_RE = re.compile(r"/\*.*?\*/|<!--.*?-->", re.S)
BG_RE = re.compile(r"background(?:-color)?\s*:\s*([^;}\n]+)")
VAR_DEF_RE = re.compile(r"(--[\w-]+)\s*:\s*([^;}\n]+)")
VAR_USE_RE = re.compile(r"var\(\s*(--[\w-]+)\s*(?:,[^)]*)?\)")


def _linear(channel: int) -> float:
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _cbrt(x: float) -> float:
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def to_oklch(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    """sRGB 0-255 to OKLCH. L 0-1, C 0-0.4ish, H degrees."""
    r, g, b = (_linear(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = _cbrt(l), _cbrt(m), _cbrt(s)
    light = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return light, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _hex_rgb(hex_digits: str) -> tuple[int, int, int]:
    if len(hex_digits) == 3:
        hex_digits = "".join(c * 2 for c in hex_digits)
    return (
        int(hex_digits[0:2], 16),
        int(hex_digits[2:4], 16),
        int(hex_digits[4:6], 16),
    )


def extract(text: str) -> tuple[list[tuple[str, tuple[int, int, int]]], list[float], list[str]]:
    text = COMMENT_RE.sub(" ", text)
    colors: list[tuple[str, tuple[int, int, int]]] = []
    for match in HEX_RE.finditer(text):
        colors.append(("#" + match.group(1).lower(), _hex_rgb(match.group(1))))
    for match in RGB_RE.finditer(text):
        rgb = (
            min(255, int(match.group(1))),
            min(255, int(match.group(2))),
            min(255, int(match.group(3))),
        )
        colors.append(("rgb" + str(rgb), rgb))

    sizes: list[float] = []
    for match in FONT_RE.finditer(text):
        value, unit = float(match.group(1)), match.group(2)
        sizes.append(value * 16 if unit in ("rem", "em") else value * 4 / 3 if unit == "pt" else value)

    surfaces = [m.group(1).strip().lower() for m in BG_RE.finditer(text)]
    # `background: var(--bg)` is how every modern page sets its surface, so a
    # pure white field hides behind a variable name unless the vars are resolved.
    defined = {m.group(1): m.group(2).strip().lower() for m in VAR_DEF_RE.finditer(text)}
    resolved: list[str] = []
    for surface in surfaces:
        name = VAR_USE_RE.fullmatch(surface)
        resolved.append(defined.get(name.group(1), surface) if name else surface)
    return colors, sizes, resolved


def measure(text: str) -> dict:
    colors, sizes, surfaces = extract(text)
    unique: dict[str, tuple[float, float, float]] = {}
    for name, rgb in colors:
        unique.setdefault(name, to_oklch(rgb))

    chromatic = {n: v for n, v in unique.items() if v[1] >= 0.04}
    hues = sorted({int(v[2] // 30) * 30 for v in chromatic.values()})
    max_chroma = max((v[1] for v in unique.values()), default=0.0)

    body = 16.0
    largest = max(sizes, default=body)
    steps = math.log(largest / body, 1.25) if largest > body else 0.0

    flat_surfaces = [
        s
        for s in surfaces
        if re.fullmatch(r"#(fff|ffffff|000|000000)|white|black", s)
    ]

    problems: list[str] = []
    if len(hues) < MIN_HUES:
        problems.append(
            f"hues: {len(hues)} distinct ({', '.join(str(h) for h in hues) or 'none'}), need {MIN_HUES}"
        )
    if not chromatic:
        problems.append("chroma: no color reaches C 0.04, the page has no color at all")
    if max_chroma < MIN_MAX_CHROMA:
        problems.append(
            f"max chroma: {max_chroma:.3f}, need {MIN_MAX_CHROMA} — every color is a grey"
        )
    if steps < MIN_SCALE_STEPS:
        problems.append(
            f"type scale: {steps:.2f} steps above 16px, need {MIN_SCALE_STEPS} — the headline is a label"
        )
    if len(set(sizes)) < MIN_TYPE_SIZES:
        problems.append(f"type sizes: {len(set(sizes))} distinct, need {MIN_TYPE_SIZES}")
    if flat_surfaces:
        problems.append(
            f"surface: pure {flat_surfaces[0]} — a 100% neutral field has no temperature"
        )

    return {
        "colors": len(unique),
        "chromatic_colors": len(chromatic),
        "hues": hues,
        "max_chroma": round(max_chroma, 4),
        "largest_px": round(largest, 1),
        "scale_steps": round(steps, 2),
        "type_sizes": sorted(set(sizes)),
        "flat_surfaces": flat_surfaces[:3],
        "problems": problems,
        "verdict": "PLAIN" if problems else "RICH",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", type=Path)
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    args = parser.parse_args(argv)

    try:
        text = args.path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"cannot read {args.path}: {exc}", file=sys.stderr)
        return 2

    report = measure(text)
    if args.json:
        print(json.dumps(report, indent=2))
        return 0 if report["verdict"] == "RICH" else 1

    print(f"{args.path}: {report['colors']} colors, {report['chromatic_colors']} chromatic")
    print(f"  hues       {report['hues'] or 'none'}")
    print(f"  max chroma {report['max_chroma']} (need {MIN_MAX_CHROMA})")
    print(f"  type scale {report['scale_steps']} steps above 16px, largest {report['largest_px']}px")
    print(f"  sizes      {report['type_sizes']}")
    for problem in report["problems"]:
        print(f"  - {problem}")
    print(f"VERDICT: {report['verdict']}")
    return 0 if report["verdict"] == "RICH" else 1


if __name__ == "__main__":
    raise SystemExit(main())

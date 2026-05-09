#!/usr/bin/env python3
"""
Generate a scaled font.ini for Neocron's RPOS UI.

Modes:
    1) Uniform scale:
        ./scale-fonts.py 1.5 > ../ini/font.ini

    2) Per-section scale (recommended for legibility without overflow):
        ./scale-fonts.py --section RPOS=1.5 --section RPOSBIG=1.2 ...

    3) "Balanced" preset — bumps data fonts to 1.5x but keeps headers at
       1.2x so they don't overflow the 2004-pixel-size UI frames:
        ./scale-fonts.py --balanced > ../ini/font.ini

The balanced preset corresponds to:
    TERMINAL=1.5, MAINMENU=1.5, CHAT=1.3, RPOS=1.5,
    RPOSBIG=1.2, RPOSCHAT=1.4, DAMAGE=1.5

Use the balanced preset on 1080p displays where Phase 2C (D3D9 sprite
scaling) hasn't shipped yet — it's the highest text size that still fits
inside the unscaled UI frame artwork.
"""

import argparse
import os
import re
import sys

DEFAULT_SOURCE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "ini", "font.ini-source",
)
SECTION_RE = re.compile(r"^\s*\[([^\]]+)\]\s*$")
SIZE_RE = re.compile(r"^(\s*SIZE\s*=\s*)(\d+)\s*$", re.IGNORECASE)

BALANCED_PRESET = {
    "TERMINAL": 1.5,
    "MAINMENU": 1.5,
    "CHAT": 1.3,
    "RPOS": 1.5,
    "RPOSBIG": 1.2,
    "RPOSCHAT": 1.4,
    "DAMAGE": 1.5,
}


def scale_lines(lines, factor_for):
    """factor_for: callable(section_name) -> float scale factor."""
    out = []
    section = None
    for line in lines:
        sm = SECTION_RE.match(line)
        if sm:
            section = sm.group(1).upper()
            out.append(line)
            continue
        m = SIZE_RE.match(line)
        if m and section is not None:
            old = int(m.group(2))
            f = factor_for(section)
            new = max(1, round(old * f))
            out.append(f"SIZE={new}\n")
        else:
            out.append(line)
    return out


def parse_section_overrides(items):
    out = {}
    for item in items or ():
        if "=" not in item:
            sys.exit(f"--section value must be NAME=FLOAT, got: {item!r}")
        name, val = item.split("=", 1)
        try:
            out[name.strip().upper()] = float(val)
        except ValueError:
            sys.exit(f"--section {name}: not a float: {val!r}")
    return out


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scale", nargs="?", type=float, default=None,
                   help="uniform scale factor (e.g. 1.5)")
    p.add_argument("--balanced", action="store_true",
                   help="apply per-section preset that fits within unscaled UI frames")
    p.add_argument("--section", action="append", metavar="NAME=FLOAT",
                   help="per-section override; can be repeated")
    p.add_argument("--source", default=DEFAULT_SOURCE,
                   help="source font.ini (default: ../ini/font.ini-source)")
    args = p.parse_args()

    if args.balanced and args.scale is not None:
        sys.exit("--balanced and a positional scale are mutually exclusive")
    if not (args.balanced or args.scale or args.section):
        p.print_help(sys.stderr)
        sys.exit("\nmust pass: a scale, --balanced, or one or more --section")

    if not os.path.isfile(args.source):
        sys.exit(f"source not found: {args.source}")

    overrides = parse_section_overrides(args.section)
    base = BALANCED_PRESET if args.balanced else {}
    fallback = args.scale if args.scale is not None else 1.0

    def factor_for(section):
        if section in overrides:
            return overrides[section]
        if section in base:
            return base[section]
        return fallback

    with open(args.source, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    sys.stdout.writelines(scale_lines(lines, factor_for))


if __name__ == "__main__":
    main()

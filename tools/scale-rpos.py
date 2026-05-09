#!/usr/bin/env python3
"""
Scale Neocron's rpos.ini window positions to compensate for the matrix-based
HUD scaling in `neocron-rpos-bitmap-scale`.

Background. The bitmap-scale addon multiplies the HUD's local-to-screen
matrix by a scale factor (default 1.2x), expanding HUD geometry around the
screen centre in NDC space. Without compensation, a window the user
positioned near the right edge (e.g. X=1693 on a 1920-wide screen) gets
pushed even further right by the scale and disappears off the side.

This script applies the INVERSE transform to rpos.ini X/Y values:

    new_X = cx + (old_X - cx) / SCALE
    new_Y = cy + (old_Y - cy) / SCALE

where (cx, cy) is the screen centre. After the in-engine matrix scale, the
window ends up at its original on-screen position but at SCALE× size. Edge
windows therefore stay visible while still benefiting from the scale.

Sub-keys other than X= and Y= (State=, Mask*=, Tip*=, ExtraRows/Columns,
HUDTheme=, Version=, SubVersion=) are preserved verbatim.

Usage:
    ./scale-rpos.py --resolution 1920x1080 --scale 1.2 [< source.ini] > rpos.ini
    ./scale-rpos.py --resolution 1920x1080 --scale 1.2 --source ../ini/rpos.ini-source > ../ini/rpos.ini

Defaults read from ../ini/rpos.ini-source if --source is omitted.
"""

import argparse
import os
import re
import sys

DEFAULT_SOURCE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "ini", "rpos.ini-source",
)
SECTION_RE = re.compile(r"^\s*\[([^\]]+)\]\s*$")
COORD_RE   = re.compile(r"^(\s*)([XY])\s*=\s*(-?\d+)\s*$", re.IGNORECASE)


def scale_lines(lines, sx, sy, cx, cy, screen_w, screen_h, margin):
    """Apply inverse-scale around (cx, cy) to X= and Y= values, clamped to
    [margin, screen - margin] so windows can't end up totally off-screen."""
    out = []
    for line in lines:
        m = COORD_RE.match(line)
        if not m:
            out.append(line)
            continue
        indent, axis, val_s = m.group(1), m.group(2).upper(), int(m.group(3))
        if axis == "X":
            new = round(cx + (val_s - cx) / sx)
            new = max(margin, min(screen_w - margin, new))
        else:
            new = round(cy + (val_s - cy) / sy)
            new = max(margin, min(screen_h - margin, new))
        out.append(f"{indent}{axis}={new}\n")
    return out


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--resolution", required=True,
                   help="target screen resolution, e.g. 1920x1080")
    p.add_argument("--scale", type=float, required=True,
                   help="matrix scale factor used by neocron-rpos-bitmap-scale (e.g. 1.2)")
    p.add_argument("--scale-y", type=float, default=None,
                   help="optional separate Y scale (defaults to --scale)")
    p.add_argument("--margin", type=int, default=4,
                   help="pixel margin from screen edges to clamp positions to (default 4)")
    p.add_argument("--source", default=DEFAULT_SOURCE,
                   help="source rpos.ini (default: ../ini/rpos.ini-source)")
    args = p.parse_args()

    if "x" not in args.resolution.lower():
        sys.exit(f"--resolution must be WxH, got {args.resolution!r}")
    w_s, h_s = args.resolution.lower().split("x", 1)
    try:
        screen_w, screen_h = int(w_s), int(h_s)
    except ValueError:
        sys.exit(f"--resolution must be ints, got {args.resolution!r}")

    if args.scale <= 0:
        sys.exit("--scale must be > 0")
    sx = args.scale
    sy = args.scale_y if args.scale_y is not None else args.scale
    cx, cy = screen_w / 2.0, screen_h / 2.0

    if not os.path.isfile(args.source):
        sys.exit(f"source not found: {args.source}")
    with open(args.source, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    sys.stdout.writelines(
        scale_lines(lines, sx, sy, cx, cy, screen_w, screen_h, args.margin))


if __name__ == "__main__":
    main()

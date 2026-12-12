#!/usr/bin/env python3
"""check-palette.py -- flag chart colours outside the hub's three primaries.

Reads every hex colour inside <script> blocks (and assets/*.js), because that is
where chart series colours live and where hub-theme.css cannot reach.

  OFF-PALETTE  a saturated hue that is not Bay Blue, Berkshire Green, the
               cranberry mark #A81733 or cranberry text #680A1D  -> fails
  TEXT-GREEN   #2A6B44 inside chart code: the text green reads grey as a mark
               -> warning (it is legal in tooltips and labels)

Greys are not reported: grids, ticks and muted text use them legitimately.
Grey DATA marks are still against the rules; this script cannot tell a grey
series from a grey gridline, so that stays a review item.

Usage:
  python scripts/check-palette.py                 # every page, report only
  python scripts/check-palette.py page.html ...   # these files; exit 1 on any OFF-PALETTE
Palette source of truth: assets/hub-palette.js.
"""
import colorsys
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED = {"14558F", "388557", "A81733", "680A1D"}
ALLOWED |= {"7EA2C1", "CF7F8F", "92BCA3"}   # 55% tints of the primaries (hub-palette.js tint)
# Reviewed exceptions, each with its reason. Add here only after a look.
ALLOWED |= {
    # a single-hue SEQUENTIAL ramp of Bay Blue (ma-housing price-distribution bars):
    # magnitude, not identity, so it is legal under the dataviz rules
    "BBD3EA", "9BBEDF", "7BA8D3", "5B92C7", "3C7CBB", "2A68A4", "1E5285",
    # chart-kit onNavy text steps, contrast-checked for hero TEXT on Bay Blue,
    # and its ink; neither is a chart mark
    "EFC66B", "8FE3B4", "FFC2CC", "0F2942",
    # instrument.html: the hub's own blue-to-red RAMP as a continuous colour scale
    # (same stops as the 7px stripe); a diverging scale, not series identity
    "08243D", "5C97CC", "CE6A78", "BFD6F0",
}
TEXT_GREEN = "2A6B44"
SCRIPT = re.compile(r"<script(?![^>]*ld\+json)[^>]*>([\s\S]*?)</script>", re.I)
HEX = re.compile(r"#([0-9a-fA-F]{6})(?:[0-9a-fA-F]{2})?\b")   # 8-digit hex = colour + alpha


def chroma(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    _, l, s = colorsys.rgb_to_hls(r, g, b)
    return s * (1 - abs(2 * l - 1))


def scan(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    code = "".join(SCRIPT.findall(text)) if path.endswith(".html") else text
    # Comments name the old colours on purpose (the history of a fix); skip them.
    code = re.sub(r"/\*[\s\S]*?\*/", "", code)
    code = re.sub(r"(?m)(^|[^:'\"])//.*$", r"\1", code)
    off, warn = {}, 0
    for h in (m.upper() for m in HEX.findall(code)):
        if h in ALLOWED:
            continue
        if h == TEXT_GREEN:
            warn += 1
        elif chroma(h) > 0.18:
            off[h] = off.get(h, 0) + 1
    return off, warn


def main(argv):
    explicit = bool(argv)
    files = argv or sorted(glob.glob(os.path.join(ROOT, "*.html"))) + sorted(glob.glob(os.path.join(ROOT, "assets", "*.js")))
    bad = 0
    for f in files:
        off, warn = scan(f)
        if not off and not warn:
            continue
        name = os.path.relpath(f, ROOT)
        top = " ".join("#%s x%d" % (h, n) for h, n in sorted(off.items(), key=lambda kv: -kv[1])[:6])
        print("%-40s OFF-PALETTE %3d  TEXT-GREEN %3d  %s" % (name, sum(off.values()), warn, top))
        bad += bool(off)
    print("%d file(s) with off-palette chart colours" % bad)
    return 1 if (explicit and bad) else 0


if __name__ == "__main__":
    assert chroma("14558F") > 0.18 and chroma("8C979B") < 0.18  # blue is a hue, slate is grey
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Every "see the method" pointer must land on a real heading in method.html.

WHY THIS EXISTS
---------------
Each dashboard carries a standing line: "Every figure on this page is listed
with its source in the <Energy> section of the method". As of 2026-12-20 that
deferral is the recorded provenance for 164 of the 415 pinned chart arrays --
the ones with no source statement on the chart itself.

That makes a method.html heading rename a provenance outage. Nothing would
look broken: the pages still render, the link still clicks, it just lands
nowhere, and 164 arrays quietly point at a section that no longer exists. A
deferral to a missing anchor is worse than no deferral, because it reads as
sourced.

So the pointer is tested rather than trusted. This is the same rule the chart
array checker records about owner scripts: a claim of provenance that can rot
silently must have something that fails when it rots.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DEFERRAL = re.compile(r"""class=["'][^"']*\bmsrc\b[^"']*["'][^>]*>(.*?)</""", re.S | re.I)
HREF = re.compile(r"""href=["']method\.html#([^"'#]+)["']""")


def main():
    method = REPO / "method.html"
    if not method.exists():
        print("ERROR: method.html is missing and 164 chart arrays defer to it",
              file=sys.stderr)
        return 1
    anchors = set(re.findall(r"""id=["']([^"']+)["']""",
                             method.read_text(encoding="utf-8", errors="replace")))

    problems, checked = [], 0
    for page in sorted(REPO.glob("*.html")):
        if page.name == "method.html":
            continue
        src = page.read_text(encoding="utf-8", errors="replace")
        for block in DEFERRAL.finditer(src):
            for anchor in HREF.findall(block.group(1)):
                checked += 1
                if anchor not in anchors:
                    problems.append(f"{page.name} defers to method.html#{anchor}, "
                                    "which is not a heading in method.html")

    if not checked:
        print("no method deferrals found at all -- either every page lost its "
              "pointer or this reader is broken", file=sys.stderr)
        return 1

    print(f"{checked} method-ledger deferrals checked across the dashboards")
    if problems:
        print("\nprovenance pointers lead nowhere:")
        for msg in problems:
            print(f"  FAIL  {msg}")
        return 1
    print("every deferral lands on a real method.html section")
    return 0


if __name__ == "__main__":
    sys.exit(main())

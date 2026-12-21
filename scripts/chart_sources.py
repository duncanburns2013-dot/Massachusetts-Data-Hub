#!/usr/bin/env python3
"""Resolve each chart array to what its own page states as the source.

HOW THE PAGES ACTUALLY WORK, measured 2026-12-20 and not assumed:

  - three chart-wiring forms: sc('id',...), safeChart('id',...), and
    new Chart(document.getElementById('id'), ...);
  - two attribution classes, split by page: class="src" (Boston, Haverhill,
    immigration, tax-burden) and class="source" (pension, tax-budget,
    education, energy). Scanning for only one of them is what produced an
    earlier report that three of these pages were unsourced. They are among
    the best-sourced on the site;
  - class="cs" is NOT a source. It is a descriptive note ("Rate -- $800K
    constant basis", "Still open, or took longer than 30 days"). Including it
    raised coverage from 28 to 36 and every one of those 8 was a caption
    recorded as provenance. Excluded deliberately.

TIERS, because a resolver that cannot tell these apart is worse than none:

  card      the source element sits inside the chart's own card. Trustworthy:
            the statement and the chart are the same unit of markup.
  section   the nearest source element is further up, covering a section that
            holds several charts. It may or may not describe THIS array, so it
            is recorded for a human to confirm, never asserted.
  none      no statement found.

The method is derived from an outside review that mapped all 51 by hand. Its
script carried a per-page lookup table specific to that bundle; this does not,
because a hardcoded fragment list rots silently the first time a caption is
reworded. The tree walk reproduced its chart assignments without the table,
including the two same-named `natl` arrays landing on different charts.
"""
from html.parser import HTMLParser
import re

CAPTION_CLASSES = ("src", "source")
CARD_CLASSES = ("chart-card", "cd", "card", "section")
CALL = re.compile(r"""\b(?:sc|safeChart|new\s+Chart)\s*\(\s*"""
                  r"""(?:['"]([^'"]+)['"]|document\.getElementById\(\s*['"]([^'"]+)['"]\s*\))""")


class Node:
    def __init__(self, tag="", attrs=(), parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def text(self):
        return " ".join(" ".join(x.text() if isinstance(x, Node) else x
                                 for x in self.children).split())

    def walk(self):
        yield self
        for x in self.children:
            if isinstance(x, Node):
                yield from x.walk()

    def cls(self, c):
        return c in self.attrs.get("class", "").split()


class Tree(HTMLParser):
    VOID = set("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self):
        super().__init__()
        self.root = Node()
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in self.VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n.parent:
            if n.tag == tag:
                self.cur = n.parent
                return
            n = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def _call_end(s, start):
    """End of a call expression, respecting nesting, quotes and escapes."""
    depth = 0
    quote = None
    esc = False
    for i in range(start, len(s)):
        c = s[i]
        if quote:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                quote = None
        elif c in "'\"`":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
    return len(s)


def _caption_in(node):
    for x in node.walk():
        if any(x.cls(c) for c in CAPTION_CLASSES):
            t = x.text()
            if t:
                return t
    return ""


def chart_calls(html):
    """[(canvas_id, start, end, title, card_caption, section_caption, body)]."""
    tree = Tree()
    tree.feed(html)
    ids = {n.attrs.get("id"): n for n in tree.root.walk() if n.attrs.get("id")}
    out = []
    for m in CALL.finditer(html):
        cid = m.group(1) or m.group(2)
        end = _call_end(html, html.index("(", m.start()))
        node = ids.get(cid)
        card = node
        while card and card.parent and not any(card.cls(c) for c in CARD_CLASSES):
            card = card.parent
        title = next((x.text() for x in card.walk() if x.tag in ("h2", "h3", "h4")), "") \
            if card and card.parent else ""
        card_cap = _caption_in(card) if card and card.parent else ""
        # Section fallback: keep climbing for a statement covering several charts.
        sect_cap = ""
        anc = card.parent if card else None
        while anc and anc.parent and not sect_cap:
            sect_cap = _caption_in(anc)
            anc = anc.parent
        out.append((cid, m.start(), end, title, card_cap, sect_cap, html[m.start():end]))
    return out


def resolve(html, name, pos, all_positions):
    """Which chart draws this array, and what the page says about it.

    Returns (chart_id, title, statement, tier).
    """
    calls = chart_calls(html)
    endpos = min([p for n, p in all_positions if n == name and p > pos] + [len(html)])
    word = re.compile(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])")
    matches = [c for c in calls if pos < c[1] < endpos and word.search(c[6])]
    # A declaration INSIDE a call belongs to that call, innermost wins.
    enclosing = [c for c in calls if c[1] < pos < c[2]]
    if enclosing:
        matches = [min(enclosing, key=lambda c: c[2] - c[1])]
    if not matches:
        return None, "", "", "none"
    c = matches[0]
    if c[4]:
        return c[0], c[3], c[4], "card"
    if c[5]:
        return c[0], c[3], c[5], "section"
    return c[0], c[3], "", "none"

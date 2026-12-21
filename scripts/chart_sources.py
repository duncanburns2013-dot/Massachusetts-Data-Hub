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

# Every class the site actually uses for a per-element source statement.
#
# This list was TWO names until 2026-12-20, and that is why 54 arrays recorded
# UNDOCUMENTED: healthcare-dashboard.html states a source on nearly every card
# and chart, in card-src / dc-src / hl-src / info-src / sc-src, and the resolver
# could not see any of them. Same mistake as the named-only array scan -- a
# closed list guessed from two pages, applied to fifteen.
#
# Derived by listing every class on every page whose element text begins
# "Source"/"Sources" and keeping those that hold a statement rather than a
# heading. Deliberately excluded, because they are labels or whole sections and
# would attach a page-level list to a specific array: footer ("Sources:"),
# tab-btn ("Sources" tab), mk-h3 ("Sources and transport"), card ("Sources for
# every input"), section ("Source ledger"), cm (a bare "Source").
#
# `cd` is excluded too, and it is the instructive one. It appeared in the
# derivation, so the first cut added it -- and all 118 all-things-boston rows
# flipped from UNCONFIRMED to "sourced", with their CHART TITLES recorded as
# their sources ("Office of New Bostonians -- Growth"). `cd` is that page's
# chart card, a CARD_CLASS, so _caption_in matched the card itself and returned
# its whole text. A title read as provenance is worse than a blank, because it
# looks answered. Hence skip_self below.
#
# Re-derive it after adding a page, with the one-liner in the commit that
# introduced this comment. Do not extend it from memory.
CAPTION_CLASSES = ("src", "source", "card-src", "dc-src", "hl-src", "info-src",
                   "sc-src", "sec-desc", "note")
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
    """End of a call expression, respecting nesting, quotes, escapes and COMMENTS.

    Comments matter because an apostrophe in one is not a quote. On 2026-12-21 a
    comment reading "that year's LOWEST MONTH" was added above a chart call on
    employment-dashboard.html. That lone apostrophe opened a string this scanner
    never closed, so the call's end ran 24,665 characters past its real one and
    swallowed nine later charts. Twenty-two series were then attributed to the
    wrong chart and inherited a citation that was false for them.

    Nothing failed. The run still exited 0 and reported every array accounted
    for; the damage showed up only because the re-pin was read by eye. Any
    apostrophe in any comment inside a chart call does this -- "the town's
    share", "DESE's figure", "don't retype" -- so it is a trap for whoever edits
    these pages next, not a one-off.

    Swept the committed tree after fixing: no call span exceeds its plausible
    length, so no live attribution was affected.
    """
    depth = 0
    quote = None
    esc = False
    i = start
    n = len(s)
    while i < n:
        c = s[i]
        if quote:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                quote = None
        elif c == "/" and i + 1 < n and s[i + 1] == "/":
            j = s.find("\n", i)
            i = n if j < 0 else j
            continue
        elif c == "/" and i + 1 < n and s[i + 1] == "*":
            j = s.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        elif c in "'\"`":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(s)


def _caption_in(node):
    """The source statement inside a card. Never the card's own text.

    A card is not its own caption: matching self returns title + note + caption
    as one blob and records a chart title as provenance. See CAPTION_CLASSES.
    """
    for x in node.walk():
        if x is node:
            continue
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


COMMENT_RUN = re.compile(r"(?:^[ \t]*//[^\r\n]*(?:\r?\n|\r))+", re.M)


def preceding_comment(html, pos, window=1400):
    """The // comment block immediately above a declaration, if any.

    A third place these pages state provenance, found 2026-12-20 on
    education-statewide.html: the DESE series carry a shared block comment
    ("Statewide DESE 2026 series ... the same statewide numbers
    education-boston.html and education-merrimack-valley.html plot") and
    ST_ABSENT_YTD names its own report. No card caption, no section statement,
    but the origin is stated plainly in the source.
    """
    seg = html[max(0, pos - window):pos]
    runs = list(COMMENT_RUN.finditer(seg))
    if not runs:
        return ""
    last = runs[-1]
    # Only if nothing but whitespace or further declarations sit between the
    # comment and this declaration -- otherwise it belongs to something else.
    between = seg[last.end():]
    # Reject if ANOTHER declaration sits between the comment and this one. A
    # character-count gap was not enough: ST_GRAD and ST_DROP sit just below
    # ST_ABSENT_YTD, whose comment names an absenteeism report, and they were
    # being recorded as graduation rates sourced to it. A comment describes the
    # declaration it precedes, nothing further down.
    if re.search(r"\b(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=", between):
        return ""
    if len(between.strip()) > 220:
        return ""
    text = re.sub(r"(?m)^\s*//\s?", "", last.group()).strip()
    text = re.sub(r"[\u2500-\u257f]+", "", text).strip()
    return " ".join(text.split())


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


TEXT_SINK = re.compile(r"""(?:putTxt|setText|textContent\s*=)\s*\(?\s*['"]([\w-]+)['"]""")


def text_sink_statement(html, name, pos, window=2500):
    """Source for an array that feeds TEXT spans instead of a chart.

    t1Share on tax-budget-dashboard is read only by putTxt('erShareMin') and
    putTxt('erShareMax'); no chart call mentions it, so the chart walk finds
    nothing. The card holding those spans states its own source, which is the
    statement that covers the array.
    """
    seg = html[pos:pos + window]
    for m in re.finditer(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])", seg):
        line_start = seg.rfind("\n", 0, m.start()) + 1
        line = seg[line_start: seg.find("\n", m.start())]
        sink = TEXT_SINK.search(line)
        if not sink:
            continue
        i = html.find(f'id="{sink.group(1)}"')
        if i < 0:
            continue
        tree = Tree()
        tree.feed(html)
        node = next((n for n in tree.root.walk()
                     if n.attrs.get("id") == sink.group(1)), None)
        while node and node.parent:
            cap = _caption_in(node)
            if cap:
                return cap, sink.group(1)
            node = node.parent
    return "", None


HIST_PROV_P = re.compile(r"<p\b[^>]*>(?=[^<]*<span[^>]*id=[\"']hist-prov)(.*?)</p>", re.S | re.I)
HIST_PROV_CONST = re.compile(r"""HIST_PROV\s*=\s*['"](.*?)['"]\s*;""", re.S)


def statement_containing(html, needle):
    """The full text of the element holding `needle`, or "".

    Used where two charts share one card and the shared caption describes only
    one of them, so the other must be pointed at a different statement the page
    already makes. The needle locates it; the page still supplies the words.
    """
    i = html.find(needle)
    if i < 0:
        return ""
    start = html.rfind("<", 0, i)
    start = html.rfind("><", 0, start) + 1 if start > 0 else 0
    open_tag = html.rfind(">", 0, i)
    seg_start = html.rfind("<", 0, open_tag) if open_tag > 0 else 0
    end = html.find("</", i)
    if end < 0:
        return ""
    seg = html[html.find(">", seg_start) + 1:end] if seg_start >= 0 else html[i:end]
    text = " ".join(re.sub(r"<[^>]+>", " ", seg).split())
    return text.lstrip(". ").strip()


def page_statement(html):
    """A page-level provenance paragraph naming the publisher and the basis, or "".

    ma-housing-dashboard.html and haverhill-market-report.html carry no per-chart
    captions, and the first read of this said they needed some written. They do
    not. Both already print, and update-mls-figures.py maintains:

        Historical years (2014-2025) are closed-sale aggregates queried from
        MLS PIN per calendar year, cached and refetched only on demand. The 2026
        column of every series is the live MLS PIN trailing-12-month window,
        refreshed daily. Months supply is current-period only ...

    That names the publisher, the basis, the window, the cadence and the reason
    inventory has no history. It was invisible here only because it sits in a
    footer paragraph with no caption class -- which made it look like missing
    provenance and nearly had new copy written onto two public pages to replace
    a statement that was already better than the replacement.

    The sentence is a runtime span in the served HTML, so the JS constant that
    fills it is substituted back in; otherwise this returns the paragraph with a
    bare dash where the publisher should be.
    """
    m = HIST_PROV_P.search(html)
    if not m:
        return ""
    text = " ".join(re.sub(r"<[^>]+>", " ", m.group(1)).split())
    const = HIST_PROV_CONST.search(html)
    if const:
        # The span renders as a bare dash until the page's JS fills it. Strip
        # that placeholder and nothing else -- an earlier cut used str.replace
        # on "-" and rewrote the hyphen inside "(2014-2025)".
        text = f"{const.group(1)} {text.lstrip(chr(8212) + chr(45) + ' ')}".strip()
    return text


DEFERRAL = re.compile(
    r"""class=["'][^"']*\bmsrc\b[^"']*["'][^>]*>(.*?)</""", re.S | re.I)


def page_deferral(html):
    """The page's standing pointer to the method ledger, or "".

    Every dashboard carries one: "Every figure on this page is listed with its
    source in the <Energy> section of the method". That is real provenance --
    method.html holds the per-figure ledger with publisher, URL and re-read date
    -- but it is page-wide, so it ranks below anything stated on the chart
    itself. Used in place of a bare UNCONFIRMED, never in place of a caption.

    The pointer is only as good as its anchor, so
    test-method-deferrals-resolve.py asserts every one of them lands on a real
    heading in method.html. A deferral to a renamed section is worse than none:
    it reads as sourced and leads nowhere.
    """
    m = DEFERRAL.search(html)
    if not m:
        return ""
    text = " ".join(re.sub(r"<[^>]+>", " ", m.group(1)).split())
    return text if "method" in text.lower() else ""


def resolve_with_comment(html, name, pos, all_positions):
    """resolve(), falling back to the comment block above the declaration."""
    cid, title, stmt, tier = resolve(html, name, pos, all_positions)
    if tier in ("none", "section") and not stmt.strip().lower().startswith("source"):
        c = preceding_comment(html, pos)
        if c:
            return cid, title, c, "comment"
    if tier == "none" and cid is None:
        cap, sink = text_sink_statement(html, name, pos)
        if cap:
            return f"text:{sink}", title, cap, "text-sink"
    return cid, title, stmt, tier

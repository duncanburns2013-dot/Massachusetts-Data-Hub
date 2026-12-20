#!/usr/bin/env python3
"""Fail when a script sends api.eia.gov a User-Agent its edge refuses.

WHY THIS EXISTS

api.eia.gov sits behind Akamai, and the User-Agent decides whether the request
reaches the API at all. Three nightlies died on this -- 2026-12-16, 12-19 and
12-20 -- as `urllib.error.HTTPError: HTTP Error 403: Forbidden`, which reads
exactly like a rejected key and is not. A controlled test on 2026-12-20, 16
requests from one desktop with the same key and URL and only this header
varying, was perfectly deterministic:

    "ma-data-hub-energy"                                   403 403 403 403
    "MA-Data-Hub/1.0"                                      403 403 403 403
    "Mozilla/5.0 (Massachusetts-Data-Hub updater)"         403 403 403 403
    "MA-Data-Hub/1.0 (+https://massachusettsdatahub.com)"  200 200 200 200
    urllib's own default                                   200 200 200 200
    "curl/8.4.0"                                           200 200 200 200

Akamai serves an honest tool agent, or a bot agent carrying a contact URL --
the ordinary well-behaved-crawler convention. It refuses a bare private token,
and it refuses a fake browser string, which is the worse offence: claiming
Chrome from a non-Chrome TLS stack is what WAF fingerprinting hunts for.

The first fix for this added 403 to a retry list. That was treating a
deterministic block as a transient one: it bought 30 seconds of backoff and
still failed, and its error message sent the next reader off to test the key.
The header was the bug the whole time.

This runs offline. It reads what the scripts send, not what EIA says today --
a test that asks Akamai for its current opinion would be flaky by design.
"""
import ast
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Enough to be a contact: a URL EIA can use to find out who is calling.
CONTACT = re.compile(r"\+https?://")
# Pretending to be a browser. The one form that is refused AND dishonest.
BROWSER = re.compile(r"Mozilla/|AppleWebKit|Chrome/|Safari/|Gecko", re.I)
# Agents that name a real tool honestly; EIA serves these.
TOOL = re.compile(r"^(curl|python-urllib|wget|httpie)/", re.I)


def _uas_in(text, consts):
    out = []
    # Either quote style, on the key and on the value. The first cut matched
    # only double quotes, so {'User-Agent': 'ma-data-hub-energy'} read as
    # sending no header at all and passed.
    for m in re.finditer(r"""['"]User-Agent['"]\s*:\s*(?:['"]([^'"]*)['"]"""
                         r"|([A-Za-z_][A-Za-z0-9_]*))", text):
        literal, name = m.group(1), m.group(2)
        if literal is not None:
            out.append(literal)
        elif name in consts:
            out.append(consts[name])
        else:
            out.append(f"<unresolved name {name}>")
    return out


def ua_literals(src):
    """Every User-Agent sent on an EIA request, resolving module constants.

    Scoped to the FUNCTION that builds the EIA URL, not the file. A file-level
    scan is wrong and this test proved it on itself: the first cut flagged
    update-tax-budget-dashboard.py for the "MA-Data-Hub/1.0" its BLS helper
    sends, which never goes near eia.gov. Same mistake as a whole-file regex --
    a match that escapes its scope reports a fault that is not there.
    """
    consts = dict(re.findall(r'^([A-Z][A-Z0-9_]*)\s*=\s*"([^"]*)"', src, re.M))
    eia_const = {k for k, v in consts.items() if "eia.gov" in v}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return _uas_in(src, consts)          # unparseable: fall back to the file

    out, covered = [], False
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        body = ast.get_source_segment(src, node) or ""
        names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        if "eia.gov" not in body and not (names & eia_const):
            continue
        covered = True
        out += _uas_in(body, consts)
    if not covered:
        # The call is not inside a function (module-level script). Use the file.
        return _uas_in(src, consts)
    return out


def main():
    # Every .py in the repo, not just the root. The first cut globbed the root
    # only: a caller added under scripts/ would never have been read. Tests are
    # skipped because they carry the host string as fixture data, not as a call.
    callers = sorted(p for p in REPO.rglob("*.py")
                     if "__pycache__" not in p.parts
                     and not p.name.startswith("test-")
                     and "api.eia.gov" in p.read_text(encoding="utf-8"))
    if not callers:
        print("no script calls api.eia.gov -- this reader is broken", file=sys.stderr)
        return 1

    bad = []
    for path in callers:
        src = path.read_text(encoding="utf-8")
        uas = ua_literals(src)
        if not uas:
            # urllib's default is served by the edge today, so this used to
            # print "ok" -- and that is how update-fuel-prices.py stayed the
            # one EIA caller sending no identification while the commit that
            # fixed the other two said "both callers". The test named it in
            # this very line and the report said two. A caller that does not
            # identify itself is now a failure, not a note.
            bad.append((path.name, "<no User-Agent header>",
                        "sends urllib's default; identifies nobody"))
            continue
        for ua in uas:
            if BROWSER.search(ua):
                bad.append((path.name, ua, "impersonates a browser"))
            elif CONTACT.search(ua) or TOOL.match(ua):
                print(f"  ok    {path.name}: {ua!r}")
            else:
                bad.append((path.name, ua, "bare token, no contact URL"))

    print(f"\n{len(callers)} script(s) call api.eia.gov")
    if bad:
        print("\nEIA's edge refuses these, with an HTML 403 that reads like a bad key:")
        for name, ua, why in bad:
            print(f"  FAIL  {name}: {ua!r} -- {why}")
        print('\nUse the form that is measured to work:\n'
              '  "MA-Data-Hub/1.0 (+https://massachusettsdatahub.com)"\n'
              'Identify the client and give a contact URL. Do not claim to be Chrome.')
        return 1

    print("every EIA caller sends a User-Agent the edge serves")
    return 0


if __name__ == "__main__":
    sys.exit(main())

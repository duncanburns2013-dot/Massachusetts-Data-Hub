"""Does _fetch survive a transient timeout? Stub urlopen to fail twice then succeed."""
import sys, types, io, json, os
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))   # the script under test imports envfile from the repo root
os.environ['EIA_API_KEY'] = 'stub'
src = (REPO / 'update-energy-dashboard.py').read_text(encoding='utf-8')
head = src[:src.index('# --------------------------------------------------------------------------\n# Formatting helpers')]
mod = types.ModuleType('e'); mod.__file__ = str(REPO/'update-energy-dashboard.py')
exec(compile(head, 'x', 'exec'), mod.__dict__)

calls = {'n': 0}
class FakeResp:
    def __enter__(self): return self
    def __exit__(self,*a): return False
    def read(self): return json.dumps({"response":{"data":[{"price":"29.61","period":"2026-06"}]}}).encode()

def flaky(req, timeout=None, context=None):
    calls['n'] += 1
    if calls['n'] <= 2:
        raise TimeoutError("The read operation timed out")
    return FakeResp()
mod.urlopen = flaky
mod.time = types.SimpleNamespace(sleep=lambda s: None)   # don't actually wait

out = mod._fetch([("frequency","monthly")])
print(f"attempts made: {calls['n']}   result: {out}")
assert calls['n'] == 3, "should have retried twice then succeeded"
assert out[0]['price'] == '29.61'
print("PASS: transient timeout retried and recovered")

# And it must still fail loudly when the timeout never clears.
calls['n'] = 0
def always(req, timeout=None, context=None):
    calls['n'] += 1
    raise TimeoutError("The read operation timed out")
mod.urlopen = always
try:
    mod._fetch([("frequency","monthly")])
    print("FAIL: should have raised after exhausting retries"); sys.exit(1)
except TimeoutError:
    print(f"PASS: persistent timeout still raises after {calls['n']} attempts")

# ---------------------------------------------------------------------------
# 403, the 2026-12-19 failure. EIA throttles with 403 as well as 429, so the
# nightly died 1.5s in on the FIRST state of the loop while the same key
# answered 200 from a desktop minutes later. Nothing above covers it: the
# timeout cases pass whether or not 403 is in the retry tuple.
# ---------------------------------------------------------------------------
from urllib.error import HTTPError

def _http(code, ctype="application/json"):
    """EIA's own 403 answers in JSON. Akamai's edge 403 answers in HTML, and
    telling them apart is the whole point of the branch under test."""
    return HTTPError("https://api.eia.gov/v2/x", code, "Forbidden",
                     {"Content-Type": ctype}, None)

calls['n'] = 0
def flaky403(req, timeout=None, context=None):
    calls['n'] += 1
    if calls['n'] <= 2:
        raise _http(403)
    return FakeResp()
mod.urlopen = flaky403
out = mod._fetch([("frequency", "monthly")])
assert calls['n'] == 3, f"403 should be retried; made {calls['n']} call(s)"
assert out[0]['price'] == '29.61'
print(f"PASS: transient 403 retried and recovered on call {calls['n']}")

# A key that is genuinely revoked must still fail, and say which it might be.
calls['n'] = 0
def always403(req, timeout=None, context=None):
    calls['n'] += 1
    raise _http(403)
mod.urlopen = always403
err = io.StringIO()
_stderr, sys.stderr = sys.stderr, err
try:
    mod._fetch([("frequency", "monthly")])
    sys.stderr = _stderr
    print("FAIL: persistent 403 should still raise"); sys.exit(1)
except HTTPError as e:
    sys.stderr = _stderr
    assert e.code == 403
    assert calls['n'] == 4, f"should stop after 4 tries, made {calls['n']}"
    assert "key or its quota" in err.getvalue(), \
        "a persistent JSON 403 must name the key or its quota"
    assert "edge" in err.getvalue()
    print(f"PASS: persistent JSON 403 raises after {calls['n']} tries, with the diagnostic")

# An HTML 403 is the Akamai edge refusing the client. It is DETERMINISTIC, so
# retrying it buys 30s of backoff and still fails -- which is exactly what
# happened on 2026-12-20. It must fail on the first call and name the header.
calls['n'] = 0
def edge403(req, timeout=None, context=None):
    calls['n'] += 1
    raise _http(403, "text/html")
mod.urlopen = edge403
err = io.StringIO()
_stderr, sys.stderr = sys.stderr, err
try:
    mod._fetch([("frequency", "monthly")])
    sys.stderr = _stderr
    print("FAIL: edge 403 should raise"); sys.exit(1)
except HTTPError:
    sys.stderr = _stderr
    assert calls['n'] == 1, f"an edge block must NOT be retried; made {calls['n']} call(s)"
    assert "User-Agent" in err.getvalue(), \
        "an HTML 403 must point at the User-Agent, not send the reader to the key"
    print("PASS: HTML 403 fails on call 1 and names the User-Agent")

# 404 is NOT transient and must not burn the retry budget.
calls['n'] = 0
def notfound(req, timeout=None, context=None):
    calls['n'] += 1
    raise _http(404)
mod.urlopen = notfound
try:
    mod._fetch([("frequency", "monthly")])
    print("FAIL: 404 should raise"); sys.exit(1)
except HTTPError:
    assert calls['n'] == 1, f"404 must not be retried; made {calls['n']} call(s)"
    print("PASS: 404 raises on the first call, retry budget untouched")

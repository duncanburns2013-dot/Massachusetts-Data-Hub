#!/usr/bin/env python3
"""A partial re-read must be declared, and must not reset a page's age."""
import datetime
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cf", HERE / "check-freshness.py")
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)

STAMP = datetime.date(2026, 10, 14)
LONG = "<p>read from Trepp's own report on 2026-12-21</p>"  # 28 chars: old 24 window missed it
META = '<meta name="data-partial" content="%s">'


def dates(body):
    return [str(d) for d in cf.undeclared_dates(body, STAMP)]


assert dates(LONG) == ["2026-12-21"], "undeclared newer date must fail"
assert dates(META % "2026-12-21: Trepp CMBS only" + LONG) == [], "declared date passes"
assert dates(META % "2026-12-20: Trepp CMBS only" + LONG) == ["2026-12-21"], "wrong date"
assert dates(META % "2026-12-21: " + LONG) == ["2026-12-21"], "scope is required"
assert dates(META % "2026-12-21: Trepp CMBS only" + LONG + "<p>read 2026-12-22</p>") \
    == ["2026-12-22"], "one declaration must not cover a later re-read"
assert dates("<p>read 2026-10-01</p>") == [], "older dates never matter"
print("partial re-read rule holds")

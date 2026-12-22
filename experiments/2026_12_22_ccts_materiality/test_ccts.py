import csv
from pathlib import Path

import pytest
from prove import find, verdict
from score import load, summary


def test_edges():
    assert verdict(98, 100) == "PROVEN MET"        # 98 x 1.02 = 99.96
    assert verdict(99, 100) == "CANNOT TELL"
    assert verdict(102, 100) == "CANNOT TELL"      # 102 x 0.98 = 99.96
    assert verdict(103, 100) == "PROVEN MISSED"


def test_criterion_matches_definition():
    # "inside" must mean: a do-nothing plant's lowest clean figure B/1.02 reaches the target
    for x in (r for s in load()[:2] for r in s if r["t1"]):
        assert (summary([x], "t1")["inside"] == 1) == (x["base"]/1.02 <= x["t1"] + 1e-12)


def test_row_counts_and_unique_codes():
    seen, held, ref, steel = load()
    assert [len(s) for s in (seen, held, ref, steel)] == [280, 208, 21, 255]
    codes = [x["code"] for x in seen + held + steel]
    assert len(codes) == len(set(codes))


def test_removed_targets_are_refused():
    with pytest.raises(KeyError): find("TXTOE002TN", "2025-26")
    with pytest.raises(KeyError): find("NOPE", "2025-26")
    assert find("REFOE011GJ", "2026-27") == (5.5541, 5.3415)


def test_september_amendment_overrides_january():
    assert find("TXTOE095DN", "2026-27") == (0.3927, 0.3658)


def test_world_table_verdict():
    # W1: share of programmes with both numbers whose one-year tightening fits inside the largest tolerance
    rows = [r for r in csv.DictReader(open(Path(__file__).parent/"data"/"world_programmes.csv"))]
    assert len(rows) == 11
    both = [r for r in rows if r["tightening_pct_min"] and r["tolerance_pct_max"]]
    core = [r for r in both if r["programme"] != "CORSIA"]
    inside = lambda rs: sum(float(r["tightening_pct_min"]) <= float(r["tolerance_pct_max"]) for r in rs)
    assert (inside(core), len(core)) == (4, 6)
    assert (inside(both), len(both)) == (5, 7)

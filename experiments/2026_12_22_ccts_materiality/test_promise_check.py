import json, random, re, shutil, subprocess
from pathlib import Path

import pytest
from promise_check import check
from prove import verdict
from score import load, summary

PAGE = Path(__file__).parent / "promise_check" / "index.html"


def test_agrees_with_the_india_count():
    seen, held, _, _ = load()
    for x in seen + held:
        if x["t1"] and x["t1"] < x["base"]:
            r = check(x["base"], 100*(1 - x["t1"]/x["base"]), 2)
            assert r["provable"] == (summary([x], "t1")["inside"] == 0), x["code"]


def test_each_fix_really_fixes_it():
    rnd = random.Random(1)
    for _ in range(3000):
        d = rnd.choice(["down", "up"])
        a = dict(start=rnd.uniform(1, 1e4), change_pct=rnd.uniform(.1, 40), audit_error_pct=rnd.uniform(.1, 25),
                 start_error_pct=rnd.choice([0, rnd.uniform(0, 10)]), repeats_pct=rnd.choice([0, 50, 90]),
                 years=rnd.randint(1, 5), direction=d)
        r = check(**a)
        if r["provable"]: continue
        assert check(**{**a, "change_pct": r["need_change_pct"] + .01})["provable"]
        assert not check(**{**a, "change_pct": r["need_change_pct"] - .01})["provable"]
        if r["max_audit_error_pct"] > .02:
            assert check(**{**a, "audit_error_pct": r["max_audit_error_pct"] - .01})["provable"]
        if r["years_at_this_pace"]:
            n = r["years_at_this_pace"]
            assert n > a["years"]
            assert check(**{**a, "change_pct": a["change_pct"]*n/a["years"], "years": n})["provable"]


def test_no_do_nothing_reporter_can_pass_a_provable_target():
    # brute force: true figure never moves; both figures are misreported anywhere inside the allowed error
    rnd = random.Random(2)
    for _ in range(300):
        c, m, m0 = rnd.uniform(1, 30), rnd.uniform(0, 15), rnd.uniform(0, 10)
        for d in ("down", "up"):
            r = check(100, c, m, m0, direction=d)
            reach = [100*(1 + e0/100)/(1 + e/100) for e0 in (-m0, 0, m0) for e in (-m, 0, m)]
            passes = min(reach) <= r["target"] if d == "down" else max(reach) >= r["target"]
            assert passes == (not r["provable"])


def test_full_proof_figure_matches_prove():
    r = check(100, 2, 2)
    assert verdict(r["report_to_prove_target"] - 1e-9, r["target"]) == "PROVEN MET"
    assert verdict(r["report_to_prove_target"] + 1e-6, r["target"]) == "CANNOT TELL"


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_page_does_the_same_sums():
    core = re.search(r'<script id="core">(.*?)</script>', PAGE.read_text(), re.S)[1]
    rnd, cases = random.Random(3), []
    for _ in range(500):
        cases.append([rnd.uniform(1, 1e4), rnd.uniform(.1, 60), rnd.uniform(0, 25), rnd.uniform(0, 10),
                      rnd.choice([0, 25, 100]), rnd.randint(1, 9), rnd.choice(["down", "up"])])
    js = core + ";console.log(JSON.stringify(" + json.dumps(cases) + """.map(a=>{const r=check({start:a[0],change:a[1],
      err:a[2],err0:a[3],repeats:a[4],years:a[5],dir:a[6]});return[r.provable,r.target,r.idle,r.need,r.maxErr,r.years,r.report]})))"""
    got = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    for a, g in zip(cases, got):
        w = list(check(*a).values())
        assert g[0] == w[0] and g[5] == w[5]
        for x, y in zip(g, w):
            assert (x is None and y is None) or x == pytest.approx(y, abs=1e-8)

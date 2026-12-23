"""Score the held-out runs against PREREG.md. usage: score.py RUNS_DIR OUT.json"""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from evenkeel.autopilot import Autopilot
from evenkeel.knobs import Knob

rng = np.random.default_rng(20261222)
def placebo(a):
    """Old-settings days with a pretend schedule: any bill is false."""
    f, seeds = a; r = json.load(open(f)); n = 0
    for s in seeds:
        p = Autopilot([Knob(k) for k in r["knobs"]], 9000 + s, history=r["days"]["y1"])
        for d in r["days"]["old"]:
            p.record(d["day"], cost=d["cost"], co2=d["co2"], discomfort=d["discomfort"], temp=d["temp"], weekday=d["weekday"],
                     holiday=d["holiday"], dew=d["dew"], sun=d["sun"])
        n += p.statement()["proven"]
    return n, len(seeds)

def main():
    files = sorted(glob.glob(sys.argv[1] + "/*.json")); rows = []
    for f in files:
        r = json.load(open(f)); o, c = r["old_cost"], r["old_co2"]; e, b = r["evenkeel"], r["before_after"]; s = e["statement"]
        p = lambda x: 100 * x / o; t = e["true_prove"]["cost"]
        rows.append(dict(site=os.path.basename(f)[:2], model=r["model"], weather=r["weather"], scenario=r["scenario"], change=r["change"], n_knobs=len(r["knobs"]),
            ek_claim=p(s["saved"]), ek_low=p(s["low"]), ek_high=p(s["high"]), ek_true=p(t), ek_bill=p(s["billable"]), ek_year=p(o - e["year_cost"]),
            ek_co2=100 * (1 - e["year_co2"] / c), ek_comfort=e["comfort_new"] - e["comfort_old"], comfort_old=e["comfort_old"], ledger_ok=s["ledger_ok"],
            ba_claim=p(b["claim"]), ba_low=p(b["low"]), ba_high=p(b["high"]), ba_true=p(b["true"]), ba_comfort=b["comfort_new"] - e["comfort_old"],
            ba_co2=100 * b["true_co2"] / c, old_cost=o, old_co2=c))
    A = lambda k, sc=None: np.array([r[k] for r in rows if sc in (None, r["scenario"])], float)
    out = dict(runs=len(rows), sites=len({r["site"] for r in rows}))
    for sc in ("stable", "change"):
        ek, ba = abs(A("ek_claim", sc) - A("ek_true", sc)), abs(A("ba_claim", sc) - A("ba_true", sc)); d = ek - ba
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)]
        out[sc] = dict(ek_mae=ek.mean(), ba_mae=ba.mean(), diff=d.mean(), diff_lo=np.percentile(bs, 2.5), diff_hi=np.percentile(bs, 97.5),
            ek_max=ek.max(), ba_max=ba.max(), ek_cover=int(((A("ek_low", sc) <= A("ek_true", sc)) & (A("ek_true", sc) <= A("ek_high", sc))).sum()),
            ba_cover=int(((A("ba_low", sc) <= A("ba_true", sc)) & (A("ba_true", sc) <= A("ba_high", sc))).sum()),
            ba_overclaim_1pt=int((A("ba_claim", sc) > A("ba_true", sc) + 1).sum()), n=len(d))
    out["overbilled"] = int(((A("ek_bill") > 0) & (A("ek_bill") > A("ek_true"))).sum())
    out["billed_runs"] = int((A("ek_bill") > 0).sum()); out["billed_share_of_true"] = float(A("ek_bill").sum() / A("ek_true").sum())
    out["median_year_saving"] = float(np.median(A("ek_year"))); out["mean_year_saving"] = float(A("ek_year").mean()); out["median_year_co2"] = float(np.median(A("ek_co2")))
    out["comfort_ok"] = int((A("ek_comfort") <= 2).sum()); out["median_comfort_change"] = float(np.median(A("ek_comfort")))
    out["all_on_median"] = float(np.median(A("ba_true"))); out["all_on_comfort_ok"] = int((A("ba_comfort") <= 2).sum()); out["share_of_all_on"] = float(A("ek_year").sum() / A("ba_true").sum())
    out["ledgers_ok"] = int(A("ledger_ok").sum())
    per = 100; jobs = [(f, range(i, i + 25)) for f in files if f.endswith("stable.json") for i in range(0, per, 25)]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(placebo, jobs))
    out["placebo_bills"], out["placebo_tries"] = sum(a for a, _ in res), sum(b for _, b in res)
    out["verdicts"] = {"1 honest claims": bool(out["change"]["diff_hi"] < 0), "2 ranges": out["stable"]["ek_cover"] + out["change"]["ek_cover"] >= 41,
        "3 no overbilling": out["overbilled"] <= 4, "4 worth having": bool(out["median_year_saving"] >= 3 and out["comfort_ok"] >= 0.9 * len(rows)),
        "5 nothing from nothing": out["placebo_bills"] <= 0.05 * out["placebo_tries"]}
    out["rows"] = rows; json.dump(out, open(sys.argv[2], "w"), indent=1)
    for r in rows: print(f"{r['site']} {r['model'][:26]:26} {r['weather'][:12]:12} {r['scenario']:6} k{r['n_knobs']} | EK {r['ek_claim']:5.1f} [{r['ek_low']:5.1f},{r['ek_high']:5.1f}] true {r['ek_true']:5.1f} bill {r['ek_bill']:4.1f} year {r['ek_year']:5.1f} comf {r['ek_comfort']:+.1f} | BA {r['ba_claim']:6.1f} true {r['ba_true']:5.1f} comf {r['ba_comfort']:+.1f}")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))
if __name__ == "__main__": main()

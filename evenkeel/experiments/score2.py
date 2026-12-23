"""Score held-out runs against PREREG_2.md or PREREG_3.md. usage: score2.py RUNS_DIR OUT.json [2|3]"""
import glob, json, os, sys
import numpy as np
rng = np.random.default_rng(20261223)
rows = []
for f in sorted(glob.glob(sys.argv[1] + "/*.json")):
    r = json.load(open(f)); o, c = r["old_cost"], r["old_co2"]; e, b = r["evenkeel"], r["before_after"]; s = e["statement"]; p = lambda x: 100 * x / o
    rows.append(dict(site=os.path.basename(f)[:2], model=r["model"], weather=r["weather"], scenario=r["scenario"], change=r["change"], n_knobs=len(r["knobs"]),
        ek_claim=p(s["saved"]), ek_low=p(s["low"]), ek_high=p(s["high"]), ek_true=p(e["true_prove"]["cost"]), ek_bill=p(s["billable"]), ek_year=p(o - e["year_cost"]),
        ek_co2=100 * (1 - e["year_co2"] / c), comfort_old=e["comfort_old"], ek_comfort=e["comfort_new"] - e["comfort_old"], ledger_ok=s["ledger_ok"],
        verdicts=[x["result"]["status"] for x in e["seasons"]], ba_claim=p(b["claim"]), ba_true=p(b["true"]), ba_comfort=b["comfort_new"] - e["comfort_old"],
        old_cost=o, old_co2=c, days="".join("t" if d % 91 < 21 or d >= 364 else "n" if any(x["on"]) else "o" for d, x in enumerate(r["days"]["auto"]))))
out = dict(runs=len(rows))
for sc in ("change", "neglected"):
    R = [r for r in rows if r["scenario"] == sc]; A = lambda k: np.array([r[k] for r in R], float)
    ek, ba = abs(A("ek_claim") - A("ek_true")), abs(A("ba_claim") - A("ba_true")); d = ek - ba; ids = sorted({r["site"] for r in R})
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)]; med = lambda k: float(np.median(A(k)))
    bm = [np.median(A("ek_year")[rng.integers(0, len(d), len(d))]) for _ in range(10000)]
    out[sc] = dict(n=len(R), ek_mae=ek.mean(), ba_mae=ba.mean(), diff=d.mean(), diff_lo=np.percentile(bs, 2.5), diff_hi=np.percentile(bs, 97.5), ek_max=ek.max(), ba_max=ba.max(),
        ek_mean_signed=float((A("ek_claim") - A("ek_true")).mean()), ba_over_1pt=int((A("ba_claim") > A("ba_true") + 1).sum()), cover=int(((A("ek_low") <= A("ek_true")) & (A("ek_true") <= A("ek_high"))).sum()),
        overbilled=int(((A("ek_bill") > 0) & (A("ek_bill") > A("ek_true"))).sum()), billed=int((A("ek_bill") > 0).sum()), bill_median=med("ek_bill"), bill_share=float(A("ek_bill").sum() / A("ek_true").sum()),
        year_median=med("ek_year"), year_lo=float(np.percentile(bm, 2.5)), year_hi=float(np.percentile(bm, 97.5)), year_min=A("ek_year").min(), year_max=A("ek_year").max(), co2_median=med("ek_co2"),
        comfort_ok=int((A("ek_comfort") <= 2).sum()), comfort_median=med("ek_comfort"), comfort_worst=A("ek_comfort").max(), allon_median=med("ba_true"), allon_comfort_ok=int((A("ba_comfort") <= 2).sum()), allon_comfort_median=med("ba_comfort"))
a, b = out["change"], out["neglected"]
most_over, least_comfy = {"2": (4, 43), "3": (3, 27)}[sys.argv[3] if len(sys.argv) > 3 else "2"]
out["verdicts"] = {"1 claims": bool(a["diff_hi"] < 0 and b["diff_hi"] < 0), "2 no overbilling": a["overbilled"] + b["overbilled"] <= most_over, "3 neglected >= 8 %": b["year_median"] >= 8,
                   "4 well run >= 2 %": a["year_median"] >= 2, "5 comfort": a["comfort_ok"] + b["comfort_ok"] >= least_comfy}
out["ledgers_ok"] = sum(r["ledger_ok"] for r in rows); out["rows"] = rows
json.dump(out, open(sys.argv[2], "w"), indent=1)
for r in rows: print(f"{r['site']} {r['model'][7:24]:17} {r['weather'][:12]:12} {r['scenario']:9} | EK {r['ek_claim']:5.1f} [{r['ek_low']:5.1f},{r['ek_high']:5.1f}] true {r['ek_true']:5.1f} bill {r['ek_bill']:4.1f} year {r['ek_year']:5.1f} comf {r['comfort_old']:.1f}{r['ek_comfort']:+.1f} | BA {r['ba_claim']:6.1f} true {r['ba_true']:5.1f} comf {r['ba_comfort']:+.1f}")
print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))

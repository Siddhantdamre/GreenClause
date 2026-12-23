"""Score the 50 live runs against PREREG_4.md. usage: score.py RUNS_DIR OUT.json"""
import glob, json, sys
from statistics import mean, median
R = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]; jobs = sorted({r["job"] for r in R}); J = {}
for r in R:
    t = r["true_old"]; r["pct"] = 100 * r["true_saved"] / t; r["low_pct"] = 100 * r["low"] / t
    r["ba_err"] = 100 * (r["before_after"] - r["true_saved"]) / t; r["ba_sized_err"] = 100 * (r["before_after_sized"] - r["true_saved"]) / t
for j in jobs:
    S = [r for r in R if r["job"] == j]
    J[j] = dict(seeds=len(S), saved=mean(r["pct"] for r in S), saved_min=min(r["pct"] for r in S), saved_max=max(r["pct"] for r in S), floor=mean(r["low_pct"] for r in S),
        proven=sum(r["low"] > 0 for r in S), first_proof=median([r["first_proof"] or 10**9 for r in S]), bad_served=100 * mean(r["served_harm"] for r in S), ba_err=mean(abs(r["ba_err"]) for r in S),
        ba_sized_err=mean(abs(r["ba_sized_err"]) for r in S), ended_on=[r["live"] for r in S])
ok = [r["served_harm"] <= (0.05 if r["job"] == "model answers" else 0.005) for r in R]
out = dict(runs=len(R), floor_broken=sum(r["worst_gap"] > 0 for r in R), closest_gap_pct=100 * max(r["worst_gap"] for r in R), median_job_saving=median(v["saved"] for v in J.values()),
    jobs_always_proven=sum(v["proven"] == v["seeds"] for v in J.values()), harm_ok=sum(ok), ba_off_5pt=sum(abs(r["ba_err"]) > 5 for r in R), ba_over_5pt=sum(r["ba_err"] > 5 for r in R),
    ba_sized_off_5pt=sum(abs(r["ba_sized_err"]) > 5 for r in R), ba_sized_over_5pt=sum(r["ba_sized_err"] > 5 for r in R), options_tried=sum(r["tried"] for r in R),
    options_dropped_for_bad_answers=sum("unacceptable" in o["why"] for r in R for o in r["options"]), logs_ok=sum(r["ledger_ok"] for r in R),
    pooled_saving=100 * sum(r["true_saved"] for r in R) / sum(r["true_old"] for r in R), jobs=J)
f = [r for r in R if r["job"] == "file fingerprint"]
out["verdicts"] = {"1 floor holds": out["floor_broken"] <= 3, "2 worth having": out["jobs_always_proven"] >= 6 and out["median_job_saving"] >= 20, "3 answers stay good": out["harm_ok"] >= 47,
    "4 usual sum misleads": out["ba_off_5pt"] >= 25, "5 nothing from nothing": sum(r["billable"] == 0 for r in f) >= 4}
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))

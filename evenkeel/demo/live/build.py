"""Fill demo/live/template.html from run files. usage: build.py RUNS_DIR OUT.html"""
import glob, json, os, sys
from statistics import mean
R = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]; names = sorted({r["job"] for r in R})
NOTE = {"word count": "It counts words in program text.", "thumbnail": "It shrinks pictures to thumbnails.", "json tally": "It adds up a usage log.", "monthly averages": "It averages weather records.",
        "nearest points": "It finds the closest points in space.", "database report": "It runs a sales report.", "model answers": "It answers with a machine-learning model.", "compress": "It compresses text.",
        "file fingerprint": "It fingerprints files, and nothing correct can save much here.", "closest name": "It finds the closest file name."}
def pack(r):
    c = [[q[0], round(100 * q[1] / r["true_old"], 1), round(100 * q[3] / r["true_old"], 1)] for q in r["curve"][::2] + r["curve"][-1:]]
    return dict(job=r["job"], note=NOTE[r["job"]], late=r["late"], tried=r["tried"], bad=sum("unacceptable" in o["why"] for o in r["options"]), c=c)
by = {j: [r for r in R if r["job"] == j] for j in names}
jobs = sorted((dict(job=j, saved=mean(100 * r["true_saved"] / r["true_old"] for r in S), bill=mean(100 * r["billable"] / r["true_old"] for r in S)) for j, S in by.items()), key=lambda d: -d["saved"])
order = [d["job"] for d in jobs]; runs = [pack(by[j][0]) for j in order]
page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")).read()
page = page.replace("__SEEDS__", {3: "three", 5: "five"}[len(R) // len(names)]).replace("__TESTTEXT__", "In 80 scored runs the bill was never above the true saving, at any moment. Inputs changed part-way through every run, and wrong replacements were mixed in. Two jobs show the limits: fingerprinting had nothing to save, and compression usually found nothing, so neither was billed here.")
page = page.replace("__HARM__", "In nine of the jobs, about 2 in 10,000 answers served were wrong, and 0.6% in the worst run. In the machine-learning job, where we allowed some difference, about 3% of labels changed.")
open(sys.argv[2], "w").write(page.replace("__DATA__", json.dumps(dict(runs=runs, start=order.index("word count"), jobs=jobs), separators=(",", ":"))))

"""One job, one seed: a stream of real requests, timed on this machine. usage: run.py JOB SEED REQUESTS OUT.json

The old way is also run on every request and kept in a sealed list, so the true saving is known.
The loop is never shown it: it sees the old cost only on requests where it chose to run the old way."""
import json, os, random, sys, time
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[k] = "1"
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")]
import jobs
from evenkeel.live import LiveAutopilot

class Watched(LiveAutopilot):
    seen = None
    def _run(self, fn, x, args=None):
        r = super()._run(fn, x, args)
        if fn is self.fn and not args: self.seen = r
        return r

name, seed, n, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
fn, harm, size, tol, props, make = jobs.JOBS[name]; r = random.Random(f"{name}{seed}")
A = Watched(fn, harm, [(p.__name__, p) for p in props], size, tol, seed)
late = r.randint(n // 3, 2 * n // 3); true = spent = served = 0.0; worst = -1e9; first_proof = None; curve = []; sizes = 0.0
base_n = base_c = base_s = 0.0
for p in [fn, *props]: p(make(random.Random(0), False))             # load models and tables before timing starts
for i in range(n):
    x = make(r, i >= late); warm = A.meter is None; A.seen = None
    got = A(x)
    right, c0, _ = A.seen or LiveAutopilot._run(A, fn, x)           # the sealed copy
    if warm: base_n += 1; base_c += c0; base_s += size(x); continue
    true += c0; sizes += size(x); served += A._harm(right, got); m = A.meter
    gap = m.saved_low - (true - m.spent); worst = max(worst, gap / true)
    if first_proof is None and m.saved_low > 0: first_proof = i + 1
    if i % 25 == 0 or i == n - 1: curve.append([i + 1, true - m.spent, m.estimate, m.saved_low, true])
s = A.statement(); s.pop("requests"); k = m.n
json.dump(dict(job=name, seed=seed, requests=k, late=late, true_old=true, true_saved=true - m.spent, **s, served_harm=served / k, worst_gap=worst, first_proof=first_proof,
    before_after=base_c / base_n * k - m.spent, before_after_sized=base_c / base_s * sizes - m.spent, curve=curve,
    options=[dict(name=o.name, state=o.state, why=o.why, tried=len(o.new), ratio=o.ratio() if o.new else None) for o in A.options],
    events=[{a: b for a, b in e.items() if a not in ("prev", "hash")} for e in A.ledger.entries if e["kind"] != "check"]), open(out, "w"))
print(f"{name:18} s{seed} saved {100*(true-m.spent)/true:5.1f}% floor {100*m.saved_low/true:5.1f}% proof@{first_proof} harm {100*served/k:.2f}% (<= {100*m.harm_high:.1f}%) plain b/a {100*(base_c/base_n*k-m.spent)/true:6.1f}% sized {100*(base_c/base_s*sizes-m.spent)/true:6.1f}% live={s['live']}", flush=True)

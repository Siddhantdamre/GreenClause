"""One building, one climate, one scenario: the four runs every score is built from.

neglected = the change scenario in a building whose timers were switched off: fans and
room setpoints run at daytime values around the clock.

usage: site.py MODEL WEATHER.epw SCENARIO(stable|change|neglected) SEED OUT.json
"""
import json, os, random, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from evenkeel import sim
from evenkeel.autopilot import SEASON_DAYS, TRY_DAYS
from evenkeel.knobs import busy_hours
from evenkeel.stats import History

idf, epw, scen, seed, out = sys.argv[1:6]; seed = int(seed); t0 = time.time()
tmp = tempfile.mkdtemp(); r = random.Random(f"{os.path.basename(idf)}{os.path.basename(epw)}{seed}")
wx2 = sim.second_year(epw, os.path.join(tmp, "y2.epw"), seed)
# Change event: on a random day, people, lights and equipment move by 10 to 30 %, up or down.
change = (r.randint(60, 300), 1 + r.choice([-1, 1]) * r.uniform(0.10, 0.30)) if scen != "stable" else None
bad = scen == "neglected"
y1 = sim.run(idf, epw, sim.Fixed(0), neglect=bad)["days"]          # last year, old settings: everyone may use it
hrs = busy_hours(y1)
old = sim.run(idf, wx2, sim.Fixed(0), change, neglect=bad)["days"]              # this year untouched: the truth, shown to nobody
allon = sim.run(idf, wx2, sim.Fixed(1), change, neglect=bad, hours=hrs)                    # this year, every change made at once
P = sim.Piloted(seed, history=y1); auto = sim.run(idf, wx2, P, change, neglect=bad, hours=hrs)["days"]
tot = lambda d, k: float(sum(x[k] for x in d))
def comfort(d):
    v = [x["discomfort"] for x in d if x["discomfort"] is not None]; return float(np.mean(v))
prove = [s["start"] + TRY_DAYS + i for s in P.pilot.seasons if "result" in s for i in range(SEASON_DAYS - TRY_DAYS)]
# The true saving over the proving weeks counts every day in them, old-setting days included.
truth = {k: float(sum(old[i][k] - auto[i][k] for i in prove)) for k in ("cost", "co2")}
H = History(y1, "cost"); a = allon["days"]
ba_claim = float(H.predict(a).sum()) - tot(a, "cost"); se = H.total_se(365)
seasons = []
for s in P.pilot.seasons:
    if "result" in s:
        ii = range(s["start"] + TRY_DAYS, s["start"] + SEASON_DAYS)
        seasons.append({**s, "true_saved": float(sum(old[i]["cost"] - auto[i]["cost"] for i in ii))})
res = dict(model=os.path.basename(idf), weather=os.path.basename(epw), scenario=scen, seed=seed, change=change,
           knobs=allon["knobs"], refused=allon["refused"], old_cost=tot(old, "cost"), old_co2=tot(old, "co2"),
           evenkeel=dict(statement=P.pilot.statement(), true_prove=truth, year_cost=tot(auto, "cost"), year_co2=tot(auto, "co2"),
                         comfort_old=comfort(old), comfort_new=comfort(auto), seasons=seasons),
           before_after=dict(claim=ba_claim, low=ba_claim - 1.96 * se, high=ba_claim + 1.96 * se, true=tot(old, "cost") - tot(a, "cost"),
                             true_co2=tot(old, "co2") - tot(a, "co2"), comfort_new=comfort(a)),
           seconds=time.time() - t0)
res["days"] = dict(y1=y1, old=old, auto=auto, allon=a)
res["ledger"] = P.pilot.ledger.entries
json.dump(res, open(out, "w"))
e = res["evenkeel"]; st = e["statement"]; o = res["old_cost"]; b = res["before_after"]
print(f"{res['model'][:28]:28} {res['weather'][:14]:14} {scen:6} {res['seconds']:.0f}s | EK claim {100*st['saved']/o:.1f} [{100*st['low']/o:.1f},{100*st['high']/o:.1f}] true {100*truth['cost']/o:.1f} "
      f"yr {100*(1-e['year_cost']/o):.1f} co2 {100*(1-e['year_co2']/res['old_co2']):.1f} comf {e['comfort_old']:.1f}->{e['comfort_new']:.1f} {[s['result']['status'][:10] for s in seasons]} | BA claim {100*b['claim']/o:.1f} true {100*b['true']/o:.1f} se {100*se/o:.1f} comf {b['comfort_new']:.1f}", flush=True)

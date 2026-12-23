# Evenkeel

Software that runs a large building's heating and cooling for less energy, proves the
saving, and bills only for what it can prove. (Working name; no trademark check done.)

- **Finds** the settings it may touch, and refuses hot tap water, clinical rooms, kitchens,
  server rooms, and anything another program already controls.
- **Tries** them, each on or off at random by day, for three weeks a season.
- **Proves** the chosen set: five days in seven on, two random days a week back on the old settings.
  A weekly check drops a change that makes people uncomfortable.
- **Bills** the low end of the range over all proving seasons, good and bad. No proof, no bill.
  A season in which comfort was not protected is never billed.

No model API key, no digital twin of the building, no new sensors beyond meters and room temperatures.

## The live loop: the same idea for work a computer repeats

`evenkeel/live.py` takes a function, a way to compare answers and any number of proposed replacements,
from its own settings search, an engineer or an AI that writes code. It tries them on live requests, serves the
best, goes back when a check fails, and bills on one running floor (`evenkeel/meter.py`) that covers the total of every
change at every moment, whatever the drift. The proof is in the module's docstring.

    auto = LiveAutopilot(report, harm=lambda right, got: float(right != got), proposals=[("indexed", report_index)], size=len)
    answer = auto(request)          # use it in place of report(request)
    auto.statement()                # proven floor, bill, harm ceiling, log check

Measured, not simulated: ten real jobs on one machine, 6,000 requests a run, inputs changing part-way,
wrong replacements mixed in.

| Test | Runs | Floor ever above the truth | Median job's saving | Predictions met |
|---|---|---|---|---|
| [First](experiments/RESULTS_4.json), [plan](experiments/PREREG_4.md) | 50 | 0 | 48 % | 5 of 5 |
| [After one fix](experiments/RESULTS_5.json), [plan](experiments/PREREG_5.md) | 30 | 0 | 53 % | 2 of 2 |

The jobs are untuned code picked by us, so the savings say that the loop works, not what a company would save.
It needs work that is safe to run twice. Processor time was measured, not energy. A few wrong answers can be served before
a check catches them: about 2 in 10,000 over the nine exact jobs, 0.6 % in the worst run.
The inequality is published work (Howard, Ramdas and colleagues 2021; Waudby-Smith and colleagues 2022).

    python experiments/live/run.py "word count" 1 6000 out.json      # needs pandas pillow scikit-learn orjson zstandard

## The building autopilot: results

| Version | New sites / runs | Median yearly saving, timers left on | Median yearly saving, well run | Extra discomfort within 2 points | Billed above the true saving | Predictions met |
|---|---|---|---|---|---|---|
| [1](experiments/RESULTS_1.json) | 24 / 48 | not tested | 0.9 % | 48 of 48 | 2 of 48 | 4 of 5 (saving too small) |
| [2](experiments/RESULTS_2.json) | 24 / 48 | 9.3 % | 2.2 % | 36 of 48 | 2 of 48 | 4 of 5 (comfort failed) |
| [3](experiments/RESULTS_3.json) | 15 / 30 | 12.5 % | 2.7 % | 30 of 30 | 1 of 30 | 5 of 5 |

The site lists differ, so the savings columns are not like for like. Version 3 was tested on
schools, offices and shops only; hotels, hospitals and clinics save little. Version 2 failed on
comfort because a check was skipped in buildings shut at weekends ([details](experiments/PREREG_3.md)).
In version 3's neglected buildings the 95 % range missed the truth in 5 of 15 runs, each time
too low. Against a plain before-and-after comparison, its average error was 0.6 against 6.0
points in well-run buildings and 1.1 against 4.1 in neglected ones.

All of this is simulation, using US Department of Energy building models in EnergyPlus. **No real
building has run Evenkeel yet.** Simulation is used because the same year can be run twice, with
and without the changes, so the true saving is known. Plans were frozen before results:
[version 1](experiments/PREREG.md), [version 2](experiments/PREREG_2.md),
[version 3](experiments/PREREG_3.md).

## Use it

    pip install -e ".[bacnet]"
    evenkeel points points.json                                   # what it would try, what it refuses, why
    evenkeel start site.json points.json --seed 7 --history last_year.csv
    evenkeel plan site.json                                       # today's settings
    evenkeel day site.json yesterday.csv                          # record a day, get the next plan
    evenkeel statement site.json                                  # savings, range, bill, log check

`points.json` is a list of `{"name", "kind", "serves"}`; kinds are in `evenkeel/knobs.py`.
A day needs `cost, co2, temp, weekday`; `discomfort, holiday, dew, sun` make it sharper.

`evenkeel/bacnet.py` writes to a building over BACnet/IP at priority 14, so an operator's
override (8) and safety systems (1 to 5) always win. Releasing a point hands it back to the
building's own program. It is tested against a second BACnet device on the same machine, not
against vendor hardware. If the program is killed without warning, its last writes stay in
force until released, so a real site needs a watchdog in the building controller.

## Repeat the tests

    mkdir runs3 && pip install -e ".[sim,test]" && python -m pytest -q tests
    python experiments/sites3.py runs3 | xargs -P4 -L1 python experiments/site.py
    python experiments/score2.py runs3 out.json 3
    python demo/build.py out.json page.html

Weather files come from the `sinergym` 3.12.2 wheel on PyPI (set `SINERGYM_WEATHER`).

## What is not new

Switching days at random to measure a control change is the work of Raftery, Zou and
colleagues at UC Berkeley ([Applied Energy 2026](https://www.sciencedirect.com/science/article/pii/S0306261926004368),
[2023 preprint](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4531516)). The measures are
standard ones ([PNNL 2017](https://www.pnnl.gov/news-media/cut-us-commercial-building-energy-use-29-widespread-controls)).
What Evenkeel adds is the closed loop: pick, try together, prove on new days, account for
yesterday's leftover heat, hold a comfort limit, and turn that into a bill.

## Can this promise be proven?

`demo/promise/` is a page that plans which parts of a promise to check, draws them from a public number, and gives the most that can honestly be claimed. It opens on India's
262 carbon-market plants (inspection outcomes there are made up; targets are real). `python3 evenkeel/promise.py CERT.json` checks a certificate without the page's code.
Maths: `docs/PROOFS.md`. Comparison with published rules: `experiments/RESULTS_9.md`. Build: `python3 demo/promise/build.py OUT.html`; tests: `node demo/promise/test.js`.

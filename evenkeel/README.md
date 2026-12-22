# Evenkeel

Software that runs a large building's heating and cooling for less energy, proves the
saving, and bills only for what it can prove. (Working name; no trademark check done.)

- **Finds** the settings it may touch, and refuses hot tap water, clinical rooms, kitchens,
  server rooms, and anything another program already controls.
- **Tries** them, each on or off at random by day, for three weeks a season.
- **Proves** the chosen set: five days in seven on, two random days a week back on the old settings.
- **Bills** the low end of the range over all proving seasons, good and bad. No proof, no bill.
  A season in which comfort was not protected is never billed.

No model API key, no digital twin of the building, no new sensors beyond meters and room temperatures.

## Results

Version 1, 24 unseen sites: 4 of 5 predictions held. Claims were accurate, but the median saving was only 0.9 % of energy cost
([numbers](experiments/RESULTS_1.json)). Version 2 tests are still running.

All of this is simulation, using US Department of Energy building models in EnergyPlus. **No real
building has run Evenkeel yet.** Simulation is used because the same year can be run twice, with
and without the changes, so the true saving is known. Plans were frozen before results:
[version 1](experiments/PREREG.md), [version 2](experiments/PREREG_2.md).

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

    pip install -e ".[sim,test]" && python -m pytest -q tests
    python experiments/sites2.py runs2 | xargs -P4 -L1 python experiments/site.py
    python experiments/score2.py runs2 out.json

Weather files come from the `sinergym` 3.12.2 wheel on PyPI (set `SINERGYM_WEATHER`).

## What is not new

Switching days at random to measure a control change is the work of Raftery, Zou and
colleagues at UC Berkeley ([Applied Energy 2026](https://www.sciencedirect.com/science/article/pii/S0306261926004368),
[2023 preprint](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4531516)). The measures are
standard ones ([PNNL 2017](https://www.pnnl.gov/news-media/cut-us-commercial-building-energy-use-29-widespread-controls)).
What Evenkeel adds is the closed loop: pick, try together, prove on new days, account for
yesterday's leftover heat, hold a comfort limit, and turn that into a bill.

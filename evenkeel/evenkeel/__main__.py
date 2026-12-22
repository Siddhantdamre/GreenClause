"""evenkeel points|start|plan|day|statement"""
import argparse, json, sys
from .knobs import discover
from .service import Site, read_csv


def main(argv=None):
    p = argparse.ArgumentParser(prog="evenkeel", description="Finds, tries, proves and keeps energy savings in a building.")
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("points", help="show which settings would be tried, and which are refused and why"); a.add_argument("points")
    a = s.add_parser("start", help="set up a site"); a.add_argument("state"); a.add_argument("points"); a.add_argument("--seed", type=int, required=True); a.add_argument("--history")
    a = s.add_parser("plan", help="settings for today"); a.add_argument("state")
    a = s.add_parser("day", help="record a finished day from a one-row CSV and get the next plan"); a.add_argument("state"); a.add_argument("csv")
    a = s.add_parser("statement", help="savings to date, the bill, and whether the log is intact"); a.add_argument("state")
    v = p.parse_args(argv)
    try:
        if v.cmd == "points":
            k, r = discover(json.load(open(v.points)))
            out = dict(will_try=[dict(what=x.label, points=x.points) for x in k], refused=[dict(point=x["name"], why=x["reason"]) for x in r])
        elif v.cmd == "start": out = Site.create(v.state, json.load(open(v.points)), v.seed, read_csv(v.history) if v.history else None).plan()
        elif v.cmd == "plan": out = Site(v.state).plan()
        elif v.cmd == "day":
            site = Site(v.state); out = site.plan()
            for r in read_csv(v.csv): out = site.finish_day(**r)
        else: out = Site(v.state).pilot.statement()
    except (ValueError, OSError) as e: sys.exit(f"evenkeel: {e}")
    print(json.dumps(out, indent=2))


if __name__ == "__main__": main()

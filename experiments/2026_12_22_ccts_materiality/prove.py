"""What does a clean verified report prove about one CCTS plant?

    python3 prove.py CMTOE001AP 0.61 [--year 2025-26|2026-27]

A clean opinion allows misstatements up to 2% of reported emissions, so the
true intensity lies anywhere in reported x (1 - 0.02) to reported x (1 + 0.02).
"""
import argparse
from score import M, load


def verdict(reported, target, m=M):
    if reported <= 0 or target <= 0:
        raise ValueError("intensities must be positive")
    if reported * (1 + m) <= target: return "PROVEN MET"
    if reported * (1 - m) > target: return "PROVEN MISSED"
    return "CANNOT TELL"


def find(code, year):
    seen, held, ref, steel = load()
    rows = [x for x in seen + held + steel if x["code"] == code and not code.startswith("REF")]
    rows += [x for x in ref if x["code"] == code]
    if not rows: raise KeyError(f"{code} is not in the parsed schedules")
    if year == "2025-26" and code.startswith(("REF", "TXT")):
        raise KeyError(f"{code}: 2025-26 target removed by G.S.R. 794(E)")
    t = rows[0].get("t1" if year == "2025-26" else "t2")
    if not t: raise KeyError(f"{code}: no {year} target on file")
    return rows[0]["base"], t


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("code"); a.add_argument("reported", type=float)
    a.add_argument("--year", default="2025-26", choices=["2025-26", "2026-27"])
    a = a.parse_args()
    try: base, t = find(a.code, a.year)
    except KeyError as e: raise SystemExit(e.args[0])
    print(f"{a.code} {a.year}: baseline {base}, target {t}, reported {a.reported}")
    print(f"{verdict(a.reported, t)}. Proof of meeting it needs a reported figure of {t/(1+M):.4f} or lower.")

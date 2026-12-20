"""EXP-2026-12-20-MONEY scorer. Implements PREREG.md (sha256 b519c7d7...) exactly.
Run from the repository root: python experiments/2026_12_20_money/score_money.py"""
import glob, json, math, random, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from greenclause import data                      # noqa: E402
from greenclause.checker import check             # noqa: E402
from greenclause.money import price, payee        # noqa: E402
from greenclause.stats import wilson              # noqa: E402

HERE = Path(__file__).resolve().parent
F2 = ROOT / "experiments/2026_12_11/f2"
SEED, B = 20261220, 10_000
FX = {"EUR": 1.0, "GBP": 1.18, "USD": 0.92, "NOK": 0.085, "SEK": 0.088, "CHF": 1.05, "JPY": 0.0061}


def isin_of(s):
    m = re.search(r"\b([A-Z]{2}[A-Z0-9]{9}\d)\b", s or "")
    return m.group(1) if m else None


# ---------- frame and statuses ----------
frame = {}
for line in (F2 / "frame_raw.txt").read_text().splitlines():
    if line and not line.startswith("#"):
        iss, isin, d, nom, ccy, typ, venue = line.split("|")
        nom = nom.replace(" ", "").replace("\u202f", "").replace(",", ".")
        frame[isin] = (iss, float(nom) if nom else None, ccy)

last = {}
for line in (F2 / "collection_log.jsonl").read_text().splitlines():
    r = json.loads(line)
    if "status" not in r:
        continue
    last[r["id"]] = r                                   # later rows win (CAP Holding)

spec_isin = {}
for p in glob.glob(str(F2 / "specs/*.json")):
    s = json.load(open(p))
    spec_isin[s["id"]] = s.get("identifier") or isin_of(s.get("instrument"))

near_gold = json.load(open(ROOT / "experiments/2026_12_11_near/NEAR_GOLD.json"))
HIME = "XS2385390724"

bonds = []
for key, r in last.items():
    isin = spec_isin.get(key) if key.startswith("F20") else isin_of(key)
    status = r["status"]
    judgeable = status == "ELIGIBLE" or isin == HIME
    note = r.get("note") or ""
    if status not in ("ELIGIBLE", "NOT_DETERMINED"):
        continue
    nom = frame.get(isin)
    bonds.append(dict(key=key, isin=isin, judgeable=judgeable, likely_future="likely FUTURE" in note,
                      nominal=nom[1] if nom and nom[1] is not None else None, ccy=nom[2] if nom else None))


def money_share(rows, fx_all):
    rows = [b for b in rows if b["nominal"] is not None and (fx_all or b["ccy"] == "EUR")]
    eur = lambda b: b["nominal"] * FX[b["ccy"]]
    tot = sum(eur(b) for b in rows)
    unv = sum(eur(b) for b in rows if not b["judgeable"])
    rng = random.Random(SEED)
    boots = []
    for _ in range(B):
        s = [rows[rng.randrange(len(rows))] for _ in rows]
        t = sum(eur(b) for b in s)
        boots.append(sum(eur(b) for b in s if not b["judgeable"]) / t if t else float("nan"))
    boots.sort()
    lo, hi = boots[int(0.025 * B)], boots[int(0.975 * B) - 1]
    # permutation test on mean log nominal, judgeable vs not
    lg = [math.log(eur(b)) for b in rows]
    lab = [b["judgeable"] for b in rows]
    def diff(l):
        a = [x for x, j in zip(lg, l) if j]; c = [x for x, j in zip(lg, l) if not j]
        return (statistics.mean(a) - statistics.mean(c)) if a and c else 0.0
    obs = diff(lab)
    rng = random.Random(SEED)
    ext = 0
    for _ in range(B):
        l = lab[:]; rng.shuffle(l)
        ext += abs(diff(l)) >= abs(obs) - 1e-12
    return dict(n=len(rows), n_unverifiable=sum(not b["judgeable"] for b in rows),
                nominal_total_eur_mm=round(tot, 1), nominal_unverifiable_eur_mm=round(unv, 1),
                S_w=round(100 * unv / tot, 1), S_w_ci95=[round(100 * lo, 1), round(100 * hi, 1)],
                log_nominal_diff_judgeable_minus_not=round(obs, 3), perm_p=round((ext + 1) / (B + 1), 4)), rows


def count_share(rows):
    k = sum(not b["judgeable"] for b in rows)
    return dict(n=len(rows), not_judgeable=k, S_n=round(100 * k / len(rows), 1), wilson95=wilson(k, len(rows)))


primary_set = [b for b in bonds if b["judgeable"] or not b["likely_future"]]
s1_set = bonds
out = {"experiment": "EXP-2026-12-20-MONEY", "prereg_sha256": (HERE / "PREREG.sha256").read_text().split()[0]}
A = {}
for name, rows in (("primary", primary_set), ("S1_all_not_determined", s1_set)):
    A[name] = {"count": count_share(rows)}
    for lab, fx_all in (("money_EUR_only", False), ("money_S2_all_ccy", True)):
        res, used = money_share(rows, fx_all)
        A[name][lab] = res
    A[name]["dropped_no_nominal"] = [b["key"] for b in rows if b["nominal"] is None]
p = A["primary"]
sn, sw = p["count"]["S_n"], p["money_EUR_only"]["S_w"]
A["H12"] = dict(S_n=sn, S_w=sw, bar=round(sn - 15, 1), falsified=sw < sn - 15)
A["headline_sentence_allowed"] = p["money_EUR_only"]["S_w_ci95"][0] > 50

# ---------- Part B: pool ----------
pool_paths = (sorted(glob.glob(str(ROOT / "data/outcome_blind/*.json"))) + sorted(glob.glob(str(ROOT / "data/case_series/*.json")))
              + sorted(glob.glob(str(ROOT / "experiments/2026_12_11/f2/specs/*.json")))
              + sorted(glob.glob(str(ROOT / "experiments/2026_12_11_enriched/specs/*.json")))
              + sorted(glob.glob(str(ROOT / "experiments/2026_12_11_near/specs/*.json"))))
pool = [data.with_economics(json.load(open(p))) for p in pool_paths]


def step_up_rate(desc):
    m = re.search(r"(\d+(?:\.\d+)?)%\s*to\s*(\d+(?:\.\d+)?)%", desc)
    if m:
        return round(float(m.group(2)) - float(m.group(1)), 6)
    m = re.search(r"(\d+(?:\.\d+)?)\s*bp", desc)
    if m:
        return float(m.group(1)) / 100
    m = re.search(r"(\d+(?:\.\d+)?)%", desc)
    return float(m.group(1)) if m else None


rates = {s["id"]: step_up_rate(s["consequence"]["description"]) for s in pool
         if s["consequence"]["type"] == "coupon_step_up"}
rates = {k: v for k, v in rates.items() if v is not None}
r_med, r_min, r_max = statistics.median(rates.values()), min(rates.values()), max(rates.values())
unv = [b for b in primary_set if not b["judgeable"] and b["nominal"] is not None and b["ccy"] == "EUR"]
unv_nom = sum(b["nominal"] for b in unv)
A["M2_annual_contingent_coupon_EUR_mm"] = dict(
    rates_parsed=rates, r_median=r_med, r_min=r_min, r_max=r_max, nominal_eur_mm=round(unv_nom, 1),
    at_median=round(unv_nom * r_med / 100, 2), at_min=round(unv_nom * r_min / 100, 2), at_max=round(unv_nom * r_max / 100, 2))

japan = lambda s: "Japan MoE" in (s.get("frame") or "")
pay = {}
for s in pool:
    pay.setdefault(payee(s["consequence"]["type"]), []).append(s["id"])
def pay_counts(ss):
    n = len(ss); k = sum(payee(s["consequence"]["type"]) == "bondholders" for s in ss)
    t = sum(payee(s["consequence"]["type"]) == "third party" for s in ss)
    return dict(n=n, bondholders=k, bondholders_wilson=wilson(k, n), third_party=t, third_party_wilson=wilson(t, n))
Bres = {"n_pool": len(pool), "payee_ids": pay, "M3_all": pay_counts(pool),
        "M3_japan_moe": pay_counts([s for s in pool if japan(s)]),
        "M3_other_frames": pay_counts([s for s in pool if not japan(s)])}

rows4 = []
for s in pool:
    v = check(s)
    gold = (s.get("gold") or {}).get("verdict")
    if v.verdict == "CONSEQUENCE_TRIGGERED" or gold == "BREACH":
        pv = {d: price(s, d).cash["pv_per_100"] for d in (0.0, 0.03, 0.06)}
        pr = price(s)
        rows4.append(dict(id=s["id"], issuer=s["issuer"], checker=v.verdict, gold=gold, payee=pr.cash["payee"],
                          currency=pr.cash["currency"], per_100=pr.cash["per_100"], total=pr.cash["total"],
                          pv_per_100_at=pv, basis=pr.cash["basis"], missing=pr.cash["missing"]))
Bres["M4_breaches"] = rows4
rows5 = []
for i in ("NF05", "HO15"):
    s = next(x for x in pool if x["id"] == i)
    pr = price(s)
    rows5.append(dict(id=i, issuer=s["issuer"], checker=pr.verdict, headline=pr.headline, payee=pr.cash["payee"],
                      currency=pr.cash["currency"], headline_error_total=pr.headline_error_total,
                      headline_error_per_100=pr.headline_error_per_100,
                      headline_error_total_per_year=pr.headline_error_total_per_year, missing=pr.cash["missing"]))
Bres["M5_headline_errors"] = rows5
out["A"], out["B"] = A, Bres
(HERE / "RESULTS_MONEY.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
print(json.dumps(out, indent=1, ensure_ascii=False))

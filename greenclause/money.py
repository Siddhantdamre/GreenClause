"""Turn a contract-bound verdict into money.

The checker answers "was the consequence triggered?". A buyer also needs
"how much is owed, to whom, and when?" and, when the public record cannot
settle the verdict, "how wide is the range of what is owed?". This module
answers those from an optional ``economics`` block in the instrument spec.
Standard library only; every input carries its own quote and source in
``economics.sources``.

economics block (all fields optional; missing ones widen the answer, they
are never guessed):

    currency, notional            issue size in currency units
    coupon_pct, frequency         base coupon and payments per year
    maturity                      ISO date
    step_up_pct, step_up_start    coupon step-up (% p.a.) and the date it accrues from
    premium_pct, premium_date     one-off premium (% of face) and when it is paid
    donation_pct, donation_years  third-party payment (% of issue per year, number of years)
    first_call                    {"date": ISO, "price_pct": 100.0}
    sources                       {field: {"quote": ..., "url": ...}}
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date
from typing import Optional

from .checker import check, V_TRIGGERED, V_UNDETERMINABLE
from .headline import headline_verdict

PAYEE = {
    "coupon_step_up": "bondholders",
    "redemption_premium": "bondholders",
    "premium_at_maturity": "bondholders",
    "coupon_step_down_forgone": "bondholders",
    "coupon_grid": "bondholders",
    "donation": "third party",
    "credit_purchase": "third party",
    "coupon_step_up_or_donation": "either",
}


def payee(consequence_type: str) -> str:
    return PAYEE.get(consequence_type, "other")


def _d(s: Optional[str]) -> Optional[date]:
    return date.fromisoformat(s) if s else None


def _add_months(d: date, months: int) -> date:
    y, m = divmod(d.month - 1 + months, 12)
    y += d.year
    m += 1
    for day in (d.day, 30, 29, 28):
        try:
            return date(y, m, day)
        except ValueError:
            continue
    raise ValueError(d)


def coupon_dates(maturity: date, frequency: int, after: date) -> tuple:
    """Coupon dates strictly after ``after`` up to maturity (counted back from maturity),
    and the last coupon date on or before ``after``."""
    step = 12 // frequency
    out, d = [], maturity
    while d > after:
        out.append(d)
        d = _add_months(d, -step)
    return sorted(out), d


@dataclass
class Cash:
    payee: str
    currency: str = ""
    schedule: list = field(default_factory=list)  # [(iso date, amount per 100 face)]
    per_100: Optional[float] = None               # undiscounted, per 100 of face
    per_100_per_year: Optional[float] = None      # for step-ups when maturity is unknown
    total: Optional[float] = None                 # undiscounted, in currency
    pv_per_100: Optional[float] = None
    pv_total: Optional[float] = None
    if_called_per_100: Optional[float] = None     # if the issuer calls at the first call date
    missing: list = field(default_factory=list)
    basis: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def consequence_cash(spec: dict, discount: float = 0.03, as_of: Optional[str] = None,
                     missed: Optional[int] = None) -> Cash:
    """Cash the consequence pays if it triggers, per 100 of face and in total."""
    ctype = spec["consequence"]["type"]
    e = spec.get("economics") or {}
    c = Cash(payee=payee(ctype), currency=e.get("currency", ""))
    notional = e.get("notional")
    if notional is None:
        c.missing.append("notional")
    mat = _d(e.get("maturity"))
    sched, amounts = [], []

    if ctype in ("coupon_step_up",) or (ctype == "coupon_step_up_or_donation" and e.get("step_up_pct") is not None):
        su, start, freq = e.get("step_up_pct"), _d(e.get("step_up_start")), e.get("frequency", 1)
        for k, v in (("step_up_pct", su), ("step_up_start", start), ("maturity", mat)):
            if v is None:
                c.missing.append(k)
        if su is not None:
            c.per_100_per_year = su
        if su is not None and start and mat:
            dates, prev = coupon_dates(mat, freq, start)
            period = 1 / freq
            for i, d in enumerate(dates):
                if i == 0:
                    # first period: accrue only from the step-up start (act/365 share of the period)
                    frac = max(0.0, (d - start).days / max(1, (d - prev).days)) if prev < start else 1.0
                else:
                    frac = 1.0
                sched.append((d, su * period * frac))
            c.basis = f"{su}% p.a. from {start} to {mat}, {freq}x a year"
            fc = e.get("first_call") or {}
            call = _d(fc.get("date"))
            if call and call < mat:
                # paid coupons up to the call, plus the stepped-up accrued interest on the call date
                paid = sum(a for d, a in sched if d <= call)
                nxt = [(i, d) for i, (d, a) in enumerate(sched) if d > call]
                if nxt:
                    i, d = nxt[0]
                    p0 = dates[i - 1] if i > 0 else max(prev, start)
                    paid += su * period * max(0.0, (call - max(p0, start)).days / max(1, (d - p0).days))
                c.if_called_per_100 = round(paid, 6)
    elif ctype in ("redemption_premium", "premium_at_maturity"):
        pp, pd = e.get("premium_pct"), _d(e.get("premium_date")) or mat
        tiers = e.get("premium_pct_by_missed")
        if tiers and missed is not None:
            pp = tiers.get(str(missed), pp)
        if pp is None:
            c.missing.append("premium_pct")
        if pd is None:
            c.missing.append("premium_date")
        if pp is not None:
            amounts.append(pp)
            c.basis = f"one-off {pp}% of face" + (f" on {pd}" if pd else "")
            if pd:
                sched.append((pd, pp))
    elif ctype in ("donation", "credit_purchase") or ctype == "coupon_step_up_or_donation":
        dp, yrs, dd = e.get("donation_pct"), e.get("donation_years", 1), _d(e.get("donation_date"))
        if dp is None:
            c.missing.append("donation_pct")
        if dd is None:
            c.missing.append("donation_date")
        if dp is not None:
            amounts.extend([dp] * yrs)
            c.basis = f"{dp}% of issue x {yrs} year(s)" + (f" from {dd}" if dd else "") + ", paid to a third party"
            if dd:
                for i in range(yrs):
                    sched.append((_add_months(dd, 12 * i), dp))
    else:
        c.missing.append(f"cash rule for consequence type '{ctype}'")

    if sched and not amounts:
        amounts = [a for _, a in sched]
    if amounts:
        c.per_100 = round(sum(amounts), 6)
        if notional is not None:
            c.total = round(notional * c.per_100 / 100, 2)
    if sched:
        c.schedule = [(d.isoformat(), round(a, 6)) for d, a in sched]
        t0 = _d(as_of) or sched[0][0]
        c.pv_per_100 = round(sum(a / (1 + discount) ** max(0.0, (d - t0).days / 365.25) for d, a in sched), 6)
        if notional is not None:
            c.pv_total = round(notional * c.pv_per_100 / 100, 2)
    return c


@dataclass
class PricedVerdict:
    instrument_id: str
    verdict: str
    headline: str
    cash: dict
    owed_per_100: tuple        # (low, high): equal when the verdict is settled
    owed_total: tuple
    headline_owed_per_100: Optional[float]
    headline_error_per_100: Optional[float]
    headline_error_total: Optional[float]
    headline_error_total_per_year: Optional[float] = None   # when only the yearly step-up is known
    note: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def price(spec: dict, discount: float = 0.03) -> PricedVerdict:
    """Verdict, cash and the range of what is owed given what the record settles."""
    v = check(spec)
    h = headline_verdict(spec)["direction"]
    c = consequence_cash(spec, discount, missed=v.missed)
    full, tot = c.per_100, c.total
    if v.verdict == V_TRIGGERED:
        owed, owed_t = (full, full), (tot, tot)
        note = "consequence triggered: the full amount is owed"
    elif v.verdict == V_UNDETERMINABLE:
        owed, owed_t = (0.0, full), (0.0, tot)
        note = "the public record does not settle the verdict: anything from nothing to the full amount"
    else:
        owed, owed_t = (0.0, 0.0), (0.0, 0.0)
        note = "nothing owed under the contract's own terms"
    h_owed = full if h == "BREACH" else (0.0 if h == "COMPLIANT" else None)
    err = err_t = None
    if h_owed is not None and owed[0] == owed[1] and owed[0] is not None:
        err = round(abs(h_owed - owed[0]), 6)
        err_t = None if tot is None else round(abs((tot if h == "BREACH" else 0.0) - owed_t[0]), 2)
    err_y = None
    notional = (spec.get("economics") or {}).get("notional")
    if full is None and c.per_100_per_year is not None and notional is not None \
            and h == "BREACH" and owed == (0.0, 0.0):
        # the headline reading assigns a step-up the contract does not owe; only the yearly rate is known
        err_y = round(notional * c.per_100_per_year / 100, 2)
    return PricedVerdict(spec["id"], v.verdict, h, c.to_dict(), owed, owed_t, h_owed, err, err_t, err_y, note)

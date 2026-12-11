# DEVIATIONS 03 (written 2026-12-11 ~11:25 UTC, before any F2 bond document is read)

- Order key: the Euronext list gives a listing date, not an issue date; the
  listing date (DD/MM/YYYY) is used. Rows with no date go last, in list order.
- One instrument per issuer: the earliest-listed bond of each issuer is
  attempted; later bonds of the same issuer are marked SIBLING and skipped.
  Reason: sibling bonds usually share one framework and one KPI outcome, so
  counting them separately would inflate n with dependent rows.
- Exclusion matching is by issuer-name substring (see f2/build_order.py).
  Fomento Economico Mexicano (FEMSA) is kept: the excluded ledger issuer is
  Coca-Cola FEMSA, a different issuer.
- Result: 164 rows, 74 to attempt (f2/frame_order.json, hashed below).
1c90d56d551783bdda7e39b0216c6da8e61e3d43f1bd1f4ea9495aa4829bac2a  f2/frame_raw.txt
835b77048e201751c49c36eca5fddffde92aac56f9d3f6fe53b0e078cb4c7a53  f2/frame_order.json
1b20a70b75abc91310cea0bdb1201553f9a6a9fac2f4576ee708707545a8b7ef  f2/build_order.py

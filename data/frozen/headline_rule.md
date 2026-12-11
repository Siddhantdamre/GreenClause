# PREREG EXP-2026-11-04-HEADLINE-READER-VS-CONTRACT (frozen before scoring)
Population: 25 scored ledger rows GC-REAL-01..25 (Axpo excluded). Comparison on DIRECTION of ledger verdict (BREACH vs COMPLIANT; composite labels take first-named verdict).
HR rule (frozen):
R1 Figure: H = the single most prominent issuer-disclosed value for the instrument's KPI family, latest reported year. No averaging, no cumulative windows.
R2 Baseline: the baseline/base-year stated in the same issuer disclosure as H (current/restated as the issuer prints it). Contract's defined baseline version ignored.
R3 Definition: consolidated / 100%-operated / group-wide aggregate as headlined. Equity-share/entity definitions ignored.
R4 Target: T = issuer-stated target printed next to H in the same disclosure (incl. internal/programme targets). FALLBACK if none is recorded: the plain threshold number from the issuer-authored issue document (term sheet, framework, prospectus, issue release) WITHOUT its averaging/baseline/definition qualifiers.
R5 Aggregation: every KPI in the headline disclosure is compared to its T; any miss => BREACH, none => COMPLIANT. Contract AND/OR/additive/averaging structure, per-condition dates and thresholds ignored. A categorical issuer statement (achieved / not achieved / fell short) in the SAME document as H overrides arithmetic.
R6 Consequence/step-up ignored.
Row labels: DIFFER if HR direction != contract direction; SAME otherwise; UNDETERMINABLE if the Project does not record H (or any T incl. fallback) for the row -> excluded from denominator, count reported.
Pass criterion (frozen): DIFFER >= 5 among determinable rows. CI (Wilson 95%) reported, not a criterion.
Sensitivity (labelled exploratory, not primary): S1 HR-B reads baseline from issue-date issuer documents; S2 Enbridge as 'not yet testable'; S3 sibling rows sharing identical evidence collapsed; S4 fallback-T rows excluded.
No tuning after results. Rule applied once.

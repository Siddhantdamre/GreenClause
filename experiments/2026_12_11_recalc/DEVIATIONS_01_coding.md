# DEVIATIONS_01: coding notes (written after coding, BEFORE closeness is computed)

1. Strict vs broad R. Some documents describe a change to the KPI's
   boundary or perimeter without saying the baseline was restated:
   - Legrand: acquired companies excluded from KPI 3;
   - Worley: India diesel reclassified from Scope 1 to Scope 3;
   - Graanul: Scope 3 coverage widened in the test year.
   The prereg definition ("adjusted (M&A, ... perimeter)") counts these
   as YES, so R (broad) is PRIMARY as preregistered. A stricter code
   (explicit recalculation, restatement, revision or amendment of the
   bond KPI baseline or definition) is added as a sensitivity analysis.
   The strict code was not in the prereg.
2. Pernod Ricard (F205): its recalculation notice (4 Sep 2026) post-dates
   the FY25 test and concerns the 2032 notes. It is coded NO by the
   window rule. The frame's instrument field (FR001400DOV0) and its
   evidence URL (2032 notes) disagree, so this is flagged.
3. L&Q (HO02): an RNS titled "Update to £300m Sustainability Linked Bond
   KPIs" (20 Mar 2024) exists, but its text was not visible, so it is
   coded NO by rule. Sensitivity: recode it YES.
4. The search effort was not identical. Lookups were 1-3 per bond: the
   3rd lookup was skipped where no search hit looked relevant. HO14 had
   1 lookup (its fetch answered clearly). No bond exceeded 3. Before
   the coding started, the WebFetch budget ran out once, which caused
   pacing only.
5. Several fetches were truncated at 100k characters; where a second part
   existed and lookups remained, it was read (Teva, Shui On).
Frozen R_codes.jsonl sha256 is in R_CODES.sha256.

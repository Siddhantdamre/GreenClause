# Compute-disclosure checker

Checks AI training-compute disclosures against their own definitions,
the way GreenClause checks bond covenants against their defined terms.
Deterministic, standard-library Python, no model API.

- `PREREG.md`: hypotheses and decision rule, committed first
- `disclosures.json`: 11 models, every input quoted with its source
- `checker.py`: the four estimators, threshold test, sensitivity band,
  distillation break-even, energy and emissions consistency
- `test_checker.py`: 9 tests, including the positive control
- `RESULTS.md`: findings and threats to validity

    python3 checker.py
    python3 -m unittest test_checker

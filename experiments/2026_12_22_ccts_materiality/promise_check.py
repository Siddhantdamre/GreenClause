"""Could someone who changed nothing still report a figure that meets the target?

Worst case: the true figure lies within reported x (1 +/- error). `start_error`
is the error in the starting figure, and `repeats` is the share of both errors
that is the same in both years and so cancels. The page in promise_check/ uses
the same sums (tested against this file).
"""
import math


def check(start, change_pct, audit_error_pct, start_error_pct=0, repeats_pct=0, years=1, direction="down"):
    keep = 1 - repeats_pct / 100
    m, m0, c = audit_error_pct / 100 * keep, start_error_pct / 100 * keep, change_pct / 100
    if not (start > 0 and c > 0 and years > 0 and 0 <= m < 1 and 0 <= m0 < 1): raise ValueError("out of range")
    if direction == "down":
        if c >= 1: raise ValueError("a cut must be under 100%")
        target = start * (1 - c)
        idle = start * (1 - m0) / (1 + m)              # best figure a do-nothing reporter could show
        need = 1 - idle / start
        provable = target < idle - 1e-12 * start
        max_m = start * (1 - m0) / target - 1
        report = target * (1 - m0) / (1 + m)
    else:
        target = start * (1 + c)
        idle = start * (1 + m0) / (1 - m)
        need = idle / start - 1
        provable = target > idle + 1e-12 * start
        max_m = 1 - start * (1 + m0) / target
        report = target * (1 + m0) / (1 - m)
    pace = c / years
    n = math.floor(need / pace + 1e-9) + 1
    if direction == "down" and n * pace >= 1: n = None  # would need to fall below zero
    return {"provable": provable, "target": target, "idle": idle, "need_change_pct": 100 * need,
            "max_audit_error_pct": None if keep == 0 else 100 * max_m / keep,
            "years_at_this_pace": n, "report_to_prove_target": report}

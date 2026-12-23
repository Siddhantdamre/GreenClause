"""Effect estimates from randomly assigned days."""
from __future__ import annotations

import numpy as np
from scipy import stats as st


def weather_terms(temp: np.ndarray, daytype: np.ndarray) -> np.ndarray:
    """Intercept, day type, and heating/cooling degree terms (daily mean temperature, degC)."""
    cols = [np.ones(len(temp))]
    for d in ("sat", "sun"):
        c = (daytype == d).astype(float)
        if 0 < c.sum() < len(c): cols.append(c)
    for c in (np.maximum(12 - temp, 0), np.maximum(temp - 12, 0), np.maximum(temp - 20, 0)):
        if (c > 0).sum() >= 4 and np.ptp(c) > 0: cols.append(c)
    return np.column_stack(cols)


class History:
    """Expected daily use, learned from an earlier year of meter data (ridge regression).

    Used in two ways: as a yardstick that removes weather noise from the randomised
    comparison (it cannot bias that comparison, because days are assigned at random),
    and on its own as the ordinary before-and-after method we compare against.
    """
    def __init__(self, days: list[dict], key: str):
        X, y = self._x(days), np.array([d[key] for d in days], float)
        self.mu, self.sd, self.ym = X.mean(0), X.std(0) + 1e-9, y.mean()
        Z = (X - self.mu) / self.sd
        A = Z.T @ Z + 2.0 * np.eye(Z.shape[1])
        self.b = np.linalg.solve(A, Z.T @ (y - self.ym))
        e = y - self.ym - Z @ self.b
        self.dof = len(y) - np.trace(np.linalg.solve(A, Z.T @ Z))
        self.s2 = float(e @ e / self.dof)
        self.rho = float(np.clip(np.corrcoef(e[1:], e[:-1])[0, 1], 0, 0.95))

    @staticmethod
    def _x(days):
        T, dew, sun = (np.array([d[k] for d in days], float) for k in ("temp", "dew", "sun"))
        ty = np.array([d["type"] for d in days]); w = (ty == "week") * 1.0
        L = np.r_[T[0], T[:-1]]; after_off = np.r_[1.0, ty[:-1] != "week"] * w
        bend = [np.maximum(k - T, 0) for k in (-5, 0, 5, 10, 15)] + [np.maximum(T - k, 0) for k in (10, 15, 20, 25)]
        return np.column_stack([w, ty == "sat", after_off, after_off * np.maximum(10 - L, 0), L, np.maximum(5 - L, 0), sun, w * sun]
                               + [m * b for m in (w, 1 - w) for b in bend] + [w * np.maximum(dew - k, 0) for k in (5, 12, 18)])

    def predict(self, days): return self.ym + (self._x(days) - self.mu) / self.sd @ self.b

    def total_se(self, n: int) -> float:
        """Standard error of a predicted n-day total, widened for day-to-day correlation (ASHRAE Guideline 14 style)."""
        f = (1 + self.rho) / (1 - self.rho)
        return float(np.sqrt(self.s2 * f * n * (1 + n / 365)))


def fit(y, treat, temp, daytype, level=0.95, expected=None):
    """Least squares with HC3 errors. treat: (days, k). Returns effect, se, lo, hi, p per column.

    expected: optional prediction from History, added as one more explanatory column.
    """
    y = np.asarray(y, float); T = np.asarray(treat, float)
    if T.ndim == 1: T = T[:, None]
    temp, daytype = np.asarray(temp, float), np.asarray(daytype)
    if expected is None: W = weather_terms(temp, daytype)
    else: W = np.column_stack([np.ones(len(y)), expected, temp, daytype == "week"])
    X = np.column_stack([T, W]).astype(float)
    n, k = X.shape
    if n - k < 5: raise ValueError(f"only {n} days for {k} terms")
    XtX = np.linalg.pinv(X.T @ X)
    b = XtX @ X.T @ y
    e = y - X @ b
    h = np.clip(np.einsum("ij,jk,ik->i", X, XtX, X), 0, 0.99)
    V = XtX @ (X.T * (e / (1 - h)) ** 2) @ X @ XtX
    m = T.shape[1]
    se = np.sqrt(np.diag(V))[:m]; b = b[:m]
    q = st.t.ppf(0.5 + level / 2, n - k)
    p = 2 * st.t.sf(np.abs(b) / np.where(se > 0, se, np.inf), n - k)
    return {"effect": b, "se": se, "lo": b - q * se, "hi": b + q * se, "p": p, "dof": n - k, "cov": V[:m, :m]}


def total(f: dict, weights, level=0.95):
    """Weighted sum of fitted effects with its standard error and range."""
    w = np.asarray(weights, float)
    v = float(w @ f["effect"]); se = float(np.sqrt(w @ f["cov"] @ w)); q = st.t.ppf(0.5 + level / 2, f["dof"])
    return v, se, v - q * se, v + q * se

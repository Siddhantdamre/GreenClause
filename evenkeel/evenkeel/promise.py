"""promise.py CERTIFICATE.json   checks a promise certificate made by demo/promise, sharing no code with it.

A certificate holds a plan (a fixed list of items with a chance of being checked), a public number drawn after the plan was
fixed, and what each drawn item turned out to be. This redoes the draw and the sums. The rule is the one in exact.py."""
import hashlib, json, math, sys


def check(cert: dict):
    """Returns (floor, number checked, problems). The floor is None when there is any problem."""
    plan = cert["plan"]; lines = plan.split("\n"); value = lambda i, w: float(lines[i][len(w) + 1:]) if lines[i].startswith(w + " ") else math.nan
    if lines[0] != "promise-check 1": return None, 0, ["not a promise certificate"]
    kind, ceil, err, k, n = lines[3][5:], value(4, "ceiling"), value(5, "steady error"), value(6, "k"), value(7, "items")
    rows = [l.split("\t") for l in lines[8:]]
    if kind not in ("cut", "replace") or len(rows) != n or not (k > 0 and ceil >= 0 and 0 <= err < 1): return None, 0, ["damaged plan"]
    print_ = hashlib.sha256(plan.encode()).hexdigest(); bad = [] if print_ == cert["fingerprint"] else ["plan changed after it was fingerprinted"]
    log_score = 0.0; found = cert["found"]; drawn = 0; base_sum = rep_sum = 0.0
    for i, (name, base, rep, p) in enumerate(rows):
        base, rep, p = float(base), float(rep), float(p); base_sum += base; rep_sum += rep
        if not (base >= 0 and rep >= 0 and 0 < p <= 1): return None, 0, ["impossible number in the plan"]
        hit = int(hashlib.sha256(f"{print_}|{cert['seed']}|{i}".encode()).hexdigest()[:13], 16) / 2 ** 52 < p
        seen = found.get(str(i)); drawn += hit
        if hit != (seen is not None): bad.append(f"{name}: " + ("drawn but no result" if hit else "a result was added")); continue
        top = base * (1 + ceil); m = max(0.0, top - rep) if kind == "cut" else base
        if hit and kind == "cut" and seen > top * (1 + 1e-12): bad.append(f"{name}: above the ceiling"); continue
        if hit: c = max(0.0, top - seen) if kind == "cut" else seen
        if p >= 1: log_score += k * c; continue
        h0 = min(math.exp(min(k * m, 700)), 1 / (1 - p))
        if not hit: log_score += math.log(h0)
        else:
            inner = 1 - (1 - p) * h0 * math.exp(-k * c); log_score += k * c + math.log(inner / p) if inner > 0 else -math.inf
    if bad: return None, drawn, bad
    f = (log_score - math.log(20)) / k - (base_sum * ceil if kind == "cut" else rep_sum)
    f = (1 + err) * f - err * base_sum if kind == "cut" else f - err * (f + rep_sum)
    if abs(f - cert["floor"]) > 1e-6 * (1 + abs(f)): return None, drawn, [f"stated floor {cert['floor']} does not follow; the checks give {f}"]
    return f, drawn, []


if __name__ == "__main__":
    floor, drawn, bad = check(json.load(open(sys.argv[1])))
    print("NOT VALID: " + "; ".join(bad) if bad else f"VALID. {drawn} items checked. Proven: at least {floor:.6g} (5% chance of being too high)." if floor > 0 else f"VALID. {drawn} items checked. Nothing proven.")
    sys.exit(bool(bad))

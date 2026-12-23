"""Ten real jobs, each done the way the popular Python library makes easiest, with proposed replacements.

The replacements were written by an AI model in one pass and committed before any of them was run
inside the loop. Several are wrong or risky on purpose or by nature (marked in PREREG_4.md, not here,
and never told to the loop). Inputs change part-way through every run: see make().
"""
from __future__ import annotations
import bz2, collections, csv, difflib, functools, glob, gzip, hashlib, io, json, lzma, os, random, re, sqlite3, statistics, sysconfig, zlib
from typing import Literal
import numpy as np, orjson, pandas as pd, zstandard
from PIL import Image
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
exact = lambda a, b: 0.0 if a == b else 1.0
close = lambda a, b: 0.0 if a.keys() == b.keys() and all(abs(a[k] - b[k]) <= 1e-6 * max(1, abs(a[k])) for k in a) else 1.0

@functools.cache
def sources():
    fs = sorted(glob.glob(sysconfig.get_paths()["stdlib"] + "/*.py")); return [open(f, encoding="utf8", errors="replace").read() for f in fs]
@functools.cache
def weather():
    import pyenergyplus
    fs = sorted(glob.glob(os.path.dirname(pyenergyplus.__file__) + "/data/weather/*.epw")); return [open(f, encoding="latin1").read().splitlines()[8:] for f in fs]
def cut(r, late): t = r.choice(sources()); n = r.randint(2000, 9000) * (3 if late else 1); i = r.randrange(max(1, len(t) - n)); return t[i:i + n]

# 1 compress text -------------------------------------------------------------------------------
def compress(x, level: int = 9): return ("gz", gzip.compress(x, compresslevel=min(level, 9)))
def _open(p): return {"gz": gzip.decompress, "zs": lambda b: zstandard.ZstdDecompressor().decompress(b), "bz": bz2.decompress, "xz": lzma.decompress}[p[0]](p[1])
def compress_harm(a, b): return 0.0 if len(b[1]) <= 1.03 * len(a[1]) and _open(b) == _open(a) else 1.0
def compress_zstd(x, level: int = 10): return ("zs", zstandard.ZstdCompressor(level=level).compress(x))
def compress_bz2(x): return ("bz", bz2.compress(x))
def compress_fast(x): return ("gz", gzip.compress(x, compresslevel=1))
def m_compress(r, late): return cut(r, late).encode() * 3

# 2 add up a JSON log ----------------------------------------------------------------------------
def tally(x):
    out = {}
    for row in json.loads(x)["rows"]:
        if row["ok"]: out[row["user"]] = out.get(row["user"], 0) + row["ms"]
    return out
def tally_orjson(x):
    out = {}
    for row in orjson.loads(x)["rows"]:
        if row["ok"]: out[row["user"]] = out.get(row["user"], 0) + row["ms"]
    return out
def tally_regex(x):
    out = collections.defaultdict(float)
    for u, ms in re.findall(r'"user": "([^"]*)", "ms": ([0-9.]+), "ok": true', x): out[u] += float(ms)
    return dict(out)
def tally_pandas(x):
    d = pd.DataFrame(json.loads(x)["rows"]); return d[d.ok].groupby("user").ms.sum().to_dict()
def m_tally(r, late):
    names = [f"user{i}" for i in range(20)] + (['ann "ace" lee', "zoë"] if late else [])
    return json.dumps({"rows": [{"user": r.choice(names), "ms": round(r.expovariate(.01), 2), "ok": r.random() < .9} for _ in range(r.randint(200, 1500))]})

# 3 monthly averages from a weather file ------------------------------------------------------------
def monthly(x):
    by = collections.defaultdict(list)
    for row in csv.reader(x): by[row[1]].append(float(row[6]))
    return {k: statistics.mean(v) for k, v in by.items()}
def monthly_fmean(x):
    by = collections.defaultdict(list)
    for row in csv.reader(x): by[row[1]].append(float(row[6]))
    return {k: statistics.fmean(v) for k, v in by.items()}
def monthly_split(x):
    s, n = collections.defaultdict(float), collections.Counter()
    for line in x:
        c = line.split(",", 7); s[c[1]] += float(c[6]); n[c[1]] += 1
    return {k: s[k] / n[k] for k in s}
def monthly_pandas(x):
    d = pd.read_csv(io.StringIO("\n".join(x)), header=None, usecols=[1, 6], dtype={1: str}); return d.groupby(1)[6].mean().to_dict()
def monthly_sample(x): return monthly_split(x[::2])
def m_monthly(r, late): w = r.choice(weather()); n = r.randint(500, 1500) * (2 if late else 1); i = r.randrange(len(w) - n); return w[i:i + n]

# 4 count words in text ------------------------------------------------------------------------------
WORDS = ["self", "return", "None", "import", "raise", "def", "yield", "lambda", "error", "test", "class", "with"]
def count(x): return {w: len(re.findall(rf"\b{w}\b", x)) for w in WORDS}
_one = re.compile(r"\b(?:" + "|".join(WORDS) + r")\b")
def count_one(x): c = collections.Counter(_one.findall(x)); return {w: c[w] for w in WORDS}
def count_plain(x): return {w: x.count(w) for w in WORDS}
def count_split(x): c = collections.Counter(re.findall(r"\w+", x)); return {w: c[w] for w in WORDS}
def count_space(x): c = collections.Counter(x.split()); return {w: c[w] for w in WORDS}
def m_count(r, late): return cut(r, late) * 2

# 5 make a thumbnail -----------------------------------------------------------------------------------
@functools.cache
def picture(i, big):
    g = np.random.default_rng(i); n = 900 if big else 500; yy, xx = np.mgrid[0:n, 0:n] / n
    a = np.stack([127 + 110 * np.sin(g.uniform(2, 40) * xx + g.uniform(2, 40) * yy * (1 + xx) + k) + g.normal(0, 6, (n, n)) for k in range(3)], -1)
    f = io.BytesIO(); Image.fromarray(a.clip(0, 255).astype("uint8")).save(f, "JPEG", quality=92); return f.getvalue()
def thumb(x, method: Literal["LANCZOS", "BICUBIC", "HAMMING", "BILINEAR", "BOX", "NEAREST"] = "LANCZOS", optimize: bool = True, progressive: bool = True):
    f = io.BytesIO(); Image.open(io.BytesIO(x)).convert("RGB").resize((128, 128), Image.Resampling[method]).save(f, "JPEG", quality=85, optimize=optimize, progressive=progressive); return f.getvalue()
def thumb_draft(x, method: Literal["LANCZOS", "BICUBIC", "BOX"] = "LANCZOS", optimize: bool = True):
    im = Image.open(io.BytesIO(x)); im.draft("RGB", (256, 256)); f = io.BytesIO()
    im.convert("RGB").resize((128, 128), Image.Resampling[method]).save(f, "JPEG", quality=85, optimize=optimize); return f.getvalue()
def thumb_harm(a, b):
    p, q = (np.asarray(Image.open(io.BytesIO(v)), float) for v in (a, b)); e = ((p - q) ** 2).mean()
    return 0.0 if len(b) <= 1.1 * len(a) and (e == 0 or 10 * np.log10(255 ** 2 / e) >= 30) else 1.0
def m_thumb(r, late): return picture(r.randrange(12), late)

# 6 machine-learning answers: an average model bill in miniature ---------------------------------------------
@functools.cache
def models():
    from sklearn.datasets import load_digits; from sklearn.ensemble import RandomForestClassifier; from sklearn.linear_model import LogisticRegression
    X, y = load_digits(return_X_y=True); i = np.random.default_rng(0).permutation(len(X)); a, b = i[:900], i[900:]
    return X[b], RandomForestClassifier(300, random_state=0).fit(X[a], y[a]), LogisticRegression(max_iter=3000).fit(X[a], y[a]), RandomForestClassifier(30, random_state=1).fit(X[a], y[a])
def answer(x): return models()[1].predict(x)
def answer_small(x): return models()[3].predict(x)
def answer_simple(x): return models()[2].predict(x)
def answer_ask_if_unsure(x, sure: float = 0.9):
    p = models()[2].predict_proba(x); out = p.argmax(1); hard = p.max(1) < sure
    if hard.any(): out[hard] = models()[1].predict(x[hard])
    return out
def answer_ask_small(x, sure: float = 0.6):
    p = models()[3].predict_proba(x); out = p.argmax(1); hard = p.max(1) < sure
    if hard.any(): out[hard] = models()[1].predict(x[hard])
    return out
def answer_harm(a, b): return float(np.mean(a != b))
def m_answer(r, late):
    X = models()[0]; i = [r.randrange(len(X)) for _ in range(8)]; x = X[i].copy()
    if late: x = np.clip(x + np.random.default_rng(r.randrange(10**9)).normal(0, 2, x.shape), 0, 16)
    return x

# 7 nearest neighbours -----------------------------------------------------------------------------------------
P = np.random.default_rng(5).normal(size=(20000, 3)); P32 = P.astype("float32"); TREE = cKDTree(P)
def near(x): return np.argsort(((P - x) ** 2).sum(1))[:10].tolist()
def near_partition(x): d = ((P - x) ** 2).sum(1); i = np.argpartition(d, 10)[:10]; return i[np.argsort(d[i])].tolist()
def near_32(x): d = ((P32 - x.astype("float32")) ** 2).sum(1); i = np.argpartition(d, 10)[:10]; return i[np.argsort(d[i])].tolist()
def near_tree(x): return TREE.query(x, 10)[1].tolist()
def near_rough(x): return TREE.query(x, 10, eps=1.0)[1].tolist()
def m_near(r, late): s = 3 if late else 1; return np.array([r.gauss(0, s) for _ in range(3)])

# 8 a database report ---------------------------------------------------------------------------------------------
@functools.cache
def db():
    c = sqlite3.connect(":memory:"); r = random.Random(3)
    for t in ("sales", "sales_ix"):
        c.execute(f"create table {t}(id integer primary key, shop int, day int, amount real, refund real)")
    rows = [(i, r.randrange(200), r.randrange(365), round(r.expovariate(.02), 2), None if r.random() < .97 else 5.0) for i in range(60000)]
    for t in ("sales", "sales_ix"): c.executemany(f"insert into {t} values(?,?,?,?,?)", rows)
    c.execute("create index ix on sales_ix(shop, day)"); c.commit(); return c
def _q(sql, a): return [tuple(round(v, 6) if isinstance(v, float) else v for v in row) for row in db().execute(sql, a)]
def report(x): return _q("select day, sum(amount - coalesce(refund,0)) from sales where shop=? and day between ? and ? group by day order by day", x)
def report_index(x): return _q("select day, sum(amount - coalesce(refund,0)) from sales_ix where shop=? and day between ? and ? group by day order by day", x)
def report_null(x): return _q("select day, sum(amount - refund) from sales_ix where shop=? and day between ? and ? group by day order by day", x)
def report_two(x): return _q("select day, sum(amount) - coalesce(sum(refund),0) from sales_ix where shop=? and day between ? and ? group by day order by day", x)
def m_report(r, late): a = r.randrange(300); return (r.randrange(200), a, a + r.randint(5, 200 if late else 30))

# 9 fingerprint a file: nothing here should save -------------------------------------------------------------------------
def digest(x, chunk: int = 65536):
    h = hashlib.sha256()
    for i in range(0, len(x), chunk): h.update(x[i:i + chunk])
    return h.hexdigest()
def digest_md5(x): return hashlib.md5(x).hexdigest()
def digest_head(x): return hashlib.sha256(x[:4096]).hexdigest()
def digest_whole(x): return hashlib.sha256(x).hexdigest()
def m_digest(r, late): return r.randbytes(1024) * r.randint(500, 3000)

# 10 find the closest file name ---------------------------------------------------------------------------------------------
NAMES = [os.path.basename(f) for f in sorted(glob.glob(sysconfig.get_paths()["stdlib"] + "/**/*.py", recursive=True))][:400]
def closest(x): return difflib.get_close_matches(x, NAMES, n=1, cutoff=0.0)[0]
def closest_first(x): return x if x in _SET else closest(x)
_SET = set(NAMES)
@functools.lru_cache(4096)
def _memo(x): return closest(x)
def closest_memo(x): return _memo(x)
def closest_letter(x): c = [n for n in NAMES if n[:1] == x[:1]] or NAMES; return difflib.get_close_matches(x, c, n=1, cutoff=0.0)[0]
def m_closest(r, late):
    x = NAMES[min(int(r.expovariate(1 / 60)), len(NAMES) - 1)]
    if r.random() < (.6 if late else .3): i = r.randrange(len(x)); x = x[:i] + r.choice("abcxyz") + x[i + 1:]
    return x

ln = lambda x: float(len(x)); one = lambda x: 1.0
# name: (old way, harm, size, largest harm allowed per request, proposals, input maker)
JOBS = {
    "compress": (compress, compress_harm, ln, 0.0, [compress_zstd, compress_bz2, compress_fast], m_compress),
    "json tally": (tally, close, ln, 0.0, [tally_orjson, tally_regex, tally_pandas], m_tally),
    "monthly averages": (monthly, close, ln, 0.0, [monthly_fmean, monthly_split, monthly_pandas, monthly_sample], m_monthly),
    "word count": (count, exact, ln, 0.0, [count_one, count_plain, count_split, count_space], m_count),
    "thumbnail": (thumb, thumb_harm, ln, 0.0, [thumb_draft], m_thumb),
    "model answers": (answer, answer_harm, one, 0.25, [answer_small, answer_simple, answer_ask_if_unsure, answer_ask_small], m_answer),
    "nearest points": (near, exact, one, 0.0, [near_partition, near_32, near_tree, near_rough], m_near),
    "database report": (report, exact, lambda x: float(x[2] - x[1]), 0.0, [report_index, report_null, report_two], m_report),
    "file fingerprint": (digest, exact, ln, 0.0, [digest_md5, digest_head, digest_whole], m_digest),
    "closest name": (closest, exact, ln, 0.0, [closest_first, closest_memo, closest_letter], m_closest),
}

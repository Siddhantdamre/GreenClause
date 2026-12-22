"""Compare data/ with the official gazette PDFs hosted by BEE, and fill 2026-27 targets.

    python3 check_gazette.py OCT2025.pdf JAN2026.pdf

Sources (https://beeindia.gov.in/WriteReadData/RTF1984/):
  RTF-PDF-f0db112734284168_1776057153.pdf  G.S.R. 739(E)  sha256 363a9012...
  RTF-PDF-de57eb4cfcc5ab0c_1776057184.pdf  G.S.R. 25(E)   sha256 877c7181...
"""
import re, subprocess, sys
from score import D, load

NUM = r"(?:-|[\d,]*\.?\d+)"
ROW = re.compile(r"((?:ALM|REF|PC|TXT|CMT|CGU|CNA|PNP)OE\d{3}[A-Z]{2})((?:\s+" + NUM + r")+)(?=\s|$)")

def parse(pdf):
    text = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True, check=True).stdout
    out = {}
    for line in text.splitlines():
        for m in ROW.finditer(line):
            v = tuple(m[2].replace(",", "").split())
            if len(v) > len(out.get(m[1], ())): out[m[1]] = v   # keep the fuller language copy
    return out

def main():
    seen, held, _, _ = load()
    f = lambda s: None if s == "-" else float(s)
    lines = []
    for rows, pdf in ((seen, sys.argv[1]), (held, sys.argv[2])):
        g = parse(pdf); bad = []
        for r in rows:
            v = g[r["code"]]
            if r["code"].startswith("REF"): v = v[:1] + v[2:]     # drop NRGF
            o, b, t1, t2 = map(f, v)
            if (o, b, t1) != (r["output"], r["base"], r["t1"]): bad.append((r["code"], v))
            if rows is held: lines.append(f"{r['code']}|{t2}")
        print(f"{len(g)} codes in gazette, {len(rows)} rows on file, mismatches: {bad}")
    (D/"jan2026_t2_official.txt").write_text("\n".join(lines) + "\n")

if __name__ == "__main__": main()

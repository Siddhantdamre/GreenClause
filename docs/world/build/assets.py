"""Turn the downloaded imagery, terrain and buildings into the files the page loads.
assets.py WORKDIR OUTDIR      (WORKDIR holds the .npz and .pkl files written by fetch.py)"""
import json, pickle, sys
import numpy as np
from PIL import Image, ImageFilter
from shapely import wkb
from shapely.geometry import Polygon
W, O = sys.argv[1], sys.argv[2]

def tone(a, hi, g=1/1.85, sat=1.25):
    x = np.clip(a[:3].astype(np.float32)/hi, 0, 1)**g
    m = x.mean(0, keepdims=True); return np.clip(m+(x-m)*sat, 0, 1).transpose(1, 2, 0)

def save_height(h, path):          # 16 bits split over red and green; returns the scale
    lo, hi = float(h.min()), float(h.max()); q = np.round((h-lo)/(hi-lo)*65535).astype(np.uint16)
    Image.fromarray(np.dstack([q >> 8, q & 255, np.zeros_like(q)]).astype(np.uint8)).save(path); return [round(lo, 2), round(hi, 2)]

def blur(a, r): return np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(r)))
meta = {}
for k, hi in dict(water=2300, tokyo=3000, paris=2700, miami=4200, india=3300).items():
    z = np.load(f"{W}/{k}.npz"); a, h, bb = z["a"].astype(np.float32), z["h"].copy(), z["bb"]
    hole = a[0] == 0
    ndwi = np.where(hole, 0, (a[1]-a[3])/np.maximum(a[1]+a[3], 1)); wet = (ndwi > (.12 if k != "water" else .0)) & ~hole
    if k == "water": wet = (a[3] < 700) & ~hole
    rgb = tone(a, hi)
    if k == "india":
        H = np.asarray(Image.fromarray(h).resize(hole.shape[::-1], Image.BICUBIC)); wet = hole | wet
        d = np.clip(-H/3500, 0, 1)[..., None]; sea = np.array([.16, .42, .47])*(1-d)**1.5+np.array([.015, .10, .19])*(1-(1-d)**1.5)
        soft = blur((hole*255).astype(np.uint8), 1.2)[..., None]/255.; rgb = rgb*(1-soft)+sea*soft
        h = np.maximum(h, 0)
    else:
        if hole.any() and k != "water":           # small gaps in the composite: use the nearby median
            fill = np.median(rgb[wet], 0) if wet.any() else np.median(rgb.reshape(-1, 3), 0); soft = np.clip(blur((hole*255).astype(np.uint8), 4)[..., None]/110., 0, 1); rgb = rgb*(1-soft)+fill*soft; wet |= hole
        if k != "water": h = np.clip(h, 0, None)
        w2 = np.asarray(Image.fromarray((wet*255).astype(np.uint8)).resize(h.shape[::-1], Image.BILINEAR))/255.
        if k == "water": level = float(np.median(h[w2 > .9])); h = np.where(w2 > .5, np.minimum(h, level), h)
        else: h = h*(1-w2)
    n = 2048 if k != "water" else 1536
    im = Image.fromarray((rgb*255).astype(np.uint8)).resize((n, n), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 90 if k != "india" else 60, 0)); im.save(f"{O}/{k}.jpg", quality=84, progressive=True)
    Image.fromarray(blur((wet*255).astype(np.uint8), .8)).resize((768, 768), Image.BILINEAR).save(f"{O}/{k}_wet.png")
    hs = Image.fromarray(h.astype(np.float32)).resize((512, 512), Image.BICUBIC)
    meta[k] = dict(bb=[round(float(x), 5) for x in bb], h=save_height(np.asarray(hs), f"{O}/{k}_h.png"))
    if k == "water": meta[k]["level"] = round(level, 1)

for k, floor, cap in (("tokyo", 9, 8000), ("paris", 9, 8000), ("miami", 6, 7000)):
    b, R = pickle.load(open(f"{W}/b_{k}.pkl", "rb")); cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2; kx, ky = 111320*np.cos(np.radians(cy)), 110950; out = []
    for r in R:
        h = r["height"] or (r["num_floors"] or 0)*3.4
        if h < floor or r["is_underground"]: continue
        g = wkb.loads(r["geometry"])
        for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
            q = Polygon([((x-cx)*kx, (y-cy)*ky) for x, y in p.exterior.coords]).simplify(2.5)
            if q.geom_type != "Polygon" or q.area < 90: continue
            pts = [(round(x), round(y)) for x, y in q.exterior.coords[:-1]]
            if not q.exterior.is_ccw: pts = pts[::-1]
            if len(pts) > 2: out.append((q.area**.5*h, [round(h)]+[c for t in pts for c in t]))
    out.sort(key=lambda t: -t[0]); out = [o for _, o in out[:cap]]
    json.dump(out, open(f"{O}/{k}_b.json", "w"), separators=(",", ":")); meta[k]["buildings"] = len(out); print(k, len(out))
json.dump(meta, open(f"{O}/places.json", "w"), indent=1); print(meta)

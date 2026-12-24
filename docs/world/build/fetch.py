"""Download the satellite pictures and terrain for the five places. fetch.py WORKDIR   (needs rasterio, numpy, pillow; about a minute)
Pictures: ESA WorldCover 2021 Sentinel-2 composite, 10 m. Terrain: the open Terrarium tiles on AWS."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from imagery import *
W = sys.argv[1]
PLACES = dict(water=(54.505, -2.805, 13), tokyo=(35.652, 139.765, 9), paris=(48.8915, 2.2385, 8), miami=(25.775, -80.185, 9))
for k, (la, lo, km) in PLACES.items():
    dy = km/2/110.95; dx = km/2/(111.32*math.cos(math.radians(la))); bb = (lo-dx, la-dy, lo+dx, la+dy); N = 1536
    np.savez_compressed(f"{W}/{k}.npz", a=mosaic(bb, (N/(2*dx), N/(2*dy)), 4), h=dem(bb, 14 if k == "water" else 13)(384, 384), bb=bb)
bb = (66.5, 5.5, 98.5, 37.5)
np.savez_compressed(f"{W}/india.npz", a=mosaic(bb, (96, 96), 32), h=dem(bb, 6)(1024, 1024), bb=bb)

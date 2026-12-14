#!/usr/bin/env python3
"""Prefetch Sentinel-2 cloudless 2016 (EOX, CC BY 4.0) tiles for a Sat spec's camera path.
usage: python3 tools/sat_tiles.py specs/sat-<slug>.json"""
import sys, json, math, os, concurrent.futures as cf, urllib.request
spec = json.load(open(sys.argv[1])); W, H, FPS = 1080, 1920, 30
out = "public/" + spec.get("tiles", "sat/tiles"); maxL = spec.get("maxLevel", 13)
def clamp(x, a=0, b=1): return max(a, min(b, x))
def eio(x): return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def wx(lon): return (lon + 180) / 360
def wy(lat):
    s = math.sin(math.radians(lat)); return 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)
def cam(t):
    cs = spec["cams"]; x, y, z = wx(cs[0]["c"][0]), wy(cs[0]["c"][1]), cs[0]["z"]
    for k in cs[1:]:
        if t < k["t"]: break
        p = eio(clamp((t - k["t"]) / k.get("d", 1.4)))
        x += (wx(k["c"][0]) - x) * p; y += (wy(k["c"][1]) - y) * p; z += (k["z"] - z) * p
    return x, y, z
need = set(); dur = spec["voiceEnd"] + spec.get("endCard", 1.5)
for f in range(int(dur * FPS) + 1):
    x, y, z = cam(f / FPS); L = int(clamp(round(z), 2, maxL)); s = 2 ** (z - L); n = 2 ** L
    px, py = x * n * 256, y * n * 256; hw, hh = W / 2 / s + 256, H / 2 / s + 256
    for tx in range(int((px - hw) // 256), int((px + hw) // 256) + 1):
        for ty in range(max(0, int((py - hh) // 256)), min(n - 1, int((py + hh) // 256)) + 1):
            need.add((L, tx % n, ty))
print(len(need), "tiles")
def get(t):
    L, x, y = t; p = f"{out}/{L}/{x}/{y}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 0: return 0
    os.makedirs(os.path.dirname(p), exist_ok=True)
    u = f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{L}/{y}/{x}.jpg"
    for _ in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "IndiaByBharat-reel-engine"}), timeout=30).read()
            open(p, "wb").write(d); return len(d)
        except Exception as e: err = e
    print("fail", u, err); return 0
with cf.ThreadPoolExecutor(8) as ex: tot = sum(ex.map(get, sorted(need)))
print("downloaded MB", round(tot / 1e6, 1))

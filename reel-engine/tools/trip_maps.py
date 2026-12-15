#!/usr/bin/env python3
"""Stitch EOX map tiles into static map images for the Trip composition.
usage: python3 tools/trip_maps.py specs/<slug>.maps.json  -> public/trip/<slug>/maps/*.jpg + maps.out.json
Layers: osm_3857 (street) / terrain-light_3857. Credit: Data © OpenStreetMap contributors, Rendering © EOX (CC BY 4.0)."""
import sys, json, math, os, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
spec = json.load(open(sys.argv[1])); out = spec["out"]; os.makedirs(out, exist_ok=True)
cache = "public/trip/tilecache"; os.makedirs(cache, exist_ok=True)
def px(lat, lon, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def tile(layer, z, x, y):
    f = f"{cache}/{layer}_{z}_{y}_{x}.jpg"
    if not os.path.exists(f):
        url = f"https://tiles.maps.eox.at/wmts/1.0.0/{layer}/default/g/{z}/{y}/{x}.jpg"
        data = urllib.request.urlopen(url, timeout=30).read(); open(f, "wb").write(data)
    return Image.open(f).convert("RGB")
res = {}
for m in spec["maps"]:
    z, W, H = m["z"], m["w"], m["h"]; cx, cy = px(*m["center"], z)
    x0, y0 = cx - W / 2, cy - H / 2
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int((x0 + W) // 256), int((y0 + H) // 256)
    img = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    jobs = [(x, y) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with ThreadPoolExecutor(8) as ex:
        tiles = list(ex.map(lambda p: tile(m["layer"], z, *p), jobs))
    for (x, y), t in zip(jobs, tiles): img.paste(t, ((x - tx0) * 256, (y - ty0) * 256))
    ox, oy = x0 - tx0 * 256, y0 - ty0 * 256
    img = img.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
    sc = m.get("scale", 1)
    if sc != 1: img = img.resize((W * sc, H * sc), Image.LANCZOS)
    img.save(f"{out}/{m['id']}.jpg", quality=90)
    pts = {k: [round((px(*v, z)[0] - x0) * sc, 1), round((px(*v, z)[1] - y0) * sc, 1)] for k, v in m.get("pts", {}).items()}
    res[m["id"]] = {"w": W * sc, "h": H * sc, "pts": pts}
    print(m["id"], len(jobs), "tiles", pts)
json.dump(res, open(f"{out}/maps.out.json", "w"), indent=1)

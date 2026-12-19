"""Build simplified SVG path data for the RI native-plant source map.

Reads the Census 2010 1:500k county file, keeps counties that touch the map
window, clips + simplifies them, and projects to an SVG viewBox using a local
equirectangular projection (fine at this scale).
"""
import json, math, sys
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union

SRC = sys.argv[1]  # Census 2010 1:500k counties GeoJSON (gz_2010_us_050_00_500k.json)
OUT = sys.argv[2] if len(sys.argv) > 2 else __file__.rsplit("/", 1)[0] + "/map.json"

LON_MIN, LON_MAX = -71.93, -70.88
LAT_MIN, LAT_MAX = 41.12, 42.04
LAT0 = (LAT_MIN + LAT_MAX) / 2
COS0 = math.cos(math.radians(LAT0))
H = 1000.0
K = H / (LAT_MAX - LAT_MIN)
W = (LON_MAX - LON_MIN) * COS0 * K

def proj(lon, lat):
    return ((lon - LON_MIN) * COS0 * K, (LAT_MAX - lat) * K)

with open(SRC, encoding="latin-1") as f:
    gj = json.load(f)

win = box(LON_MIN - 0.02, LAT_MIN - 0.02, LON_MAX + 0.02, LAT_MAX + 0.02)
TOL = 0.0012

ri, ctx = [], {}
for ft in gj["features"]:
    p = ft["properties"]
    st = p["STATE"]
    if st not in ("44", "25", "09", "36"):
        continue
    g = shape(ft["geometry"])
    if not g.intersects(win):
        continue
    g = g.intersection(win)
    if g.is_empty:
        continue
    g = g.simplify(TOL, preserve_topology=True)
    if st == "44":
        ri.append((p["COUNTY"], p["NAME"], g))
    else:
        ctx.setdefault(st, []).append(g)

def path_d(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    out = []
    for pg in polys:
        if pg.geom_type != "Polygon" or pg.area < 1e-6:
            continue
        for ring in [pg.exterior] + list(pg.interiors):
            pts = [proj(x, y) for x, y in ring.coords]
            if len(pts) < 4:
                continue
            s = "M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts[:-1]) + "Z"
            out.append(s)
    return "".join(out)

res = {"w": round(W, 1), "h": H, "lonMin": LON_MIN, "latMax": LAT_MAX, "cos0": COS0, "k": K,
       "ri": [], "ctx": []}
for fips, name, g in sorted(ri):
    c = g.representative_point()
    res["ri"].append({"fips": "44" + fips, "name": name, "d": path_d(g),
                      "lx": round(proj(c.x, c.y)[0], 1), "ly": round(proj(c.x, c.y)[1], 1)})
names = {"25": "Massachusetts", "09": "Connecticut", "36": "New York"}
for st, gs in ctx.items():
    # buffer out/in to close sliver gaps between adjacent counties
    u = unary_union([g.buffer(0.0008) for g in gs]).buffer(-0.0008).simplify(TOL, preserve_topology=True)
    res["ctx"].append({"state": names[st], "d": path_d(u)})

with open(OUT, "w") as f:
    json.dump(res, f)
tot = sum(len(r["d"]) for r in res["ri"]) + sum(len(r["d"]) for r in res["ctx"])
print("W", round(W, 1), "H", H, "RI counties", [r["name"] for r in res["ri"]],
      "ctx", [c["state"] for c in res["ctx"]], "path chars", tot)

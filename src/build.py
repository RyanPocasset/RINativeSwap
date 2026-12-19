"""Assemble index.html from template.html + data.json + map.json.
Usage: python3 src/build.py [out=index.html]"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "index.html"

tpl = open(HERE / "template.html", encoding="utf-8").read()
D = json.load(open(HERE / "data.json", encoding="utf-8"))
m = json.load(open(HERE / "map.json"))


def lic_url(lic):
    """Licence deed for a Wikimedia Commons licence label ('' for public domain)."""
    if lic == "CC0":
        return "https://creativecommons.org/publicdomain/zero/1.0/"
    if lic == "Public domain":
        return ""
    mm = re.fullmatch(r"CC (BY|BY-SA) ([\d.]+)( US)?", lic)
    assert mm, lic
    return f"https://creativecommons.org/licenses/{mm[1].lower()}/{mm[2]}{'/us' if mm[3] else ''}/"


# photos.tsv: id, Commons file, licence, photographer. Images live in img/<id>.jpg (3:2) and img/t/<id>.jpg (square).
ph = {}
for line in open(HERE / "photos.tsv", encoding="utf-8"):
    if not line.strip() or line.startswith("#"):
        continue
    sid, fn, lic, art = line.rstrip("\n").split("\t")
    ph[sid] = [fn, art, lic, lic_url(lic)]
ids = [x["id"] for x in D["inv"]] + [x["id"] for x in D["nat"]]
assert set(ids) == set(ph), sorted(set(ids) ^ set(ph))
for sid in ids:
    for p in (HERE.parent / "img" / f"{sid}.jpg", HERE.parent / "img" / "t" / f"{sid}.jpg"):
        assert p.exists(), p
D["ph"] = ph
data = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
# PPLT-AGIKS emblem (header) and the plain two-triangle mark (footer)
EMBLEM = open(HERE / "agiks-emblem.svg", encoding="utf-8").read().strip()
MARK = ('<svg class="emb" viewBox="0 0 400 560" width="30" height="42" aria-hidden="true" focusable="false">'
        '<path d="M24 30h352L200 280z" fill="#16283A"/><path d="M24 530h352L200 280z" fill="#2A5443"/></svg>')

def xy(lat, lon):
    return ((lon - m["lonMin"]) * m["cos0"] * m["k"], (m["latMax"] - lat) * m["k"])

parts = []
for c in m["ctx"]:
    parts.append(f'<path class="ctx" d="{c["d"]}"/>')
for r in m["ri"]:
    parts.append(f'<path class="co" d="{r["d"]}"/>')
labels = [
    ("Massachusetts", 41.985, -71.16, "middle", 0),
    ("Connecticut", 41.62, -71.885, "middle", -90),
    ("Block Island", 41.225, -71.505, "start", 0),
    ("Atlantic Ocean", 41.235, -71.13, "middle", 0),
]
for t, lat, lon, anc, rot in labels:
    x, y = xy(lat, lon)
    if rot:
        parts.append(f'<text class="ml" text-anchor="{anc}" transform="translate({x:.0f} {y:.0f}) rotate({rot})">{t}</text>')
    else:
        parts.append(f'<text class="ml" text-anchor="{anc}" x="{x:.0f}" y="{y:.0f}">{t}</text>')
svg = "\n".join("          " + p for p in parts)

mp = json.dumps({"lonMin": m["lonMin"], "latMax": m["latMax"], "cos0": round(m["cos0"], 6), "k": round(m["k"], 4)})
out = (tpl.replace("__EMBLEM__", EMBLEM).replace("__MARK__", MARK)
          .replace("__DATA__", data).replace("__MAP__", mp).replace("__MAPSVG__", svg)
          .replace("__W__", str(m["w"])).replace("__H__", str(int(m["h"]))))
assert "__" not in out.replace("__proto__", ""), [l for l in out.splitlines() if "__" in l][:3]
open(OUT, "w", encoding="utf-8").write(out)
print("wrote", OUT, len(out.encode()), "bytes")

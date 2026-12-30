"""Split the demo's data so the opening view loads little.

Writes, next to the original files (which are left in place):
  core.json            what the opening map needs: class, period and map position of every star
  points_cols.json     the full star table, one array per column (loaded in the background)
  umap/<i>.json        map coordinates of one model layer each (loaded when that layer is chosen)
  lc/<shard>/<idx>.json  one raw light curve per star (loaded when a star is shown)
Run from the repository root:  python tools/split_data.py
"""
import json, os

FOLD = "z_sig + period-fold features (period found by Lomb\u2013Scargle)"
pts = json.load(open("points.json"))
assert all(p["idx"] == i for i, p in enumerate(pts)), "idx must equal position"
pl = json.load(open("per_layer_umap.json"))
names = pl["names"]; fi = names.index(FOLD)
classes = sorted({p["var_type"] for p in pts})
r3 = lambda v: None if v is None else round(v, 3)
core = {"n": len(pts), "layers": names, "fold": fi, "classes": classes,
        "vt": [classes.index(p["var_type"]) for p in pts],
        "period": [p.get("period") for p in pts],
        "x": [r3(c[0]) for c in pl["coords"][fi]], "y": [r3(c[1]) for c in pl["coords"][fi]]}
json.dump(core, open("core.json", "w"), separators=(",", ":"))

keys = []
for p in pts:
    for k in p:
        if k not in keys: keys.append(k)
keys.remove("idx")
json.dump({"n": len(pts), "cols": {k: [p.get(k) for p in pts] for k in keys}},
          open("points_cols.json", "w"), separators=(",", ":"))

os.makedirs("umap", exist_ok=True)
for i, c in enumerate(pl["coords"]):
    json.dump({"name": names[i], "x": [r3(v[0]) for v in c], "y": [r3(v[1]) for v in c]},
              open(f"umap/{i}.json", "w"), separators=(",", ":"))

mf = json.load(open("manifest.json")); n = 0
for s in range(mf["raw_n_shards"]):
    d = json.load(open(f"{mf['raw_lightcurves_dir']}shard_{s:04d}.json"))
    os.makedirs(f"lc/{s:02d}", exist_ok=True)
    for k, v in d.items():
        if k == "t_ref": continue
        json.dump({"t_ref": d.get("t_ref"), k: v}, open(f"lc/{s:02d}/{k}.json", "w"), separators=(",", ":")); n += 1
print("stars", len(pts), "layers", len(names), "light curves", n)

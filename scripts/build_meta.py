#!/usr/bin/env python3
"""Derive the aggregate files and the JSON release from data/bearings.csv."""
import csv, json, os, collections

D = "data"
rows = list(csv.DictReader(open(os.path.join(D, "bearings.csv"), encoding="utf-8")))
vs = collections.defaultdict(list)
for v in csv.DictReader(open(os.path.join(D, "variants.csv"), encoding="utf-8")):
    base = v["variant"]
    suffix = v["suffix"]
    model = base[: len(base) - len(suffix)].rstrip("-")
    vs[model].append({"variant": v["variant"], "suffix": suffix,
                      "group": v["suffix_group"], "build": v["build"]})

# categories.csv
agg = collections.OrderedDict()
for r in rows:
    c = agg.setdefault(r["category"], dict(name=r["category_name"], models=0,
                                           series=set(), dmin=1e9, dmax=0, Dmax=0))
    c["models"] += 1
    c["series"].add(r["series"])
    c["dmin"] = min(c["dmin"], float(r["d_mm"]))
    c["dmax"] = max(c["dmax"], float(r["d_mm"]))
    c["Dmax"] = max(c["Dmax"], float(r["D_mm"]))

def fmt(x):
    return ("%g" % x)

with open(os.path.join(D, "categories.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["category", "category_name", "model_count", "series_count",
                "bore_min_mm", "bore_max_mm", "od_max_mm", "url"])
    for slug, c in sorted(agg.items(), key=lambda x: -x[1]["models"]):
        w.writerow([slug, c["name"], c["models"], len(c["series"]),
                    fmt(c["dmin"]), fmt(c["dmax"]), fmt(c["Dmax"]),
                    "https://rodaxbearings.com/products/%s/" % slug])

# bearings.json
out = []
for r in rows:
    o = {
        "model": r["model"],
        "category": r["category"],
        "series": r["series"],
        "design": r["design"],
        "dimensions": {
            "d_mm": float(r["d_mm"]),
            "D_mm": float(r["D_mm"]),
            "width_mm": float(r["B_mm"]),
            "width_symbol": r["width_symbol"],
        },
        "inch": r["inch"] == "yes",
        "variants": vs.get(r["model"], []),
        "source_url": r["url"],
    }
    out.append(o)

with open(os.path.join(D, "bearings.json"), "w", encoding="utf-8") as f:
    json.dump({
        "name": "RODAX bearings catalogue dimensions",
        "publisher": "Jinan Ruidake Bearing Co., Ltd.",
        "homepage": "https://rodaxbearings.com/",
        "generated": "2026-12",
        "count": len(out),
        "records": out,
    }, f, ensure_ascii=False, indent=1)

print("categories.csv:", len(agg), "categories")
print("bearings.json :", len(out), "records")

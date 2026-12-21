#!/usr/bin/env python3
"""
RODAX bearings dataset builder.

Reads the published product pages of rodaxbearings.com and emits:
  data/bearings.csv        one row per catalogue number, ISO 15 / ISO 355 boundary dimensions
  data/variants.csv        one row per orderable suffix variant
  data/units_and_special.csv  housed units, sleeves and other non-standard geometry

Only public catalogue geometry is extracted. No price, cost, customer or
supplier data is read or written by this script.
"""
import os, re, csv, json, sys, html

SITE = sys.argv[1] if len(sys.argv) > 1 else "rodax-mp/_site"
OUT  = sys.argv[2] if len(sys.argv) > 2 else "data"

BASE = "https://rodaxbearings.com"

CATEGORY_NAME = {
    "deep-groove-ball-bearings": "Deep groove ball bearings",
    "angular-contact-ball-bearings": "Angular contact ball bearings",
    "self-aligning-ball-bearings": "Self-aligning ball bearings",
    "cylindrical-roller-bearings": "Cylindrical roller bearings",
    "tapered-roller-bearings": "Tapered roller bearings",
    "spherical-roller-bearings": "Spherical roller bearings",
    "thrust-bearings": "Thrust bearings",
    "needle-roller-bearings": "Needle roller bearings",
    "pillow-block-bearing-units": "Pillow block and housed bearing units",
    "wheel-hub-bearings": "Wheel hub bearings",
    "slewing-ring-bearings": "Slewing ring bearings",
    "thin-section-ball-bearings": "Thin section ball bearings",
}

def text(s):
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()

def num(s):
    if s is None:
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", str(s).replace(",", ""))
    return float(m.group(0)) if m else None

def parse(path):
    s = open(path, encoding="utf-8", errors="ignore").read()
    prod = None
    for b in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', s, re.S):
        try:
            j = json.loads(b.strip())
        except Exception:
            continue
        for o in (j if isinstance(j, list) else [j]):
            if isinstance(o, dict) and o.get("@type") == "Product":
                prod = o
    dims, order = {}, []
    if prod:
        for ap in prod.get("additionalProperty") or []:
            k = ap.get("name", "")
            dims[k] = ap.get("value")
            order.append(k)
    # always read the specification table too: it carries rows (Design, Cage,
    # Bore type and so on) that the JSON-LD block does not repeat.
    for m in re.finditer(r'<table[^>]*class="([^"]*)"[^>]*>(.*?)</table>', s, re.S):
        if "spec" not in m.group(1) or " var" in m.group(1) or m.group(1).endswith("var"):
            continue
        for tr in re.findall(r"<tr>(.*?)</tr>", m.group(2), re.S):
            cs = [text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            if len(cs) == 2 and cs[0] and cs[0] not in dims:
                dims[cs[0]] = cs[1]
                order.append(cs[0])
    # ordering variants table
    variants = []
    for m in re.finditer(r'<table[^>]*class="[^"]*spec[^"]*[^"]*var[^"]*"[^>]*>(.*?)</table>', s, re.S):
        for tr in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S):
            cs = [text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
            if len(cs) >= 2 and cs[0] and cs[0] != "Number":
                variants.append((cs[0], cs[1]))
    title = re.search(r"<title>(.*?)</title>", s, re.S)
    return dict(product=prod, dims=dims, order=order, variants=variants,
                title=html.unescape(title.group(1)) if title else "",
                moved="This page has moved" in s)

def pick(dims, *names):
    for n in names:
        if n in dims:
            return dims[n]
    return None

rows, vrows, urows = [], [], []
seen = set()
PRODROOT = os.path.join(SITE, "products")
for root, dirs, files in os.walk(PRODROOT):
    if "index.html" not in files:
        continue
    rel = os.path.relpath(root, PRODROOT)
    if rel in (".", ""):
        continue
    parts = [p for p in rel.split(os.sep) if p not in ("", ".", "index.html")]
    if not parts:
        continue
    cat = parts[0]
    if cat not in CATEGORY_NAME:
        continue
    p = os.path.join(root, "index.html")
    d = parse(p)
    if d["moved"]:
        continue
    model = parts[-1]
    if "/" in root:
        pass
    series = parts[-2] if len(parts) >= 3 else ""
    prod = d["product"]
    sku = (prod or {}).get("sku") or model
    if sku in seen:
        continue
    seen.add(sku)
    url = BASE + "/products/" + "/".join(parts) + "/"
    dims = d["dims"]
    bore = num(pick(dims, "Bore diameter d", "Shaft diameter d", "Bearing bore d1"))
    outd = num(pick(dims, "Outside diameter D"))
    wkey = None
    for k in ("Width", "Width B", "B", "Total width T", "Height", "Cone width B"):
        if k in dims:
            wkey = k
            break
    wid = num(dims.get(wkey)) if wkey else None
    sym = {"Width": "B", "Width B": "B", "B": "B", "Total width T": "T",
           "Height": "H", "Cone width B": "B"}.get(wkey or "", "")
    for name, desc in d["variants"]:
        if not name.startswith(sku):
            # a variant listed under a different base number is not a suffix of
            # this one; keep it out of variants.csv rather than guess
            continue
        suffix = name[len(sku):].lstrip("-").strip()
        vrows.append([name, suffix, desc, url])
    design = dims.get("Design", "")
    base = dict(category=cat, category_name=CATEGORY_NAME[cat], series=series,
                model=sku, d=bore, D=outd, B=wid, sym=sym, design=design,
                inch=("inch" in series.lower() or "/" in sku),
                variants=0, url=url)
    if bore and outd and wid and outd > bore:
        rows.append(base)
    elif dims and (bore or outd):
        urows.append(base)

def fmt(v):
    if v is None:
        return ""
    return ("%g" % v)

def group(sfx):
    t = sfx.upper().replace(" ", "")
    if not t:
        return "standard"
    if "/" in sfx and (" / " in sfx):
        return "multi_option"
    if t in ("DB", "DF", "DT") or "DB" in t or "DF" in t or "DT" in t:
        return "arrangement"
    if t == "E":
        return "internal_design"
    if (t.startswith("P") and t[1:].isdigit()) or "P4" in t or "P2" in t or "P5" in t:
        return "precision"
    if t == "A":
        return "internal_design"
    if t.startswith("C") and t[1:].isdigit():
        return "internal_clearance"
    if t in ("AC", "B", "C", "H", "AC-C3", "B-C3", "C-C3"):
        return "contact_angle"
    if "2RS" in t or "RS" in t or "2Z" in t or t.endswith("Z"):
        return "sealing"
    if any(k in t for k in ("K30", "K", "W33", "CA", "CC", "MA", "MB", "TN9")):
        return "internal_design"
    if t.startswith("+H"):
        return "housing_sleeve"
    return "other"

valid_bases = {r["model"] for r in rows} | {r["model"] for r in urows}
vrows = sorted(set(map(tuple, vrows)))
vout = []
for v in vrows:
    variant, sfx, build, url = v
    if not sfx:
        continue
    base = variant[: len(variant) - len(sfx)].rstrip(" -").strip()
    if base not in valid_bases:
        # the base number has no published dimensions, so an orderable
        # designation for it would be unverifiable — leave it out
        continue
    vout.append([variant, sfx, group(sfx), build, url])
# variant_count mirrors variants.csv exactly
vcount = {}
for row in vout:
    b = row[0][: len(row[0]) - len(row[1])].rstrip(" -").strip()
    vcount[b] = vcount.get(b, 0) + 1
for r in rows:
    r["variants"] = vcount.get(r["model"], 0)

os.makedirs(OUT, exist_ok=True)
rows.sort(key=lambda r: (r["category"], r["series"], r["d"] or 0, r["model"]))
with open(os.path.join(OUT, "bearings.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["model", "category", "category_name", "series", "design",
                "d_mm", "D_mm", "B_mm", "width_symbol", "inch",
                "variant_count", "url"])
    for r in rows:
        w.writerow([r["model"], r["category"], r["category_name"], r["series"], r["design"],
                    fmt(r["d"]), fmt(r["D"]), fmt(r["B"]), r["sym"],
                    "yes" if r["inch"] else "no", r["variants"], r["url"]])

with open(os.path.join(OUT, "variants.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["variant", "suffix", "suffix_group", "build", "source_url"])
    for v in vout:
        w.writerow(v)

urows.sort(key=lambda r: (r["category"], r["model"]))
with open(os.path.join(OUT, "units_and_special.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["model", "category", "category_name", "series", "d_or_shaft_mm",
                "D_mm", "B_mm", "url"])
    for r in urows:
        w.writerow([r["model"], r["category"], r["category_name"], r["series"],
                    fmt(r["d"]), fmt(r["D"]), fmt(r["B"]), r["url"]])

print("bearings.csv rows      :", len(rows))
print("variants.csv rows      :", len(vout))
print("units_and_special rows :", len(urows))

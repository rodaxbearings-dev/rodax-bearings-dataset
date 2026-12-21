#!/usr/bin/env python3
"""Integrity checks for the RODAX bearings dataset.

Exit code 0 when every invariant holds, 1 otherwise. Run before every release:

    python3 scripts/validate.py
"""
import csv, json, os, sys

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
fails = []

def fail(msg):
    fails.append(msg)

def load(name):
    with open(os.path.join(D, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))

bearings = load("bearings.csv")
variants = load("variants.csv")
categories = load("categories.csv")
units = load("units_and_special.csv")
units_seen = {r["model"] for r in units}

# --- bearings.csv -----------------------------------------------------------
seen = set()
for r in bearings:
    m = r["model"]
    if m in seen:
        fail("duplicate model: %s" % m)
    seen.add(m)
    d, Dd, B = float(r["d_mm"]), float(r["D_mm"]), float(r["B_mm"])
    if not d < Dd:
        fail("%s: bore %.3f not smaller than OD %.3f" % (m, d, Dd))
    if B <= 0:
        fail("%s: non-positive width %.3f" % (m, B))
    if d <= 0:
        fail("%s: non-positive bore %.3f" % (m, d))
    if r["width_symbol"] not in ("B", "T", "H"):
        fail("%s: unexpected width symbol %r" % (m, r["width_symbol"]))
    if r["inch"] not in ("yes", "no"):
        fail("%s: inch flag is %r" % (m, r["inch"]))
    if not r["url"].startswith("https://rodaxbearings.com/products/"):
        fail("%s: unexpected url %s" % (m, r["url"]))
    # plausibility: width should not exceed OD for any standard bearing
    if B > Dd:
        fail("%s: width %.3f larger than OD %.3f" % (m, B, Dd))

# --- variants.csv -----------------------------------------------------------
groups = {"sealing", "internal_clearance", "internal_design", "arrangement",
          "contact_angle", "precision", "housing_sleeve", "multi_option", "other"}
vseen = set()
for r in variants:
    v, sfx = r["variant"], r["suffix"]
    if v in vseen:
        fail("duplicate variant: %s" % v)
    vseen.add(v)
    if not sfx or not v.endswith(sfx):
        fail("%s: suffix %r does not terminate the variant name" % (v, sfx))
        continue
    base = v[: len(v) - len(sfx)].rstrip(" -").strip()
    if base not in seen and base not in units_seen:
        fail("%s: base number %s not present in bearings.csv or units_and_special.csv"
             % (v, base))
    if r["suffix_group"] not in groups:
        fail("%s: unknown suffix_group %r" % (v, r["suffix_group"]))
    if not r["build"]:
        fail("%s: empty build description" % v)

# variant_count must agree with variants.csv
counted = {}
for r in variants:
    base = r["variant"][: len(r["variant"]) - len(r["suffix"])].rstrip(" -").strip()
    counted[base] = counted.get(base, 0) + 1
for r in bearings:
    n = int(r["variant_count"])
    if n != counted.get(r["model"], 0):
        fail("%s: variant_count %d but %d rows in variants.csv"
             % (r["model"], n, counted.get(r["model"], 0)))

# --- categories.csv ---------------------------------------------------------
by_cat = {}
for r in bearings:
    by_cat[r["category"]] = by_cat.get(r["category"], 0) + 1
for r in categories:
    if int(r["model_count"]) != by_cat.get(r["category"], 0):
        fail("%s: model_count %s but %d rows in bearings.csv"
             % (r["category"], r["model_count"], by_cat.get(r["category"], 0)))
for cat in by_cat:
    if cat not in {r["category"] for r in categories}:
        fail("category %s missing from categories.csv" % cat)

# --- units_and_special.csv --------------------------------------------------
for r in units:
    if not r["model"] or not r["url"]:
        fail("unit row incomplete: %r" % (r,))

# --- bearings.json ----------------------------------------------------------
with open(os.path.join(D, "bearings.json"), encoding="utf-8") as f:
    js = json.load(f)
if js["count"] != len(bearings):
    fail("bearings.json count %d vs %d csv rows" % (js["count"], len(bearings)))
if {r["model"] for r in js["records"]} != seen:
    fail("bearings.json model set differs from bearings.csv")

# --- report -----------------------------------------------------------------
print("bearings      : %d" % len(bearings))
print("variants      : %d" % len(variants))
print("categories    : %d" % len(categories))
print("units/special : %d" % len(units))
if fails:
    print("\nFAILED (%d)" % len(fails))
    for f in fails[:40]:
        print("  -", f)
    sys.exit(1)
print("\nall checks passed")

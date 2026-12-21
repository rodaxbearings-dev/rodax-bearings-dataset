# RODAX Bearings Catalogue Dimensions

Boundary dimensions and ordering variants for 1,606 rolling bearing catalogue numbers, plus 152 housed units and adapter sleeves. Published as a plain CSV/JSON dataset so that engineers, buyers and software tools can look up a bearing without opening a catalogue PDF.

Maintained by [Jinan Ruidake Bearing Co., Ltd.](https://rodaxbearings.com/) — a bearing supplier and rebuilder based in Jinan, Shandong, China, serving maintenance and MRO buyers in 26 countries.

**This dataset contains geometry only. It deliberately contains no prices, costs, customer data or supplier information.**

---

## What is in here

| File | Rows | What it holds |
|---|---:|---|
| `data/bearings.csv` | 1,606 | One row per catalogue number: bore, outside diameter, width, series, design type |
| `data/variants.csv` | 5,048 | Every orderable suffix variant of those numbers, with its meaning in plain English |
| `data/categories.csv` | 8 | Per-family summary: model count, bore range, largest outside diameter |
| `data/units_and_special.csv` | 152 | Housed units, adapter sleeves and other parts whose geometry is not a simple d/D/B triple |
| `data/bearings.json` | 1,606 | The same data as `bearings.csv`, with suffixes nested, for programmatic use |

Coverage by family:

| Family | Numbers | Bore range | Max OD |
|---|---:|---|---:|
| Cylindrical roller bearings | 372 | 20–1,270 mm | 1,600 mm |
| Tapered roller bearings | 356 | 15.875–300 mm | 500 mm |
| Thrust bearings | 312 | 12–480 mm | 650 mm |
| Deep groove ball bearings | 217 | 3–400 mm | 600 mm |
| Spherical roller bearings | 146 | 20–560 mm | 920 mm |
| Self-aligning ball bearings | 88 | 12–140 mm | 250 mm |
| Angular contact ball bearings | 74 | 10–140 mm | 300 mm |
| Wheel hub bearings | 41 | 20–49 mm | 88 mm |

---

## Quick start

```python
import pandas as pd

b = pd.read_csv("data/bearings.csv")
v = pd.read_csv("data/variants.csv")

# what is a 6205, and what can I order?
print(b[b.model == "6205"][["model", "d_mm", "D_mm", "B_mm", "design"]])
print(v[v.variant.str.startswith("6205-")][["variant", "build"]])

# every sealed deep groove ball bearing with a 25 mm bore
dgb = b[(b.category == "deep-groove-ball-bearings") & (b.d_mm == 25)]
print(dgb[["model", "D_mm", "B_mm"]])
```

```bash
# straight from GitHub, no download
curl -s https://raw.githubusercontent.com/rodaxbearings-dev/rodax-bearings-dataset/main/data/bearings.csv | head
```

JSON records carry the same fields plus a nested `variants` array:

```json
{
  "model": "22205",
  "category": "spherical-roller-bearings",
  "series": "22200",
  "design": "Double-row spherical roller bearing, self-aligning",
  "dimensions": { "d_mm": 25, "D_mm": 52, "width_mm": 18, "width_symbol": "B" },
  "inch": false,
  "variants": [
    { "variant": "22205-K", "suffix": "K", "group": "internal_design",
      "build": "tapered bore, taper 1:12" }
  ],
  "source_url": "https://rodaxbearings.com/products/spherical-roller-bearings/22200/22205/"
}
```

---

## Column reference

`data/bearings.csv`

| Column | Meaning |
|---|---|
| `model` | Catalogue number as ordered, without suffix |
| `category` | Family slug, matches the product tree on the website |
| `category_name` | Human-readable family name |
| `series` | Dimensional series, e.g. `6200`, `30200`, `22200`, `series-2` |
| `design` | Structural description, e.g. `Single-row tapered roller bearing` |
| `d_mm` | Bore diameter *d* |
| `D_mm` | Outside diameter *D* |
| `B_mm` | Width. For thrust bearings this is the height *H*; see `width_symbol` |
| `width_symbol` | Which symbol `B_mm` stands for: `B`, `T` (total width) or `H` (height) |
| `inch` | `yes` for inch-series numbers, whose metric values are exact conversions |
| `variant_count` | How many orderable suffixes exist for this number |
| `url` | Product page on rodaxbearings.com |

`data/variants.csv`

| Column | Meaning |
|---|---|
| `variant` | Full orderable designation, e.g. `6205-2RS/C3` |
| `suffix` | The part after the base number, e.g. `2RS/C3` |
| `suffix_group` | `sealing`, `internal_clearance`, `internal_design`, `arrangement`, `contact_angle`, `precision`, `housing_sleeve`, `multi_option`, `other` |
| `build` | Plain-English description of what that suffix changes |
| `source_url` | Page the variant is listed on |

Full field notes and the suffix taxonomy live in [`docs/schema.md`](docs/schema.md) and [`docs/suffix-guide.md`](docs/suffix-guide.md).

---

## How far to trust these numbers

Boundary dimensions follow ISO 15 for radial bearings, ISO 104 for thrust bearings and ISO 355 for tapered roller bearings. The values were transcribed from published catalogue pages and checked for internal consistency — every row has `d < D`, `B > 0` and a unique model number.

They have **not** been independently re-measured on a CMM, and this dataset carries no rating data. Load ratings, limiting speeds, fatigue load limits and mass are confirmed per order on the drawing that accompanies the quotation. Where a drawing and this table disagree, the drawing governs.

Inch-series values are exact metric conversions of the inch dimensions and are shown to three decimal places where the source does.

Corrections are welcome — open an issue with the model number and the source you are comparing against.

---

## Licence

- **Data** (`data/`): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — use it commercially, just credit *RODAX Bearings, Jinan Ruidake Bearing Co., Ltd.* and link back to https://rodaxbearings.com/.
- **Scripts** (`scripts/`): MIT.

Attribution example:

> Bearing dimensions from the RODAX bearings catalogue dataset, Jinan Ruidake Bearing Co., Ltd., https://github.com/rodaxbearings-dev/rodax-bearings-dataset (CC BY 4.0).

---

## Citation

A `CITATION.cff` is included, so GitHub will render a "Cite this repository" button. If you use the data in a paper or a tool, please cite it as above.

---

## About

RODAX is the export brand of Jinan Ruidake Bearing Co., Ltd. We grind, assemble and inspect in Jinan and supply replacement bearings for maintenance, repair and overhaul — tapered, spherical and cylindrical roller bearings, deep groove and angular contact ball bearings, thrust bearings, housed units and wheel hub bearings. Minimum order quantity is one piece, quotations are issued within 60 minutes during China business hours.

- Website: https://rodaxbearings.com/
- Email: sales@rodaxbearings.com
- WhatsApp / Telegram: +86 187 6615 8832

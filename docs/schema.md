# Field reference

Two tables describe bearings, one describes the parts whose geometry is not a simple d/D/B triple, and one is a family roll-up.

## data/bearings.csv

One row per catalogue number whose radial boundary dimensions are known.

| Field | Type | Notes |
|---|---|---|
| `model` | string | Catalogue number without suffix. Unique across the file. |
| `category` | string | Family slug. Matches the URL path on rodaxbearings.com. |
| `category_name` | string | Display name of the family. |
| `series` | string | Dimensional series. Numeric series like `6200`, `30200`, `22200`; named ones like `series-2`, `double-row`, `inch`. |
| `design` | string | Structural description as printed on the product page, e.g. `Single-row tapered roller bearing`. |
| `d_mm` | float | Bore diameter *d* in millimetres. For inch numbers this is the exact metric conversion. |
| `D_mm` | float | Outside diameter *D* in millimetres. |
| `B_mm` | float | Width in millimetres. Meaning depends on `width_symbol`. |
| `width_symbol` | enum | `B` width, `T` total width of a tapered assembly, `H` height of a thrust bearing. |
| `inch` | enum | `yes` / `no`. `yes` means the number originates in an inch series and the metric values are conversions. |
| `variant_count` | int | Number of rows in `variants.csv` for this model. Zero means the number is supplied in standard build only. |
| `url` | string | Canonical product page. |

## data/variants.csv

One row per orderable suffix combination.

| Field | Type | Notes |
|---|---|---|
| `variant` | string | Full designation, base number plus suffix, e.g. `6205-2RS/C3`. |
| `suffix` | string | Everything after the base number, without the leading hyphen. |
| `suffix_group` | enum | `sealing`, `internal_clearance`, `internal_design`, `arrangement`, `contact_angle`, `precision`, `housing_sleeve`, `multi_option`, `other`. See `docs/suffix-guide.md`. |
| `build` | string | What the suffix changes, in plain English, as stated on the product page. |
| `source_url` | string | Page the variant is listed on. |

`multi_option` marks a line that offers a choice rather than one build, such as `DB / DF / DT` or `P5 / P4`. Filter those out when you need a single fixed configuration.

## data/units_and_special.csv

Housed units, adapter sleeves and parts whose geometry is not a plain bore/OD/width triple — pillow block and flanged units keyed on shaft diameter and housing dimensions, sleeves keyed on shaft and bearing bore.

| Field | Type | Notes |
|---|---|---|
| `model` | string | Part number. |
| `category` | string | Always `pillow-block-bearing-units` in this release. |
| `series` | string | Housing or sleeve series. |
| `d_or_shaft_mm` | float | Shaft diameter for units and sleeves, bore diameter where that is what the part is keyed on. |
| `D_mm`, `B_mm` | float | Populated only where the part has a meaningful outside diameter and width. Empty for sleeves. |
| `url` | string | Product page. |

Housing dimensions (centre height *H*, bolt hole spacing *J*, overall length *L*) are on each product page but are not normalised into this table yet.

## data/categories.csv

| Field | Notes |
|---|---|
| `category`, `category_name` | As above. |
| `model_count` | Rows in `bearings.csv` for the family. |
| `series_count` | Distinct dimensional series. |
| `bore_min_mm`, `bore_max_mm`, `od_max_mm` | Envelope of the family. |
| `url` | Family landing page. |

## data/bearings.json

Same records as `bearings.csv`, with dimensions nested under `dimensions` and the model's variants nested under `variants`. Intended for direct consumption by a script or an assistant; the CSV pair is intended for spreadsheets.

## How the files are produced

`scripts/extract.py` reads the published product pages of rodaxbearings.com, takes the `Product` JSON-LD block where present and the specification table in all cases, and writes the four CSVs. `scripts/build_meta.py` derives `categories.csv` and `bearings.json` from them. `scripts/validate.py` re-checks the invariants listed below and exits non-zero if any fail.

Invariants enforced: `d < D`, `B > 0`, `model` unique within `bearings.csv`, every `variant` in `variants.csv` starts with a `model` that exists in `bearings.csv`.

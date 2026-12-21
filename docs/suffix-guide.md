# Bearing suffix guide

How RODAX writes bearing suffixes, and what each one changes. The same taxonomy is applied mechanically in `data/variants.csv` through the `suffix_group` column, so anything in this document can be joined back to a row.

## How a designation is built

A RODAX orderable designation is a base number followed by suffixes:

```
6205-2RS/C3
└──┘ └──┘ └┘
  |    |   └── radial internal clearance above Normal
  |    └────── two contact seals
  └─────────── base number, 25 × 52 × 15 mm
```

Three rules apply throughout the catalogue:

1. **Suffixes are separated by a hyphen.** `6205-2RS`, not `62052RS`. Two suffixes attach with a slash: `6205-2RS/C3`.
2. **A suffix does not get its own page or URL.** Every orderable build of a number is listed on that number's page.
3. **The base number alone is a valid order** — standard build, cylindrical bore, Normal clearance, open or sealed as the family default.

Combinations not listed — matched triplets, insulated versions, special clearance outside C2–C4 — are quoted on request rather than stocked as a catalogue item.

---

## 1. Sealing and shielding — `suffix_group: sealing`

Applies to deep groove ball, self-aligning ball and some angular contact and insert bearings.

| Suffix | Meaning |
|---|---|
| `Z` | One shield, non-contact, on one side; the other side open |
| `2Z` | Two shields, non-contact |
| `RS` | One contact seal |
| `2RS` | Two contact seals |
| `2RS/C3` | Two contact seals, radial internal clearance above Normal |
| `2Z/C3` | Two shields, radial internal clearance above Normal |

Which one to use: `2Z` suits high speed and low contamination where drag matters; `2RS` seals out water and fine dust at some cost in speed and friction. Tapered roller bearings in this catalogue are open only — the range has no sealed variant.

## 2. Internal clearance — `suffix_group: internal_clearance`

| Suffix | Meaning |
|---|---|
| `C3` | Radial (or axial, on tapered and thrust) internal clearance above Normal |
| `C4` | Clearance above C3 |

C3 is the usual choice where the bearing runs hot — the housing expands and eats clearance — or where the fit is heavy. On tapered and thrust bearings the clearance is set on assembly, so `C3` and `C4` are measured after mounting rather than supplied pre-set.

## 3. Internal design and cage — `suffix_group: internal_design`

Spherical and cylindrical roller bearings mostly.

| Suffix | Meaning |
|---|---|
| `K` | Tapered bore, taper 1:12, mounts on an adapter sleeve without a location shoulder |
| `K30` | Tapered bore, taper 1:30 |
| `W33` | Annular groove and three lubrication holes in the outer ring |
| `E` | Optimised internal design with higher load rating — not a cage code |
| `CA` | Integral brass cage, inner-ring centred |
| `CC` | Two-piece pressed-steel cage, inner-ring centred |
| `CC/W33` | Pressed-steel cage plus annular groove and three lubrication holes |
| `MA` | Machined brass cage, outer-ring centred |
| `MB` | Machined brass cage, inner-ring centred |

Cage suffixes matter where vibration or shock loading is present: brass cages tolerate higher temperatures and misalignment than pressed steel, at higher cost.

## 4. Matched arrangement — `suffix_group: arrangement`

Angular contact and tapered roller bearings.

| Suffix | Meaning |
|---|---|
| `DB` | Two bearings back-to-back — load lines converge outside the bearing pair; the stiffest choice against bending moment |
| `DF` | Two bearings face-to-face — load lines converge inside the pair; tolerates more misalignment |
| `DT` | Two bearings in tandem — doubles the axial load capacity in one direction |

The catalogue also lists `DB / DF / DT` as a single line on some numbers, which means the pair can be supplied in any of the three arrangements to order, clearance or preload set on assembly.

## 5. Contact angle — `suffix_group: contact_angle`

Angular contact ball bearings.

| Suffix | Meaning |
|---|---|
| `C` | 15° contact angle — highest speed, lowest axial capacity |
| `AC` | 25° contact angle |
| `B` | 40° contact angle — highest axial capacity of the three |
| `H` | 18° contact angle, ceramic balls, P4 |

Suffixes stack: `7200AC-C3` is a 25° bearing with clearance above Normal.

## 6. Tolerance and precision — `suffix_group: precision`

| Suffix | Meaning |
|---|---|
| `P5` | Tolerance class P5, higher running accuracy |
| `P5 / P4` | Listed as one line where either class can be supplied to order |

Families also accept `P6` and `P5` as special order even where no suffix line is shown — see the tolerance row on each product page.

## 7. Housed units and adapter sleeves — `suffix_group: housing_sleeve`

| Suffix | Meaning |
|---|---|
| `+H2305`, `+H2306`, … | Cast iron housing with a UK-series tapered-bore insert mounted on the matching H adapter sleeve |

The sleeve number follows the shaft size, not the bearing bore. `UK205+H205` is a UK205 tapered-bore insert — 25 mm bearing bore — on an H205 sleeve, which fits a 20 mm shaft. A cylindrical-bore insert such as UCP205 mounts directly on a 25 mm shaft and needs no sleeve.

---

## What is deliberately absent

- **No brand-equivalence claims.** A RODAX `6205` is dimensionally interchangeable with any ISO 15 `6205`, but this dataset does not assert that it equals a specific competitor's part number, tolerance or internal design.
- **No ratings.** Dynamic and static load ratings, limiting speed and mass are per-order values confirmed on the drawing.
- **No price.** Nothing in this repository carries a price, a cost or a lead time.

# Point smoke and heat detectors

Use these layers for engineering review. Include devices on an occupant plan only when its approved scope calls for them. SD (smoke) and HD (heat) are project markers. Match the approved legend and identify them in the key.

For Türkiye check [Article 75 and Annex 7](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=39) for applicability and the applicable TS EN 54-14 edition for placement. Record the building use, height, area, detection strategy, exceptions, approved design and manufacturer limits. ISO 23601 governs plan presentation and supplies no detector spacing here. Never substitute heat automatically when smoke detection is unsuitable. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).

## Survey and prepare

1. Require a dimensioned source. Check scale against independent dimensions. Convert DWG to dimensioned DXF or PDF and recheck. Run the scanner separately for each type. Use a cropped legend symbol or exact block name when needed.
2. Reconcile each candidate with the ceiling plan, legend and site inventory. Exclude keys, duplicates and ambiguous text. Verify multisensors once and avoid double credit. Transform hits to sheet millimetres. Record evidence for each ID. Put installed units in confirmed and only verified usable units in credited.
3. Check ceiling height, slope, beams, voids, partitions, air movement, dust, steam, normal temperature and hazard. Generate eligible sites only on verified clear ceiling areas using approved offsets from walls, obstructions, lights and ventilation. Check test access, spacing and compatibility across all candidate combinations. Record each decision.
4. For missing design data use mode inventory, eligible [], and omit zones, device_zone and verification flags. Keep unknown areas pending. For complex geometry request specialist review.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1 --kind smoke
uv run --with opencv-python-headless python scripts/find_call_points.py floor.png --kind heat --template legend-HD.png
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind heat --block HD_01
python scripts/equipment.py models.json base.svg results
```

## Model and output

Follow the [equipment workflow](equipment.md) for the clean SVG and a new results folder. Use one JSON array with one model per kind per sheet, same drawing, language, floor and scale. Keep draft and AI notice groups. Coordinates start at top left. box_mm is x, y, width, height. grid counts columns and rows. For heat change both kind and type and independently verify all inputs. Use a single approved product and uniform limits per section.

Synthetic test only. Replace every value before project use. The test proposes C and reduces unresolved area from 16 to 0 m².

```json
[{
  "kind":"smoke","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","scale_denominator":100,
  "nodes":{"A":[60,90],"C":[100,90]},"device_zone":{"A":"Z","C":"Z"},
  "confirmed":["A"],"credited":["A"],"eligible":["C"],"review_label":[45,150],
  "ceiling_verified":true,"sites_screened":true,
  "zones":{"Z":{"type":"smoke","model":"fixture","basis":"test","suitability":"test",
    "height_m":3,"max_height_m":4,"grid":[4,2],"unobstructed":true,
    "box_mm":[40,70,80,40],"radius_m":3,"max_area_m2":16}}
}]
```

In coverage mode map every confirmed and eligible ID to exactly one non-overlapping, unobstructed rectangular ceiling section per type. Document verified radius, maximum area per unit and height limits in basis and type selection in suitability. Use only where the approved method supports these checks. Confirm both verification flags only after review.

Each cell must fit entirely within one detector radius and its remaining area allowance. The script credits existing units first, then selects the eligible site covering the most remaining cells. No credit crosses sections or detector types. Refine the grid (up to 10,000 cells per section) and repeat. Whole cells and greedy choices can overstate gaps. minimum_by_area is a lower bound.

Review smoke-existing, smoke-proposed, smoke-gaps and heat-existing, heat-proposed, heat-gaps in review.svg. Compare before and after_if_installed in coverage.json. existing-draft.svg includes credited units only. Check labels, legend and overlaps. Zero unresolved area cannot establish performance or compliance. Obtain authorized engineer approval before use.

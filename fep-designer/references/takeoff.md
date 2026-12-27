# Quantity take-off

This step counts the fire safety items of a project from the same models used for the [equipment analyses](equipment.md). It runs every analysis again, so the list always matches the drawings. The result is an Excel file with totals, items per floor and open points.

1. Finish and check the analyses first. Use one model file per sheet, as for equipment.py.
2. Give the product of each proposed device in specs. Do not choose a product without a documented basis.
3. Run the program with all model files. Add pipes, cables and other lengths with --extras if someone has measured them.
4. Read the open points sheet before anyone orders material.

```sh
python scripts/takeoff.py floor1.json floor2.json results --extras extras.json
```

## What each state means

| State | Meaning |
|---|---|
| Good | Existing, credited in the analysis and without a fault |
| Repair or replace | Existing, but not credited or with a fault. The reason is in coverage.json and on the review drawing |
| Unverified | Model in inventory mode. Nothing was analysed |
| New | Proposed by the analysis or listed in the extras file |

- New devices are calculated as if faulty ones did not exist. Repairing a faulty device can make a new one unnecessary. Correct the model and run it again after repairs.
- Prices are not part of the program. Enter unit prices in the yellow cells and Excel calculates the amount of new items only. Repairs need their own price.
- The quantities are net. No spare devices or cutting loss are added.

## How items are counted

- The same ID on two floors means two devices. One analysis type can cover a floor only once, so split drawings of one floor need one common model.
- Stairs, tanks, pumps, voice alarm controllers, smoke control systems, hydrants, fire department connections, assembly areas and vehicle access serve the whole building. Here the same ID on another sheet is the same item and must have the same data. Use different IDs for different items.
- An exit in both the travel and the width analysis counts once. It is faulty if either analysis finds a fault.
- Lengths come from the drawing and scale_denominator. New fire walls and faulty walls are in metres, roads in m² as centreline length times width. Overlaps at bends are not deducted. Wall height is not known, so work out wall areas separately.
- A proposed fire wall also adds its door.
- Pipes, cables, brackets, signs beside the equipment, civil works and labour are not counted unless you list them as extras.

## Fields

| Field | Meaning |
|---|---|
| specs | Optional in every model. Text per device ID, for example type, size and agent |
| extras | floor, item, unit, quantity and basis are required. spec is optional. basis names the drawing or measurement |

Data already in the model, such as detector model, pump flow or valve size, is added automatically. The open points sheet lists proposed products without any data, unverified models and analyses that still have open issues.

takeoff.json contains the same data for other programs. Keep the note at the top of the Excel sheets. The list is not a tender document until an authorized engineer has approved it.

## Software test

Save the first array as floor1.json and the second as extras.json. Values are for testing only. The result is one good extinguisher, two new ones and 120 m of cable.

```json
[{
  "kind":"ext",
  "country":"TR",
  "lang":"en",
  "floor":"L1",
  "drawing":"fixture",
  "rule":"test",
  "dimensions":"synthetic",
  "verified_network":true,
  "sites_screened":true,
  "review_label":[45,150],
  "nodes":{"A":[40,90],"B":[110,90],"C":[180,90]},
  "links":[["A","B",20],["B","C",20]],
  "escape_route":["A","B","C"],
  "limit_m":10,
  "construction_area_m2":501,
  "hazard":"medium",
  "agent_basis":"test",
  "confirmed":["A"],
  "credited":["A"],
  "eligible":["B","C"],
  "site_checks":{"A":{"mass_kg":6}},
  "specs":{"B":"6 kg ABC powder","C":"6 kg ABC powder"}
}]
```

```json
[{"floor":"L1","item":"Cable","spec":"2 x 1.5 mm²","unit":"m","quantity":120,"basis":"test"}]
```

# Fire vehicle access

Complete the scale check first. Prepare a clean SVG site plan in millimetres following the [equipment guide](equipment.md). Show the building, its neighbours, garden walls and all roads from the public street. This analysis checks whether a fire engine can drive in, turn round and stop close enough to every part of the facade.

The result is a pre-check. The local fire service knows its vehicles and must confirm the roads, the turning areas and the ladder positions.

1. Put the points where vehicles leave the public road in entries.
2. Draw roads as straight pieces between nodes. Add a node at every bend, junction and dead end.
3. Put places where a vehicle can stop in positions. List documented ones in confirmed and only usable ones in credited. Put screened new positions in eligible. New roads and turning areas carry proposed true.
4. Draw garden walls and fences in barriers. Leave a gap where there is a gate.
5. Measure widths and heights on site. Take load capacities from the project. Do not estimate them.

## Rules in Türkiye

Article 22 of both regulations. Existing public streets are the municipality's duty.

| Subject | [2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) | [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) |
|---|---|---|
| Last vehicle position to any point of the facade | 45 m | 45 m, up to twice that with sprinklers |
| If this cannot be met | No alternative | A hydrant system (hydrants true) |
| Road width | 4 m | 4 m |
| Dead end | 8 m wide | Shorter than 20 m without turning area: 6 m wide. From 20 m: turning area at the end |
| Turning area | No sizes | Circle: 30 m diameter, 8 m road. Y: arms 20 m long, 6 m wide. T: arms 20 m long, 6 m wide, other road 8 m |
| Bend | Inner radius 11 m, outer 15 m | Same |
| Gradient and vertical curve | At most 6%, radius at least 100 m | Same |
| Clear height | 4 m | 4.5 m |
| Load | 15 t, 10 t rear axle | Same |
| Weak wall where a wall keeps vehicles away | At least 8 m long, red cross, no parking in front | Same |

- A parking ban with signs is needed at and around the main entrance (art. 11 in 2007, checked with no_parking for each position).
- The regulation says horizontal distance. The program measures around buildings and closed walls, because a hose cannot pass through them. This is the stricter reading.
- The ladder range is not in the regulation. Ask the local fire service.
- As a comparison, [Approved Document B](https://assets.publishing.service.gov.uk/media/6aa3bb7492e72b8ac437f145/AD_B2_2026.pdf) in England asks for turning facilities in dead ends longer than 20 m and a 3.7 m road for high reach appliances. These are not Turkish rules.

criteria may tighten these values with a basis. Outside Türkiye enter reach_m, width_m, height_m, load_t, axle_t, grade_pct, inner_m, outer_m and dead_end_m, and adequate for each turning area.

## Fields

| Field | Meaning |
|---|---|
| buildings | study marks the building to check. sprinklered and hydrants need documents. ladder true asks for a ladder position |
| roads | nodes, width_m, height_m, load_t, axle_t, grade_pct and clear. Optional curve_m, gate_opens, passage (through a building) |
| clear | No parked cars, posts or stored goods at any time |
| gate_opens | The fire service can open the gate at once |
| bends | inner_m and outer_m at every node where the road turns by more than 15° |
| turnings | shape circle, Y or T with diameter_m, arm_m, arm_width_m and road_m |
| positions | load_t, clear and no_parking. ladder for positions suitable for a ladder vehicle |
| barriers | line_mm and weak. For a weak wall also marked and clear |
| criteria | basis, ladder_min_m and ladder_max_m (straight distance to the facade), and tighter limits |

## Results

- uncovered_m is the length of facade out of reach, checked about every 2 m. farthest shows the longest hose route.
- A road with any fault is closed for the check, so everything behind it loses its access. Correct the road first.
- dead_ends lists each end with its reversing length. A loop is not a dead end.
- The program adds the fewest screened positions that bring the facade in reach, with the shortest new roads. new_roads and new_turnings list what they need. rejected gives the reason for unsuitable candidates.
- reviews lists the relaxations used: sprinklers or hydrants.

Check by hand: swept paths of the real vehicles, manhole covers and underground car parks under the road, overhead lines and trees, inner courtyards, snow, falling facade parts, and distance to hydrants and fire service connections ([hydrants](hydrants.md), [connections](fdc.md)). Keep people away from the vehicle routes in the [assembly area model](assembly.md).

## Drawing layers

| Layer | Content |
|---|---|
| vehicle-existing | Buildings, roads at true width, walls, entries and positions |
| vehicle-proposed | New roads, turning areas and positions |
| vehicle-gaps | Facade out of reach, longest hose route, dead ends and totals |

Use label_mm to move a text by its name, building name with -after, turning- or end- with the node name. existing-draft.svg contains only the credited positions. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan.

The [symbol](../assets/FV.svg) was drawn for this project and is for the review only.

## Software test

Save the array as models.json. Values are for testing only. D does not reach the far side of the building, so X is proposed with two roads and a turning area.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"vehicle",
  "country":"TR",
  "regulation":"2026",
  "lang":"en",
  "floor":"site",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.22",
  "mode":"analysis",
  "review_label":[40,232],
  "scale_denominator":500,
  "sites_screened":true,
  "buildings":{"A":{"outline_mm":[[160,95],[240,95],[240,135],[160,135]],"study":true,"sprinklered":false,"hydrants":false}},
  "nodes":{"E":[60,155],"D":[150,155],"F":[270,155],"X":[270,110]},
  "entries":["E"],
  "roads":{"R1":{"width_m":4,"height_m":4.5,"load_t":15,"axle_t":10,"grade_pct":3,"clear":true,"nodes":["E","D"]},"R2":{"width_m":4,"height_m":4.5,"load_t":15,"axle_t":10,"grade_pct":3,"clear":true,"nodes":["D","F"],"proposed":true},"R3":{"width_m":4,"height_m":4.5,"load_t":15,"axle_t":10,"grade_pct":3,"clear":true,"nodes":["F","X"],"proposed":true}},
  "bends":{"F":{"inner_m":11,"outer_m":15}},
  "turnings":{"D":{"shape":"T","arm_m":20,"arm_width_m":6,"road_m":8},"X":{"shape":"T","arm_m":20,"arm_width_m":6,"road_m":8,"proposed":true}},
  "positions":{"D":{"load_t":15,"clear":true,"no_parking":true},"X":{"load_t":15,"clear":true,"no_parking":true}},
  "confirmed":["D"],
  "credited":["D"],
  "eligible":["X"],
  "label_mm":{"R3":[290,134]}
}]
```

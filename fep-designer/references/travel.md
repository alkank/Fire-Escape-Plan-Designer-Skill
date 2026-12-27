# Travel distance and dead-end corridors

Complete the dimension check first. Prepare a clean base SVG in millimetres as described in the [equipment workflow](equipment.md). Analyse one floor per model. This screen covers distance and direction only. Check exit count, widths, capacity, stairs and compartments separately.

1. Trace the walking network on the dimensioned plan. Give every bend, door, junction and branch its own node. Measure links in metres along the path people can actually walk, around fixed furniture and never through walls, locked doors or rooms used by others. Set scale_denominator. The program rejects links shorter than the drawing allows. Set network_verified only after checking completeness.
2. List documented or site-confirmed exits in confirmed. Put only exits that lead to a protected stair, horizontal evacuation area or safe open air, are clear and can be opened, in credited. Give each exit its own end node at the door. Never credit an ordinary door or lift. For an unprotected stair or ramp accepted under article 31(7), extend the link by the remaining walk to the protected or outdoor point.
3. Give exits that share a stair, lobby or outlet the same group in exits. They count as one direction.
4. Add the furthest occupied point of every space to origins, 0.40 m from the walls for Türkiye. Every network end must be listed. Use start door with inner_m, the distance inside the room, only where the rules measure from the door. For Türkiye these are apartments (art. 48), hotel rooms (art. 50) and subdivided floors in existing buildings (art. 147/3).
5. List every corridor link in corridors so that dead ends are measured from the closed end to the first point with two directions, or to the only exit.
6. Put feasible new exit positions in eligible after checking façade, stair, structure, discharge and separation. Without candidates, search_areas lists network points where an extra exit would help. These are search hints, not exit proposals.

## How the result is reached

- One-way travel ends at an exit or at the first point with two independent directions (art. 4). Two directions that meet again at one point, or lead to the same exit group, are not independent.
- With two directions available, the nearest exit is checked against the two-way limit and the initial one-way section against the one-way limit. With a single direction, the full distance uses the one-way limit.
- Dead-end corridors have a separate limit.
- The program tries the smallest number of candidate exits that clears every exceedance, up to max_new_exits (default 3). If none does, it keeps the best improvement and reports NETWORK_SCREEN_ISSUES_REMAIN.

## Limits for Türkiye

From [Annex 5/B](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5), in metres, without / with sprinklers. The rule was checked against the consolidated text in December 2026. Confirm the current text and the project date before use.

| occupancy | Use | One-way | Two-way | Dead-end corridor |
|---|---|---|---|---|
| `high_hazard` | High hazard | 10 / 20 | 20 / 35 | 10 / 20 |
| `industrial` | Industrial | 15 / 25 | 30 / 60 | 15 / 20 |
| `dormitory` | Dormitories | 15 / 30 | 45 / 75 | 15 / 20 |
| `retail` | Shops and markets | 15 / 25 | 45 / 60 | 15 / 20 |
| `office` | Offices | 15 / 30 | 45 / 75 | 15 / 20 |
| `parking_storage` | Parking and storage | 15 / 25 | 45 / 60 | 15 / 20 |
| `education` | Education | 15 / 30 | 45 / 75 | 15 / 20 |
| `assembly` | Assembly | 15 / 25 | 45 / 60 | 15 / 20 |
| `health` | Hospitals and care homes | 15 / 25 | 30 / 45 | 15 / 20 |
| `hotel` | Hotels | 15 / 20 | 30 / 45 | 15 / 20 |
| `apartment` | Apartments | 15 / 30 | 30 / 75 | 15 / 20 |

- Set building to new or existing. Existing buildings use Annex 14, which has the same distances but no dead-end limit. Enter limits.dead_end_m if the reviewer sets one.
- distance_factor needs factor_basis. New industrial buildings without highly flammable production allow up to 1.5. Existing industrial facilities under the same condition allow up to 2. Other existing buildings that meet article 147/4 allow up to 1.5. Dead-end limits never increase.
- For apartments, hotels and existing buildings the walk inside the unit or room is checked separately. The limits are 20 / 30 m, 15 / 20 m and 15 m. A new unsprinklered hotel room over 15 m needs two doors, so review that case manually.
- Open car parks and external escape passages use the sprinklered distances. Mixed uses follow the strictest use or separate models (art. 31/5).
- The straight-line method (art. 32/5), the ground-floor shop exception (art. 32/8), small housing (art. 48/1) and the two-stair rule for existing buildings (art. 147/5) are not automated. Record any reliance on them for the engineer.
- limits may only tighten these values. For other countries enter verified one_way_m, two_way_m and dead_end_m, plus inner_m when starting at doors, and cite the provision in rule.

### 2026 regulation

Set regulation to 2026 for projects under the [new text](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf). See the [equipment guide](equipment.md) for the choice. Annex 6 keeps every distance in the table. These points differ:

- Outpatient centres use the retail row.
- The straight-line method is gone. Measure the walking route from a point 40 cm in front of the walls (art. 32).
- distance_factor up to 1.5 is allowed for industrial buildings without easily flammable production or storage (Annex 6, note 2).
- Not automated: a single exit for small shops, offices and outpatient centres on the ground floor and the floor next to it, with fewer than 50 people and less than 25 m to an outside door (art. 32/4). Dwellings up to 4 floors including basements, and single homes, have no distance limit (art. 48/1).

## Drawing layers

| Layer | Content |
|---|---|
| travel-existing | Current exits and routes. Green within limits, red over |
| travel-proposed | Proposed exits and only the routes they change. Blue dashed, red if still over |
| travel-gaps | Exceeded link sections, dead ends and review points in red |

existing-draft.svg contains credited exits only, without route analysis. coverage.json lists distance, limit, mode, path and issues for each origin. Set mode to inventory with empty eligible when the network is not verified. Keep review.svg out of posted plans. Authorized engineer approval is still required.

## Software test

Save as models.json. Values are for testing only. T sits at the end of a 20 m dead end against a 15 m limit. Exit X clears it.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"travel",
  "country":"TR",
  "lang":"en",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5/B",
  "mode":"analysis",
  "review_label":[45,160],
  "network_verified":true,
  "sites_screened":true,
  "scale_denominator":250,
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "nodes":{"E1":[40,100],
    "J":[80,100],
    "K":[200,100],
    "T":[200,180],
    "R":[80,70],
    "E2":[240,100],
    "X":[200,190]},
  "links":[["E1","J",10],["J","K",30],["K","E2",10],["K","T",20],["J","R",7.5],["T","X",2.5]],
  "corridors":[["E1","J"],["J","K"],["K","E2"],["K","T"]],
  "origins":{"R":{"start":"far_point"},
    "T":{"start":"far_point"}},
  "confirmed":["E1","E2"],
  "credited":["E1","E2"],
  "eligible":["X"],
  "exits":{"E1":{"basis":"test","safe_discharge":true,"clear":true,"openable":true},
    "E2":{"basis":"test","safe_discharge":true,"clear":true,"openable":true},
    "X":{"basis":"test","safe_discharge":true,"clear":true,"openable":true}}
}]
```

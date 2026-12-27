# Fire compartments and fire doors

Complete the dimension check first. Prepare a clean base SVG in millimetres as described in the [equipment workflow](equipment.md). This screen covers one floor. It checks compartment areas, whether each compartment is fully enclosed, wall and slab ratings, and fire doors and other openings.

1. Draw each compartment in compartments as an outline_mm polygon in sheet millimetres. The program calculates its area with scale_denominator. Outlines must share the wall line and must not overlap. Add stairs, shafts and technical rooms as separate compartments with a role.
2. Enter every enclosing wall in barriers with the two sides it separates, its line, rating_min and continuous. Use outside for external walls and neighbour for a wall shared with another building. External walls need only between and line_mm. Set continuous to true only when the rating is kept at every joint, from slab to slab.
3. Enter every opening in rated walls under openings and in confirmed, with its position in nodes on the wall line. Include doors, glazing, shaft hatches, pipe penetrations and ducts. Put only openings with a verified certificate or label in credited. The others count as a hole in the wall.
4. Give slab_min for each space as the ratings below and above it. Use null for a slab on soil, a roof or an open connection. Add other_floors_m2 and floors when the compartment is open to other floors.
5. Describe screened new walls in dividers and list them in eligible. A divider is one straight wall with one fire door. It must run from wall to wall and may end on another divider. One with its own defect is listed in rejected.
6. Set barriers_verified and sites_screened after checking all of this on site.

## Compartment and wall data

| Field | Values |
|---|---|
| use | A key from the tables below. It is needed for special rooms too |
| role | space (default), stair, lobby, shaft, lift, fire_lift, boiler, kitchen, transformer, generator, fuel, electrical |
| floors_served, serves_basement | Stairs and lobbies only. Include the discharge floor |
| function | Walls inside one compartment only. smoke_stop or bedroom_corridor. Write the same compartment twice in between |
| loadbearing | false allows 90 instead of 120 minutes above 30.50 m |
| needed_min | A higher requirement for one wall or opening from another rule |

| Opening type | Fields besides barrier and rating_min |
|---|---|
| door | self_closing, smoke_tight, held_open as no, alarm (released by the fire alarm) or blocked |
| hatch | smoke_tight |
| glazing, lift_door, penetration | None |
| duct | rating_min is the damper rating, 0 without a damper. Use no_damper_basis where a damper is not allowed, for example kitchen exhaust |

## Checks

- An area above the limit is reported as area. When a wall, door or penetration fails, the spaces on both sides count as one. area_open means this joined area exceeds the limit.
- A part of the outline without a wall is reported as open_boundary and drawn as a thick dashed line.
- The program proposes the smallest set of dividers with the best result, up to max_new_walls (default 3). A divider does not repair an existing wall or door.
- Check every proposed wall against the travel distance and width models. It can lengthen a route or create a dead end.

## Values for Türkiye

From the [fire regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5), checked against the consolidated text in December 2026. Confirm the current text and project date before use.

Wall and slab ratings in minutes, Annex 3/C. A compartment needs at least 60 minutes on every side by definition.

| use | Sprinklers | Basement over 10 m | Other basement | Below 5 m | Up to 21.50 m | Up to 30.50 m | Above |
|---|---|---|---|---|---|---|---|
| `hotel`, `dormitory`, `dining`, `assembly` | no | 90 | 60 | 60 | 60 | 90 | not allowed |
| `hotel`, `dormitory`, `dining`, `assembly` | yes | 60 | 60 | 30 | 60 | 60 | 120 |
| `health`, `education` | no | 90 | 60 | 60 | 60 | 90 | not allowed |
| `health`, `education` | yes | 90 | 60 | 30 | 60 | 90 | 120 |
| `office` | no | 90 | 60 | 30 | 60 | 90 | not allowed |
| `office` | yes | 60 | 60 | 30 | 30 | 60 | 120 |
| `retail` | no | 90 | 60 | 60 | 60 | 90 | not allowed |
| `retail` | yes | 60 | 60 | 30 | 30 | 60 | 120 |
| `industrial`, `storage` | no | 120 | 90 | 60 | 90 | 120 | not allowed |
| `industrial`, `storage` | yes | 90 | 60 | 30 | 60 | 90 | 120 |
| `apartment`, `parking` | any | 90 | 60 | 30 | 60 | 90 | 120 |

Largest compartment area in m², Annex 4

| use | Limit | With fire_control_basis |
|---|---|---|
| `hotel` | 4000 | 8000 |
| `dormitory` | 4000 | 8000 |
| `health` | 1500 | 3000 |
| `education` | 6000 | no limit |
| `office` | 8000 | 16000 |
| `retail` | 2000 | no limit |
| `dining` | 4000 | no limit |
| `assembly` | 6000 | no limit |
| `apartment` | no limit | no limit |
| `parking` | no limit | no limit |
| `industrial`, hazard `ordinary_1_2` | 15000 (no limit in one storey) | no limit |
| `industrial`, hazard `ordinary_3_up` | 6000 | no limit |
| `storage`, hazard `ordinary_1_2` | 5000 (no limit in one storey) | no limit |
| `storage`, hazard `ordinary_3_up` | 1000 | no limit |

- fire_control_basis describes suitable systems such as detection, sprinklers and smoke exhaust. Enter it only when they are installed and working.
- Wholesale food markets and metal spare part stores are outside the retail limit. Ask the authority.

| Item | Requirement |
|---|---|
| Boiler, kitchen, transformer, generator, fuel room | 120 minutes (art. 54–57, 65, 66). Boiler room door 90 |
| Stair, lobby, service shaft, firefighting lift | 120 minutes. 60 between stair, lobby and firefighting lift (Annex 3/B) |
| Other lift shaft | 60 minutes (art. 62) |
| Wall shared with another building | 90 minutes (art. 25) |
| Door or glazing in a rated wall | Half the required wall rating, doors self-closing and smoke-tight (art. 25) |
| Stair and lobby door | 90 minutes, 60 below 4 floors without a basement (art. 47/3). Article 38/3 asks for 90, so 60 minute doors are listed as door_rating |
| Shaft door or hatch in a high-rise building | 90 minutes, smoke-tight (art. 25) |
| Lift landing door | 30 minutes, 60 above 51.50 m structure height (Annex 3/B) |
| Pipe penetration, duct damper | Full wall rating. The program asks for a damper in every compartment wall, article 87 names 120 minute walls and shared air handling units |
| Smoke stop | 60 minutes for wall and door (art. 50) |
| Bedroom corridor in hotels | 60 minute wall, 30 minute self-closing door (art. 50) |
| Slab between basement and ground floor | 90 minutes. Set top_basement or over_basement |
| Floors above 21.50 m, dwellings 30.50 m | At most 3 floors in one compartment (art. 24). Give floor_level_m |
| Hospital and care home floor with beds over 300 m² | At least 2 compartments or a protected refuge area (art. 49). Set sleeping_floor. Use refuge_basis for a refuge |

- The regulation has no compartment rules for existing buildings and refers open points to the licensing authority (art. 144). With building existing, shortfalls are advice, drawn in amber. Only the rating and smoke seal of stair doors stay binding (art. 157). Use new when the building changed to one of the uses in article 138.
- For other countries enter rules with wall_min, door_min, slab_min and max_area_m2, or null for no limit. Special rooms then need needed_min.
- Check by hand the 100 cm fire-resistant strip between windows of two floors, curtain wall joints, atriums, structural fire resistance, roofs, smoke stop spacing, corridor ventilation, equal sizes of hospital compartments, explosive and LPG rooms, and doors tested as complete sets.

### 2026 regulation

Set regulation to 2026 for new projects under the [new text](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf). See the [equipment guide](equipment.md) for the choice. The ratings of Annex 3/C and the areas of Annex 4 are the same as above, except that use `outpatient` is added with the ratings of `health` and 2000 m², or 4000 m² with fire_control_basis. Museums and entertainment venues have the `dining` area limit of 4000 m². Rules not listed stay the same.

| Item | 2026 |
|---|---|
| Door or hatch | 30 minutes less than a 90 or 120 minute wall, otherwise the full wall rating (Annex 3 note) |
| Glazing | Full wall rating. The regulation names no reduction |
| Opening in a wall shared with another building | Full wall rating (art. 25/2) |
| Stair and lobby door | 90 minutes above 15.50 m building height, or when the stair serves a basement and more than 4 floors. Otherwise 60 (art. 47/3), listed as door_rating because articles 34 and 38 ask for 90 |
| Service shaft wall and hatch | Structure height up to 12.50 m 30 and 30 minutes, below 21.50 m 60 and 60, from 21.50 m 120 and 90 (Annex 3/B) |
| Lift landing door | None up to 12.50 m structure height, 30 below 21.50 m, 60 from 21.50 m (Annex 3/B) |
| Lift that serves a basement without a lobby or protected corridor there | Shaft 120, doors 90 (art. 62/5) |

- Give serves_basement for every lift, and basement_lobby when it is true.
- Check by hand public shelters (4000 m²), open car parks (15 minutes, 60 above 30.50 m), 60 minute walls between buildings where the table gives 30, and atriums (art. 24/4). Car parks, main electrical rooms, transformer and generator rooms must be compartments of their own (art. 24/2).

## Drawing layers

| Layer | Content |
|---|---|
| compartment-existing | Walls, areas and openings. Green when sufficient, red with the reason when not, grey for external walls |
| compartment-proposed | Proposed walls and doors with required ratings and the new areas, blue |
| compartment-gaps | Summary, open boundaries and rings at openings to correct |

Use label_mm to move an area label. existing-draft.svg contains credited openings only, without walls or ratings. Set mode to inventory with empty eligible when the data is not verified. Keep review.svg out of posted plans. Authorized engineer approval is still required.

## Software test

Save as models.json. Values are for testing only. K1 is 6000 m² and the hotel limit is 4000 m². Divider X cuts it into two parts of 3000 m². Stair door D1 still has to be replaced by a 90 minute door.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"compartment",
  "country":"TR",
  "lang":"en",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-3, Ek-4",
  "mode":"analysis",
  "review_label":[45,205],
  "scale_denominator":500,
  "barriers_verified":true,
  "sites_screened":true,
  "building":"new",
  "sprinklered":false,
  "building_height_m":20,
  "structure_height_m":24,
  "storey":"upper",
  "over_basement":false,
  "nodes":{"D1":[240,80],"X":[140,130]},
  "confirmed":["D1"],
  "credited":["D1"],
  "eligible":["X"],
  "compartments":{
    "K1":{"use":"hotel","outline_mm":[[40,70],[240,70],[240,190],[40,190]],"slab_min":[90,90]},
    "S1":{"use":"hotel","role":"stair","outline_mm":[[240,70],[260,70],[260,90],[240,90]],"floors_served":5,"serves_basement":false}},
  "barriers":{
    "W1":{"between":["K1","S1"],"line_mm":[[240,70],[240,90]],"rating_min":120,"continuous":true},
    "O1":{"between":["K1","outside"],"line_mm":[[240,90],[240,190],[40,190],[40,70],[240,70]]},
    "O2":{"between":["S1","outside"],"line_mm":[[240,70],[260,70],[260,90],[240,90]]}},
  "openings":{"D1":{"barrier":"W1","type":"door","rating_min":60,"self_closing":true,"smoke_tight":true,"held_open":"no"}},
  "dividers":{
    "X":{"splits":"K1","line_mm":[[140,70],[140,190]],"rating_min":60,"continuous":true,"door":{"type":"door","rating_min":60,"self_closing":true,"smoke_tight":true,"held_open":"no"}}}
}]
```

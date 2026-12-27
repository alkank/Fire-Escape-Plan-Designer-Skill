# Escape stair capacity

Complete the dimension check first. Prepare a clean base SVG in millimetres as described in the [equipment workflow](equipment.md). This screen covers the stairs of the whole building and draws the result on one floor sheet. It checks stair count, capacity, continuity, geometry and discharge. Calculate each floor load with the [width guide](width.md) first.

1. List every floor in floors from the top down, basements last. Give persons for each floor except discharge_floor, the floor where people leave the building. Set floors_verified after checking every load.
2. Set floor to the sheet being drawn. Put stairs that reach this floor in confirmed, credited and eligible with their positions in nodes. Put usable stairs that do not reach it in elsewhere. They count in the calculation but are not drawn.
3. Describe each stair under stairs using site measurements. serves lists the floors that use it, without the discharge floor. width_cm is the narrowest clear width, or an object with one width per floor for the flight that leaves that floor towards the exit.
4. Set type to straight, winder, spiral or ramp and place to internal or external. Set clear to true only when the stair is free of storage and usable.
5. Add screened new stairs to eligible with their planned data. A candidate with its own defect is listed in rejected and never proposed.

## Data for each stair

| Field | Meaning |
|---|---|
| height_m | Height of the stair shaft. Leave out the basement part when a 120 minute smoke-tight wall and a separate exit divide it at ground level |
| riser_mm, tread_mm, headroom_cm | Largest riser, smallest tread, smallest headroom. For spirals measure the tread 50 cm from the centre |
| narrow_tread_mm | Winder only. Tread width at the narrow end |
| landing_cm, landing_rise_cm | Smallest landing dimension, largest level difference between landings |
| steps_min, steps_max | Fewest and most steps between landings |
| slope_percent | Ramp only. Replaces step data |
| noncombustible | Spiral only |
| wall_min, door_min, smoke_tight, ventilation | Internal only. Fire resistance in minutes. ventilation is none, natural, mechanical or pressurised |
| opening_m | External only. Distance to the nearest less protected door or window |
| basement_separated, basement_lobby | Stairs that serve both upper floors and basements |
| discharge | type is direct or lobby, with door_width_cm. For a lobby add distance_m and visible |

## Checks

- Loads are not added from floor to floor. The most crowded floor sets the requirement for every flight between it and the exit. Upper floors and basements are calculated separately.
- The capacity of a stair at a floor is its narrowest flight from there to the exit.
- A stair that skips a floor before reaching the exit gets no credit.
- Where two stairs are required in a new building, each must carry at least half the load (art. 33/4).
- A new stair does not correct a defect of an existing one. needed_cm gives the width to aim for at worst_floor.
- The program proposes the smallest set of candidates with the best result, up to max_new_stairs (default 3).
- reviews are open questions, not failures. converging means that people from upper floors and basements meet at the same exit. enclosure means the protection needs an engineer's decision. door_rating marks a 60 minute door where articles 38 and 47 differ. The discharge floor counts as one of the floors served. geometry means only capacity, count and minimum width were checked.

## Values for Türkiye

From the [fire regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5), checked against the consolidated text in December 2026. Confirm the current text and project date before use. Widths, people per unit and exit counts follow the [width guide](width.md).

| Rule | building new | building existing |
|---|---|---|
| Riser and tread | 175 and 250 mm (art. 41) | 180 and 200 mm (art. 152) |
| Headroom | 210 cm, spiral 250 (art. 41, 43) | 210 cm (art. 152) |
| Landings | At least the stair width. 4 to 17 steps and at most 300 cm between them (art. 41) | At least the stair width (art. 152) |
| Winder | Not above 15.50 m building height or 100 people per floor. Narrow end 125 mm, dwellings 100 (art. 41) | Not in health buildings and primary schools (art. 148) |
| Spiral | Noncombustible, 100 cm, up to 25 people per floor and 9.50 m (art. 43) | Noncombustible, up to 100 people and 30.50 m, dwellings 51.50. Not in health buildings, primary schools or entertainment venues over 50 people (art. 154) |
| External | Up to 21.50 m, no openings within 3 m (art. 42) | Up to 30.50 m, dwellings 51.50. No openings within 1.8 m (art. 153) |
| Ramp | At most 10% (art. 44) | Same value used |
| Enclosure | 120 minute walls, 90 minute smoke-tight doors (art. 38). Doors of 60 minutes pass below 4 floors without a basement (art. 47/3) and are listed for review | Doors 60 minutes, 90 from 30.50 m structure height (art. 157). Missing enclosure is listed for review |
| Ventilation | Protected stairs ventilated or pressurised (art. 45) | Above 30.50 m (art. 155) |
| Pressurisation | Shaft above 30.50 m, dwellings with structure height above 51.50 m, or more than 4 basements (art. 89) | Above 51.50 m or more than 4 basements (art. 155) |
| Basement | Separated at ground level. Lobby when serving more than 4 floors (art. 46) | Separated at ground level (art. 156) |
| Discharge | Half of the stairs by number and capacity directly outside. Others within 10 m, 15 with sprinklers, with the exit in view (art. 41) | Check article 151 on site |

- Enter single_exit_basis on a floor only after confirming every condition of the exception.
- Enter enclosure_basis when a new internal stair is allowed without an enclosure, for example a second stair in a low dwelling.
- Set young_pupils for existing nurseries and primary schools and entertainment for existing entertainment venues.
- For other countries enter rules as in the width guide. The geometry checks in this table do not apply. Check local requirements separately.
- Check by hand the distance between stairs, adjacent stairs, lobbies under article 34, door swing over landings, shafts opening into the stair, and an external stair ending above ground.

### 2026 regulation

Set regulation to 2026 for new projects under the [new text](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf). See the [equipment guide](equipment.md) for the choice. Rules not listed keep the value for new buildings above.

| Rule | 2026 |
|---|---|
| Winder | Stair shaft up to 15.50 m, not the building height (art. 41/5) |
| Spiral | Same limits. Not in bed health buildings, nurseries and primary schools (art. 43) |
| External | The stair itself up to 21.50 m (art. 42/3) |
| Ramp | At most 8%. Landing at least as wide as the ramp and 150 cm long (art. 44) |
| Stair doors | 90 minutes above 15.50 m building height, or when the stair serves a basement and more than 4 floors. Otherwise 60 pass (art. 47/3) and are listed for review, because article 38 asks for 90 |
| Pressurisation | Shaft above 21.50 m, dwellings 30.50 m, or more than 4 basements (art. 90) |
| Fire safety lobby | Shaft above 30.50 m (art. 34/3). In dwellings at least one stair from 30.50 m structure height, all from 51.50 m (art. 48/4) |
| Discharge | Half of the stairs directly outside. If not, every other stair needs a protected corridor (art. 41/3) |
| Final door | 90 cm (art. 47/1) |
| Single stair | Dwellings below 21.50 m structure height (art. 48/4). Hotels below 12.50 m with fewer than 12 bedrooms (art. 50/1). Shops, offices, outpatient centres, industry and storage below 21.50 m with fewer than 50 people per floor (art. 52) |

- Internal stairs need lobby, true when every floor enters through a fire safety lobby. noncombustible is not used. Ramps need landing_width_cm, and landing_cm is the landing length.
- discharge also accepts type protected, a corridor or hall with the same protection as the stair. It needs only door_width_cm.
- Education buildings with a spiral stair need young_pupils.
- single_exit_basis is refused above the height and head count in the table. Check the other conditions by hand. In dwellings from 21.50 to 30.50 m structure height one of the two stairs may be unprotected. Give enclosure_basis for it.
- Check by hand the lobby size of 3 to 6 m² and 1.8 m depth, re-entry doors at least every 4 floors (art. 47/4), scissor stairs (art. 41/12) and the distance between two stairs on one corridor (art. 39/5). Check refuge points with the [access guide](access.md).

## Drawing layers

| Layer | Content |
|---|---|
| stairs-existing | Current stairs with their capacity at this floor. Green when sufficient, red with the reason when not |
| stairs-proposed | Proposed stairs, blue |
| stairs-gaps | Load, capacity and stair count for this floor and every floor that fails. Red rings at stairs to correct |

existing-draft.svg contains credited stairs only. When the width model covers the same floor, its load must match persons here. Give each model its own review_label so the summaries do not overlap. Set mode to inventory with empty eligible when the data is not verified. Keep review.svg out of posted plans. Authorized engineer approval is still required.

## Software test

Save as models.json. Values are for testing only. The third floor has 240 people and governs both floors below it. B is 80 cm wide and must be widened to 100 cm. C restores the load split.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"stairs",
  "country":"TR",
  "lang":"en",
  "floor":"2",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5",
  "mode":"analysis",
  "review_label":[45,150],
  "floors_verified":true,
  "sites_screened":true,
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "building_height_m":12,
  "structure_height_m":15,
  "floors":[{"id":"3","persons":240},{"id":"2","persons":80},{"id":"1","persons":100},{"id":"0"}],
  "discharge_floor":"0",
  "nodes":{"A":[40,100],"B":[240,100],"C":[200,190]},
  "confirmed":["A","B"],
  "credited":["A","B"],
  "eligible":["C"],
  "stairs":{
    "A":{"type":"straight","place":"internal","basis":"test","clear":true,"serves":["3","2","1"],"width_cm":120,"height_m":10,"riser_mm":170,"tread_mm":280,"headroom_cm":220,"landing_cm":200,"steps_min":8,"steps_max":12,"landing_rise_cm":200,"wall_min":120,"door_min":90,"smoke_tight":true,"ventilation":"natural","discharge":{"type":"direct","door_width_cm":100}},
    "B":{"type":"straight","place":"internal","basis":"test","clear":true,"serves":["3","2","1"],"width_cm":80,"height_m":10,"riser_mm":170,"tread_mm":280,"headroom_cm":220,"landing_cm":200,"steps_min":8,"steps_max":12,"landing_rise_cm":200,"wall_min":120,"door_min":90,"smoke_tight":true,"ventilation":"natural","discharge":{"type":"direct","door_width_cm":100}},
    "C":{"type":"straight","place":"internal","basis":"test","clear":true,"serves":["3","2","1"],"width_cm":120,"height_m":10,"riser_mm":170,"tread_mm":280,"headroom_cm":220,"landing_cm":200,"steps_min":8,"steps_max":12,"landing_rise_cm":200,"wall_min":120,"door_min":90,"smoke_tight":true,"ventilation":"natural","discharge":{"type":"direct","door_width_cm":100}}}
}]
```

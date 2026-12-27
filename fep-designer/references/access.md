# Accessible routes and refuges

Complete the scale check first. Prepare a clean SVG base in millimetres following the [equipment guide](equipment.md). Study one floor per model. This analysis checks whether each person who cannot use stairs reaches a step-free exit or a refuge with a free wheelchair space.

1. In origins, enter the number of people who need help at each room or workplace. Include visitors, older people, pregnant workers and temporary injuries where they are expected. Record numbers only. Never enter names or medical details in the model or on a plan.
2. Draw the walking network in links with measured metres. Set network_verified only after walking it and checking for steps.
3. List every door, ramp, narrow passage and step on these routes in elements. Use one element per link and split links where needed.
4. Set exit_floor. On that floor list the exits with a step-free way to a safe place outside in exits. Other floors can also have such exits, for example on a slope or into another protected compartment.
5. List documented refuges in confirmed and only usable ones in credited. Put screened new positions in eligible. Describe each in refuges.
6. Enter the criteria and their basis.

## Values in Türkiye

| Item | 2007 | 2026 |
|---|---|---|
| Clear door width | 80 cm (art. 47) | 90 cm (art. 47) |
| Door threshold | None (art. 47) | None (art. 47) |
| Escape ramp slope | 10% (art. 44) | 8% (art. 44) |
| Refuge space | No size given | 90 × 140 cm (art. 35) |
| Refuge place | A fire lobby can hold disabled and injured people (art. 34) | Fire lobby, escape stair, or protected lobby or corridor on every floor except the exit floor. It must not narrow the route (art. 35) |
| Lobby area | 3 to 6 m², 6 to 10 m² at an emergency lift (art. 34) | Upper limit 2 m² higher when it holds a refuge (art. 34) |
| Sign | No rule | Braille sign at 120 to 160 cm and a white wheelchair symbol in a dotted frame on the floor (art. 74/9) |
| Call for help | No rule | Button or intercom at 80 to 120 cm. Braille instructions at 120 to 160 cm (art. 76/9) |
| Emergency lift | Structure height over 51.50 m (art. 63) | Over 51.50 m in dwellings and 30.50 m elsewhere (art. 63) |

The sources are the [2007](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf) and [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) regulations. The program uses these values for new buildings and rejects weaker ones. For existing buildings enter your documented values for door_width_cm, ramp_percent and threshold_mm. With 2007 enter space_cm as well. Missing signs and call points then appear in advice. List them in required to make them mandatory.

The 2026 text gives no number of spaces and no longest walk. The analysis asks for one space per person in origins, and at least one usable refuge on every upper floor of a new building.

The [accessibility guide of the ministry](https://www.aile.gov.tr/media/193494/erisilebilirlik_kilavuzu_binalar_24.pdf) asks for 90 cm on accessible routes, 100 cm on ramps and 120 cm in corridors of buildings. Its ramp slopes fall with the height, from 8% up to 15 cm to 5% above 100 cm. These are stricter than the fire regulation. Section 9.2 says that steps cannot be part of an accessible exit route and asks for two-way visual and audible contact between the refuge and the main entrance.

Outside Türkiye enter all values. As an example, the [International Building Code](https://www.access-board.gov/ada/ada-ibc-comparison/chapter-2/) asks for one space of 30 × 48 inches (76 × 122 cm) for every 200 people. Enter persons_per_space 200 and floor_persons for such a rule.

## Criteria

| Field | Meaning |
|---|---|
| route_width_cm | Clear width of passages |
| ramp_width_cm | Clear width of ramps. Uses route_width_cm when left out |
| door_width_cm, threshold_mm, ramp_percent | Tighter values than the table, or the values for other cases |
| space_cm | Wheelchair space, two sides |
| required | Any of sign, floor_mark, call and call_text |
| max_walk_m | Optional longest step-free walk |
| persons_per_space | Optional rule based on the floor load |
| basis | Source of the values and who set them |

## Elements and refuges

Element types are door (width_cm, threshold_mm), ramp (width_cm, slope_percent), passage (width_cm) and steps. A failed element closes its link to people who cannot use stairs.

| Refuge field | Meaning |
|---|---|
| place | lobby, lift_lobby, stair, corridor or other. corridor means a protected lobby or corridor |
| spaces, space_cm, area_m2 | Number and size of the spaces and clear floor area of the place |
| protected | Fire and smoke protection verified with the [stair](stairs.md) and [compartment](compartments.md) guides |
| clear_of_route | The spaces leave the full escape width free |
| sign_cm, call_cm, call_text_cm | Mounting heights above the floor. null when missing |
| floor_mark | Marking on the floor |
| method | emergency_lift, evacuation_chair, carried or none |
| team | Trained helpers are assigned for every shift |

An ordinary lift is never a method. A refuge is only a place to wait. The [workplace emergency regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=18493&MevzuatTur=7&MevzuatTertip=5) asks for an escort for elderly, disabled and pregnant workers (art. 10/4).

## Results

- origins shows where each person goes. unreachable means no step-free route, full means too few spaces and walk means a longer route than max_walk_m.
- An unsuitable place, missing protection, a blocked escape route or a small space makes a refuge unusable. Other faults must be corrected on site and are not solved by a new refuge.
- Spaces are shared so that most people get one, then with the shortest walk. The program adds the fewest screened refuges. max_new_refuges is 3 by default. Candidates with a fault are listed in rejected.
- repairs names the fewest doors, ramps or steps to correct when no refuge can be reached. The layout of the correction needs a designer.
- An obstacle that nobody needs to pass is shown red but does not fail the floor.
- single_refuge or single_exit in reviews means that one fire can block the only place. Consider a second one in another direction.

Check by hand turning space in front of doors, door closing force, handrails, visual alarms, people with impaired sight or hearing, landings on ramps, the 2 m and 1.8 m lobby dimensions, emergency lifts in hospitals (2026, art. 63) and the time until help arrives. Rehearse with the people concerned.

## Drawing layers

| Layer | Content |
|---|---|
| access-existing | Step-free routes, obstacles with measured and required values, refuges with used and total spaces |
| access-proposed | New refuges and changed routes, blue and dashed |
| access-gaps | Summary, corrections and rings at places to correct |

Use label_mm at the top level of the model to move a text. existing-draft.svg contains only the credited refuges. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan. It shows where people who need help are. Approval by a qualified engineer is still required.

The [REF symbol](../assets/REF.svg) was drawn for this project and is for the review only. Use the E024 temporary refuge sign of ISO 7010 on the posted plan and on site.

## Software test

Save the array as models.json. Values are for testing only. R1 has 2 spaces for 3 people. X takes the 2 people at B. The narrow door D1 is shown red.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"access",
  "country":"TR",
  "lang":"en",
  "regulation":"2026",
  "floor":"2",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.35, 44, 47, 74, 76",
  "mode":"analysis",
  "review_label":[250,180],
  "scale_denominator":200,
  "network_verified":true,
  "sites_screened":true,
  "building":"new",
  "dwelling":false,
  "structure_height_m":12,
  "emergency_lift":false,
  "exit_floor":false,
  "criteria":{"route_width_cm":90,"basis":"test"},
  "nodes":{"A":[60,100],"B":[200,100],"C1":[90,100],"C2":[130,100],"C3":[170,100],"R1":[90,70],"X":[170,70],"R2":[130,140]},
  "links":[["A","C1",6],["C1","C2",8],["C2","C3",8],["C3","B",6],["C1","R1",6],["C3","X",6],["C2","R2",8]],
  "elements":{
    "D1":{"link":["C2","R2"],"type":"door","width_cm":80,"threshold_mm":0}},
  "origins":{"A":1,"B":2},
  "exits":[],
  "confirmed":["R1"],
  "credited":["R1"],
  "eligible":["X"],
  "refuges":{
    "R1":{"place":"lobby","spaces":2,"space_cm":[90,140],"area_m2":6,"protected":true,"clear_of_route":true,"sign_cm":140,"floor_mark":true,"call_cm":100,"call_text_cm":140,"method":"evacuation_chair","team":true},
    "X":{"place":"lobby","spaces":2,"space_cm":[90,140],"area_m2":6,"protected":true,"clear_of_route":true,"sign_cm":140,"floor_mark":true,"call_cm":100,"call_text_cm":140,"method":"evacuation_chair","team":true}}
}]
```

# Assembly areas

Complete the scale check first. Prepare a clean SVG base in millimetres following the [equipment guide](equipment.md). Use a site plan that shows the buildings, neighbouring buildings, roads and hazards. This analysis checks whether everyone leaving the exits reaches a safe area that is large enough. It does not design for explosion, collapse or gas spread.

1. Draw every building on and next to the site in buildings with outline_mm and height_m.
2. Enter the site hazards in hazards. Give one position as outline_mm, line_mm or at_mm, and the clearance_m from the risk assessment.
3. Give the number of people leaving by each exit in exits. Include visitors, customers and contractors. The total must match the site load, not one floor. Take the split from the [width](width.md) and [stair](stairs.md) results.
4. Trace the outdoor walking network in links with measured metres. Put each exit on the outline of its building. The program rejects links that cross a building or are shorter than the drawing. Set network_verified only after checking the routes and head counts.
5. List documented areas in confirmed and only usable ones in credited. Put screened new positions in eligible. Describe each in areas and place its node inside the outline, where the sign stands or will stand.
6. In assigned, enter the area that the emergency plan names for each exit. Leave out exits without one.
7. Enter the criteria with their basis.

## Criteria

| Field | Meaning |
|---|---|
| m2_per_person | Standing area per person |
| distance_m | Fixed distance from every building |
| height_factor | Distance as a multiple of the height of each building. When both are given the larger value applies |
| max_walk_m | Optional longest walk from the exit to the area |
| basis | Source of the values and who set them |

**Türkiye sets no figure.** The [workplace emergency regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=18493&MevzuatTur=7&MevzuatTertip=5) defines the assembly place as a safe place at a distance, or in a shelter, where the emergency cannot harm people (art. 4). The [ministry guide](https://www.csgb.gov.tr/Media/vnfptwuo/acil-durum-plani-hazirlama-rehberi_mdb.pdf), section 3.4.1, asks for a visible sign and enough room to avoid crowding. Neither fire regulation gives a distance or an area per person. A distance of 1.5 times the building height is common advice, not law. The employer or the engineer must set the values from the risk assessment.

As an example from another country, [section 1028.5 of the International Fire Code](https://codes.iccsafe.org/s/PHXFC2024V1.0/chapter-10-means-of-egress/PHXFC2024V1.0-Pt03-Ch10-Sec1028.5) asks for 0.46 m² per person and 15.24 m from the building when an exit has no access to a public way. Use it only where it applies.

## Area details

| Field | Meaning |
|---|---|
| outline_mm, usable_m2 | Outline and the part people can stand on. Leave out parked cars, planting and slopes |
| available | Always open, never locked, parked on or used for storage |
| street_link | Connected to a street without going back through the building. Closed courtyards fail |
| step_free | Wheelchair users can reach it |
| sign | An E007 sign is visible to people coming from the exits |
| lit | Lit after dark |
| headcount | Someone is assigned to count. Record the role, not a name |

Hazard types are fire_lane, traffic, gas, fuel, chemical, transformer, power_line, facade and other. An area must keep clear of all of them. Routes may cross fire_lane and traffic, which is listed for review. Other hazards close the route.

## Checks

- An area too close to a building or hazard, not always available or without a street link cannot be used. The people assigned to it need another one.
- Missing signs, lighting, step-free access and headcount leads must be corrected on site. A new area does not remove these faults.
- People leaving by one exit stay together, which keeps the headcount simple. Split a large group by entering separate exits with separate counts.
- The program first moves people between existing areas, then adds the fewest screened areas. It moves as few people as possible, then prefers the shorter walk. max_new_areas is 3 by default. Read assigned for the new plan.
- Candidates with a fault are listed in rejected. search_complete false means that a better distribution may exist.
- An area with faults but no people is listed as unused in reviews. Remove it from the plans and take down its sign.
- single_area in reviews means that wind, smoke or a gas release could make the only area unusable. Consider a second one.

In Türkiye the evacuation plan must show the assembly places (art. 12), people on site must be told about them (art. 5) and a headcount follows the evacuation (art. 10). Elderly, disabled and pregnant workers and children in a nursery need an escort (art. 10/4). The 2007 fire regulation calls the outdoor waiting place a safety zone. The 2026 text requires it to be connected to a street (art. 4). Check by hand wind direction, falling glass along the route, access for fire vehicles, the capacity of the street outside and agreements for land that belongs to others. City disaster assembly areas serve another purpose.

## Drawing layers

| Layer | Content |
|---|---|
| assembly-existing | Buildings, hazards, areas with assigned people and capacity, and routes with distances. Green when sufficient, red with the reason when not |
| assembly-proposed | New areas and changed routes, blue and dashed |
| assembly-gaps | Summary and rings at areas and exits to correct |

Use label_mm at the top level of the model to move the text of an exit, area or hazard. existing-draft.svg contains only the credited areas. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan. Approval by a qualified engineer is still required. Use the same area code on the site plan and on every floor plan.

The [symbol](../assets/E007.svg) is [ISO 7010 E007](https://commons.wikimedia.org/wiki/File:ISO_7010_E007.svg) by MaxxL et al., Wikimedia Commons, marked public domain.

## Software test

Save the array as models.json. Values are for testing only. T1 holds 300 people but 350 are assigned to it. X takes the 150 people from E2.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"assembly",
  "country":"TR",
  "lang":"en",
  "floor":"SITE",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"18493 m.10, 12",
  "mode":"analysis",
  "review_label":[250,180],
  "scale_denominator":500,
  "network_verified":true,
  "sites_screened":true,
  "criteria":{"m2_per_person":1,"height_factor":1.5,"basis":"test"},
  "nodes":{"E1":[160,100],"E2":[60,100],"N1":[50,150],"N2":[170,150],"T1":[200,95],"X":[70,170]},
  "links":[["E1","T1",20],["E2","N1",26],["N1","N2",60],["N2","T1",32],["N1","X",15]],
  "confirmed":["T1"],
  "credited":["T1"],
  "eligible":["X"],
  "buildings":{
    "B1":{"outline_mm":[[60,70],[160,70],[160,130],[60,130]],"height_m":12}},
  "hazards":{},
  "exits":{"E1":200,"E2":150},
  "assigned":{"E1":"T1","E2":"T1"},
  "areas":{
    "T1":{"outline_mm":[[200,80],[240,80],[240,110],[200,110]],"usable_m2":300,"available":true,"street_link":true,"step_free":true,"sign":true,"lit":true,"headcount":true},
    "X":{"outline_mm":[[60,170],[100,170],[100,200],[60,200]],"usable_m2":300,"available":true,"street_link":true,"step_free":true,"sign":true,"lit":true,"headcount":true}}
}]
```

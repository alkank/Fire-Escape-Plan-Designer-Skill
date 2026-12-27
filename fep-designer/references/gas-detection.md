# Gas detection and automatic shut-off

Complete the scale check first. Prepare a clean SVG base in millimetres following the [equipment guide](equipment.md). Study one floor per model. This analysis checks whether each likely leak point is near a suitable gas detector, and whether the detectors close a valve that stops the gas to the room. Study manual valves and switches with the [cut-off guide](cutoffs.md).

If there is a smell of gas or an alarm, stop the study. Do not touch switches, leave, and call the gas emergency line (187 in Türkiye) from outside. Never release gas or trigger an alarm to fill in this model. Take test results from the authorised service.

1. Draw every room with gas in rooms.
2. Put burners, valves, meters, flanges and hose connections in leaks. Every room needs at least one.
3. Describe detectors and automatic valves in devices. List documented ones in confirmed and only those with a valid test in credited. Put screened new positions in eligible.
4. Link detectors and valves with detectors in the valve or valves in the detector. Take the links from the control diagram.
5. Enter the criteria with their basis.

## Rules in Türkiye

| Place | Rule |
|---|---|
| Boiler room | Detectors for the gas in use ([2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) and [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) art. 55) |
| Boiler room with natural gas | One safety solenoid valve at the entrance, controlled by at least 2 explosion-protected detectors (2007 art. 112, 2026 art. 114). An integrated gas alarm unit from 2,000 kW (2026). The 2007 text says large consumers |
| Boiler room with LPG | Automatic valve at the building entrance. Not allowed in a basement (art. 55) |
| Kitchen | Detection, shut-off and warning in shopping centres, high buildings, food factories and kitchens serving more than 50 people (2026 art. 57). The 2007 limit is 100 people at the same time. Dwellings are excluded |
| Kitchen with LPG | Detector and valve in a basement (art. 57). Audible gas alarm in large industrial kitchens (2007 art. 109, 2026 art. 111) |
| LPG filling station | An explosion-protected detector at most 20 cm above the ground at the dispenser and at the tank. The alarm cuts all power except fire-fighting and lighting (2007 art. 110, 2026 art. 112). The valve closes automatically and from a distance (2007 art. 111, 2026 art. 113) |

- The regulations give no detector distance, no height inside buildings and no alarm level. Take them from the manual of the detector and the specification of your gas company.
- Natural gas rises and LPG sinks. One [gas company](https://selcukgaz.com.tr/Dosya/8b876192-d6a5-476a-a5fb-54165fe90e45.pdf) asks for detectors above the upper vent of the boiler room, a siren outside the room and a valve that stops the gas before the room. It asks for detectors in rooms with gas generators too.
- As examples of distances, [New York City](https://www.nyc.gov/site/buildings/property-or-business-owner/natural-gas-detector-faqs.page) asks for natural gas alarms in dwellings within 12 inches (30 cm) of the ceiling and 3 to 10 feet (0.9 to 3 m) from the appliance. One [manufacturer](https://www.internationalgasdetectors.com/wp-content/uploads/2016/04/SITING-GAS-DETECTORS-BS023.pdf) uses a radius of 5 m. These are not Turkish rules.
- Closing without power (fail_closed) and manual reset are the program's own safety checks.
- For generator rooms and other places, ask the gas company and enter required. A room without a duty appears in advice.

Outside Türkiye enter required, valve and min_detectors for each room.

## Criteria

| Field | Meaning |
|---|---|
| max_distance_m, min_distance_m | Longest and optional shortest horizontal distance from a leak point |
| ceiling_gap_cm | Natural gas. Largest distance of the detector below the ceiling |
| floor_gap_cm | LPG. Largest height above the floor. The program uses 20 cm at stations in Türkiye |
| max_alarm_lel | Optional. Highest alarm level as a percentage of the lower explosive limit. Then give alarm_lel for each detector |
| basis | Source of the values and who set them |

## Rooms

| Field | Meaning |
|---|---|
| type | boiler, kitchen, generator, dispenser, tank or other |
| gas | natural or lpg |
| ceiling_cm, vent_top_cm | Ceiling height for natural gas and optional top of the upper vent |
| heat_kw, integrated | Boiler output and the integrated alarm unit |
| dwelling, listed, persons_served | Kitchen in a home, in a shopping centre, high building or food factory, and people served |
| industrial | Large industrial LPG kitchen |
| basement | LPG rooms |
| ventilated, alarm | Working ventilation, and an alarm that people hear in time |
| power_cut | Stations. The alarm cuts the power as in the table |

## Devices

| Field | Meaning |
|---|---|
| gas, height_cm | Gas the detector is calibrated for and its height above the floor |
| works | Valid test and calibration, or a valve that closed in its last test |
| ex | Certified for explosive atmospheres. In Türkiye the program asks for it in every boiler room and station. The rule for LPG boiler rooms does not name it |
| rooms | Rooms the valve cuts |
| outside | The valve stands outside these rooms |
| fail_closed, reset | Closes when power fails, and opens again only by hand |
| entrance, remote | LPG boiler room and LPG station rules in the table |

## Results

- undetected names leak points without a suitable detector in reach. A wall between them blocks the detector. They are drawn red.
- count, coverage and valve show missing detectors, missing reach and missing automatic shut-off. valve also appears when a detector does not control a usable valve.
- The program adds the fewest screened detectors and valves that close these gaps. max_new_devices is 4 by default. rejected gives the reason for unsuitable candidates.

The distance is a simple screen. Check by hand air movement, beams and ceiling pockets, explosion zones, carbon monoxide alarms, ventilation areas, cable and power supply, and the link to the fire alarm system.

## Drawing layers

| Layer | Content |
|---|---|
| gas-existing | Rooms, detectors with their reach, valves, control links and faults |
| gas-proposed | New detectors and valves |
| gas-gaps | Leak points that are not covered and totals |

Use label_mm to move a text by room, device or leak name, or leak name with -after. existing-draft.svg contains only the credited devices. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan. Approval by qualified gas, electrical and fire engineers is still required.

The [detector](../assets/GD.svg) and [valve](../assets/GV.svg) symbols were drawn for this project and are for the review only.

## Software test

Save the array as models.json. Values are for testing only. D does not reach L2 and the room needs two detectors, so X is proposed.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"gas",
  "country":"TR",
  "regulation":"2026",
  "lang":"en",
  "floor":"0",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.55, 57, 114",
  "mode":"analysis",
  "review_label":[40,200],
  "scale_denominator":100,
  "sites_screened":true,
  "criteria":{"basis":"test","max_distance_m":4,"ceiling_gap_cm":30},
  "rooms":{"BR":{"type":"boiler","gas":"natural","outline_mm":[[140,85],[260,85],[260,155],[140,155]],"ceiling_cm":300,"vent_top_cm":270,"heat_kw":500,"ventilated":true,"alarm":true}},
  "leaks":{"L1":{"room":"BR","at_mm":[160,130]},"L2":{"room":"BR","at_mm":[235,130]}},
  "nodes":{"D":[175,115],"X":[220,115],"V":[85,115]},
  "devices":{"D":{"type":"detector","room":"BR","gas":"natural","height_cm":290,"works":true,"ex":true},"X":{"type":"detector","room":"BR","gas":"natural","height_cm":290,"works":true,"ex":true},"V":{"type":"valve","rooms":["BR"],"detectors":["D","X"],"works":true,"fail_closed":true,"outside":true,"reset":true}},
  "confirmed":["D","V"],
  "credited":["D","V"],
  "eligible":["X"],
  "label_mm":{"L2-after":[246,124]}
}]
```

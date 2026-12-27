# First aid points and AEDs

Complete the scale check first. Prepare a clean SVG base in millimetres following the [equipment guide](equipment.md). Study one floor per model. Use kind aed for automated external defibrillators and kind aid for first aid kits and rooms. Both can share one plan.

1. Draw the walking network in links with measured metres. Put a point in the far corner of every room. Set verified_network after walking it with doors in their normal state.
2. List documented devices in confirmed and only those checked on site in credited. Put screened new positions in eligible.
3. Describe each device in devices with true or false.
4. Enter the criteria with their basis, and the building data.
5. A usable device on another floor goes in elsewhere, at the stair point where it is reached. distance_m is the remaining walk including the stair. If the stair is slower, enter its measured time multiplied by the walking speed.

## AED rules in Türkiye

The [AED regulation](https://www.resmigazete.gov.tr/eskiler/2025/12/20251209-9.htm) applies from 1 January 2026. Its [Annex 1](https://www.resmigazete.gov.tr/eskiler/2025/12/20251209-9-1.pdf) lists where an AED is mandatory and by when. The [ministry guide](https://dosyamerkez.saglik.gov.tr/Eklenti/54687/0/oed-rehberipdf.pdf) of April 2026 gives the numbers.

| type | Mandatory by the end of | Number |
|---|---|---|
| workplace (persons present at the same time) | 2026 from 500, 2027 from 200, 2028 from 100 | From 500: one per 1,000. Below: one. Or one per 50,000 m² of campus |
| hotel (beds) | 2026 over 500, 2027 over 100 | 2026 group: one per 500 beds. 2027 group: one |
| dormitory of higher education (beds) | 2026 from 500, 2027 from 100 | As for hotels |
| sports (area_m2, seats, stands) | 2026 over 10,000 m² or seats. 2027 over 5,000 m² or 1,000 seats | 2026 group: one per 5,000 m², one per 10,000 seats and one per separate stand. 2027 group: one |
| fitness (area_m2) | 2026 over 800 m² | One. Two when over 2,000 m² on several floors |
| mall (sales_area_m2, area_m2) | 2026 over 5,000 m² of sales area | One per 10,000 m² |
| worship (area_m2) | 2027 from 10,000 m² | One per 10,000 m² |
| terminal for intercity buses (platforms, area_m2, listed) | 2026 when listed is true: in a provincial centre or a district of 100,000 people or more | One per 50 platforms or 20,000 m² |
| event (persons) | 2026 from 1,000 | One per 1,000 |
| olympic | 2027 | One |
| petrol | 2028 | One |
| other | Not listed | See below |

- The time to reach an AED is at most 3 minutes, and buildings with several floors need at least one for every 3 floors (guide 4.1). The program applies both to every type. For a building that is not listed the result is advice, and due is empty.
- Where the guide gives two rules, the program takes the larger number. Add campus_area_m2 to a workplace to include the area rule. At universities count students as well.
- Airports, railway stations, city squares, ships, trains and aircraft are not covered. Read the guide for these.
- The guide gives no walking speed. Measure it on site and enter walk_m_per_min. delay_s takes off time lost at doors or lifts.
- The 3 minutes are the time to the device. The [American Heart Association](https://cpr.heart.org/en/-/media/CPR-Files/Training-Programs/AED-Implementation/2023-updates/KJ1683-AED-Guide.pdf?sc_lang=en) counts the way there and back within 3 to 5 minutes. Set round_trip to true for that stricter check.

## First aid rules in Türkiye

- The [workplace buildings regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=18592&MevzuatTur=7&MevzuatTertip=5) (Annex 1, items 58 to 60) asks for first aid equipment in easily reached and marked places wherever the work requires it, and visible emergency addresses and phone numbers. It asks for one or more first aid rooms depending on size, work and accident risk. It gives no distance. Enter max_walk_m or a time from your risk assessment.
- The [first aid regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=20992&MevzuatTur=7&MevzuatTertip=5) (art. 19) asks for one certified first aider per 20 workers in low hazard, 15 in hazardous and 10 in very hazardous workplaces. The program rounds up. Enter only valid certificates in first_aiders, and check every shift by hand.

Outside Türkiye enter your own values. Use min_devices for the number of AEDs and required for the features to check.

## Criteria

| Field | Meaning |
|---|---|
| max_minutes, walk_m_per_min | Longest time and measured walking speed. At most 3 minutes for AEDs in Türkiye |
| delay_s, round_trip | Optional lost time, and counting the way back |
| max_walk_m | Longest walk, in place of a time. Not for AEDs in Türkiye |
| required | Outside Türkiye, the correctable features to check |
| basis | Source of the values and who set them |

## Devices

| Field | Meaning |
|---|---|
| ready | Status light, battery and pads are in order, or the kit is complete and in date |
| openable | Opens at once without looking for a key |
| always | Can be reached whenever people are in the building |
| clear_of_hazard | AED only. Not in an area with flammable gas, explosion risk or oxygen supply |
| visible, reachable | In sight and at a height that everyone can reach |
| sign | Sign at the device and direction signs on the way |
| cabinet, alarm, instructions | AED only. Protective cabinet, alarm on opening, illustrated instructions |
| pediatric | AED only. Child pads or child mode |
| registered | AED only. Registered in OED-Net within 30 days of purchase |
| phones | First aid only. Emergency numbers are posted |

A device that fails one of the first four fields gives no coverage. The other faults are shown and must be corrected on site.

## Results

- gaps are route parts beyond the limit, drawn red. farthest names the most distant point and its device.
- The program adds the fewest screened positions that close the gaps. max_new_devices is 3 by default. Candidates that are hidden, out of reach, in a hazard area or not always available are listed in rejected.
- A new device counts as complete. Check all its fields after installation.
- count means too few AEDs in the whole building. The missing ones may belong on other floors, so the program does not place them.
- due is the last day for a mandatory AED.

Check by hand the contents of kits, stretchers and rooms, training, maintenance records, a responsible person and a deputy, and that devices are spread over the floors.

## Drawing layers

| Layer | Content |
|---|---|
| aed-existing, aid-existing | Documented devices with their faults |
| aed-proposed, aid-proposed | New positions |
| aed-gaps, aid-gaps | Route parts beyond the limit, farthest point, totals and AED deadline |

Use label_mm to move a text by device name, farthest or farthest-after. Give the two models different review_label positions. existing-draft.svg contains only the credited devices. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan. Approval by a qualified engineer is still required.

The [AED](../assets/AED.svg) and [first aid](../assets/AID.svg) symbols were drawn for this project and are for the review only. Use the signs E010 and E003 of ISO 7010 on the posted plan and on site.

## Software test

Save the array as models.json. Values are for testing only. The AED at K reaches 180 m in 3 minutes and B is 210 m away, so X is proposed. The kit at J reaches 150 m, so Y is proposed.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"aed",
  "country":"TR",
  "lang":"en",
  "floor":"1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2025 m.6, 2026 guide 3.1, 4.1",
  "mode":"analysis",
  "scale_denominator":1000,
  "verified_network":true,
  "sites_screened":true,
  "review_label":[60,180],
  "criteria":{"max_minutes":3,"walk_m_per_min":60,"basis":"test"},
  "nodes":{"A":[50,100],"K":[90,100],"J":[120,100],"C":[200,100],"X":[250,100],"Y":[270,100],"B":[300,100]},
  "links":[["A","K",40],["K","J",30],["J","C",80],["C","X",50],["X","Y",20],["Y","B",30]],
  "confirmed":["K"],
  "credited":["K"],
  "eligible":["X"],
  "devices":{"K":{"ready":true,"openable":true,"always":true,"clear_of_hazard":true,"visible":true,"reachable":true,"sign":true,"cabinet":true,"alarm":true,"instructions":true,"pediatric":true,"registered":true},"X":{"ready":true,"openable":true,"always":true,"clear_of_hazard":true,"visible":true,"reachable":true,"sign":true,"cabinet":true,"alarm":true,"instructions":true,"pediatric":true,"registered":true}},
  "building":{"type":"workplace","persons":600,"floors":1,"devices_elsewhere":0}
},
{
  "kind":"aid",
  "country":"TR",
  "lang":"en",
  "floor":"1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"28710 Annex 1 58-60, 29429 m.19",
  "mode":"analysis",
  "scale_denominator":1000,
  "verified_network":true,
  "sites_screened":true,
  "review_label":[60,210],
  "criteria":{"max_walk_m":150,"basis":"test"},
  "nodes":{"A":[50,100],"K":[90,100],"J":[120,100],"C":[200,100],"X":[250,100],"Y":[270,100],"B":[300,100]},
  "links":[["A","K",40],["K","J",30],["J","C",80],["C","X",50],["X","Y",20],["Y","B",30]],
  "confirmed":["J"],
  "credited":["J"],
  "eligible":["Y"],
  "devices":{"J":{"ready":true,"openable":true,"always":true,"visible":true,"reachable":true,"sign":true,"phones":true},"Y":{"ready":true,"openable":true,"always":true,"visible":true,"reachable":true,"sign":true,"phones":true}},
  "building":{"hazard":"hazardous","persons":31,"first_aiders":3},
  "label_mm":{"farthest":[300,122],"farthest-after":[195,117]}
}]
```

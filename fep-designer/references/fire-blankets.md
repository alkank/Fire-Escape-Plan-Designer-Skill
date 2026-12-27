# Fire blankets

Complete the scale check first. Prepare a clean SVG base in millimetres following the [equipment guide](equipment.md). Study one floor per model. This analysis checks whether each small fire risk has a suitable fire blanket in the same room, and whether the blankets are in good condition.

A blanket is for a small fire that has just started. It does not replace extinguishers, the kitchen hood system or evacuation. Never light a fire to test one.

1. Draw the rooms and put every hob, bench, bin and similar risk in risks. Each one points to a node with at.
2. Measure the walking links in the room around furniture. The program ignores links that leave the room, so nobody has to pass a doorway.
3. Describe blankets in devices. List documented ones in confirmed and only inspected, usable ones in credited. Put screened new positions in eligible.
4. Enter the criteria with their basis.

## Rules and guidance

- **Türkiye:** no requirement for fire blankets was found in the [2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) or [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) fire regulation. The need comes from your risk assessment, the insurer or the fire service. Extinguishers and the hood system in article 57 stay compulsory where they apply.
- **Product:** [EN 1869:2019](https://standards.iteh.ai/catalog/standards/cen/61e68f57-60c6-47cd-abb5-8c7506e8fcfd/en-1869-2019) covers single-use blankets for one person, with edges between 1.0 and 1.8 m.
- **Position:** a British [code of practice](https://www.fia.uk.com/static/uploaded/fb0ed8b9-57bd-4914-994eb1f1f11ec417.pdf) advises the same room, at most 10 m from the risk, no doorway on the way and hand holds about 1.5 m above the floor. Keep blankets away from heating appliances, cupboards and the space behind doors. These are not Turkish rules.
- **Size:** the same code and the [Finnish rescue services](https://pelastustoimi.fi/en/home-everyday-life/emergencies/fire-blanket) advise 120 × 180 cm for burning clothes. The program uses this size for clothing.
- **Cooking oil:** sources differ on deep fat fryers. Use the oil limit in the manual of the blanket. For larger amounts set suitable to false and plan a class F extinguisher or a hood system.
- **Care:** the British code advises a monthly look, a yearly service and considering replacement after 7 years if the maker gives no date.

The minimum distance from the heat source and the overlap have no value in these sources. Take them from the manual of the blanket or the risk assessment.

## Criteria

| Field | Meaning |
|---|---|
| max_walk_m | Longest walk from the risk to the blanket |
| min_from_source_m | Shortest straight distance between blanket and risk |
| hand_height_cm | Lowest and highest hand hold |
| overlap_cm | Extra blanket on each side of the burning object |
| basis | Source of the values and who set them |

## Risks

| Field | Meaning |
|---|---|
| type | cooking, bench, bin, electrical or clothing |
| size_cm | Size of the object to cover. Not needed for clothing |
| oil_l | Oil in litres for cooking |
| suitable | A competent person agrees that a blanket suits this fire. Use false for gas leaks, large oil baths, battery fires and flammable liquids in quantity |
| extinguisher | A suitable extinguisher is also at hand |

## Blankets

| Field | Meaning |
|---|---|
| size_cm, max_oil_l | Size and oil limit from the label or manual. Write 0 if it is not for oil |
| ready | Unused, undamaged and in its container |
| standard | Marked EN 1869 |
| replace_by | Replacement date of an existing blanket. Compared with survey_date |
| clear | A fire at the risk does not cut off the way to it |
| inspected, visible, sign | Inspected on time, easy to see and marked |
| hand_height_cm | Height of the hand holds |

## Results

- uncovered lists risks without a suitable blanket. reasons gives walk, size, oil, route or no_device (no usable blanket in the room).
- Used, damaged, unmarked, outdated or badly placed blankets do not count. Other faults are flagged for correction.
- The program adds the fewest screened blankets that cover the risks. If there are several options it takes the shortest walks. max_new_devices is 4 by default. rejected gives the reason for unsuitable candidates.
- other_means lists risks where a blanket is not suitable. no_extinguisher lists points without an extinguisher.

Check by hand whether people are trained, whether staff can handle the blanket alone, and whether one fire could block both the blanket and the exit.

## Drawing layers

| Layer | Content |
|---|---|
| blanket-existing | Rooms, risks, blankets and the walk between them |
| blanket-proposed | New blankets and their walks |
| blanket-gaps | Risks without a blanket and totals |

Use label_mm to move a text by risk or blanket name, or risk name with -after. existing-draft.svg contains only the credited blankets. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan.

The [symbol](../assets/BL.svg) was drawn for this project and is for the review only. Replace it with the official [ISO 7010 F016](https://commons.wikimedia.org/wiki/File:ISO_7010_F016.svg) sign on the posted plan and on the wall.

## Software test

Save the array as models.json. Values are for testing only. W is 11.5 m from B, so X is proposed.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"blanket",
  "country":"TR",
  "regulation":"2026",
  "lang":"en",
  "floor":"0",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"FIA 2019",
  "mode":"analysis",
  "review_label":[40,200],
  "scale_denominator":100,
  "sites_screened":true,
  "survey_date":"2026-12-27",
  "criteria":{"basis":"test","max_walk_m":10,"min_from_source_m":1,"hand_height_cm":[140,160],"overlap_cm":15},
  "rooms":{"K":{"outline_mm":[[80,85],[240,85],[240,155],[80,155]]}},
  "risks":{"H":{"room":"K","at":"h","type":"cooking","size_cm":[30,30],"oil_l":2,"suitable":true,"extinguisher":true},"W":{"room":"K","at":"w","type":"bench","size_cm":[60,60],"suitable":true,"extinguisher":true}},
  "nodes":{"B":[100,125],"h":[130,125],"w":[215,125],"X":[215,100]},
  "links":[["B","h",3],["h","w",8.5],["w","X",2.5]],
  "devices":{"B":{"room":"K","size_cm":[120,120],"max_oil_l":3,"hand_height_cm":150,"ready":true,"clear":true,"standard":true,"inspected":true,"visible":true,"sign":true,"replace_by":"2030-01-01"},"X":{"room":"K","size_cm":[120,120],"max_oil_l":3,"hand_height_cm":150,"ready":true,"clear":true,"standard":true,"inspected":true,"visible":true,"sign":true}},
  "confirmed":["B"],
  "credited":["B"],
  "eligible":["X"],
  "label_mm":{"W-after":[190,115]}
}]
```

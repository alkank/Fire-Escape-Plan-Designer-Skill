# Power and gas cut-off points

Complete the scale check first. Prepare a clean SVG base in millimetres following the [equipment guide](equipment.md). Study one floor per model. This analysis checks whether every electricity, gas and emergency power supply of the building can be cut off, and whether a cut-off also stops a fire pump or another emergency load.

Never operate a switch or valve to fill in this model. Take the circuits from the single-line diagram and the gas project, and have an electrician and the gas company confirm them on site.

1. List every supply of the building in supplies, including generators, UPS units, batteries and solar panels. A forgotten supply stays live.
2. Draw the walking network in links with measured metres. Put the entrances used by the fire service or trained staff in arrivals.
3. List documented cut-offs in confirmed and only those checked on site in credited. Put screened new positions in eligible. Describe each one in points.
4. List the loads that must keep running in a fire in loads, with the supplies that feed them. Enter {} when there are none.
5. Draw the boiler room outline in rooms when it is on this floor.

## Rules in Türkiye

| Subject | Rule |
|---|---|
| Boiler room | Main gas valve, main breaker and main panel stand outside the room, easy to reach. A plate at the building entrance shows where the gas valve is ([2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) and [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) art. 55). Power can be cut without entering the room (2007 art. 112, 2026 art. 114) |
| Emergency circuits | Escape lighting, exit signs, fire alarm and similar systems are not affected when other circuits are cut (2026 art. 67) |
| Solar panels | Emergency breakers. The switch stands where fire does not affect it and it is easy to reach, or in an enclosure with 30 minutes of fire resistance. A layout plan shows breakers, cables and inverters (2026 art. 68, for existing buildings art. 141) |
| Vehicle charging | Emergency button in enclosed and multi-storey open car parks (2026 art. 60) |
| Earthquake | A device at the main entrance stops the gas in seismic design classes 1, 1a, 2 and 2a (2026 art. 114). The 2007 rule names seismic zones and building uses. Decide yourself and enter seismic_required |
| LPG tanks | The valve closes automatically and from a distance (2007 art. 111, 2026 art. 113) |

- These texts give no walking distance and no general place for the main breaker. They also name no cut-off for generators, UPS units and batteries. The program asks for one as its own safety check, because these supplies can keep circuits live after the mains is off.
- Gas companies set the place of the main valve. One [specification](https://udas.com.tr/wp-content/uploads/2020/11/Dogal-gaz-ic-tesisat-sartnamesi.pdf) asks for a valve outside, near the main entrance, at 180 to 210 cm. Read the one of your company and enter gas_outside and gas_height_cm.
- Study gas detectors and the automatic valves tied to them with the [gas detection guide](gas-detection.md).
- The 2026 rules start on 1 January 2028. With regulation 2007 the program checks solar details only when you enter them.

Outside Türkiye the special fields are checked only when entered. As an example, the [2023 National Electrical Code](https://nyeia.com/2023-national-electrical-code-article-230-85-emergency-disconnects/) asks for an emergency disconnect outdoors at dwellings, on or within sight of the building.

## Criteria

| Field | Meaning |
|---|---|
| max_walk_m | Optional longest walk from an arrival point |
| gas_outside | Optional. The main gas valve must be outside |
| gas_height_cm | Optional lowest and highest valve position |
| basis | Source of the values and who set them |

## Supplies and loads

Supply types are mains, generator, ups, battery, solar, ev, gas, lpg, boiler_power and boiler_gas.

| Field | Meaning |
|---|---|
| room | Boiler room outline on this floor |
| plate_at_entrance | boiler_gas. Plate with the valve location |
| seismic_shutoff | gas. Device that closes in an earthquake |
| plan_posted | solar. Layout plan and warning signs are in place |

Load types are pump, smoke_control, pressurisation, emergency_lift, emergency_lighting, alarm, voice_alarm and other. battery true means the load runs on its own battery long enough. upstream_of lists cut-offs that the load is connected ahead of, so they do not stop it.

## Cut-off points

| Field | Meaning |
|---|---|
| isolates | Supplies this point really cuts |
| works | Tested by a qualified person |
| openable | Reached and operated at once at any hour, without looking for a key |
| clear | Nothing is stored or parked in front |
| sign, status | Labelled with what it cuts, and on and off can be told apart |
| outside_room | Boiler supplies when the room or the point is on another floor |
| fire_safe, remote | Solar and LPG rules in the table |
| outside, height_cm | Main gas valve |
| fire_service_only | Guarded switch for the fire service that may stop emergency loads |
| floor, extra_m | Point on another floor, placed at the stair where the route leaves this plan. extra_m is the rest of the walk |

## Results

- live names the supplies that no usable point cuts. They are written in red.
- A point that does not work, is locked, blocked or too far does not count. For boiler supplies a point inside the room, or behind it, does not count either. Missing signs and wrong heights must be corrected on site.
- cuts names emergency loads that a single point stops. lost_if_all names those that stop when every point is used. Tell the fire service about them, so that the pump is not switched off by mistake.
- The program adds the fewest screened points that leave no supply live. max_new_points is 3 by default. rejected gives the reason for unsuitable candidates.

Solar cables between the panels and the switch [stay live in daylight](https://iea-pvps.org/wp-content/uploads/2020/01/Task_12_Report_Photovoltaics_and_Firefighters__Operations_July_2017.pdf) even after the cut. Mark their route on the drawing. Also check by hand the order of operation, who may use each point, transfer switches, cable fire resistance, elevator rescue and equipment that becomes dangerous when it stops.

## Drawing layers

| Layer | Content |
|---|---|
| cutoff-existing | Documented points, walks, what they cut and their faults |
| cutoff-proposed | New points |
| cutoff-gaps | Supplies that stay live, missing plates or devices, loads that stop |

Use label_mm to move a text by point, room or arrival name. existing-draft.svg contains only the credited points. Use mode inventory with eligible [] when data is unverified. Never add review.svg to the posted plan. Approval by qualified electrical, gas and fire engineers is still required.

The [symbol](../assets/CUT.svg) was drawn for this project and is for the review only. On site and on the fire service plan, use the signs that the authority and the gas company ask for.

## Software test

Save the array as models.json. Values are for testing only. No point cuts the solar panels, so S is proposed. The pump stops only when both M and G are used.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"cutoff",
  "country":"TR",
  "regulation":"2026",
  "lang":"en",
  "floor":"0",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.55, 67, 68, 114",
  "mode":"analysis",
  "review_label":[40,190],
  "scale_denominator":1000,
  "verified_network":true,
  "sites_screened":true,
  "criteria":{"basis":"test","max_walk_m":200},
  "seismic_class":"1",
  "arrivals":["E"],
  "nodes":{"E":[50,120],"M":[95,120],"G":[165,120],"S":[215,120],"B":[290,120]},
  "links":[["E","M",45],["M","G",70],["G","S",50],["S","B",75]],
  "rooms":{"BR":{"outline_mm":[[255,95],[330,95],[330,145],[255,145]]}},
  "supplies":{"MAINS":{"type":"mains"},"GEN":{"type":"generator"},"PV":{"type":"solar","plan_posted":true},"GAS":{"type":"gas","seismic_shutoff":true},"BGAS":{"type":"boiler_gas","room":"BR","plate_at_entrance":true},"BPOW":{"type":"boiler_power","room":"BR"}},
  "points":{"M":{"isolates":["MAINS","BPOW"],"works":true,"openable":true,"clear":true,"sign":true,"status":true},"G":{"isolates":["GAS","BGAS","GEN"],"works":true,"openable":true,"clear":true,"sign":true,"status":true},"S":{"isolates":["PV"],"fire_safe":true,"works":true,"openable":true,"clear":true,"sign":true,"status":true}},
  "loads":{"PUMP":{"type":"pump","supplies":["MAINS","GEN"]},"EL":{"type":"emergency_lighting","supplies":["MAINS"],"battery":true}},
  "confirmed":["M","G"],
  "credited":["M","G"],
  "eligible":["S"]
}]
```

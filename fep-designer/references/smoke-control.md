# Smoke exhaust and pressurisation

Complete the dimension check first. Prepare a clean base SVG in millimetres as described in the [equipment workflow](equipment.md). This screen covers one floor. It checks where smoke exhaust or pressurisation is required, whether the airflow is sufficient, and whether fans and vents meet the listed conditions. It does not design fans, ducts or air inlets.

1. Choose regulation for Türkiye, 2007 or 2026. See the section below.
2. Draw each space to check in spaces with type, outline_mm and height_m. Give total_area_m2 when the same use covers several floors, because the limits apply to the total. The airflow is calculated for the area on this floor.
3. Enter stairs and lift shafts in shafts with type and at_mm on the sheet.
4. Describe every fan and vent in systems, list the installed ones in confirmed and give their positions in nodes. Put only systems with verified data in credited. The others do not count.
5. Add screened new systems to eligible with their planned data. One with its own defect is listed in rejected.
6. Set systems_verified and sites_screened after checking all of this. Use design values for planned fans and measured values for installed fans. Set tested to true only with an acceptance or periodic test report.

## Spaces and shafts

| type in spaces | Extra fields |
|---|---|
| parking | car_lift when cars arrive by lift |
| boiler, basement_storage | dust for flour, grain, starch or sugar |
| shelter, atrium, corridor, other | None |
| hotel_corridor | smoke_stops_basis when the corridor has no smoke control and is divided by smoke stops |
| kitchen, generator | Commercial cooking areas, and rooms where a generator or diesel pump needs mechanical ventilation |

Set gas to true where natural gas, LPG or hazardous material is present. needed_m3h and needed_vent_m2 add a higher design value.

| type in shafts | Extra fields |
|---|---|
| stair | height_m, basements served and area_m2. Leave out the basement part when it is separated at ground level by a 120 minute smoke-tight wall and has its own exit |
| lift | area_m2, and floors joined for the 2026 rules |
| fire_lift | None |

An existing dwelling between 30.50 and 51.50 m structure height also needs only_stair. True means the enclosed internal main stair is the only escape stair.

## Systems

| type | Fields |
|---|---|
| exhaust | serves as space and m³/h, independent, outside, generator, cable_min, activation, monitored, tested. For gas ex_proof. For kitchen and generator outlet_gap_m. For kitchen damper and combustible_gap_cm |
| vent | serves as space or shaft and free area in m², outside, opening |
| pressure | serves as a list of shafts, closed_pa, open_pa, door_force_n, velocity_ms, relief, manual_switch, intake_outside, intake_gap_m, intake_detector, injection_points, injection_span_m, injection_floors, generator, cable_min, activation, monitored, tested. lobby_pa when the lobby is pressurised too |

- activation is automatic (fire alarm), remote (manual) or none.
- opening is open (permanent), automatic, manual, both or fixed (cannot be opened).
- A system with a defect still counts for its space, but the defect stays until it is corrected. A new system does not repair it.
- The program proposes the smallest set of new systems with the best result, up to max_new_systems (default 3).
- In reviews, design_size means the regulation gives no size and an engineer must calculate it.

## Values for Türkiye

The [2007 regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) is in force until 1 January 2028. The [2026 regulation](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) replaces it on that date. Both were checked in December 2026. Building permits applied for before that date can still follow the 2007 rules on request (2026, provisional art. 4). Existing buildings keep the 2007 rules for this analysis (2026, art. 141). Confirm the choice with the authority.

| Rule | 2007 | 2026 |
|---|---|---|
| Closed car park, mechanical exhaust | Over 2000 m² total, 10 air changes per hour (art. 60, 88) | Over 1000 m², 300 L/min for each m² (art. 60) |
| Boiler room, mechanical exhaust | Over 2000 m², 10 air changes per hour (art. 88) | No area rule |
| Basement storage, mechanical exhaust | Over 2000 m² total, 10 air changes per hour (art. 88) | Over 2000 m², 300 L/min for each m², 500 with dust (art. 89) |
| Car park with car lift | Natural or mechanical (art. 60) | Mechanical (art. 60) |
| Shelter over 100 m², atrium | Natural or mechanical (art. 59, 24) | The same |
| Halls and corridors | Over 51.50 m structure height (art. 87) | The same for escape routes (art. 88) |
| Internal hotel corridor | Natural, mechanical or smoke stops (art. 50) | The same |
| Stair pressurisation | Stair over 30.50 m. Dwellings over 51.50 m structure height. More than 4 basements (art. 89) | Stair over 21.50 m, in dwellings 30.50 m. More than 4 basements (art. 90) |
| Other escape stairs | Opening window or permanent roof vent (art. 89) | Vent of 0.025 × stair area, automatic and manual (art. 90) |
| Lift shaft | Vent of 0.025 × shaft area, at least 0.1 m², or pressurisation (art. 62) | The same from 4 connected floors |
| Firefighting lift shaft | Pressurised (art. 63, 89) | Pressurised (art. 63, 90) |
| Pressure | 50 Pa with doors closed, 15 Pa with doors open, door force up to 110 N, 1 m/s through open doors (art. 89) | EN 12101 series. Enter the report in standard_basis |
| Air injection | Several points in stairs over 25 m. Two points at least half the stair height apart. Over 51.50 m structure height at most every 3 floors | The same, from 21.50 m |
| Air intake | From outside, 5 m from exhausts, with a smoke detector that stops the fan | The same |
| Fan supply | Generator and 60 minute cable (art. 85) | 60 minute cable (art. 84) |
| Kitchen exhaust | Independent, outlet 5 m from intakes, 50 cm from combustibles, no fire damper (art. 88) | The same (art. 89) |

- Existing buildings need pressurisation when the stair is over 51.50 m or serves more than 4 basements (art. 155, 163), and in dwellings under art. 158. Stairs over 30.50 m need ventilation. Lift shafts follow the same vent rule (art. 160). Shortfalls in other spaces, and for a firefighting lift, are advice and drawn in amber. Fan supply and monitoring are listed for review there.
- For other countries leave out regulation. Enter required as none, any or mechanical for spaces, and none, vent or pressure for shafts, with needed_m3h or needed_vent_m2. Pressurisation needs rules with closed_pa, open_pa, door_force_n and velocity_ms.
- When the same stair ID is in the stair model, its ventilation must be pressurised in both or in neither.
- Check by hand the make-up air, fan temperature class, duct material and routes, smoke curtains and reservoirs, smoke movement in atriums, dust and gas ventilation, and the choice between a lobby and pressurisation in new dwellings from 30.50 to 51.50 m (2007, art. 48). Check compartment crossings and dampers with the [compartment guide](compartments.md).

## Drawing layers

| Layer | Content |
|---|---|
| smokecontrol-existing | Spaces with existing and required airflow, shafts as squares, fans and vents. Green when sufficient, red with the reason when not |
| smokecontrol-proposed | Proposed fans and vents and the new totals, blue |
| smokecontrol-gaps | Summary and rings at systems to correct |

Use label_mm at the top level to move a space label. existing-draft.svg contains credited systems only. Set mode to inventory with empty eligible when the data is not verified. Keep review.svg out of posted plans. Authorized engineer approval is still required.

## Software test

Save as models.json. Values are for testing only. The car park needs 64800 m³/h on this floor and fan F1 moves 40000. Fan X adds 32000. Pressurisation fan P1 still has to be raised from 40 to 50 Pa.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"smokecontrol",
  "country":"TR",
  "lang":"en",
  "floor":"B1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"m.60, 88, 89",
  "mode":"analysis",
  "review_label":[45,205],
  "scale_denominator":300,
  "regulation":"2007",
  "systems_verified":true,
  "sites_screened":true,
  "building":"new",
  "dwelling":false,
  "structure_height_m":40,
  "nodes":{"F1":[60,90],"P1":[250,80],"X":[200,150]},
  "confirmed":["F1","P1"],
  "credited":["F1","P1"],
  "eligible":["X"],
  "spaces":{
    "OT":{"type":"parking","outline_mm":[[40,70],[240,70],[240,190],[40,190]],"height_m":3,"total_area_m2":2400}},
  "shafts":{
    "M1":{"type":"stair","at_mm":[295,80],"height_m":36,"basements":0,"area_m2":18}},
  "systems":{
    "F1":{"type":"exhaust","serves":{"OT":40000},"independent":true,"outside":true,"generator":true,"cable_min":60,"activation":"automatic","monitored":true,"tested":true},
    "P1":{"type":"pressure","serves":["M1"],"closed_pa":40,"open_pa":15,"door_force_n":110,"velocity_ms":1,"relief":true,"intake_outside":true,"intake_gap_m":5,"intake_detector":true,"manual_switch":true,"injection_points":2,"injection_span_m":20,"generator":true,"cable_min":60,"activation":"automatic","monitored":true,"tested":true},
    "X":{"type":"exhaust","serves":{"OT":32000},"independent":true,"outside":true,"generator":true,"cable_min":60,"activation":"automatic","monitored":true,"tested":true}}
}]
```

# Exit count and widths

Complete the dimension check first. Prepare a clean base SVG in millimetres as described in the [equipment workflow](equipment.md). Set scope to floor for a whole floor or room for one undivided space. This screen covers occupant load, exit count, clear widths and basic door conditions. Check stair capacity across floors, fire resistance and [travel distance](travel.md) separately.

1. List every occupied space in spaces with its use and measured area. For Türkiye enter area_basis as net or gross exactly as the table requires. Use persons where the head count is known. The larger of the two counts. Give uses outside the table, such as apartments, use other with a documented head count. Exclude toilets, stores and similar shared rooms only with excluded_basis (art. 31/6). Set spaces_verified after checking that no space is missing.
2. List site-confirmed exits in confirmed and only usable ones in credited, under the same conditions and IDs as the travel analysis. Running both models together requires the same credited list.
3. Describe the whole way out in parts, in order, using measured clear widths. Types are final_door, door, stair and corridor. Measure a single leaf between frame and leaf open at 90 degrees, not the nominal size. For stairs include up to 80 mm of handrail projection. The narrowest part sets the capacity of the exit.
4. Doors need leaves, height_cm, opens_outward and panic. Add stair_discharge for a door from a stair to the outside. Corridors need serves_rooms. In existing buildings mark spiral stairs with shape spiral.
5. Exits that lead to one stair or passage share a group. Describe the shared part under groups. They count as one exit.
6. Put screened new exits with their planned widths in eligible.

## Checks

- Capacity is the sum over independent exits and must cover the full load. Fractions of a person are kept. The program does not round widths to whole 50 cm units.
- Where two exits are required in a new building, two of them must each carry at least half the load (art. 33/4).
- Existing exits below a minimum width need widening. A new exit cannot correct them. needed_cm gives the width to aim for at each part.
- The program proposes the smallest set of candidates that gives the best result, up to max_new_exits (default 3).
- capacity_without_largest shows what remains if the largest exit is lost. It is information only.
- reviews are open questions, not failures.

## Values for Türkiye

From the [fire regulation](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5), checked against the consolidated text in December 2026. Confirm the current text and project date before use.

| Rule | building new | building existing |
|---|---|---|
| Total width | Load ÷ people per unit × 50 cm (art. 32–33) | Load × 0.4 cm, at most 200 cm per exit (art. 148, 150) |
| Exits | 2 on a floor. 2 over 50 people, or over 25 at high hazard. 3 over 500, 4 over 1000 (art. 39) | 2 over 60, or over 25 at high hazard. 3 over 600, 4 over 1000 (art. 150) |
| Stairs and corridors | 80 cm. 100 from 50 people, 150 over 500, 200 over 2000. High-rise 120 (art. 33) | Stairs 60 cm, 70 over 60 people, spiral 10 more. Health and primary schools 100, straight only (art. 148) |
| Corridors serving rooms | 110 cm. Hospitals 200 (art. 33, 49) | Not set |
| Doors | 80 × 200 cm, single leaf up to 120 (art. 47) | 70 × 190 cm (art. 157) |
| Door swing and panic hardware | Outward over 50 people. Panic hardware over 100 people and at stair discharge (art. 47) | Same (art. 157) |
| Exit separation in one room | 1/2 of the diagonal, 1/3 with sprinklers (art. 39/3) | 1/3, 1/4 with sprinklers (art. 150) |

People per 50 cm unit, Annex 5/B

| occupancy | Final door | Other doors | Stairs | Corridors |
|---|---|---|---|---|
| `high_hazard`, `dormitory`, `hotel`, `apartment` | 50 | 40 | 30 | 50 |
| `industrial`, `retail`, `office`, `parking_storage`, `education`, `assembly` | 100 | 80 | 60 | 100 |
| `health` | 30 | 30 | 30 | 30 |

Occupant load, Annex 5/A

| use | Space | m² per person | Area |
|---|---|---|---|
| `conference` | Conference, restaurant, cinema, waiting halls | 1.5 | net |
| `dance_seated` | Bars and clubs, seated | 1 | net |
| `dance_standing` | Bars and clubs, standing | 0.5 | net |
| `exhibition` | Exhibition, studios | 1.5 | net |
| `terminal` | Terminal waiting halls | 3 | net |
| `classroom` | Classrooms, seminar and computer rooms | 1.5 | gross |
| `reception` | Reception, waiting areas, atrium floor | 3 | gross |
| `sports_hall` | Multipurpose sports halls | 3 | gross |
| `shop` | Shops, supermarkets | 5 | gross |
| `gallery_workshop` | Galleries, museums, workshops | 5 | gross |
| `fitness_reading` | Fitness, reading rooms | 5 | gross |
| `office` | Offices, public libraries | 10 | gross |
| `student_bedroom` | Student bedrooms | 10 | gross |
| `production` | Production, packaging | 10 | gross |
| `ward` | Hospital bedrooms, nurse rooms | 20 | gross |
| `kitchen_laundry` | Kitchens, laundries | 10 | gross |
| `hotel_bedroom` | Hotel bedrooms | 20 | gross |
| `lab_pharmacy` | Hospital laboratories, pharmacies | 20 | gross |
| `clinic_student_lab` | Clinics, student laboratories | 5 | gross |
| `storage_plant` | Storage, plant rooms | 30 | gross |
| `parking` | Parking | 30 | gross |

- Mixed uses follow the strictest occupancy (art. 31/5).
- A floor needs two exits even at low occupancy. Enter single_exit_basis only after confirming every condition of the exception, for example articles 48, 50 or 52, or 158 and 159 for existing buildings. It does not lift the occupant threshold except in apartments.
- Set high_rise true for buildings over 21.50 m building height or 30.50 m structure height. Set hospital false for care homes that are not hospitals. Set young_pupils true for existing nurseries and primary schools.
- Article 33 can be read to apply the 100, 150 and 200 cm steps to doors as well. Doors that meet article 47 but not that step appear as route_class in reviews for the engineer.
- A room that needs two exits also needs scale_denominator and diagonal_m. Straight-line separation is taken from the exit positions.
- For other countries enter rules with required_count, half_load, cm_per_person and minimum_cm for all four part types. Give each space m2_per_person or persons and cite the provision in rule.

### 2026 regulation

Set regulation to 2026 for new projects under the [new text](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf). See the [equipment guide](equipment.md) for the choice.

| Rule | 2026 |
|---|---|
| Doors | 90 × 210 cm. Single leaf up to 120. In a double door the wider leaf must be 90 to 120 cm (art. 33, 47). Enter it as leaf_cm |
| Corridors | 120 cm wide and 220 cm high. 150 to classrooms, 200 to patients (art. 33) |
| Stairs | 100 cm, high-rise 120. No steps by number of people (art. 33) |
| Panic hardware | Every final exit, and every door of a stair, protected corridor or lobby, for any number of people (art. 47/5) |
| Door swing | Outward over 50 people (art. 47/2) |
| Exits, half load, separation | Same values as in 2007 (art. 33, 39) |
| People per 50 cm | Same as in 2007, except 15 on stairs in `health` (Annex 6) |

- Doors other than final_door need protected. True means a stair, lobby or protected corridor door. stair_discharge is not used.
- Corridors need height_cm. serves_rooms means classrooms in education and patient rooms in health. hospital is not used.
- Revolving and sliding doors do not count as exits (art. 47/1). Stairs over 200 cm need handrails that divide them into parts of 100 to 160 cm (art. 33/5). Stairs inside a dwelling need 90 cm.
- For outpatient centres use occupancy retail.

Occupant load uses net area for every space (Annex 5). Enter area_basis net. The table above changes as follows:

| use | Space | m² per person |
|---|---|---|
| `terminal` | Terminal waiting halls | 1.5 |
| `recreation` | Rest, play and activity rooms | 1.5 |
| `tribune` | Tribune seating, orchestra pit | 1.5 |
| `fitness` | Fitness, indoor pools, spa. Replaces fitness_reading | 5 |
| `reading` | Libraries, reading rooms | 10 |
| `archive_ticket` | Archives, ticket areas | 10 |
| `hotel_bedroom` | Hotel bedrooms | 15 |
| `dwelling` | Homes | 15 |
| `pharmacy_theatre` | Pharmacies, operating theatres. Replaces lab_pharmacy | 7.5 |
| `laboratory` | Laboratories | 20 |

## Drawing layers

| Layer | Content |
|---|---|
| width-existing | Current exits with capacity. Green when sufficient, red with the short part when not |
| width-proposed | Proposed exits, blue |
| width-gaps | Load, capacity and exit count, with red rings at exits to correct |

existing-draft.svg contains credited exits only. Proposals from the travel and width models are independent. Credit the combined set in a trial copy and run both again before recommending it. Set mode to inventory with empty eligible when widths are not verified. Keep review.svg out of posted plans. Authorized engineer approval is still required.

## Software test

Save as models.json. Values are for testing only. 150 people use a 100 cm and a 60 cm stair. X restores the load split. The 60 cm stair still has to be widened to 100 cm.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"width",
  "country":"TR",
  "lang":"en",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5",
  "mode":"analysis",
  "review_label":[45,160],
  "spaces_verified":true,
  "sites_screened":true,
  "scope":"floor",
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "high_rise":false,
  "nodes":{"E1":[40,100],"E2":[240,100],"X":[200,190]},
  "spaces":{"open":{"use":"office","area_m2":1500,"area_basis":"gross"}},
  "confirmed":["E1","E2"],
  "credited":["E1","E2"],
  "eligible":["X"],
  "exits":{"E1":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]},
    "E2":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":60}]},
    "X":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]}}
}]
```

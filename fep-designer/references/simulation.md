# Evacuation simulation

People at refuges remain inside. A scenario with rescue_pending has no complete evacuation time. Purple dots identify people awaiting rescue.

This step moves every person through a network of rooms, corridors, doors and stairs and estimates when each floor and the building are empty. It shows queues, compares existing and proposed exits and plays the evacuation on the plan. The result is an estimate for the engineer. It is not a certificate.

1. Finish the [travel, width and stair analyses](equipment.md) first. Use the same people, exits and clear widths.
2. Make one model for the whole building. Verify widths, lengths and people on site or on dimensioned drawings, then set network_verified and loads_verified to true.
3. Ask the engineer for detection, alarm and start times and for the time available. Never invent them.
4. Run the program, open evacuation.html, choose a scenario and play it. Give it to the engineer with the drawings.

```sh
python scripts/simulate.py building.json results
```

## Model

| Field | Meaning |
|---|---|
| floors | Sheet size in mm per floor. Optional base is an SVG, PNG or JPG plan of that size, relative to the model file |
| nodes | Floor and position in mm on the sheet |
| links | Two nodes, type (door, corridor, stair, ramp) and clear width_cm. Everything but a door needs the measured walking length_m. A stair also needs riser_mm and tread_mm, with its length along the slope |
| exits | Nodes where people are safe |
| refuges | Nodes where people wait for rescue. They are not counted as evacuated |
| spaces | Node, persons, inner_m (longest walk inside the space), start_s (first and last person to move after the alarm) and optional speed_factor and to |
| timing | detection_s, alarm_s and their source |
| available_s | Optional. Seconds for building and/or a floor, margin_s and the source. Without it there is no comparison |
| scenarios | id and the blocked exits, links or nodes |
| candidates | Screened proposals: new links and exits, or widths_cm for a wider existing link |

- Test the loss of every exit in turn. The report names exits that no scenario blocks.
- Enter slower people as their own space with a lower speed_factor. Send people who cannot use stairs to a refuge with to and plan their rescue separately.
- to assigns everyone in a space to exits or refuges, for example {"E1":40,"E2":60}. Someone whose exit is blocked takes the nearest open one. Someone whose refuge is blocked has no way out.
- Separate groups may not use one link in opposite directions. Change the assignment or split the model.
- One model holds up to 5000 people.

## Calculation

- Speed and flow follow the hydraulic model in [CFPA-E Guideline 19:2023](https://cfpa-e.eu/app/uploads/2022/05/CFPA_E_Guideline_No_19_2023-F.pdf), tables 9 to 11: 1.40 for level routes and 1.00 to 1.23 for stairs, a = 0.266 m² per person. Free walking is 1.19 m/s on the level.
- Effective width is the clear width minus 15 cm on each side of doors and stairs and 20 cm on each side of corridors and ramps.
- A link full at 3.5 people per m² holds back the people behind it. People at a merge enter in order of arrival.
- The last person to move is also the one furthest from the exit of the space.
- People take the nearest open exit by walking time. Exits at most 5 s further away are shared by capacity. This 5 s is a rule of this program, not of a standard. Change it with share_within_s and run it again to see how much it matters.
- Steeper stairs than 191/254 mm have no published value here. The engineer enters k and k_basis.

Smoke, heat, panic, people turning back, firefighters coming in and doors that jam are not modelled. The result is the same on every run and has no statistical spread. Use a specialist program where the engineer needs those effects.

## Result

- Times run from the start of the fire. A floor is clear when everyone who started there has entered a stair or left.
- An excess over the available time minus the margin is red. The program then proposes the fewest candidates, at most three, that remove it in all scenarios. If none is enough it shows the best option and says so.
- No time limit for evacuation was found in the Turkish regulations of 2007 and 2026. They limit distance, width and exit count. A short time does not excuse a shortfall in those analyses.
- Queues are information, not a fault by themselves.
- evacuation.json holds the same results. The files show weak points of the building. Share them only with those who need them.

## Software test

Save as building.json. Values are for testing only. When E1 is lost, the first floor has to use the same stair and cross the ground floor. Exit X gives it a second way out.

```json
{
  "kind":"evacuation",
  "lang":"en",
  "project":"Sample office",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "network_verified":true,
  "loads_verified":true,
  "scale_denominator":200,
  "floors":{
    "L1":{"size_mm": [297, 210]},
    "L0":{"size_mm": [297, 210]}},
  "nodes":{
    "A1":{"floor": "L1", "at": [100, 100]},
    "S1":{"floor": "L1", "at": [220, 100]},
    "L1a":{"floor": "L1", "at": [224, 100]},
    "X":{"floor": "L1", "at": [60, 100]},
    "P":{"floor": "L1", "at": [64, 100]},
    "S0":{"floor": "L0", "at": [224, 100]},
    "A0":{"floor": "L0", "at": [150, 100]},
    "E1":{"floor": "L0", "at": [230, 100]},
    "E2":{"floor": "L0", "at": [64, 100]},
    "H0":{"floor": "L0", "at": [70, 100]}},
  "links":{
    "C1":{"nodes": ["A1", "S1"], "type": "corridor", "width_cm": 150, "length_m": 24},
    "D1":{"nodes": ["S1", "L1a"], "type": "door", "width_cm": 90},
    "ST":{"nodes": ["L1a", "S0"], "type": "stair", "width_cm": 120, "length_m": 9, "riser_mm": 170, "tread_mm": 290},
    "D0":{"nodes": ["S0", "E1"], "type": "door", "width_cm": 100},
    "C0":{"nodes": ["A0", "H0"], "type": "corridor", "width_cm": 150, "length_m": 16},
    "C2":{"nodes": ["A0", "S0"], "type": "corridor", "width_cm": 150, "length_m": 14.8},
    "D2":{"nodes": ["H0", "E2"], "type": "door", "width_cm": 100}},
  "exits":["E1", "E2"],
  "spaces":{
    "office1":{"node": "A1", "persons": 120, "inner_m": 12, "start_s": [30, 90]},
    "office0":{"node": "A0", "persons": 60, "inner_m": 10, "start_s": [30, 90]}},
  "timing":{"detection_s": 60, "alarm_s": 30, "basis": "test"},
  "available_s":{"building": 390, "L1": 330, "margin_s": 60, "basis": "test"},
  "scenarios":[{"id": "All exits open"}, {"id": "E1 lost", "blocked": ["E1"]}, {"id": "E2 lost", "blocked": ["E2"]}],
  "candidates":{"X": {"basis": "test", "links": {"CX": {"nodes": ["A1", "P"], "type": "corridor", "width_cm": 150, "length_m": 7.2}, "DX": {"nodes": ["P", "X"], "type": "door", "width_cm": 100}}, "exits": ["X"]}}
}
```

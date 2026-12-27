# Voice alarm control and indicating equipment

Use the [equipment workflow](equipment.md) with a dimensioned drawing and a clean SVG in sheet mm. VACIE is a project marker. Review one coordinated controller network per model.

1. Verify scale and convert DWG to dimensioned DXF or PDF first. Scan symbols, blocks and labels. Use --template with a cropped custom symbol when needed. Confirm each hit against the equipment schedule, rack layout, routing diagram and site. Exclude legend entries, ordinary PA racks, fire alarm panels and microphone stations. For integrated systems verify both functions and avoid counting the same hardware twice. Record installed IDs in confirmed and verified available IDs in credited.
2. For Türkiye check [Article 81](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) for applicability, automatic messages, live announcements from the fire centre, evacuation phases and automatic emergency override of normal broadcasts. Verify the alarm interface, fault supervision, backup power, operating access, cooling, cable paths and rack space. Document each conclusion in basis. The script reads these checks from project data. It cannot test physical operation. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).
3. Without verified routing, capacities or compatible sites use mode inventory and eligible [] and omit analysis fields. For coverage, reconcile line IDs with the [speaker assessment](speakers.md). Enter the total connected tap load in load_w for each line, its zone and a review point on this sheet. Include remote floors and other loads sharing the equipment. Do not infer loads from icon counts.
4. Model each controller with its dedicated amplification. Use verified usable watts after allowances in available_w and per-output limits in outputs_w. Enter max_zones from the design. Do not count shared or standby amplification twice. Refer pooled, redundant or dynamically switched outputs for separate engineering review. Include all required simultaneous and phased zone combinations in scenarios. Set routing_verified after checking the complete activation matrix.
5. Generate eligible sites from the surveyed installation space. Confirm sites_screened. Map each routed line to one controller and one output in routes. Use one aggregated line per output. For each option give the full revised routing, all additional IDs and verified compatibility. The script picks the first complete passing option when the current arrangement has a gap. It never merges options.
6. Inspect before, trials and after_if_installed in coverage.json for missing lines, affected lines, faults and scenario loads. Review vacie-existing, vacie-proposed and vacie-gaps in review.svg. Rings mark affected units and line review points. existing-draft.svg omits proposals and controllers failing baseline checks. Verify shared resources, message delivery, acoustic coverage, battery autonomy, failure modes and commissioning separately. Obtain authorized engineer approval.

## Synthetic test

Save the array as models.json and use a new output folder. These values are test inputs only. A serves L1. The proposal routes missing line L2 to B. To test simultaneous overload, add "L2":["A","2"] to the baseline routes. The all-zone load becomes 110 W against 90 W available on A.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind vacie --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind vacie --block VACIE_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"vacie","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"routing_verified":true,
  "nodes":{"A":[50,90],"B":[100,90],"P":[50,110],"Q":[100,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],
  "lines":{"L1":{"zone":"east","load_w":60,"point":"P"},
           "L2":{"zone":"west","load_w":50,"point":"Q"}},
  "scenarios":{"all":["east","west"],"east_only":["east"]},
  "controllers":{
    "A":{"basis":"test","access":true,"power_backup":true,"supervision":true,
         "alarm_interface":true,"automatic_message":true,"live_mic":true,
         "emergency_priority":true,"max_zones":2,"available_w":90,"outputs_w":{"1":75,"2":75}},
    "B":{"basis":"test","access":true,"power_backup":true,"supervision":true,
         "alarm_interface":true,"automatic_message":true,"live_mic":true,
         "emergency_priority":true,"max_zones":1,"available_w":60,"outputs_w":{"1":60}}
  },
  "routes":{"L1":["A","1"]},
  "options":[{"add":["B"],"compatible":true,"routes":{"L1":["A","1"],"L2":["B","1"]}}]
}]
```

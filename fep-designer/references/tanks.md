# Fire water tanks

Follow the [equipment workflow](equipment.md) with a dimensioned drawing and clean SVG in sheet mm. FWT is a project marker. Review one verified supply network and demand scenario per run. Never pool unrelated networks or count a shared tank twice.

1. Verify dimensions and convert DWG to dimensioned DXF or PDF if needed. Scan each sheet. Use --template with a cropped symbol for custom raster legends. Confirm hits against the tank schedule, sections, piping schematic and field records. Exclude duplicate labels, keys and domestic-only tanks. Record installed IDs in confirmed and verified available IDs in credited.
2. If demand, tank levels or connections are uncertain, use mode inventory, eligible [] and omit analysis fields. Do not infer capacity from plan area or the pump nameplate.
3. In coverage mode document demand.basis. Use method hydraulic with approved required_m3 whenever available. For Türkiye review [Articles 91–92 and Annex 8](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) including supply reliability, mains performance and exceptions. For combined or cabinet_only preliminary checks enter documented simultaneous flow_lpm and minutes. The script multiplies flow by duration and divides by 1,000. It checks minimum durations of 30, 60 and 90 minutes for low, medium and high hazard. Verify applicable combined flows and cabinet-only exceptions separately.
4. For Türkiye use hydraulic results for hydrant_only, special_hydrant and other systems. The first two check volume floors of 171 m³ (1,900 L/min for 90 minutes) and 342 m³ (5,700 L/min for 60 minutes under Article 7(12)) respectively. Verify flow and duration separately. Record the applicable jurisdiction and technical basis for any other project. With regulation 2026 hydrant_only also needs hazard, and the floor is 57 m³ for low, 114 for medium and 171 for high (2026, art. 94).
5. Document each physical tank once. gross_m3 is total volume, fire_m3 is the protected firefighting allocation before losses and unusable_fire_m3 is the inaccessible part of that allocation only. Credit their difference. Check actual water levels, suction limits, isolation from other uses, pump connectivity, simultaneous availability and maintenance scenarios. Never deduct losses twice or credit unverified refill.
6. Generate eligible sites from measured footprints. Check structural suitability, access, maintenance clearances, suction and connections. Document evidence in basis before confirming the flags. Set network_verified and sites_screened only after review. List compatible groups of additions in options, preferred first. The script proposes the first group satisfying the entire shortfall. It never merges alternatives.
7. Inspect before and after_if_installed in coverage.json, including usable_m3, shortfall_m3, issues and excluded. In review.svg check tank-existing, tank-proposed and tank-gaps. Rings identify excluded tanks and unresolved demand at review_node. existing-draft.svg includes only credited tanks passing the checks in coverage mode. A zero deficit verifies volume arithmetic only. Require separate hydraulic and structural checks, field verification and authorized engineer approval.

## Synthetic example

Save the array as models.json and use a new results directory. These are test inputs only. Demand is 120 m³. A provides 90 m³ of usable reserve and B is proposed for the 30 m³ deficit.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py site.pdf --kind tank --page 1
uv run --with ezdxf python scripts/find_call_points.py site.dxf --kind tank --block FWT_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"tank","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"network_verified":true,"review_node":"R",
  "demand":{"method":"preliminary","system":"combined","hazard":"medium",
            "flow_lpm":2000,"minutes":60,"basis":"test"},
  "nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "tanks":{
    "A":{"gross_m3":150,"fire_m3":100,"unusable_fire_m3":10,"basis":"test",
         "protected_reserve":true,"connected":true,"suction":true,"access":true,"structure":true},
    "B":{"gross_m3":35,"fire_m3":35,"unusable_fire_m3":5,"basis":"test",
         "protected_reserve":true,"connected":true,"suction":true,"access":true,"structure":true}
  }
}]
```

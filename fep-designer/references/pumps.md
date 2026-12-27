# Fire pump sets

Follow the [equipment workflow](equipment.md) for a dimensioned plan and clean SVG in sheet mm. FP is a project marker. Analyse one independent pump set and one demand scenario per run. Keep separate networks and pressure zones separate.

1. Verify scale and convert DWG to dimensioned DXF or PDF if needed. Scan blocks, text and symbols. Use --template for a cropped legend sample. Cross-check the schematic, nameplates, schedule and site. Remove room labels, controls, duplicates and domestic pumps. Record installed IDs in confirmed and verified available IDs in credited. Identify duty, standby and jockey roles in the legend. Jockey units maintain pressure and receive no firefighting flow credit.
2. Without approved demand, pump curves or site evidence, set mode to inventory with eligible [] and omit analysis fields. No proposals or capacity estimates are made. Never derive demand from the drawing alone.
3. In coverage mode use demand_lpm and required_head_m from the hydraulic design. Document the operating point and curve source in basis. Supply each pump's usable flow in L/min at the same head in metres. Verify individual and parallel operation against the system curve and suction conditions before setting parallel_operation_verified. Never add unrelated nameplate flows.
4. For Türkiye review [Article 93](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21). The script screens shutoff head up to 140% of rated head, head at 150% flow of at least 65% of rated head and credited flow up to 130% of rated flow at the required pressure. For one duty pump it looks for a standby matching rated flow and head with sufficient operating flow. For multiple duty pumps it screens at least half the duty capacity using both rated and operating flows. These conservative checks require engineering review. Elsewhere provide minimum_standby_lpm and verify local criteria separately. With regulation 2026 the credited flow may reach 150% of rated flow (2026, art. 95).
5. Generate eligible sites from measured plant-room clearances and pipe layouts. Check servicing and removal access, suction, power reliability and independence, auxiliary valves, individual panels and pressure switches. Verify ventilation, drainage, emergency lighting and drive-specific temperature provisions. Document evidence before setting access, suction, power, controls, room and sites_screened. Assess interactions within each option.
6. List complete compatible additions in options, preferred first. Each option is a list of candidate IDs. The script selects the first passing set if existing capacity or standby is deficient. It never combines separate options. Recheck each duty and failure scenario. Keep unresolved needs visible at review_node. Inspect excluded, issues, before and after_if_installed in coverage.json.
7. Inspect pump-existing, pump-proposed and pump-gaps in review.svg. Rings mark excluded units and outstanding capacity checks. existing-draft.svg contains only credited units passing the screen in coverage mode. Check overlap and labels. Independently verify hydraulic calculations, combined performance, water supply and field tests. Obtain authorized engineer approval.

## Synthetic test

Save the array as models.json and use a new results folder. All values are test fixtures. A remains installed and B is proposed as standby.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py plant.pdf --kind pump --page 1
uv run --with ezdxf python scripts/find_call_points.py plant.dxf --kind pump --block FP_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"pump","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"parallel_operation_verified":true,"review_node":"R",
  "demand_lpm":1000,"required_head_m":60,
  "nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "pumps":{
    "A":{"role":"duty","basis":"test","access":true,"suction":true,"power":true,
         "controls":true,"room":true,"rated_lpm":1000,"at_head_lpm":1000,
         "at_head_m":60,"rated_head_m":60,"shutoff_m":72,"head_150_m":42},
    "B":{"role":"standby","basis":"test","access":true,"suction":true,"power":true,
         "controls":true,"room":true,"rated_lpm":1000,"at_head_lpm":1000,
         "at_head_m":60,"rated_head_m":60,"shutoff_m":72,"head_150_m":42}
  }
}]
```

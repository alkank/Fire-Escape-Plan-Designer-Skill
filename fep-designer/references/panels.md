# Fire alarm panels

Follow the [equipment workflow](equipment.md) with a dimensioned drawing and a clean SVG in sheet mm. FACP is a project marker. Use one verified system with a single main panel per analysis. For distributed systems or panels on different sheets, inventory separately and reconcile the complete network manually.

1. Check scale and convert DWG to dimensioned DXF or PDF if needed. Scan symbols, blocks and text. Use --template with a cropped symbol for custom legends. Verify the role of each hit against the legend, alarm schematic and field records. Exclude keys, duplicates, unrelated controls and call points. Record installed IDs in confirmed and verified available IDs in credited. Label main, secondary and repeater roles in the printed key.
2. If site, capacity or staffing data are missing, choose mode inventory and eligible [] and omit the analysis fields. Do not infer monitoring from the room name. A schedule is required for proposals.
3. For Türkiye review [Articles 76–80](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21). Prefer accessible ground-floor sites. Identify who monitors the main panel and where a repeater can be continuously monitored during absences. In periods list every distinct staffing interval including breaks, nights, weekends and holidays. Split at every change. For each room use one consistent ID and list only fully attended intervals in staffed. Confirm schedule_verified after checking the entire operating calendar. Under the 2026 regulation panels are in art. 78 and the related signals in art. 79–81.
4. Build eligible sites after checking access, mounting, readability, mains and backup power, communications and system compatibility. Verify required alarm, fault and supervisory indications and relevant sprinkler, suppression, smoke control and other interfaces. Record evidence in basis before confirming the checks. For each main panel verify the manufacturer's loop, zone, address, output and power limits. Enter device counts and permitted counts in circuits for automatic comparisons. capacity_verified requires separate review of the full design. Confirm sites_screened only after checking the proposed combinations.
5. In coverage mode list complete compatible candidate groups in options, preferred first. The script selects the first group that leaves exactly one usable main panel and covers all periods. During each main-room absence it requires a staffed repeater in a different room. Secondary panels receive no repeater credit. A repeater cannot resolve an overloaded main panel.
6. Inspect issues, excluded, before and after_if_installed in coverage.json. Check monitors and unmonitored against the roster. In review.svg inspect panel-existing, panel-proposed and panel-gaps. Rings flag excluded devices and unresolved monitoring at review_node. Existing-draft output (existing-draft.svg) includes only credited devices passing the checks in coverage mode. Confirm labels, legend and overlap. Verify actual alarm transmission, backup operation and commissioning separately. Obtain authorized engineer approval before use.

## Synthetic test

Save the array as models.json and use a new results directory. All numbers are test inputs. A is monitored during the day and B is proposed for night monitoring in another room.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind panel --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind panel --block FACP_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"panel","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"schedule_verified":true,"review_node":"R",
  "periods":["day","night"],"nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "panels":{
    "A":{"role":"main","room":"entry","staffed":["day"],"basis":"test",
         "accessible":true,"power":true,"compatible":true,"signals_verified":true,
         "capacity_verified":true,"circuits":[{"load":40,"limit":50}]},
    "B":{"role":"repeater","room":"security","staffed":["night"],"basis":"test",
         "accessible":true,"power":true,"compatible":true,"signals_verified":true}
  }
}]
```

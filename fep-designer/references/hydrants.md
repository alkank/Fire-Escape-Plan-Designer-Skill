# Outdoor fire hydrants

Follow the [equipment workflow](equipment.md) with a dimensioned site plan and clean SVG in sheet mm. Use HYD as a project marker. Show existing devices on posted plans only when approved.

1. Verify scale, buildings, gates, barriers, fire lanes and surveyed water points. Convert DWG to dimensioned DXF or PDF first. Scan the site, using --template with a cropped symbol for custom raster legends. Verify every hit against the legend, utility drawings and site records. Exclude keys, notes, cabinets, inlets and duplicates. Put installed IDs in confirmed and only verified usable IDs in credited.
2. For Türkiye check [Article 95](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5&mevzuatTur=21#page=17) for applicability and classify risk explicitly. The spacing screen uses very_high 50 m, high 100 m, medium 125 m and low 150 m as upper bounds. Document stricter project limits. Review the usual 5–15 m building offset as guidance. Record the measured distance in building_m and justify any proposed exception in offset_basis. Verify above-ground units, vehicle approach and clear connections. Other jurisdictions require local project criteria. With regulation 2026 the limits are high 50 m, medium 100 m and low 150 m, there is no very_high class, and the offset is 3–15 m (2026, art. 97).
3. Mark candidate sites near long intervals or access gaps. Verify vehicle manoeuvring, protection against impacts, connection clearance, pipe feasibility, maintenance and compatibility for all candidates. Only then populate eligible, site_checks and sites_screened. Without sufficient inputs use mode inventory, eligible [] and omit analysis fields. Keep unavailable units in the review inventory only.
4. Use coverage for one verified closed perimeter at a time. List ordered node IDs once in perimeter including all sites. Supply measured undirected links in metres including the closing edge. Break links at bends, branches and barriers. Never connect across impassable obstacles. Verify that the project accepts this perimeter measurement method. Include other hose paths as additional links. Set verified_network after checking all paths. For an open or incomplete perimeter, use inventory and request separate review.
5. Set limit_m from an independently documented usable hose deployment length in reach_basis. The script first reduces excess spacing along the circuit, then uncovered network length. It selects only improving candidates and may leave gaps. Compare before and after_if_installed in coverage.json. Broad bands mark excessive intervals and dashed lines mark unreachable lengths in hydrant-gaps. Purple shows initial conditions and orange shows remaining issues. Check excluded and offset_review separately.
6. Inspect hydrant-existing and hydrant-proposed in review.svg. existing-draft.svg includes only credited devices. Zero gaps applies only to the modelled paths. Independently verify required flow, pressure, simultaneous demand, supply, piping, isolation valves and field tests. Obtain authorized engineer approval.

## Synthetic example

Save the array as models.json and use a new results directory. These test values are not design defaults. A remains installed and C is proposed. The initial 160 m circuit becomes two 80 m intervals.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py site.pdf --kind hydrant --page 1
uv run --with ezdxf python scripts/find_call_points.py site.dxf --kind hydrant --block HYD_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"hydrant","country":"TR","lang":"tr","floor":"SITE","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"risk":"high","spacing_m":100,
  "limit_m":40,"reach_basis":"test","perimeter":["A","B","C","D"],
  "nodes":{"A":[50,60],"B":[130,60],"C":[130,140],"D":[50,140]},
  "links":[["A","B",40],["B","C",40],["C","D",40],["D","A",40]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"vehicle_access":true,"connection_clear":true,"above_ground":true,"building_m":8,"basis":"test"},
    "C":{"vehicle_access":true,"connection_clear":true,"above_ground":true,"building_m":9,"basis":"test"}
  }
}]
```

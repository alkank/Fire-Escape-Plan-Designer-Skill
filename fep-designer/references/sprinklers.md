# Sprinkler head review

Use the [equipment workflow](equipment.md) for a dimensioned source and a clean SVG in sheet mm. For Türkiye check [Article 96](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5&mevzuatTur=21#page=17), the applicable TS EN 12845 edition, approved project and product data. Record the applicable rule and evidence. SPK is a project marker. Show heads on an occupant plan only when explicitly required. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).

1. Check dimensions and scale. Convert DWG to dimensioned DXF or PDF and verify again. Scan labels, blocks or images. Use --template for a custom raster legend sample. Check all hits against the ceiling plan, piping drawing, schedule and site. Exclude legends, pipes, valves, notes and duplicates. Preserve real coordinates. Put installed IDs in confirmed and only verified usable IDs in credited.
2. If inputs are incomplete or geometry is unsuitable, use mode inventory with nodes, confirmed, credited and review_label. Omit grid settings and proposals. Report areas outside the model separately.
3. Use coverage only for isolated, unobstructed rectangular sections with a uniform centred layout and identical spacing limits on both axes. Verify hazard, storage, height, slope, head model, orientation, temperature rating, response, deflector clearance, beams, ducts, racks, ceiling voids and pipe feasibility. Refer irregular, obstructed, staggered, sidewall and special applications for separate engineering review.
4. Document the approved grid counts and limit sources in basis. box_mm is left, top, width and height from the sheet origin. grid is columns and rows (maximum 10,000 cells per section). Use horizontal and vertical pitch, half-pitch wall distances and cell area only where this method applies. Assign each installed ID to a section in device_zone. Verify every centre, interactions across boundaries and mounting conditions before setting both verification flags. Do not supply eligible sites.
5. The script compares the design grid to installed locations. Off-centre heads or failed geometry checks hold the whole section. Missing centres become proposed heads. An unavailable installed head stays unresolved without duplicate proposals. Inspect proposal_mm, issues and before/after_if_installed in coverage.json. Unresolved area measures grid cells awaiting review. It cannot establish actual water distribution.
6. Inspect sprinkler-existing, sprinkler-proposed and sprinkler-gaps in review.svg. existing-draft.svg shows credited heads only. Check legend, scale, marker overlap and labels. Require separate hydraulic calculations including supply, flow, pressure and design demand, site verification and authorized engineer approval.

## Synthetic test

Run in the skill folder with a fresh output directory. Save the array as models.json. All values are for testing only. A remains installed and SPK_Z_2_1 is proposed at [85,85] mm.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py ceiling.pdf --kind sprinkler --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind sprinkler --block SPK_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"sprinkler","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","scale_denominator":100,
  "nodes":{"A":[55,85]},"confirmed":["A"],"credited":["A"],"device_zone":{"A":"Z"},
  "review_label":[45,150],"ceiling_verified":true,"sites_screened":true,
  "zones":{"Z":{"box_mm":[40,70,60,30],"grid":[2,1],"unobstructed":true,
    "hazard":"fixture","model":"test","basis":"test","orientation":"pendent",
    "min_spacing_m":2,"max_spacing_m":3,"max_area_m2":9,
    "min_wall_m":0.2,"max_wall_m":1.5}}
}]
```

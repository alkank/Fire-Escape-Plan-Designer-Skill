# Manual fire alarm call points

List all installed IDs in confirmed and the verified usable subset in credited. If credited is omitted the tool assumes confirmed devices are usable. Explicitly inaccessible or off-route call points stay in the review inventory only.

## 1. Confirm the design basis

Apply the [mandatory input check](../SKILL.md) first. Identify jurisdiction, building status, height classification, occupancy, floor count and areas. Verify current official rules, local exceptions, project requirements and applicable standards. ISO 23601 concerns plan design. F005 identifies a manual fire alarm call point. Neither supplies a universal installation distance.

For Türkiye check [BYKHY article 75(2)](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=39) and existing building provisions. Check applicability for high-rise buildings including residential, and for non-residential buildings with more than four storeys or two to four storeys with floor area over 400 m². Do not infer an exemption from these examples. Check escape-route siting, visibility, ease of access and mounting height 110–130 cm. Check same-floor horizontal access from every point against 60 m at most. A lower limit may be appropriate for elderly or disabled users. Document the actual design limit and reason. Outside Türkiye supply the verified local limit. If unknown, stop numerical placement and list pending facts. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).

## 2. Scan locally

Run from the skill folder. Use installed Python packages instead of uv if available. The analysis script needs only Python 3. Use a new output folder.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.png --template crop.png
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --block FA_MCP
python scripts/call_points.py floor.json base.svg results
```

[Scanner](../scripts/find_call_points.py) emits unverified JSON. For multi-page PDFs repeat by page. Rendered PDF positions use top-left pixels at --dpi (150 by default). DXF uses original model coordinates. Read model-space inserts and text, inspect nested blocks, hidden layers and layouts separately. Export DWG to dimensioned DXF or PDF. For PNG, JPEG or PDF use the bundled sign or crop a known site symbol tightly. Set --low and --high to the expected symbol width range in pixels and --score for correlation. Inspect missed, rotated, obscured and monochrome symbols visually. Review even a zero-hit result. Never infer absence from a failed scan.

Exclude legend samples, notes, duplicate hits and other alarms, detectors, emergency stops or extinguishers. Record source page, coordinates, device ID and evidence. Match actual devices to the current site inventory before adding to confirmed. Leave unresolved hits off the occupant sign and list separately. Reproject through the same crop, scale and rotation as the drawing. Do not stamp raw pixel coordinates onto SVG.

## 3. Model one floor

Create the input to [call_points.py](../scripts/call_points.py) from the measured source. This miniature network illustrates fields only. Replace every value. Never use this sample as a floor plan.

```json
{
  "country":"TR","lang":"en","floor":"L1","drawing":"sheet A, rev 3",
  "dimensions":"A-B and B-C measured on drawing, metres",
  "rule":"BYKHY 75(2), check site applicability","limit_m":60,
  "verified_network":true,"review_label":[15,40],
  "nodes":{"A":[30,95],"B":[115,95],"C":[200,95]},
  "links":[["A","B",70],["B","C",70]],
  "confirmed":["A","C"],"eligible":["B"],"escape_route":["A","B","C"],
  "site_checks":{"A":{"height_cm":120,"visible":true,"accessible":true}}
}
```

- Prepare an editable, trusted, clean base from the template, replacing guides with the real drawing. Keep draft and AI notice groups. Use 0 0 viewBox origin, one unit per mm. Exclude old button artwork. Reserve review_label for the review warning.
- nodes maps unique IDs to sheet x,y in mm. Split paths at bends, doors, branches, devices and feasible mounts. links are undirected straight walkable segments with measured horizontal lengths in metres. Never connect through walls, locked passages, other floors or one-way restrictions. Include the furthest occupied points, dead ends and branches inside rooms. Reconcile isolated areas, inaccessible locations and assisted access separately. Set verified_network true only after checking geometry, dimensions, completeness and units. A graph alone cannot prove full area coverage.
- The agent identifies potential sites on documented escape paths, including decision points and exit approaches. Check usable mounting surface, visibility, access and local constraints before including each point in eligible and escape_route. Exclude uncertain sites. confirmed lists verified installed devices. Remove obstructed or out-of-service devices from the access calculation and document them separately. For installed devices record measured height, visibility and access under site_checks. Missing checks remain pending. Inspect off-route flags and any negative result. Run an additional restricted network if needed.

## 4. Review outputs

- coverage.json compares current and hypothetical coverage. Multi-source Dijkstra uses walking distance from both ends and tests the entire interior of every link. Gap offsets are metres from its first node. Null means disconnected. Uncovered metres describe network length, never floor area. The greedy selection maximizes additional covered length at each step. It does not guarantee minimum device count. Report residual gaps and expand verified candidates where appropriate.
- review.svg contains independent Inkscape layers mcp-existing, mcp-proposed (dashed frame and label) and mcp-gaps (purple before, orange remaining). Keep it off public displays. existing-draft.svg omits both analysis layers. Include the actual F005 sign in the legend for verified devices. Add the review legend separately. Render and check overlap, printed size and direction. Move a crowded marker with a leader. Preserve layers in editable output. Export separate PDFs if requested.
- Never count a proposed device as installed until installation and site verification are documented. Require authorized final review and engineer approval. Report evidence, governing provision, assumptions and missing checks.

[Bundled artwork](../assets/F005.svg) from [ISO 7010 F005.svg](https://commons.wikimedia.org/wiki/File:ISO_7010_F005.svg) · MaxxL, Maxi123ID, Clemenspool · Wikimedia Commons, marked public domain. Verify the physical sign, colour and applicable edition independently.

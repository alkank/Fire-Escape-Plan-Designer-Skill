# Fire alarm sounders and strobes

Follow the [equipment workflow](equipment.md) for a dimensioned drawing, clean millimetre SVG, technical review and draft. For Türkiye check [Article 81](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5), applicable standards, accessibility, occupied and sleeping spaces, warning zones and project exceptions. Document the approved criteria in rule. Use FS and VAD as project symbols only. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).

1. Scan siren and strobe independently. Convert DWG to dimensioned DXF or PDF first. Use --template with a cropped symbol for unfamiliar raster legends. Verify candidates against the legend, device schedule and site. Exclude keys, duplicate labels and other beacons. Link combined devices with the same ID and coordinates in both models. Offset overlapping markers via marker_mm. Count a combined unit once when reconciling quantities.
2. Place installed IDs in confirmed, verified operational IDs in credited. If evidence is missing use mode inventory with eligible [] and omit points, checks and sites_screened. No coverage is inferred.
3. Generate eligible locations at approved mounting surfaces near unresolved occupied areas. Check height, orientation, obstructions, access, zone activation, simultaneous operation, electrical load, backup power and compatibility before setting sites_screened. Sample critical receivers including remote rooms and closed-door conditions. Record locations in sheet mm. Use separate runs for distinct scenarios.
4. For sirens supply measured or validated predicted levels at each listener, including losses. Record the source, tone, measurement height and conditions in basis. Each device must individually reach the greater of min_dba and ambient_dba plus margin_db to receive credit. Do not use catalogue output as received level. Independently verify combined sound levels, upper limits and commissioning measurements. For Türkiye enter height_m 1.5 and space (sleep, bath, shower or other) at every listener. Allow at least 15 dBA above ambient and at least 75 dBA for sleeping, bath and shower areas. Record each usable or candidate sounder output at 3 m in level_3m_dba (75–120 dBA). Use inventory if unknown.
5. For strobes check each receiver at height_m against the [product coverage volume](https://www.eaton.com/gb/en-gb/products/safety-security-emergency-communications/alarms-and-signaling-devices/en-54-23-specifying-tool.html), actual mounting category, orientation, sight obstructions and ambient light. Record model, settings and evidence in basis. All three booleans must pass. Verify synchronization separately. Do not infer visual coverage from audibility or distance.
6. Omit unknown device-point pairs. The script first checks credited devices and repeatedly proposes the eligible site covering the most remaining points. Review flags (unresolved) and pending (missing evidence among active devices) in coverage.json before and after_if_installed. These are point checks only. Reconcile combined proposals and recheck the complete design with an authorized engineer. Keep review.svg separate from existing-draft.svg. Include verified devices on occupant plans only if required.

## Synthetic example

Run from the skill folder with a new results directory. Values are software fixtures, never design criteria. Save the array as models.json. Expect siren C and strobe D on independent proposal layers. The existing combination A appears in both inventories.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind siren --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind strobe --block VAD_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"siren","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","sites_screened":true,
  "nodes":{"A":[60,90],"C":[100,90],"P":[95,110]},"review_label":[45,150],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "level_3m_dba":{"A":86,"C":90},
  "points":{"P":{"height_m":1.5,"space":"other","ambient_dba":55,"margin_db":15,"min_dba":65}},
  "checks":{"A":{"P":{"received_dba":69,"basis":"test"}},
            "C":{"P":{"received_dba":70,"basis":"test"}}}
},{
  "kind":"strobe","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","sites_screened":true,
  "nodes":{"A":[60,90],"D":[140,90],"Q":[140,110]},"review_label":[45,150],
  "marker_mm":{"A":[75,90]},"confirmed":["A"],"credited":["A"],"eligible":["D"],
  "points":{"Q":{"height_m":1.5}},
  "checks":{"A":{"Q":{"inside_volume":true,"clear_view":false,"ambient_ok":true,"basis":"test"}},
            "D":{"Q":{"inside_volume":true,"clear_view":true,"ambient_ok":true,"basis":"test"}}}
}]
```

# Standpipe hose outlets

Use the [equipment workflow](equipment.md) with a dimensioned floor drawing and a clean SVG in sheet mm. FHO is a project marker for an outlet from which firefighters or trained personnel draw water. An FDC feeds water into the system.

1. Check scale against dimensions. Convert DWG to dimensioned DXF or PDF first. Scan each floor separately. Use --template with a cropped symbol for custom raster legends. Check hits against the legend, standpipe schematic and field records. Exclude legend entries, duplicates, hydrants and inlets. Record an outlet inside a cabinet only with separate evidence. Offset overlapping markers using marker_mm.
2. For Türkiye verify [Articles 94 and 164](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) and document applicability in rule. Check high-rise status, shopping centres, parking and similar premises with floor area over 1,000 m², and whether any floor dimension exceeds 60 m. In the last case review both cabinets and outlets. Review existing-building rules separately. Set applicability_verified only after this assessment. A proposal cannot justify wider cabinet spacing. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).
3. Put installed IDs in confirmed and only verified usable IDs in credited. For insufficient information select mode inventory with eligible [] and omit the analysis fields. This retains the inventory without computing coverage.
4. For coverage map the entire floor using measured undirected links in metres. Include remote corners, room access, turns, doors and dead ends. Respect barriers and keep floors independent. Check the route measurement method with the reviewer before setting verified_network. For Türkiye use limit_m up to 60 m. This is a point-to-outlet check, not a spacing rule.
5. Generate eligible sites in verified protected spaces such as escape stairs and fire safety lobbies near unresolved routes. Confirm operating access, pipe feasibility and compatibility. Record each site's evidence in basis. Check wet or dry standpipes. For Türkiye verify protected location, local brigade compatibility and 50 or 65 mm Storz couplings. For a shared sprinkler and cabinet supply confirm direct connection to the main riser. Elsewhere record local criteria and set local_spec_verified only after review. Confirm sites_screened.
6. The script excludes failed sites and repeatedly selects the candidate reducing uncovered length most. Inspect issues, excluded and before/after_if_installed in coverage.json. In review.svg check outlet-existing, outlet-proposed and outlet-gaps. Rings mark excluded existing outlets. Purple dashed lines show original gaps and orange shows remaining gaps. existing-draft.svg contains only credited outlets passing the checks in coverage mode.
7. Zero gaps applies only to modelled routes. Verify unmodelled areas, hydraulic demand, pressure, commissioning, labels and symbol overlap. Include equipment on posted plans only as approved. Obtain authorized engineer approval.

## Synthetic test

Save the array as models.json and use a new output folder. These are test inputs only. A stays installed. Adding C would resolve 40 m of uncovered route.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind outlet --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind outlet --block FHO_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"outlet","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"applicability_verified":true,"limit_m":60,
  "nodes":{"A":[40,90],"B":[160,90],"C":[240,90]},
  "links":[["A","B",60],["B","C",40]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"accessible":true,"standpipe":"wet","protected":true,"basis":"test",
         "storz_mm":65,"compatible":true,"shared_supply":true,"direct_riser":true},
    "C":{"accessible":true,"standpipe":"dry","protected":true,"basis":"test",
         "storz_mm":50,"compatible":true,"shared_supply":false}
  }
}]
```

# Fire department connections (FDC)

Follow the [equipment workflow](equipment.md) with a dimensioned site plan and a clean SVG in sheet mm. FDC is a project marker for an inlet that allows the fire service to pump water into a suppression system.

1. Check scale and dimensions. Convert DWG to dimensioned DXF or PDF first. Scan blocks, labels and images. Use --template with custom raster symbols. Reconcile every hit with the legend, piping schematic and field inventory. Exclude keys, duplicate labels, hydrants and water outlets. Record installed IDs in confirmed and only verified usable units in credited.
2. For Türkiye document applicability in rule using [Articles 97 and 166](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5&mevzuatTur=21). Article 97 addresses high-rise buildings, footprints over 1,000 m² or façade widths over 75 m. Check the separate existing-building provisions of Article 166 before deciding applicability. The agent must verify these conditions and the approved scope. The script accepts this decision via applicability_verified. For missing inputs use mode inventory with eligible [], omitting analysis fields. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).
3. Create one required entry per independently verified inlet requirement. Map each key to a review node and assign each existing or candidate inlet to one key via serves. For multiple required inlets on one system use distinct keys. Verify the served pipework, mounting, operation clearance, visibility, vehicle positioning and site feasibility. Record evidence in basis. Do not infer connectivity from proximity.
4. Generate eligible sites near accessible façades after checking the above constraints. Use approved vehicle operating positions as apparatus. Draw measured undirected links in metres from these positions to inlet locations. Split at bends, avoid barriers and omit impassable segments. Confirm every route before setting verified_network and sites_screened. Use the applicable limit_m. For Türkiye check access up to 18 m, nominal diameter at least 100 mm, two 65 mm Storz couplings, a check valve and automatic drainage between valve and connection. Elsewhere verify local_spec_verified and record the local requirements.
5. In coverage mode the shortest verified route determines access. The nearest passing candidate for each missing requirement is proposed. Inspect distance_m, issues, excluded and before/after_if_installed missing lists in coverage.json. Review rings mark missing requirements and existing inlets requiring attention even after a replacement proposal. Inspect fdc-existing, fdc-proposed and fdc-gaps in review.svg. existing-draft.svg includes credited inlets that passed the checks. In inventory mode the draft uses the supplied credited list.
6. Check legend, labels and overlap. Verify hydraulic calculations, compatibility, installation and field tests separately. Require authorized engineer approval before use.

## Synthetic test

Save the array as models.json and use a new results directory. This example assumes two independent requirements for testing only. A serves east and C is proposed for west at 18 m from T.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py site.pdf --kind fdc --page 1
uv run --with ezdxf python scripts/find_call_points.py site.dxf --kind fdc --block FDC_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"fdc","country":"TR","lang":"tr","floor":"SITE","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"applicability_verified":true,"limit_m":18,
  "apparatus":["T"],"required":{"east":"A","west":"C"},
  "nodes":{"T":[130,100],"A":[190,100],"C":[40,100]},
  "links":[["T","A",12],["T","C",18]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"serves":"east","clear":true,"system_verified":true,"basis":"test",
         "dn_mm":100,"storz_65_count":2,"check_valve":true,"automatic_drain":true},
    "C":{"serves":"west","clear":true,"system_verified":true,"basis":"test",
         "dn_mm":100,"storz_65_count":2,"check_valve":true,"automatic_drain":true}
  }
}]
```

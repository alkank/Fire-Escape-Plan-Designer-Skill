# Extinguishers and fire hose cabinets

## Verify the source

Apply the [dimension gate](../SKILL.md) and the [scan and geometry rules](call-points.md) before analysis. Work locally from the skill directory. Run [the scanner](../scripts/find_call_points.py) separately with --kind ext, cab or mcp on each floor. Use --template with a tightly cropped legend symbol if needed. DXF supports custom --block names. Request dimensioned PDF or DXF for DWG. Without optional dependencies, inspect the drawing manually and disclose the limitation.

The scanner also accepts one of the following values per run for `--kind` — `travel`, `width`, `stairs`, `compartment`, `smokecontrol`, `assembly`, `access`, `aed`, `aid`, `cutoff`, `gas`, `blanket`, `vehicle`. Check GD and GV against the legend. The shared TX marker identifies a possible exit only. Verify travel distance and clear width separately.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1 --kind ext
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.png --kind cab
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind cab --block YD_01
python scripts/equipment.py models.json base.svg results
```

The output is a candidate list. Cross-check device ID, symbol, anchor, type, inventory, service status, obstacles and accessibility. Exclude legends and duplicate hits. A cabinet may contain both a reel and an extinguisher. Confirm each separately. F001 is for extinguishers, F002 specifically for hose reels. Do not infer a reel from a cabinet label. Other cabinets get a provisional FHC label pending verified signage. Do not convert unknown equipment into a proposal.

## Determine the applicable rules

Confirm current law, jurisdiction, occupancy, existing-building provisions, exemptions and special hazards. ISO 7010 identifies signs. Verify siting rules independently. Stop numerical recommendations when required facts are unknown.

- Türkiye [article 99](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=52). Check actual travel up to 25 m and separately screen the number of suitable units using construction area, one per 500 m² at low hazard or 250 m² at medium/high hazard, rounded up. Document the calculation scope and reconcile building totals without adding rounded subtotals indiscriminately. Verify fire class, agent and 6 kg dry chemical or equivalent gas provision, special premises and additional wheeled units. Do not credit unsuitable units. Check visibility, clear access, balanced distribution near passages and cabinets, obstructions, heat sources and signage. For over 4 kg and under 12 kg flag mounting above approximately 90 cm for review.
- Türkiye [article 94](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=49) and [article 164 for existing buildings](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=80). Determine applicability from height, use, area, parking and boiler capacity. Check each floor and fire-wall section. Prefer visible, feasible locations near corridor exits and stair landings. Normally check separation up to 30 m. Allow up to 45 m only after confirming sprinkler protection and fire service outlets on the floors, with documented applicability. Never use that spacing as hose reach. Check actual deployment around corners and barriers. Verify training, TS EN 671 type, water supply, connection, pressure, flow, nozzle and maintenance independently. This tool does not perform hydraulic design.

### Fire regulation in Türkiye

The [2026 regulation](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) replaces the 2007 one on 1 January 2028. Set regulation to 2007 or 2026 in every Turkish model. Without it the 2007 values apply, and coverage.json shows which one was used. Only the smoke control model requires the field. All models of one sheet must use the same one. The article numbers in the guides follow the 2007 text unless 2026 is named.

- Until 1 January 2028 the 2007 regulation is in force. Permit applications made before that date can finish under it on request (2026, provisional art. 4). Confirm the choice with the authority.
- Existing buildings keep the 2007 rules. The owner may choose the new ones (2026, art. 141). Enter building new with 2026 in that case. Premises with hazardous materials follow the 2026 rules when deficiencies are found or major alterations are made.
- Existing dwellings over 30.50 m structure height need detection and extinguishers under the 2026 text. Electric vehicle charging and solar panels have their own rules for existing buildings (art. 141). Check these by hand.

Equipment under the 2026 regulation:

| Item | 2026 |
|---|---|
| Extinguishers | Number and spacing from TS ISO/TS 11602-1 (art. 101). The 25 m and 500 or 250 m² rules are gone. Enter required_count and count_basis, and the limit_m of the design. Hazard and area are not used. Wheeled units also in car parks, storage and plant rooms |
| Cabinets | Spacing and hose length as in 2007 (art. 96). Required in high-rise buildings, non-dwellings over 1000 m² construction area, dwellings with a floor over 1000 m², closed or multi-storey car parks over 300 m² and boiler rooms over 100 m² |
| Fire service outlets | At most 60 m from any point (art. 96). Required in high-rise buildings, buildings with a floor over 1000 m² and closed or multi-storey car parks over 300 m² |
| Fire department connection | Same sizes and 18 m (art. 99). Required with any water-based system or a façade over 75 m |
| Hydrants | High risk 50 m, medium 100, low 150. Offset 3 to 15 m (art. 97) |
| Tanks | 30, 60 or 90 minutes. Hydrants alone 57, 114 or 171 m³ by hazard, near forests 342 m³ (art. 94) |
| Pumps | Usable up to 150% of rated flow (art. 95) |
| Sprinklers | Required uses and areas in art. 98. A standard head covers at most 21 m² at low hazard and ordinary hazard 1 |
| Call points | Same 60 m and 110 to 130 cm. Required with a floor over 400 m² or structure height over 12.50 m (art. 76) |
| Detection | Required uses in Annex 8 (art. 76) |
| Alarms and voice alarm | Same sound levels. Voice alarm in hotels over 100 rooms, public and industrial buildings over 5000 m² or 1000 people, and all buildings over 51.50 m structure height (art. 82) |
| Emergency lighting and signs | Same durations, sizes and heights (art. 73, 74). Outside dwellings signs stay lit with mains power. Stairs need a floor number sign of at least 30 × 30 cm on each landing |

## Prepare models.json

[Equipment analysis](../scripts/equipment.py) uses Python 3. Supply a list of complete models for one sheet, floor and jurisdiction. Use one per kind, separate runs for different compartments, risk zones or hose types. Use a new folder per run and reconcile results by unique device ID. Optional mcp follows the call point guide unchanged with kind added. Do not combine reviews by using an earlier review SVG as the base.

Each object needs kind, country, lang, floor, drawing, dimensions, rule, limit_m, nodes, links, confirmed, eligible, review_label and verified_network as described in the call point guide. Use separate measured walking and hose deployment networks. Include room interiors and remote endpoints. Place all devices and candidates at actual nodes. Only set sites_screened true after confirming mounting feasibility and equipment suitability. List verified installed IDs in confirmed, the usable qualifying subset in credited and feasible new positions in eligible. Use marker_mm such as {"A":[45,80]} to move a crowded symbol with a leader while retaining the measured node. Review offsets manually.

Additional fields only, not a complete project:

```json
[
  {
    "kind":"ext", "limit_m":25, "hazard":"medium", "construction_area_m2":501,
    "agent_basis":"...", "site_checks":{"A":{"mass_kg":6,"height_cm":85}}
  },
  {
    "kind":"cab", "limit_m":22, "hose_length_m":25, "hose_type":"semi_rigid",
    "spacing_m":30, "compartment":"S1", "reels":["A","B","C"],
    "runs":[["A","B","C"]]
  }
]
```

- ext uses low, medium or high. Outside TR supply a verified integer required_count instead of relying on Turkish area rules. For Türkiye with regulation 2026 give required_count and count_basis. Record the fire class and chosen medium in agent_basis.
- cab uses the verified effective deployment distance limit_m, no longer than actual hose_length_m. Use one conservative verified reach per group. For TR the maximum hose lengths screened are 30 m for semi_rigid and 20 m for flat. Never add an assumed jet range. List only confirmed or specified reel sites in reels. Define runs as ordered connected node chains covering all relevant adjacent cabinet pairs, including branches and alternate routes. Document the measurement method. Never leave out a span to avoid a violation. The three flags sprinkler_protected, fire_service_outlets_on_floors and extended_spacing_verified must all be true to use the Turkish exception. Elsewhere set local limits explicitly.
- Compare before and after_if_installed in coverage.json. The algorithm prioritizes uncovered network length, then count deficit or excess inter-cabinet spacing. It tests interiors of links. A solitary cabinet has no pair to test. Check its reach and section coverage independently. Check all residual gaps, missing units and spacing violations manually. Greedy placement cannot establish optimality or compliance.
- review.svg keeps ext-existing, ext-proposed, ext-gaps, cab-existing, cab-proposed and cab-gaps separate. Purple shows existing reach gaps and orange shows residual gaps. Spacing and count findings are in JSON. Add separate legends and list device IDs. existing-draft.svg excludes proposals, gaps and uncredited devices. Keep unavailable devices in the technical inventory. Check each layer, overlap, local symbols and print size. Never post proposals. Require installation verification, authorized review and engineer approval.

Artwork [F001](https://commons.wikimedia.org/wiki/File:ISO_7010_F001.svg) · [F002](https://commons.wikimedia.org/wiki/File:ISO_7010_F002.svg) · Wikimedia Commons, MaxxL et al. Public domain per file pages. F001 adds a viewBox for scaling.

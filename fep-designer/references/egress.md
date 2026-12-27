# Exit signs and emergency lighting

## Start with a verified plan

Apply the [input and approval requirements](../SKILL.md). Confirm the actual jurisdiction, current official rules, existing-building provisions and approved routes. Inspect on-site wayfinding and electrical drawings. Record missing evidence. Never assume that a door label, drawn evacuation arrow or ordinary luminaire represents installed emergency equipment.

Run [detection](../scripts/find_call_points.py) locally from the skill folder and repeat on each floor. Refer to [scan details](call-points.md) for coordinate conversion, template sizes, optional packages and DWG conversion.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1 --kind exit
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.png --kind light --template fixture.png
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind light --block EM_LUM
python scripts/equipment.py models.json base.svg results
```

Exit mode searches both E001 and E002, labels and named blocks. Light mode searches labels, blocks and the bundled EL diagram marker. Prefer a tight crop of the actual legend for nonstandard symbols. Review rotation, duplicates, legends, misses, service records and physical locations manually. An illuminated exit sign is not evidence of floor lighting. Verify dual-purpose units independently in both inventories.

## Model contract

Use [equipment.py](../scripts/equipment.py) with the [clean base and list format](equipment.md). Include one object per kind on the same verified sheet. Run distinct lighting zones separately. These fields replace the extinguisher and cabinet data for exit and light. Examples below are individual device records, not project inputs.

- Common fields: kind (exit or light), floor, country (two uppercase letters), lang (en or tr), drawing, dimensions, rule, sites_screened, nodes, targets, confirmed, eligible, devices, review_label. Use verified evidence strings. Set sites_screened true only after checking mounting options. nodes maps all site and sample IDs to [x,y] in sheet mm. targets lists unique approach or sample IDs. confirmed lists verified installed IDs and eligible lists screened candidates. devices maps exactly these device IDs to records. Use marker_mm to move overlapping markers with leaders. Reserve review_label coordinates for the review warning.
- For Türkiye supply the actual occupant_load. [Articles 72 and 73](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=37) set emergency duration at least 60 minutes, rising to 120 above 200 occupants. Use minutes for stricter requirements or a verified local duration elsewhere. Each device needs its own minutes and serviceable status. For candidates use documented design performance. Leave missing data pending outside the numeric model. Never substitute assumed values. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).

## Exit signs

For kind exit, confirm the evacuation strategy and set routes_verified true. Identify every exit, junction, turn, level change and intervening approach from both travel directions where applicable. Use separate IDs for each sign face. Screen feasible positions along the route. Record only unobstructed direct viewing distances in views_m, in metres, with the correct face and destination visible under normal and emergency conditions. A missing approach never counts. Verify continuity between samples manually. Use direction relative to the sign viewer, independently of symbol and map rotation. Options are left, right, up, down, up-left, up-right, down-left, down-right or none for a verified sign without an arrow. Mark conflicting directions unverified and require correction before release.

```json
{"symbol":"E001","direction":"left","direction_verified":true,"mode":"internal","height_cm":15,"mount_cm":220,"minutes":120,"serviceable":true,"views_m":{"P":12,"Q":18}}
```

For Türkiye check article 73 for buildings with multiple exits. Verify white-on-green symbols, required ÇIKIŞ or ACİL ÇIKIŞ text, lighting and absence of confusing signs. Sign height is at least 15 cm and installation height 200–240 cm. Screen maximum viewing distance using physical height multiplied by 100 for external or edge lighting, 200 for internal or back lighting. For external lighting record worst-direction luminance_cd_m2 and contrast (at least 2 and 0.5 respectively). Check edge-lit installations against the actual product classification. Elsewhere provide view_limit_m per sign and independently verify local dimensions, wording and lighting.

## Emergency luminaires

For kind light verify automatic activation, backup supply and autonomy, circuit failure and testing. Inspect all locations under article 72 including escape routes, stairs, assembly spaces, lifts, high-risk areas, plant rooms, parking, first aid, fire equipment and manual call points. Check applicability by building and occupancy. Identify feasible light positions at changes of direction, exits and critical locations. Keep non-route spaces separate and apply their own requirements.

- mode preliminary: use near instead of lux on each device, for example `"near":["P","Q"]`. Record only relevant nearby locations. Proposals prioritize unassigned locations. Every point remains photometrically pending. Never assign an arbitrary coverage radius.
- mode photometry: set route_centreline true for a single verified route and record photometric_basis (emergency output, optics, mounting, obstacles, maintenance assumptions, time and calculation source). For each device supply lux at **every** walking-surface sample as [initial, end of required duration] from a validated consistent per-fixture calculation. Provide zeros only when known. Do not add whole-system meter readings per fixture. Compare actual measurements separately.

```json
{"minutes":120,"automatic":true,"serviceable":true,"lux":{"P":[1.2,0.7],"Q":[0.4,0.2]}}
```

The Turkish route screen checks 1 lx initially and 0.5 lx at the end. It flags max/min above 40 in either sample set and treats zero minima as unresolved. Check the applicable uniformity interpretation with the responsible engineer. Elsewhere supply limits as [initial minimum, end minimum, maximum ratio]. Never apply these route values to sign luminance, panel illumination or special-use areas.

## Review

Compare before and after_if_installed in coverage.json. The greedy selection reduces missed approaches, unassigned locations or total lux deficit then unevenness. Review both phases, all warnings, excluded equipment and remaining gaps. Do not treat sparse samples as continuous coverage. Confirm choices by field inspection and independent lighting verification.

In review.svg, toggle exit-existing, exit-proposed, exit-gaps and light-existing, light-proposed, light-gaps. Dashed purple rings show initial checks and solid orange rings remaining checks. In preliminary mode all rings remain. Label the legend. Keep existing-draft.svg free of proposals and checks. Suppress technical layers on public signs where unnecessary. Require verified installation, authorized site review and engineer approval.

[E001](https://commons.wikimedia.org/wiki/File:ISO_7010_E001.svg) · [E002](https://commons.wikimedia.org/wiki/File:ISO_7010_E002.svg) · MaxxL et al., Wikimedia Commons. Public domain per source pages. EL is a project marker, not a registered ISO symbol. The drawn arrows illustrate the sign schedule. Verify actual artwork before installation.

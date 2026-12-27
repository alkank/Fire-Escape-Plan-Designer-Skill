# Voice alarm loudspeakers

Use the [equipment workflow](equipment.md) with a dimensioned floor plan and a clean SVG in sheet mm. VAS is a project marker.

1. Verify scale. Convert DWG to dimensioned DXF or PDF first. Scan each sheet separately. Use --template with a cropped symbol for custom raster legends. Check hits against the legend, circuit schedule, emergency routing and site. Exclude sirens, duplicate labels and ordinary speakers without verified emergency operation. Record installed IDs in confirmed and usable IDs in credited.
2. Review [Article 81 for Türkiye](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) and document applicability, automatic messages, live microphone operation, emergency override and phased evacuation. Run each activation scenario separately. Check visual alarms independently. Never remove a siren based on a scanner hit. For projects under the 2026 regulation see [the equipment table](equipment.md#fire-regulation-in-türkiye).
3. Without verified routing, acoustic evidence or design criteria use mode inventory, eligible [] and omit analysis fields. With sufficient evidence use coverage. Sample occupied areas, noisy rooms, remote corners and closed-door conditions. Check zones and select eligible sites using approved mounting, orientation, directivity, room acoustics and service access. Verify power, backup, supervision, circuit compatibility and automatic emergency priority. Record sites_screened and routing_verified only after review.
4. For Türkiye enter listener results at 1.5 m. The screen applies at least 15 dBA above average ambient and at least 75 dBA in sleeping, bath and shower spaces, plus stricter project minima. Separately verify device levels at 3 m within 75–120 dBA. Record the approved minimum speech transmission index (min_sti) for each point. Use measured or validated predictions per the project method, such as [IEC 60268-16](https://webstore.iec.ch/en/publication/26771). Never infer STI from sound level.
5. Document baseline and each complete proposed arrangement in basis. Supply combined receiver readings for all active speakers in that scenario. Never add individual dBA or STI values. Missing readings remain pending. Enter tap_w per speaker and available_w per independent line after allowances and other loads. Verify shared amplifier budgets, losses and backup operation separately.
6. List compatible additions in options in preference order. The first arrangement resolving all modelled failures is proposed. Read before, trials, after_if_installed, issues and excluded in coverage.json. In review.svg inspect speaker-existing, speaker-proposed and speaker-gaps. Rings identify unresolved receivers and equipment issues. existing-draft.svg omits proposals and devices failing equipment or line checks. Results apply only to sampled points. Verify actual message intelligibility, equipment operation and commissioning on site. Obtain authorized engineer approval.

## Synthetic example

Save the array as models.json and use a fresh output folder. Thresholds and readings are test data only. A passes the sound level check at P. The A+B option also passes intelligibility, so B is proposed.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind speaker --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind speaker --block VAS_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"speaker","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"routing_verified":true,"available_w":{"L":20},
  "nodes":{"A":[50,90],"B":[100,90],"P":[95,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],
  "points":{"P":{"zone":"Z","space":"other","height_m":1.5,"ambient_dba":55,
                 "margin_db":15,"min_dba":65,"min_sti":0.55}},
  "speakers":{
    "A":{"zone":"Z","line":"L","tap_w":6,"level_3m_dba":84,
         "emergency_priority":true,"compatible":true,"power_verified":true},
    "B":{"zone":"Z","line":"L","tap_w":6,"level_3m_dba":84,
         "emergency_priority":true,"compatible":true,"power_verified":true}
  },
  "baseline":{"basis":"test A","readings":{"P":{"dba":71,"sti":0.42}}},
  "options":[{"add":["B"],"basis":"test A+B","readings":{"P":{"dba":74,"sti":0.62}}}]
}]
```

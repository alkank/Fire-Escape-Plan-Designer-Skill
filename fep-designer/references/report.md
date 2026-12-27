# Compliance and deficiency report

This step runs every analysis again and puts the results of all floors in one report. Use the same model files as for the [equipment analyses](equipment.md) and the [take-off](takeoff.md). The report is a pre-check for the engineer. It is not a certificate, and it never says that a building complies.

1. Finish the analyses first. Use one model file per sheet.
2. Run the program with all model files.
3. Open report.html in a browser. Read every open shortfall together with the review drawing.
4. Print it or save it as PDF from the browser (A4 landscape). Give it to the engineer with the drawings.

```sh
python scripts/report.py floor1.json floor2.json results --project "Office block" --date 2026-12-27
```

Without --date the report shows today's date. report.json holds the same data for other programs.

## Sections

| Section | Meaning |
|---|---|
| Open shortfalls | Red. They remain even when all proposed items are installed. Correct the item or enter new candidates and run again |
| Closed by proposals | Blue. They are shortfalls today. They close only when every proposed item of that analysis is installed |
| Advice | Points that the rules do not require in an existing building. The engineer decides |
| Manual checks | Points the program cannot decide |
| Unverified data | Models in inventory mode. There is no result for them |
| Scope | Result per analysis and floor, and the list of checks that were not made |
| Rejected candidates | Proposed places that failed a check, with the reason |
| Sources | Drawing, source of dimensions, rule in the model and regulation |

- "No shortfall found" applies only to the checks made with the data entered. A dash means that this floor was not checked.
- Found and limit show the measured value and the value it is checked against. When a proposal helps but is not enough, the value after it stands in brackets.
- An analysis can cover a floor only once. A finding on a stair, pump or other item that serves the whole building appears once, even when several sheets contain it. The scope table still counts it on each floor.
- A code without a text appears as the code itself. Report it as a program error.

## Rule column

In Türkiye this column names the articles to open for the check, under the 2007 or 2026 regulation of the model. Existing buildings point to the part for existing buildings when the model says building existing. Assembly areas, AEDs and first aid have their own regulations. The list is a guide to the text, not a legal opinion. Exceptions, transition rules and local conditions are for the engineer. For other countries the column repeats the rule from the model.

The articles were checked in December 2026 against the [2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) and [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) texts. Confirm the current text before use.

## Before you deliver it

- Name every check that was not made. Missing analyses are not a good result.
- Do not remove the note at the top or change open points by hand. Correct the model and run again.
- Leave the review block empty for the engineer. Never fill in a name, decision or signature.
- The report contains weak points of the building. Share it only with the people who need it.

## Software test

Save as floor1.json. Values are for testing only. The narrow stair at exit E2 stays open. Candidate exit X closes the half-load shortfall.

```json
[{
  "kind":"width",
  "country":"TR",
  "lang":"en",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5",
  "mode":"analysis",
  "review_label":[45,160],
  "spaces_verified":true,
  "sites_screened":true,
  "scope":"floor",
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "high_rise":false,
  "nodes":{"E1":[40,100],"E2":[240,100],"X":[200,190]},
  "spaces":{"open":{"use":"office","area_m2":1500,"area_basis":"gross"}},
  "confirmed":["E1","E2"],
  "credited":["E1","E2"],
  "eligible":["X"],
  "exits":{"E1":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]},
    "E2":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":60}]},
    "X":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]}}
}]
```

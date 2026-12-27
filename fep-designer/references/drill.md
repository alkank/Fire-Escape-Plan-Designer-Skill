# Offline connectivity drills

Apply the [mandatory dimension check](../SKILL.md#mandatory-input-check) first. Scenario JSON alone cannot replace the dimensioned source plan. Use [drill.html](../assets/drill.html) for planning only. Never use the model for live directions or automatically promote a computed path to a posted sign. Keep verified routes separate.

## Prepare the model

- Collect documented rooms, exits, assembly points, floor and stair IDs, clear widths, assistance needs and aggregate occupant counts. Avoid personal data. For a home, ask which rooms and exits connect to the meeting point.
- Calibrate a drawing using a known length divided by the pixel distance between its endpoints. Cross-check a second direction. If distorted, do not estimate distances. Sum walking segments and use actual stair distances.
- Model a shared doorway as one point. Label both ends of a stair with distinct floor IDs. Check exterior access separately. A refuge is not a final exit. Only use this model for bidirectional links with unrestricted transit. Run separate access profiles. If data are missing, identify the missing inputs and pause the affected analysis.

## Create or exchange scenarios

Open the HTML locally. Load UTF-8 JSON under 1 MB or save the current scenario. Both languages use the same fields. A single-file deliverable can replace the contents of the data script in a copy with serialized JSON. Escape less-than characters as \u003c. Remove all sample data and mark real projects DRAFT.

- title and source are short strings. Record revision, measurements and assumptions.
- nodes holds [id, label, x, y, occupants]. Use unique ASCII letters, digits, underscores or hyphens for IDs. Use diagram coordinates x 15–785 and y 15–365. Allow room for labels. Positive integer counts identify origins. Use zero for transit points. Exits have zero occupants plus a sixth field naming the assembly point or “Unverified”.
- edges holds [from, to, metres, accessible]. Use a positive distance and a boolean, true only for confirmed accessible links. No duplicate pairs. Limit to 120 nodes and 400 links.
- events holds ordered cumulative closures such as [["Door closed",["A:H"]],["Exit closed",["X"]]]. Use the order in edges for link IDs. An empty array is valid. Remove saved state when creating a new project.

Compare baseline, individual closures and cumulative events. Select an origin, toggle points or links, undo and compare accessible-only results. Distinguish closing an occupied room from blocking a connection. The alternative targets another exit. Check shared segments and same-exit alternatives independently. Ties go to the first exit. Counts indicate assigned demand only.

Report closures, change in disconnected population, shared points, assumptions and required field checks. Save the JSON and print the view if requested. Retest revisions separately. Assess capacity independently. No fire spread, queuing, evacuation time or code compliance is modelled. Date external hazard information and keep plans local.

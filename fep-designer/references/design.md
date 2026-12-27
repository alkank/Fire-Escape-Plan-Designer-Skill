# Design and print checks

Use [ISO 23601:2020](https://www.iso.org/standard/80678.html) and the [source list](sources.md). The available English preview covers requirements through 7.6. The translated text is secondary. Check the full applicable edition and local requirements for formal assessments.

## Final print dimensions

- Default to A3 (420 × 297 mm) or larger. A4 is an option for individual room displays only. Size tolerance is 5%. Inspect at actual print size.
- Minimum scales are 1:100 for small and medium facilities, 1:250 for large facilities and 1:350 for individual room displays. Smaller denominators produce larger drawings. Keep scales consistent within a series. Check exceptions for special areas and enlarged details. Do not reclassify a facility to fit.
- Run `python scripts/scale.py medium 24 18 278 193 100` from the skill folder. Arguments are class (medium, large, room), oriented width and height in metres, available drawing width and height in mm, and denominator. Without Python, multiply each real dimension in metres by 1000 and divide by the denominator. Compare both dimensions and the scale limit separately.
- Allow at least 2 mm visible lettering, 7 mm sign height, a header band at least 7% of the short edge and header letters at least 60% of the band height. For A3 use a 21 mm band and 13 mm capitals. Measure visible glyphs. Minimum strokes are 1.6 mm for structural walls, 0.6 mm for partitions and 0.15 mm for details.
- Reserve at most 10% of the sheet for an overview showing the site, highlighted section, simplified surroundings and assembly points. A small facility may already show all of this in the main plan.

## Composition

Include the local equivalent of “Escape plan”, facility, floor, designer, date, revision and plan number. Use a white background, black walls, contrasting green header, green arrows against light green routes and a blue location marker. Verify printed safety colours against ISO 3864-4.

Show horizontal and vertical routes, stairs, exits and documented accessible arrangements. Use ISO 3864-3 type D arrows when directing from the viewer location. Match installed ISO 7010 signs, green for safe conditions and red for firefighting equipment. Use leader lines to preserve locations in tight areas. Label unverified symbols in text on drafts.

Build the legend from actual symbols, lines and colours. Include current site instructions or confirm an adjacent notice. Never copy another site's contacts. For room signs emphasize the route from the mounting point. For partial plans show continuations. Match assembly IDs across views.

Request field checks of vertical illuminance (50 lx normal, 5 lx under provided emergency lighting during normal power failure). Check materials, colour rendering, phosphorescence and visibility separately.

## Project evidence and release checks

**Scope and inputs (§§1–5).** Apply this review to displayed occupant plans. Specialist drawings and emergency service plans have a different scope. Before drawing, reconcile current site-verified drawings with fire procedures, intended movement of occupants, how instructions are conveyed, emergency actions and individual assistance needs. Map all designated paths, alarms, firefighting and rescue equipment, evacuation aids, refuges and assembly areas. Check installed wayfinding for contradictions. Identify evidence gaps before drafting. A dimensioned file alone cannot establish an approved strategy.

**Drawing (§§5–7).** For every mounting point verify left/right orientation and exact location. Use a consistent representation across the series. Remove clutter, retain orientation cues in long corridors and identify lifts as architectural features. Check the type and location of each item, and every sign against the physical installation. Keep the assembly point visible in the main view or overview. Check heading language against the country of use, viewing distance, actual glyph heights, and legibility of both languages. Use black for ordinary text and structural outlines. Reserve other text colours for emphasis and the contrasting header. For white or phosphorescent white backgrounds and safety colours use physical samples. Consult ISO 3864-1, ISO 3864-3, ISO 3864-4:2011, ISO 7010 and ISO 17398 per §2. Use the cited edition for dated references and the current amended edition for undated references.

**Measured print check (§§5–7).** Run [print_check.py](../scripts/print_check.py) on actual final measurements in mm, separately from the drawing scale test. Example inputs only:

```sh
python scripts/print_check.py --sheet 420 297 --band 21 --capital 13 --letter 2.4 --sign 8 --wall 1.6 --partition 0.6 --detail 0.15 --overview 113 78
```

Supply the actual sheet width and height, band height, smallest visible header capital, ordinary letter and sign heights, minimum structural wall, partition and detail strokes, and overview width and height. Use --room only for individual room signs. The 5% tolerance is applied only to minimum sheet dimensions. Design for nominal size. Use --no-wall, --no-partition or --no-detail only if absent. Replace --overview W H with --integrated only for a verified small-facility exception. Record why. Exit codes 0, 1 and 2 mean numeric checks passed, failed and invalid input. Never pass unmeasured values or use placeholder numbers as evidence. If unavailable, mark pending. Check scale again after printing. The tool does not read artwork or assess safety.

**Lighting and materials (§§5, 8).** Measure illuminance on the plan face. Check lamp Ra ≥ 40 and that the luminaire preserves colour rendering. Exclude low-pressure sodium lamps. For phosphorescent plans verify ISO 17398 class C or better and white fluorescent excitation. Check the lighting failure case and any ISO 16069 phosphorescent guidance system. Test route/arrow contrast under the intended conditions. Obtain evidence that substrate and ink withstand light, humidity and local exposure through the intended service life. Request ISO 17398 testing where needed.

**Installation and service (§§9–10).** Schedule permanent, conspicuous, accessible positions for learning routes and at decision points. Evaluate floor entrances, lift and stair approaches, junctions, individual guest rooms and familiarization areas for the actual site. Confirm legibility from the intended approach after installation. Record reviewer, inspection date and next site-defined check. Inspect regularly for visibility, readability, comprehension and currency. Reassess all affected plans after facility or procedure changes. Revise where necessary and document renewed review before replacing superseded copies. Do not invent a universal inspection interval.

**Handoff.** For each panel and revision record check, evidence, measured value and unit, result (verified, failed, pending or justified N/A), corrective action and responsible reviewer. Keep this record separate from the sign. Resolve failures and pending items before release. The dimensioned-input rule, AI footer and engineer sign-off are FEP requirements. Do not attribute them to ISO.

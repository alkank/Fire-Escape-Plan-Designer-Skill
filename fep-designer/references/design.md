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

# Fire Escape Plan Designer AI Skill 🔥🏃‍♂️‍➡️➜]

**English** · [Türkçe](README.tr.md) [![Security: A — Skills Directory](https://www.skillsdirectory.com/api/skills/alkank-fep-designer/badge)](https://www.skillsdirectory.com/skills/alkank-fep-designer)

![Fictional ground floor plan with two exits](docs/plan-en.svg)

FEP Designer turns floor drawings into editable escape plan drafts. Review a sign, check print scale or compare blocked exits in an offline drill. One [Agent Skills](https://agentskills.io/specification) package supports English by default and Turkish on request.

## A note from the developer

I am an authorized engineer. I developed FEP Designer to make fire escape plans easier and faster to prepare. I drew on [occupational safety and emergency planning training materials and existing escape plans](fep-designer/references/sources.md). This skill is based on [ISO 23601:2020 — *Safety identification — Escape and evacuation plan signs*](https://www.iso.org/standard/80678.html).

## Final review and liability

Every generated plan is a draft. My work on this tool does not constitute engineering approval of any plan it produces.

**Authorized personnel must perform the final review before use.** They must check each new or revised plan against actual site conditions and applicable regulations. Do not post or use a plan until this review is complete and an authorized engineer has approved it.

**Disclaimer**

To the fullest extent permitted by applicable law, the repository owner accepts no liability for any damage, loss, injury, death or third-party claim arising from errors or omissions in plans created or modified with this tool, or from the use of or reliance on those plans.

## Required input

**Supply a floor plan with readable length dimensions on the drawing itself.** DXF, DWG, PDF, PNG, JPG/JPEG and similar formats are welcome if the agent can read them. Keep dimension lines, values and units visible for each floor. A scale label, floor area or measurements typed in chat alone are insufficient.

If the plan is missing or its dimensions cannot be verified, the agent requests a dimensioned drawing before proceeding. For unsupported CAD files, export a PDF or DXF with dimension layers visible. The screenshots and standalone demo below illustrate the interface only.

## Install

With the [Skills CLI](https://github.com/vercel-labs/skills), run the command below and select your agents.

```sh
npx skills add alkank/Fire-Escape-Plan-Designer-Skill --skill fep-designer
```

Alternatively, copy the entire [fep-designer](fep-designer) folder into one skills directory below. Keep `fep-designer/SKILL.md` and all supporting files together. Start a new session.

| Agent | Project | Personal |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `~/.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) | `.github/skills/` | `~/.copilot/skills/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills/` | `~/.gemini/skills/` |

For other agents, use their skill importer or attach the folder and ask the agent to read [SKILL.md](fep-designer/SKILL.md) and follow its relative links. Automatic discovery and file generation depend on the host. The core workflow needs no plugins. Python 3 is optional for scale checks and a browser runs the offline drill.

## Try it

> Use fep-designer to draft an A3 escape plan from the attached dimensioned floor drawing. List unverified exits and missing site information. Provide editable SVG and print PDF if available.

| Resource | English | Türkçe |
|---|---|---|
| Workflow | [Skill](fep-designer/SKILL.md) | [İş akışı](fep-designer/references/workflow.tr.md) |
| Print | [A3 template](fep-designer/assets/a3.svg) | [A3 şablonu](fep-designer/assets/a3.tr.svg) |
| Scale | [Guide](fep-designer/references/design.md) | [Kılavuz](fep-designer/references/tasarim.md) |
| Drill | [Offline HTML](fep-designer/assets/drill.html) | [Çevrimdışı HTML](fep-designer/assets/tatbikat.html) |
| Scenarios | [Model format](fep-designer/references/drill.md) | [Veri biçimi](fep-designer/references/tatbikat.md) |

Download the HTML and open it locally. Both versions accept the same scenario JSON.

## Print and site checks

The [design guide](fep-designer/references/design.md) covers dimensions, lighting, materials, installation and periodic review. The [print checker](fep-designer/scripts/print_check.py) screens manually entered measurements. Its result does not certify ISO compliance.

## Travel distance and dead-end corridors

Use the [travel guide](fep-designer/references/travel.md) to measure routes on dimensioned plans. Check one-way travel, two-way travel and dead-end corridors against the applicable limits. Show existing and proposed routes on separate layers, mark exceedances red and propose alternate exits from screened positions. Keep proposals on technical review sheets.

| Analysis | Existing | Proposed | Exceedances |
|---|---|---|---|
| <img src="fep-designer/assets/TX.svg" width="32" alt="TX"> Exits and escape routes | `travel-existing` | `travel-proposed` | `travel-gaps` |

## Exit count and widths

Use the [width guide](fep-designer/references/width.md) to calculate occupant load and check exit count, clear widths, load split and door conditions. Mark shortfalls red and propose additional exits from screened positions. Keep proposals on technical review sheets.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/TX.svg" width="32" alt="TX"> Exit capacity and widths | `width-existing` | `width-proposed` | `width-gaps` |

## Escape stairs

Use the [stair guide](fep-designer/references/stairs.md) to check escape stairs over all floors. The most crowded floor governs the flights below it. Check count, capacity, continuity, steps, landings, enclosure and discharge. Mark shortfalls red and propose additional stairs from screened positions. Keep proposals on technical review sheets.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/ST.svg" width="32" alt="ST"> Stair capacity and geometry | `stairs-existing` | `stairs-proposed` | `stairs-gaps` |

## Fire compartments and fire doors

Use the [compartment guide](fep-designer/references/compartments.md) to check compartment areas, enclosing walls, slabs, fire doors and other openings on a floor. Failed walls and doors join the spaces on both sides. Mark shortfalls red and propose dividing walls from screened positions. Keep proposals on technical review sheets.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/FD.svg" width="32" alt="FD"> Compartments and fire doors | `compartment-existing` | `compartment-proposed` | `compartment-gaps` |

## Smoke exhaust and pressurisation

Use the [smoke control guide](fep-designer/references/smoke-control.md) to check smoke exhaust in car parks, storage and other spaces, vents in stairs and lift shafts, and pressurisation fans. Compare the airflow with the required value, mark shortfalls red and propose systems from screened positions. For Türkiye choose the 2007 or the 2026 regulation.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/SC.svg" width="32" alt="SC"> Smoke exhaust and pressurisation | `smokecontrol-existing` | `smokecontrol-proposed` | `smokecontrol-gaps` |

## Assembly areas

Use the [assembly area guide](fep-designer/references/assembly.md) on a site plan to check whether everyone leaving the exits reaches a safe area with enough room. Check the distance from buildings and hazards, outdoor routes, signs and the headcount. Mark shortfalls red, redistribute people and propose areas from screened positions. Turkish rules set no distance or area per person, so record the basis of the values used.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/E007.svg" width="32" alt="E007"> Assembly areas | `assembly-existing` | `assembly-proposed` | `assembly-gaps` |

## Accessible routes and refuges

Use the [access guide](fep-designer/references/access.md) for people who cannot use stairs. Check step-free routes, door widths, ramps, refuge spaces, signs, help calls and the evacuation method on each floor. Mark obstacles red and propose refuges from screened positions. Record numbers only, never names or medical details.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/REF.svg" width="32" alt="REF"> Routes and refuges | `access-existing` | `access-proposed` | `access-gaps` |

## First aid points and AEDs

Use the [first aid guide](fep-designer/references/first-aid.md) for AEDs and first aid points. Check walking time or distance, the number of AEDs for the building type, first aiders, access, signs and readiness. Mark route parts beyond the limit red and propose the fewest screened positions.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/AED.svg" width="32" alt="AED"> AEDs | `aed-existing` | `aed-proposed` | `aed-gaps` |
| <img src="fep-designer/assets/AID.svg" width="32" alt="First aid"> First aid points | `aid-existing` | `aid-proposed` | `aid-gaps` |

## Power and gas cut-off points

Use the [cut-off guide](fep-designer/references/cutoffs.md) for electricity, gas, generator, UPS, battery, solar and vehicle charging cut-offs. List supplies that stay live in red, find switches that also stop fire pumps or other emergency loads, and propose the fewest screened points.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/CUT.svg" width="32" alt="Cut-off"> Cut-off points | `cutoff-existing` | `cutoff-proposed` | `cutoff-gaps` |

## Gas detection and automatic shut-off

Use the [gas detection guide](fep-designer/references/gas-detection.md) for gas detectors and automatic shut-off valves in boiler rooms, kitchens and LPG stations. Check gas type, height, distance to leak points and control links. Mark leak points without cover red and propose the fewest screened devices.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/GD.svg" width="32" alt="Gas detector"> <img src="fep-designer/assets/GV.svg" width="32" alt="Automatic gas valve"> Gas detectors and valves | `gas-existing` | `gas-proposed` | `gas-gaps` |

## Fire blankets

Use the [fire blanket guide](fep-designer/references/fire-blankets.md) for blankets near hobs, benches and similar small risks. Check room, walk, size, oil limit and condition. Mark risks without a suitable blanket red and propose the fewest screened positions. No requirement for blankets was found in the Turkish fire regulations.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/BL.svg" width="32" alt="Fire blanket"> Fire blankets | `blanket-existing` | `blanket-proposed` | `blanket-gaps` |

## Fire vehicle access

Use the [vehicle access guide](fep-designer/references/vehicle-access.md) for fire vehicle roads, dead ends, turning areas, weak walls and stopping positions on a site plan. Measure hose routes around buildings, mark facade out of reach and unsuitable roads red, and propose the fewest screened positions with their roads.

| Analysis | Existing | Proposed | Shortfalls |
|---|---|---|---|
| <img src="fep-designer/assets/FV.svg" width="32" alt="Fire vehicle"> Fire vehicle roads and positions | `vehicle-existing` | `vehicle-proposed` | `vehicle-gaps` |

## Quantity take-off

After the analyses, use the [quantity take-off guide](fep-designer/references/takeoff.md) to count good, faulty, unverified and new items per floor into an Excel file. Give product data in specs, add measured pipes and cables as extras, and report every open point. Never invent products, lengths or prices.

## Compliance and deficiency report

After the analyses, use the [report guide](fep-designer/references/report.md) to list all floors in one printable HTML report: open shortfalls, shortfalls that proposals close, advice, manual checks, unverified data and checks not made, each with the measured value, limit and article. It is a pre-check, never a certificate. Leave the review block to the engineer.

## Evacuation simulation

After the travel, width and stair analyses, use the [simulation guide](fep-designer/references/simulation.md) to estimate when each floor and the building are empty. Test the loss of each exit, show queues, compare candidate exits and play the evacuation on the plan. Get start times and the available time from the engineer. It is an estimate, never a certificate.

## Fire regulation in Türkiye

A [new fire regulation](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) was published on 27 November 2026 and applies from 1 January 2028. Until then the 2007 regulation is in force. All analyses cover both. Set regulation to 2007 or 2026 in each model. Without it the 2007 values apply. Existing buildings keep the 2007 rules unless the owner chooses the new ones. See the [comparison](fep-designer/references/equipment.md#fire-regulation-in-türkiye).

## Voice alarm controllers

Use the [controller guide](fep-designer/references/vacie.md) to locate and propose voice alarm control and indicating equipment (VACIE) on dimensioned plans. Check emergency priority, zone routing, speaker lines and simultaneous loads. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/VACIE.svg" width="32" alt="VACIE"> Voice alarm controller | `vacie-existing` | `vacie-proposed` | `vacie-gaps` |

## Voice alarm loudspeakers

Use the [speaker guide](fep-designer/references/speakers.md) to identify and propose emergency announcement speakers on dimensioned floor plans. Check listener levels, speech intelligibility and line loads for each emergency zone. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/VAS.svg" width="32" alt="VAS"> Voice alarm speaker | `speaker-existing` | `speaker-proposed` | `speaker-gaps` |

## Fire alarm panels

Use the [panel guide](fep-designer/references/panels.md) to identify main, secondary and repeater panels and propose sites on dimensioned plans. Check monitoring across shifts and main panel capacity. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/FACP.svg" width="32" alt="FACP"> Fire alarm panel | `panel-existing` | `panel-proposed` | `panel-gaps` |

## Fire water tanks

Use the [tank guide](fep-designer/references/tanks.md) to identify tanks, propose sites and check storage on dimensioned plans. Credit only protected, usable firefighting reserves. Use the hydraulic result when available. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/FWT.svg" width="32" alt="FWT"> Fire water tank | `tank-existing` | `tank-proposed` | `tank-gaps` |

## Fire pumps

Use the [pump guide](fep-designer/references/pumps.md) to identify fire pumps, propose sites and screen capacity on dimensioned plans. Check duty and standby capacity separately and exclude jockey pumps from firefighting flow. Keep proposals on technical review sheets. Require separate hydraulic verification and authorized engineer approval.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/FP.svg" width="32" alt="FP"> Fire pump | `pump-existing` | `pump-proposed` | `pump-gaps` |

## Fire service standpipe outlets

Use the [outlet guide](fep-designer/references/outlets.md) to detect standpipe hose outlets, propose sites and check reach along measured floor routes. Verify outlets separately from fire department inlets, hydrants and hose cabinets. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Review areas |
|---|---|---|---|
| <img src="fep-designer/assets/FHO.svg" width="32" alt="FHO"> Standpipe hose outlet | `outlet-existing` | `outlet-proposed` | `outlet-gaps` |

## Fire department connections

Use the [inlet guide](fep-designer/references/fdc.md) to detect and propose fire department connections (FDCs) on dimensioned site plans. Check apparatus access and the system served by each inlet. Distinguish inlets from hydrants and outlets. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/FDC.svg" width="32" alt="FDC"> Fire department connection | `fdc-existing` | `fdc-proposed` | `fdc-gaps` |

## Outdoor fire hydrants

Use the [hydrant guide](fep-designer/references/hydrants.md) to identify hydrants and propose locations on dimensioned site plans. Check perimeter spacing and hose reach independently. Verify fire service access and connections. Keep proposals on technical review sheets and require hydraulic verification and authorized engineering approval.

| Device | Existing | Proposed | Review areas |
|---|---|---|---|
| <img src="fep-designer/assets/HYD.svg" width="32" alt="HYD"> Fire hydrant | `hydrant-existing` | `hydrant-proposed` | `hydrant-gaps` |

## Sprinkler heads

Use the [sprinkler guide](fep-designer/references/sprinklers.md) to locate heads on dimensioned plans and propose missing heads on verified rectangular layouts. Check spacing, wall distances and area per head against project limits. Require separate hydraulic verification and authorized engineering approval. Keep proposals on technical review sheets.

| Device | Existing | Proposed | Areas to review |
|---|---|---|---|
| <img src="fep-designer/assets/SPK.svg" width="32" alt="SPK"> Sprinkler head | `sprinkler-existing` | `sprinkler-proposed` | `sprinkler-gaps` |

## Fire alarm sounders and strobes

The [notification guide](fep-designer/references/alarms.md) covers recognition, placement proposals and receiver checks. Scan both types separately on a dimensioned plan. Link combination units by physical ID and evaluate each function independently. Flag unknown points and keep proposals on technical review sheets only.

| Device | Existing | Proposed | Review points |
|---|---|---|---|
| <img src="fep-designer/assets/FS.svg" width="32" alt="FS"> Sounder | `siren-existing` | `siren-proposed` | `siren-gaps` |
| <img src="fep-designer/assets/VAD.svg" width="32" alt="VAD"> Strobe | `strobe-existing` | `strobe-proposed` | `strobe-gaps` |

## Smoke and heat detectors

The [detector guide](fep-designer/references/detectors.md) explains detection, placement and coverage screening by ceiling section. SD and HD are project markers. Calculations require verified device and ceiling data.

| Type | Existing | Proposed | Areas to review |
|---|---|---|---|
| <img src="fep-designer/assets/SD.svg" width="32" alt="SD"> Smoke | `smoke-existing` | `smoke-proposed` | `smoke-gaps` |
| <img src="fep-designer/assets/HD.svg" width="32" alt="HD"> Heat | `heat-existing` | `heat-proposed` | `heat-gaps` |

## Exit signs and emergency lighting

The [detection and placement guide](fep-designer/references/egress.md) covers sightlines, direction, runtime and illuminance checks. Without photometry, positions are preliminary only.

| Device | Existing | Proposed | Checks |
|---|---|---|---|
| <img src="fep-designer/assets/E001.svg" width="32" alt="E001"> <img src="fep-designer/assets/E002.svg" width="32" alt="E002"> Exit signs | `exit-existing` | `exit-proposed` | `exit-gaps` |
| <img src="fep-designer/assets/EL.svg" width="32" alt="EL"> Emergency lighting | `light-existing` | `light-proposed` | `light-gaps` |

## Fire extinguishers and cabinets

The [equipment guide](fep-designer/references/equipment.md) covers detection, proposals and coverage. Check extinguisher count and walking distance separately from cabinet spacing and usable hose reach.

| Device | Existing | Proposed | Gaps |
|---|---|---|---|
| <img src="fep-designer/assets/F001.svg" width="36" alt="F001"> Extinguisher | `ext-existing` | `ext-proposed` | `ext-gaps` |
| <img src="fep-designer/assets/F002.svg" width="36" alt="F002"> Cabinet (F002 for reels only) | `cab-existing` | `cab-proposed` | `cab-gaps` |

## Manual fire alarm call points

The [call point guide](fep-designer/references/call-points.md) covers PDF, image and DXF scanning, same-floor walking distances and candidate placements. The review SVG separates existing and proposed F005 signs. Only verified devices appear in the existing-condition draft. Export DWG to a dimensioned DXF or PDF first.

<img src="fep-designer/assets/F005.svg" alt="F005" width="54">

## Drill example

Closing the west exit and central link leaves 32 of 36 people without an exit connection in this fictional model.

![Offline drill with two closures and exit counts by starting room](docs/drill-en.png)

**Safety**  
The drill checks connectivity only. It does not predict fire spread or evacuation time. Never use it for live emergency navigation.

English plans include the following notice. Turkish plans use the [Turkish wording](README.tr.md). To remove it, delete the separate `ai-notice` object in the editable source.

> This plan was generated by AI. It should not be used without approval from an authorized engineer.

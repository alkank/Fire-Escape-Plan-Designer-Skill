"""Screen travel distances, exit widths, escape stairs, fire compartments, smoke control, assembly areas, step-free routes, refuges, AEDs, first aid points, power and gas cut-offs, gas detection, fire blankets, fire vehicle access, fire equipment, exit signs and emergency lighting. No certification or hydraulic design."""
import argparse
from decimal import Decimal as D, ROUND_CEILING
import json
from pathlib import Path
from xml.dom import minidom

from egress import screen
from travel import screen_travel
from access import screen_access
from first_aid import screen_first_aid
from cutoffs import screen_cutoffs
from gas_detection import screen_gas_detection
from blankets import screen_blankets
from vehicle_access import screen_vehicle_access
from assembly import screen_assembly
from compartments import screen_compartments
from smoke_control import screen_smoke_control
from stairs import screen_stairs
from width import screen_width
from vacie import screen_vacie
from speakers import screen_speakers
from panels import screen_panels
from tanks import screen_tanks
from pumps import screen_pumps
from outlets import screen_outlets
from fdc import screen_fdc
from hydrants import screen_hydrants
from sprinklers import screen_sprinklers
from alarms import screen_alarms
from detectors import screen_detectors
from call_points import analyse, is_2026, num, render, require


def quantity(m):
    if m["country"] != "TR":
        n = m["required_count"]
        require(type(n) is int and n >= 0, "Check the applicable minimum")
        return n
    if is_2026(m):
        # Article 101 leaves the count and spacing to TS ISO/TS 11602-1.
        n = m.get("required_count")
        require(type(n) is int and n > 0 and isinstance(m.get("count_basis"),str) and m["count_basis"].strip(),
                "Give the count from TS ISO/TS 11602-1 and its basis")
        return n
    require(num(m["limit_m"]) <= 25, "Check extinguisher access limit")
    area = num(m["construction_area_m2"])
    require(area > 0 and m["hazard"] in ("low","medium","high"), "Check area and hazard")
    unit = 500 if m["hazard"]=="low" else 250
    return int((area/unit).to_integral_value(rounding=ROUND_CEILING))


def cabinet_policy(m):
    sites = set(m["confirmed"] + m["eligible"])
    require(set(m["reels"]) <= sites, "Unknown reel")
    require(m["compartment"].strip() and m["hose_type"] in ("semi_rigid","flat"),
            "One fire compartment and hose type per analysis")
    require(m["hose_type"]=="semi_rigid" or not m["reels"], "Verify reel designation")
    hose = num(m["hose_length_m"])
    spacing = num(m["spacing_m"])
    require(0 < num(m["limit_m"]) <= hose and spacing>0, "Check usable hose reach and spacing")
    if m["country"]=="TR":
        require(hose <= (30 if m["hose_type"]=="semi_rigid" else 20), "Check hose length")
        extended = (m.get("sprinkler_protected") is True and
                    m.get("fire_service_outlets_on_floors") is True and
                    m.get("extended_spacing_verified") is True)
        require(spacing <= (45 if extended else 30), "Spacing exception not established")
    lengths = {frozenset((a,b)):num(d) for a,b,d in m["links"]}
    runs = []
    covered = set()
    for chain in m["runs"]:
        require(len(chain)>=2 and len(set(chain))==len(chain), "Use ordered simple runs")
        distance = D(0)
        positions = [(chain[0],distance)]
        for a,b in zip(chain,chain[1:]):
            edge = frozenset((a,b))
            require(edge in lengths,"Run crosses a missing link")
            distance += lengths[edge]
            positions.append((b,distance))
        covered.update(chain)
        runs.append(positions)
    require(runs and sites <= covered, "Include every cabinet site in spacing runs")

    def check(points):
        violations = []
        excess = D(0)
        for i,run in enumerate(runs):
            pairs = [(k,x) for k,x in run if k in points]
            for (a,start),(b,end) in zip(pairs,pairs[1:]):
                if end-start>spacing:
                    violations.append(dict(run=i+1, cabinets=[a,b],distance_m=float(end-start)))
                    excess += end-start-spacing
        return excess,violations
    return check


def evaluate(m, measure):
    ext = m["kind"]=="ext"
    require(m.get("sites_screened") is True, "Verify access, equipment suitability and sites")
    existing = m["confirmed"]
    candidates = set(m["eligible"])
    credited = m["credited"]
    require(len(set(credited))==len(credited) and set(credited)<=set(existing),
            "Only confirmed serviceable devices can be credited")
    checks = {}
    if ext:
        minimum = quantity(m)
        require(m["agent_basis"].strip(), "Identify fire class and suitable media")
        for k in existing:
            attrs = m.get("site_checks",{}).get(k,{})
            kg,cm = attrs.get("mass_kg"),attrs.get("height_cm")
            checks[k] = dict(attributes=attrs, tr_approx_height_review=(
                num(cm)>90 if m["country"]=="TR" and kg is not None and
                4<num(kg)<12 and cm is not None else None))
    else:
        check = cabinet_policy(m)

    def assess(points):
        missing,report = measure(points)
        if ext:
            deficit = max(0,minimum-len(points))
            report.update(required_count=minimum, count_shortfall=deficit)
            return (missing,deficit),report
        excess,violations = check(points)
        report.update(spacing_violations=violations,spacing_excess_m=float(excess),
                      no_credited_cabinet=not points)
        return (missing,excess),report

    score,before = assess(credited)
    after, proposed = before,[]
    while any(score) and candidates:
        options = []
        for k in sorted(candidates):
            value,report = assess(credited+proposed+[k])
            if value < score:
                distance = after["distance_m"][k]
                options.append((value, -distance if distance is not None else -float("inf"),k,report))
        if not options:
            break
        score,_,k,after = min(options)
        proposed.append(k)
        candidates.remove(k)
    return dict(status="TECHNICAL_REVIEW_ONLY",kind=m["kind"],floor=m["floor"],
                source=m["drawing"],evidence=m["dimensions"],rule=m["rule"],
                limit_m=m["limit_m"],confirmed=existing,credited=credited,
                excluded=sorted(set(existing)-set(credited)),proposed=proposed,
                site_checks=checks if ext else m.get("site_checks",{}),
                basis={k:m[k] for k in ("country","hazard","construction_area_m2","agent_basis",
                       "required_count","count_basis","compartment","hose_type","hose_length_m","spacing_m","runs","reels",
                       "sprinkler_protected","fire_service_outlets_on_floors","extended_spacing_verified")
                       if k in m},before=before,after_if_installed=after)


def screen_sheet(models):
    """Analyse one floor. Returns each model with its report."""
    require(isinstance(models,list) and models, "Use a list of floor models")
    reports,found = {},[]
    for m in models:
        kind = m["kind"]
        require(kind in ("ext","cab","mcp","exit","light","travel","width","stairs","compartment","smokecontrol","assembly","access","aed","aid","cutoff","gas","blanket","vehicle","vacie","speaker","panel","tank","pump","outlet","fdc","hydrant","sprinkler","siren","strobe","smoke","heat") and kind not in reports,"One model per equipment type")
        require(all(m.get(k)==models[0].get(k) for k in ("floor","drawing","country","lang")),
                "Use the same drawing, floor, jurisdiction and language")
        require(is_2026(m)==is_2026(models[0]),"Use one fire regulation per sheet")
        if kind=="travel":
            report = screen_travel(m)
        elif kind=="width":
            report = screen_width(m)
        elif kind=="stairs":
            report = screen_stairs(m)
        elif kind=="compartment":
            report = screen_compartments(m)
        elif kind=="smokecontrol":
            report = screen_smoke_control(m)
        elif kind=="assembly":
            report = screen_assembly(m)
        elif kind=="access":
            report = screen_access(m)
        elif kind in ("aed","aid"):
            report = screen_first_aid(m)
        elif kind=="cutoff":
            report = screen_cutoffs(m)
        elif kind=="gas":
            report = screen_gas_detection(m)
        elif kind=="blanket":
            report = screen_blankets(m)
        elif kind=="vehicle":
            report = screen_vehicle_access(m)
        elif kind=="vacie":
            report = screen_vacie(m)
        elif kind=="speaker":
            report = screen_speakers(m)
        elif kind=="panel":
            report = screen_panels(m)
        elif kind=="tank":
            report = screen_tanks(m)
        elif kind=="pump":
            report = screen_pumps(m)
        elif kind=="outlet":
            report = screen_outlets(m)
        elif kind=="fdc":
            report = screen_fdc(m)
        elif kind=="hydrant":
            report = screen_hydrants(m)
        elif kind=="sprinkler":
            report = screen_sprinklers(m)
            m = dict(m,nodes={**m["nodes"],**report["proposal_mm"]})
        elif kind in ("siren","strobe"):
            report = screen_alarms(m)
        elif kind in ("smoke","heat"):
            report = screen_detectors(m)
        elif kind in ("exit","light"):
            report = screen(m)
        else:
            report = analyse(m,None if kind=="mcp" else evaluate)
        if m["country"]=="TR":
            report["regulation"] = m.get("regulation","2007")
        found.append((m,report))
        reports[kind] = report
    if {"travel","width"}<=set(reports):
        require(set(reports["travel"]["credited"])==set(reports["width"]["credited"]),
                "Credit the same exits for travel and width")
    if {"width","stairs"}<=set(reports) and "persons" in reports["width"] and "floors" in reports["stairs"]["before"]:
        w,s = reports["width"],reports["stairs"]
        require(w["basis"]["scope"]!="floor" or w["floor"]!=s["floor"] or
                all(abs(f["persons"]-w["persons"])<=.02 for f in s["before"]["floors"] if f["id"]==s["floor"]),
                "Use the same floor load for widths and stairs")
    if {"stairs","smokecontrol"}<=set(reports) and all("basis" in reports[k] for k in ("stairs","smokecontrol")):
        known = reports["stairs"]["basis"]["stairs"]
        for k,s in reports["smokecontrol"]["before"]["shafts"].items():
            if s["type"]=="stair" and "ventilation" in known.get(k,{}):
                require((known[k]["ventilation"]=="pressurised")==bool(s["pressurised_by"]),
                        "Give the same pressurisation in the stair and smoke control models: "+k)
    return found


def run(models,base):
    draft = review = base
    reports = {}
    for m,report in screen_sheet(models):
        kind = m["kind"]
        review = render(review,m,report,True,kind,not reports)
        # Unavailable devices stay in the review inventory only.
        usable = dict(report,confirmed=report.get("credited",report["confirmed"]))
        draft = render(draft,m,usable,False,kind)
        reports[kind] = report

    def finish(data):
        dom = minidom.parseString(data)
        root = dom.documentElement
        for group in list(dom.getElementsByTagName("g")):
            if group.getAttribute("id") in ("mcp-gaps","cab-gaps","ext-gaps","exit-gaps","light-gaps","smoke-gaps","heat-gaps","travel-gaps","width-gaps","stairs-gaps","compartment-gaps","smokecontrol-gaps","assembly-gaps","access-gaps","aed-gaps","aid-gaps","cutoff-gaps","gas-gaps","blanket-gaps","vehicle-gaps","vacie-gaps","speaker-gaps","panel-gaps","tank-gaps","pump-gaps","outlet-gaps","fdc-gaps","hydrant-gaps","sprinkler-gaps","siren-gaps","strobe-gaps"):
                root.insertBefore(group, next(n for n in root.childNodes if n.nodeType==1 and
                        n.getAttribute("id") in ("mcp-existing","ext-existing","cab-existing","exit-existing","light-existing","smoke-existing","heat-existing","travel-existing","width-existing","stairs-existing","compartment-existing","smokecontrol-existing","assembly-existing","access-existing","aed-existing","aid-existing","cutoff-existing","gas-existing","blanket-existing","vehicle-existing","vacie-existing","speaker-existing","panel-existing","tank-existing","pump-existing","outlet-existing","fdc-existing","hydrant-existing","sprinkler-existing","siren-existing","strobe-existing")))
        return dom.toxml(encoding="utf-8")
    return reports,finish(review),finish(draft)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("models",type=Path)
    p.add_argument("base",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    models=json.loads(args.models.read_text(encoding="utf-8-sig"))
    reports,review,draft=run(models,args.base.read_bytes())
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"review.svg").write_bytes(review)
    (args.out/"existing-draft.svg").write_bytes(draft)
    (args.out/"coverage.json").write_text(json.dumps(reports,ensure_ascii=False,indent=2),
                                          encoding="utf-8")


if __name__=="__main__":
    main()

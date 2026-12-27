"""Screen occupant load, exit count and clear widths for one floor or room. No certification."""
from fractions import Fraction as F
from itertools import combinations
from math import ceil, hypot
import re
from call_points import is_2026, num, require

# Annex 5/A, m2 per person. The first group uses net area, the rest gross area.
NET = {"conference":1.5,"dance_seated":1,"dance_standing":.5,"exhibition":1.5,"terminal":3}
GROSS = {"classroom":1.5,"reception":3,"sports_hall":3,"shop":5,"gallery_workshop":5,"fitness_reading":5,
         "office":10,"student_bedroom":10,"production":10,"ward":20,"kitchen_laundry":10,"hotel_bedroom":20,
         "lab_pharmacy":20,"clinic_student_lab":5,"storage_plant":30,"parking":30}
# Annex 5 of 2026, net area only.
LATE = {**NET,**GROSS,"terminal":1.5,"recreation":1.5,"tribune":1.5,"fitness":5,"reading":10,"archive_ticket":10,
        "hotel_bedroom":15,"pharmacy_theatre":7.5,"laboratory":20,"dwelling":15}
del LATE["fitness_reading"],LATE["lab_pharmacy"]
TYPES = ("final_door","door","stair","corridor")
# Annex 5/B, people per 50 cm for final doors, other doors, stairs and corridors.
SLOW,FAST = (50,40,30,50),(100,80,60,100)
UNITS = {"high_hazard":SLOW,"industrial":FAST,"dormitory":SLOW,"retail":FAST,"office":FAST,
         "parking_storage":FAST,"education":FAST,"assembly":FAST,"health":(30,30,30,30),"hotel":SLOW,
         "apartment":SLOW}


def positive(x,msg):
    value = F(num(x))
    require(value>0,msg)
    return value


def occupant_load(m):
    spaces = m["spaces"]
    require(isinstance(spaces,dict) and spaces,"List every occupied space")
    rows,total,late = {},F(0),is_2026(m)
    for k,s in spaces.items():
        known = s.get("persons",0)
        require(type(known) is int and known>=0,"Check known occupancy: "+k)
        count = F(known)
        if m["country"]!="TR":
            if "area_m2" in s:
                count = max(count,positive(s["area_m2"],"Check area")/positive(s["m2_per_person"],"Check load factor"))
        elif s["use"]=="other":
            require("area_m2" not in s,"Use a table category or a documented head count: "+k)
        else:
            net = late or s["use"] in NET
            table = LATE if late else NET if net else GROSS
            require(s["use"] in table,"Unknown space use: "+k)
            require(s["area_basis"]==("net" if net else "gross"),"Check net or gross area: "+k)
            count = max(count,positive(s["area_m2"],"Check area")/F(str(table[s["use"]])))
        require(count>0,"No occupants in "+k)
        excluded = s.get("excluded_basis")
        require(excluded is None or isinstance(excluded,str) and excluded.strip(),"Explain the exclusion: "+k)
        rows[k] = dict(persons=round(float(count),2),counted=excluded is None)
        if excluded is None:
            total += count
    require(total>0,"No counted occupants")
    return total,rows


def width_rules(m,load):
    """Return cm per person, minimum cm per part, required exits and the half-load rule."""
    if m["country"]!="TR":
        r = m.get("rules")
        require(isinstance(r,dict),"Enter verified width rules")
        require(type(r["required_count"]) is int and r["required_count"]>0 and type(r["half_load"]) is bool,
                "Verify exit count and load split rules")
        return ({k:positive(r["cm_per_person"][k],"Check width per person") for k in TYPES},
                {k:positive(r["minimum_cm"][k],"Check minimum width") for k in TYPES},
                r["required_count"],r["half_load"])
    use,new = m["occupancy"],m["building"]=="new"
    high,late = use=="high_hazard",is_2026(m)
    if new:
        rate = {k:F(50,n) for k,n in zip(TYPES,UNITS[use])}
        if late and use=="health":
            rate["stair"] = F(50,15)
        route = 200 if load>2000 else 150 if load>500 else 100 if load>=50 else 80
        if m["high_rise"]:
            route = max(route,120)
        least = dict(final_door=80,door=80,stair=route,corridor=route)
        if late:
            least = dict(final_door=90,door=90,stair=120 if m["high_rise"] else 100,corridor=120)
        steps = ((25 if high else 50,2),(500,3),(1000,4))
    else:
        rate = dict.fromkeys(TYPES,F(2,5))
        school = use=="health" or m.get("young_pupils") is True
        least = dict(final_door=70,door=70,stair=100 if school else 70 if load>60 else 60,corridor=0)
        steps = ((25 if high else 60,2),(600,3),(1000,4))
    count = max([1]+[n for limit,n in steps if load>limit])
    if not new:
        count = max(count,ceil(load*F(2,5)/200))
    if m["scope"]=="floor" and count==1 and not m.get("single_exit_basis"):
        count = 2
    if count==2 and use=="apartment" and m.get("single_exit_basis"):
        count = 1
    return rate,{k:F(v) for k,v in least.items()},count,new and count==2


def screen_width(m):
    require(m["kind"]=="width","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites = m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited exits")
    doors = existing+sites
    require(len(set(doors))==len(doors) and set(doors)<=set(m["nodes"]) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in doors),"Duplicate, unknown or invalid ID")
    require(len({tuple(num(c) for c in m["nodes"][k]) for k in doors})==len(doors),"Duplicate exit position")
    report = dict(kind="width",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_WIDTH_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("spaces_verified") is True and m.get("sites_screened") is True,
            "Verify spaces, clear widths and exit candidates first")
    turkey = m["country"]=="TR"
    require(m["scope"] in ("floor","room"),"Check scope")
    if turkey:
        require(m["occupancy"] in UNITS and m["building"] in ("new","existing") and
                type(m["sprinklered"]) is bool and type(m["high_rise"]) is bool,
                "Check occupancy, building status, height class and sprinklers")
    basis = m.get("single_exit_basis")
    require(basis is None or isinstance(basis,str) and basis.strip(),"Explain the single exit")
    new,late = turkey and m["building"]=="new",is_2026(m)
    old = turkey and not new
    load,rows = occupant_load(m)
    rate,least,required,half = width_rules(m,load)

    def part_check(p):
        kind = p["type"]
        require(kind in TYPES,"Unknown exit part")
        width = positive(p["width_cm"],"Check clear width")
        minimum = least[kind]
        issues,reviews = [],[]
        if turkey and kind=="corridor" and new:
            require(type(p["serves_rooms"]) is bool,"State whether the corridor serves rooms")
            if late:
                if p["serves_rooms"]:
                    minimum = max(minimum,F({"health":200,"education":150}.get(m["occupancy"],0)))
                if positive(p.get("height_cm",0),"Check corridor height")<220:
                    issues.append("height")
            elif p["serves_rooms"]:
                minimum = max(minimum,F(110))
            if not late and m["occupancy"]=="health" and m.get("hospital",True):
                minimum = max(minimum,F(200))
        if old and kind=="stair" and p.get("shape","straight")!="straight":
            require(p["shape"]=="spiral","Check stair shape")
            minimum += 10
            if m["occupancy"]=="health" or m.get("young_pupils") is True:
                issues.append("shape")
        if width<minimum:
            issues.append("min_width")
        if kind.endswith("door"):
            require(p["leaves"] in (1,2) and type(p["opens_outward"]) is bool and type(p["panic"]) is bool,
                    "Check door leaves, swing and hardware")
            height = positive(p["height_cm"],"Check door height")
            if turkey:
                if new and p["leaves"]==1 and width>120:
                    issues.append("leaf_width")
                if late and p["leaves"]==2 and not 90<=positive(p.get("leaf_cm",0),"Check the wider leaf")<=120:
                    issues.append("leaf_width")
                if height<(210 if late else 200 if new else 190):
                    issues.append("height")
                if load>50 and not p["opens_outward"]:
                    issues.append("swing")
                if late:
                    require(kind=="final_door" or type(p.get("protected")) is bool,
                            "State whether the door is on a stair, lobby or protected corridor")
                    grip = kind=="final_door" or p["protected"]
                else:
                    grip = load>100 or p.get("stair_discharge") is True
                if grip and not p["panic"]:
                    issues.append("panic")
                if new and not late and minimum<=width<least["stair"]:
                    reviews.append("route_class")
        if new and kind=="stair" and width>200:
            reviews.append("handrail_division")
        credit = min(width,F(200)) if old else width
        return width,minimum,credit/rate[kind],issues,reviews

    exits,groups = m["exits"],m.get("groups",{})
    checked,members = {},{}
    for k in used+sites:
        d = exits[k]
        require(isinstance(d.get("basis"),str) and d["basis"].strip() and d["parts"] and
                all(d.get(v) is True for v in ("safe_discharge","clear","openable")),"Exit not verified: "+k)
        checked[k] = [part_check(p) for p in d["parts"]]
        members.setdefault(d.get("group",k),[]).append(k)
    shared = {g:[part_check(p) for p in parts] for g,parts in groups.items()}
    require(all(len(v)==1 or shared.get(g) for g,v in members.items()),
            "Enter the shared stair or passage of each exit group")
    fraction = None
    if m["scope"]=="room" and turkey and required>=2:
        scale = positive(m["scale_denominator"],"Check scale")
        diagonal = positive(m.get("diagonal_m",0),"Measure the longest room diagonal")
        fraction = diagonal/((3 if m["sprinklered"] else 2) if new else (4 if m["sprinklered"] else 3))

    def assess(active):
        group = {k:exits[k].get("group",k) for k in active}
        single = {k:min(c[2] for c in checked[k]) for k in active}
        caps = {}
        for g in sorted(set(group.values())):
            total = sum(single[k] for k in active if group[k]==g)
            caps[g] = min([total]+[c[2] for c in shared.get(g,[])])
        capacity = sum(caps.values(),F(0))
        issues = []
        if len(caps)<required:
            issues.append("exit_count")
        if capacity<load:
            issues.append("capacity")
        apart = None
        if fraction is not None and len(caps)>1:
            apart = max(hypot(*(float(F(num(p))-F(num(q))) for p,q in zip(m["nodes"][a],m["nodes"][b])))
                        for a,b in combinations(active,2) if group[a]!=group[b])*float(scale)/1000
            if apart<float(fraction):
                issues.append("separation")
        weak = set()
        if half and len(caps)>1 and sorted(caps.values())[-2]<load/2:
            weak = {g for g,v in caps.items() if v<load/2}
        share = max(F(1,2) if half else F(0),F(1,max(required,len(caps),1)))
        rows,flags = {},[]
        for k in active:
            g = group[k]
            parts = list(zip(exits[k]["parts"],checked[k]))+list(zip(groups.get(g,[]),shared.get(g,[])))
            found = ["half_load"] if g in weak else []
            reviews,shown = [],[]
            for p,(width,minimum,persons,bad,look) in parts:
                need = max(minimum,load*share*rate[p["type"]]) if g in weak or "capacity" in issues else minimum
                shown.append(dict(type=p["type"],width_cm=float(width),persons=round(float(persons),2),
                                  needed_cm=ceil(need),short=width<need))
                found += [p["type"]+":"+v for v in bad]
                reviews += [p["type"]+":"+v for v in look]
            rows[k] = dict(group=g,capacity=round(float(caps[g]),2),parts=shown,
                           issues=list(dict.fromkeys(found)),reviews=list(dict.fromkeys(reviews)))
            if found:
                flags.append(k)
        value = (len(issues)+len(weak)+sum(any(c[3] for c in checked[k]) for k in active),
                 max(0,required-len(caps)),max(F(0),load-capacity))
        rest = capacity-max(caps.values(),default=F(0))
        return value,dict(persons=round(float(load),2),count=len(caps),required_count=required,
                          capacity=round(float(capacity),2),issues=issues,exits=rows,flags=sorted(flags),gaps=[],
                          separation_m=None if apart is None else round(apart,2),
                          required_separation_m=None if fraction is None else round(float(fraction),2),
                          capacity_without_largest=round(float(rest),2))

    most = m.get("max_new_exits",3)
    require(type(most) is int and most>0,"Check max_new_exits")
    best,before = assess(used)
    after,tried = before,0
    for size in range(1,min(most,len(sites))+1):
        trials = []
        for chosen in combinations(sorted(sites),size):
            tried += 1
            require(tried<=5000,"Reduce exit candidates")
            value,trial = assess(used+list(chosen))
            trials.append((value,chosen,trial))
        value,chosen,trial = min(trials,key=lambda t:t[:2])
        if value<best:
            best,after = value,trial
            report["proposed"] = list(chosen)
    clean = not after["issues"] and not after["flags"]
    return dict(report,status="WIDTH_SCREEN_ONLY" if clean else "WIDTH_SCREEN_ISSUES_REMAIN",
                persons=round(float(load),2),spaces=rows,
                required_total_cm={k:round(float(load*v),2) for k,v in rate.items()},
                minimum_cm={k:float(v) for k,v in least.items()},
                basis={k:m[k] for k in ("country","scope","occupancy","building","sprinklered","high_rise",
                       "hospital","young_pupils","single_exit_basis","rules","exits","groups") if k in m},
                before=before,after_if_installed=after)

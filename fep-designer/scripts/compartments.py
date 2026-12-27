"""Screen fire compartment areas, enclosing walls and fire doors on one floor. No certification."""
from itertools import combinations
from math import ceil, hypot
import re
from call_points import is_2026, num, require

TOL = .5  # mm on the sheet
# Annex 3/C, minutes: basement deeper than 10 m, other basement, then building height
# below 5 m, up to 21.50 m, up to 30.50 m and above. First row without sprinklers, second with.
PLAIN = ((90,60,60,60,90,None),(60,60,30,60,60,120))
CARE = ((90,60,60,60,90,None),(90,60,30,60,90,120))
OFFICE = ((90,60,30,60,90,None),(60,60,30,30,60,120))
SHOP = ((90,60,60,60,90,None),(60,60,30,30,60,120))
WORKS = ((120,90,60,90,120,None),(90,60,30,60,90,120))
SAME = ((90,60,30,60,90,120),)*2
RATINGS = {"hotel":PLAIN,"dormitory":PLAIN,"dining":PLAIN,"assembly":PLAIN,"health":CARE,"education":CARE,
           "office":OFFICE,"retail":SHOP,"industrial":WORKS,"storage":WORKS,"apartment":SAME,"parking":SAME}
# Annex 4, m2 and the factor with suitable fire control systems. None means no limit.
AREAS = {"hotel":(4000,2),"dormitory":(4000,2),"health":(1500,2),"education":(6000,None),"office":(8000,2),
         "retail":(2000,None),"dining":(4000,None),"assembly":(6000,None),"apartment":(None,None),"parking":(None,None)}
HAZARD = {"industrial":{"ordinary_1_2":15000,"ordinary_3_up":6000},"storage":{"ordinary_1_2":5000,"ordinary_3_up":1000}}
SPECIAL = {"boiler":120,"kitchen":120,"transformer":120,"generator":120,"fuel":120,"stair":120,"lobby":120,
           "shaft":120,"fire_lift":120,"lift":60,"electrical":0}
# Added by the 2026 regulation.
LATE_RATINGS = {**RATINGS,"outpatient":CARE}
LATE_AREAS = {**AREAS,"outpatient":(2000,2)}
SHAFTS = ("stair","lobby","shaft","fire_lift","lift")
INTERNAL = ("smoke_stop","bedroom_corridor")
KINDS = ("door","glazing","hatch","lift_door","penetration","duct")


def xy(p):
    require(isinstance(p,list) and len(p)==2,"Expected x,y in sheet mm")
    return tuple(float(num(v)) for v in p)


def gap(p,a,b):
    """Distance from a point to a segment."""
    dx,dy = b[0]-a[0],b[1]-a[1]
    size = dx*dx+dy*dy
    t = 0 if not size else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/size))
    return hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)


def edges(poly):
    return list(zip(poly,poly[1:]+poly[:1]))


def size(poly):
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in edges(poly)))/2


def inside(p,poly):
    """True only well inside the outline."""
    if min(gap(p,a,b) for a,b in edges(poly))<=TOL:
        return False
    odd = False
    for a,b in edges(poly):
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:
            odd = not odd
    return odd


def cross(a,b,c,d):
    """True when two segments cross away from their ends."""
    def side(p,q,r):
        return ((q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0]))/max(hypot(q[0]-p[0],q[1]-p[1]),1e-9)
    s,t = (side(a,b,c),side(a,b,d)),(side(c,d,a),side(c,d,b))
    return min(map(abs,s+t))>TOL and s[0]*s[1]<0 and t[0]*t[1]<0


def shared(a,b,line):
    """Parts of edge a-b, in mm from a, that lie on the given lines."""
    length,found = hypot(b[0]-a[0],b[1]-a[1]),[]
    for p,q in line:
        along,off = [],[]
        for r in (p,q):
            along.append(((r[0]-a[0])*(b[0]-a[0])+(r[1]-a[1])*(b[1]-a[1]))/length)
            off.append(abs((r[0]-a[0])*(b[1]-a[1])-(r[1]-a[1])*(b[0]-a[0]))/length)
        lo,hi = max(0,min(along)),min(length,max(along))
        if max(off)<=TOL and hi-lo>TOL:
            found.append((lo,hi))
    return found


def uncovered(poly,lines):
    left = []
    for a,b in edges(poly):
        length,at = hypot(b[0]-a[0],b[1]-a[1]),0
        for lo,hi in sorted(shared(a,b,lines))+[(length,length)]:
            if lo-at>TOL:
                left.append([[round(a[i]+(b[i]-a[i])*t/length,2) for i in (0,1)] for t in (at,lo)])
            at = max(at,hi)
    return left


def split(poly,p,q):
    """Cut an outline with a straight wall. Return None when the wall does not span it."""
    ring = list(poly)
    for r in (p,q):
        if min(gap(r,a,b) for a,b in edges(ring))>TOL:
            return None
        if all(hypot(r[0]-v[0],r[1]-v[1])>TOL for v in ring):
            i = min(range(len(ring)),key=lambda i:gap(r,*edges(ring)[i]))
            ring.insert(i+1,r)
    i,j = sorted(min(range(len(ring)),key=lambda i:hypot(ring[i][0]-r[0],ring[i][1]-r[1])) for r in (p,q))
    if any(cross(p,q,a,b) for a,b in edges(poly)) or \
            not all(inside((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t),poly) for t in (.25,.5,.75)):
        return None
    return ring[i:j+1],ring[j:]+ring[:i+1]


def screen_compartments(m):
    require(m["kind"]=="compartment","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites = m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited openings")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(m["nodes"]) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),"Duplicate, unknown or invalid ID")
    nodes = {k:xy(m["nodes"][k]) for k in ids}
    require(len(set(nodes.values()))==len(ids),"Duplicate opening position")
    report = dict(kind="compartment",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_COMPARTMENT_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("barriers_verified") is True and m.get("sites_screened") is True,
            "Verify walls, slabs, openings and candidate walls first")
    turkey = m["country"]=="TR"
    scale = float(num(m["scale_denominator"]))/1000
    require(scale>0,"Check scale")
    advisory = turkey and m.get("building")=="existing"
    building,rules,late = [],m.get("rules"),is_2026(m)
    ratings,areas = (LATE_RATINGS,LATE_AREAS) if late else (RATINGS,AREAS)
    if turkey:
        require(m.get("building") in ("new","existing") and type(m.get("sprinklered")) is bool and
                m.get("storey") in ("basement","upper"),"Check building status, sprinklers and storey")
        tall,built = float(num(m["building_height_m"])),float(num(m["structure_height_m"]))
        require(tall>0 and built>0,"Check heights")
        above = 2 if tall<5 else 3 if tall<=21.5 else 4 if tall<=30.5 else 5
        if m["storey"]=="basement":
            depth = float(num(m["basement_depth_m"]))
            require(depth>0,"Check basement depth")
            column = 0 if depth>10 else 1
        else:
            column = above
        control = m.get("fire_control_basis")
        require(control is None or isinstance(control,str) and control.strip(),"Describe the fire control systems")
    else:
        require(isinstance(rules,dict) and all(float(num(rules[k]))>0 for k in ("wall_min","door_min","slab_min")) and
                (rules["max_area_m2"] is None or float(num(rules["max_area_m2"]))>0),"Enter verified compartment rules")

    def table(use,col):
        if not turkey:
            return rules["wall_min"]
        value = ratings[use][m["sprinklered"]][col]
        if value is None:
            if "sprinklers" not in building:
                building.append("sprinklers")
            value = 120
        return value

    comps = m["compartments"]
    require(isinstance(comps,dict) and comps,"List every compartment")
    outline,limit = {},{}
    for k,c in comps.items():
        require(re.fullmatch("[A-Za-z0-9_-]+",k) and k not in ("outside","neighbour"),"Invalid compartment ID")
        role = c.get("role","space")
        require(role=="space" or role in SPECIAL,"Unknown compartment role: "+k)
        require(not turkey or c.get("use") in ratings,"Unknown compartment use: "+k)
        poly = [xy(p) for p in c["outline_mm"]]
        sides = edges(poly)
        require(len(poly)>2 and size(poly)>1 and all(hypot(a[0]-b[0],a[1]-b[1])>TOL for a,b in sides) and
                not any(cross(*s,*t) for s,t in combinations(sides,2)),"Check compartment outline: "+k)
        outline[k] = poly
        extra = float(num(c.get("other_floors_m2",0)))
        require(extra>=0 and type(c.get("floors",1)) is int and c.get("floors",1)>0,"Check open floors: "+k)
        limit[k] = None
        if role=="space" and turkey:
            if c["use"] in HAZARD:
                require(c.get("hazard") in HAZARD[c["use"]] and type(m.get("single_storey")) is bool,
                        "Give the hazard class and storey count")
                free = control or c["hazard"]=="ordinary_1_2" and m["single_storey"]
                limit[k] = None if free else HAZARD[c["use"]][c["hazard"]]
            else:
                area,factor = areas[c["use"]]
                limit[k] = area if area is None or not control else area*factor if factor else None
        elif role=="space":
            limit[k] = rules["max_area_m2"]
    # A point just inside each edge also catches identical outlines.
    def near(poly):
        for a,b in edges(poly):
            length = hypot(b[0]-a[0],b[1]-a[1])
            for s in (1,-1):
                p = ((a[0]+b[0])/2-s*2*TOL*(b[1]-a[1])/length,(a[1]+b[1])/2+s*2*TOL*(b[0]-a[0])/length)
                if inside(p,poly):
                    yield p
    for a,b in combinations(outline,2):
        require(not any(inside(p,outline[b]) for p in near(outline[a])) and
                not any(inside(p,outline[a]) for p in near(outline[b])) and
                not any(cross(*s,*t) for s in edges(outline[a]) for t in edges(outline[b])),
                f"Compartments overlap: {a}, {b}")

    def role_of(k):
        return comps[k].get("role","space") if k in comps else k

    def special(k):
        """Rating a special room asks for. Shafts and lifts follow Annex 3/B and article 62 of 2026."""
        role = role_of(k)
        if late and role=="shaft":
            return 30 if built<=12.5 else 60 if built<21.5 else 120
        if late and role=="lift" and open_lift(k):
            return 120
        return SPECIAL.get(role,0)

    def open_lift(k):
        require(type(comps[k].get("serves_basement")) is bool,"State whether the lift serves a basement: "+k)
        if not comps[k]["serves_basement"]:
            return False
        require(type(comps[k].get("basement_lobby")) is bool,"State whether basements have a lift lobby: "+k)
        return not comps[k]["basement_lobby"]

    def wall_need(b):
        sides,job = b["between"],b.get("function")
        if job in INTERNAL and turkey:
            need = 60
        else:
            need = max([60 if turkey else 0]+[table(comps[k].get("use"),column if turkey else 0) for k in sides if k in comps])
            if turkey:
                if tall>30.5 and m["storey"]=="upper" and b.get("loadbearing") is False:
                    need = min(need,90)
                roles = [role_of(k) for k in sides]
                if not set(roles)<={"stair","lobby","fire_lift"}:
                    # Service shafts have their own row in Annex 3/B of 2026.
                    need = max([0 if late and "shaft" in roles else need]+[special(k) for k in sides])
                elif late:
                    need = 60
                if "neighbour" in roles:
                    need = max(need,90)
        return max(need,num(b.get("needed_min",0)))

    def wall_check(b):
        need = wall_need(b)
        require(type(b.get("continuous")) is bool and num(b["rating_min"])>=0,"Check wall rating and joints")
        return need,(["rating"] if num(b["rating_min"])<need else [])+([] if b["continuous"] else ["continuity"])

    def opening_check(d,b,need_wall):
        kind,roles = d.get("type"),[role_of(k) for k in b["between"]]
        require(kind in KINDS,"Unknown opening type")
        rating,bad,look,stair = num(d["rating_min"]),[],[],False
        require(rating>=0,"Check opening rating")
        if kind in ("penetration","duct"):
            need = need_wall
            if kind=="duct" and d.get("no_damper_basis"):
                look.append("no_damper")
            elif rating<need:
                bad.append("damper" if kind=="duct" else "seal")
            return ceil(need),bad,look,stair
        need = ceil(need_wall/2) if turkey else rules["door_min"]
        if late:
            # Annex 3 note. Openings between buildings keep the wall rating (25/2).
            need = need_wall-30 if kind in ("door","hatch") and need_wall>=90 and "neighbour" not in roles else need_wall
            if b.get("function")=="bedroom_corridor" and kind=="door":
                need = 30
        if turkey:
            if b.get("function")=="smoke_stop":
                need = 60
            if "boiler" in roles and kind=="door":
                need = max(need,90)
            if not late and kind=="hatch" and "shaft" in roles and (tall>21.5 or built>30.5):
                need = 90
            if not late and kind=="door" and "shaft" in roles and (tall>21.5 or built>30.5):
                need = 90
            if kind=="lift_door":
                need = 60 if built>51.5 else 30
                if late:
                    need = 60 if built>=21.5 else 30 if built>12.5 else 0
                    if any(role_of(k)=="lift" and open_lift(k) for k in b["between"]):
                        need = 90
            if kind=="door" and {"stair","lobby"}&set(roles):
                stair,need = True,60
                for k in b["between"]:
                    if role_of(k) in ("stair","lobby"):
                        require(type(comps[k].get("floors_served")) is int and comps[k]["floors_served"]>0 and
                                type(comps[k].get("serves_basement")) is bool,"State the floors served by "+k)
                        long = comps[k]["floors_served"]>=4 or comps[k]["serves_basement"]
                        if late:
                            long = tall>15.5 or comps[k]["serves_basement"] and comps[k]["floors_served"]>4
                        if built>=30.5 if advisory else long:
                            need = 90
                if not advisory and need==60 and 60<=rating<90:
                    look.append("door_rating")
        need = max(need,num(d.get("needed_min",0)))
        if rating<need:
            bad.append("rating")
        if kind=="door":
            require(all(type(d.get(v)) is bool for v in ("self_closing","smoke_tight")) and
                    d.get("held_open") in ("no","alarm","blocked"),"Check door closer, seals and hold-open")
            if not d["self_closing"]:
                bad.append("self_closing")
            if not d["smoke_tight"] and b.get("function")!="bedroom_corridor":
                bad.append("smoke")
            if d["held_open"]=="blocked":
                bad.append("held_open")
        elif kind=="hatch":
            require(type(d.get("smoke_tight")) is bool,"Check hatch seals")
            if not d["smoke_tight"]:
                bad.append("smoke")
        return ceil(need),bad,look,stair

    def segments(b):
        line = [xy(p) for p in b["line_mm"]]
        require(len(line)>1 and all(hypot(p[0]-q[0],p[1]-q[1])>TOL for p,q in zip(line,line[1:])),"Check wall line")
        return list(zip(line,line[1:]))

    lines,walls,links = {},{},[]
    for k,b in m["barriers"].items():
        require(isinstance(b["between"],list) and len(b["between"])==2 and
                all(s in comps or s in ("outside","neighbour") for s in b["between"]) and b["between"][0] in comps,
                "Check the two sides of wall "+k)
        a,z = b["between"]
        internal = b.get("function") in INTERNAL
        require(b.get("function") is None or internal,"Unknown wall function")
        require((a==z)==internal,"Check wall function and sides: "+k)
        lines[k] = segments(b)
        for s in () if internal else [s for s in (a,z) if s in comps]:
            on = [v for e in edges(outline[s]) for v in shared(*e,lines[k])]
            total = sum(hypot(q[0]-p[0],q[1]-p[1]) for p,q in lines[k])
            require(sum(h-l for l,h in on)>=total-TOL*2*len(lines[k]),f"Wall {k} is not on the outline of {s}")
        if z=="outside":
            continue
        need,bad = wall_check(b)
        walls[k] = dict(rating_min=float(b["rating_min"]),needed_min=ceil(need),issues=bad)
        if bad and not internal and z in comps:
            links.append((k,None))

    openings = {}
    require(set(m["openings"])==set(existing),"Describe every confirmed opening")
    for k,d in m["openings"].items():
        require(d.get("barrier") in walls,"Put opening in a rated wall: "+k)
        b = m["barriers"][d["barrier"]]
        require(min(gap(nodes[k],*s) for s in lines[d["barrier"]])<=2*TOL,"Opening is not on its wall: "+k)
        need,bad,look,stair = opening_check(d,b,walls[d["barrier"]]["needed_min"])
        if k not in used:
            bad = ["not_verified"]+bad
        openings[k] = dict(type=d["type"],rating_min=float(d["rating_min"]),needed_min=need,issues=bad,reviews=look,
                           binding=[v for v in bad if v in ("rating","smoke")] if stair or not advisory else [])
        if bad and b["between"][1] in comps and b.get("function") not in INTERNAL:
            links.append((d["barrier"],nodes[k]))

    rows = {}
    for k,c in comps.items():
        open_ = uncovered(outline[k],[s for w,b in m["barriers"].items() if k in b["between"] and
                                      b.get("function") not in INTERNAL for s in lines[w]])
        bad,role = ["open_boundary"] if open_ else [],role_of(k)
        if role not in SHAFTS:
            slabs = c.get("slab_min")
            require(isinstance(slabs,list) and len(slabs)==2 and all(v is None or num(v)>=0 for v in slabs),
                    "Give the slab ratings below and above "+k)
            for i,value in enumerate(slabs):
                need = max(60,table(c["use"],column),SPECIAL.get(role,0)) if turkey else rules["slab_min"]
                if turkey and m["storey"]=="basement" and i==1:
                    require(type(m.get("top_basement")) is bool,"State whether this is the top basement")
                    if m["top_basement"]:
                        need = max(need,90,table(c["use"],above))
                if turkey and m["storey"]=="upper" and i==0 and m.get("over_basement") is True:
                    need = max(need,90)
                if value is not None and num(value)<need and "slab" not in bad:
                    bad.append("slab")
        if turkey and role=="space" and tall>(30.5 if c["use"]=="apartment" else 21.5) and m["storey"]=="upper":
            require("floor_level_m" in m,"Give the level of this floor")
            if num(m["floor_level_m"])>(30.5 if c["use"]=="apartment" else 21.5) and c.get("floors",1)>3:
                bad.append("floors")
        rows[k] = dict(role=role,issues=bad,open_mm=round(sum(hypot(q[0]-p[0],q[1]-p[1]) for p,q in open_),1),open=open_)
    if turkey and any(c["use"]=="health" for c in comps.values()):
        require(type(m.get("sleeping_floor")) is bool,"State whether patients sleep on this floor")

    dividers = {}
    for k in sites:
        d = m["dividers"][k]
        require(d["splits"] in comps and role_of(d["splits"])=="space" and len(d["line_mm"])==2,"Check divider "+k)
        wall = dict(d,between=[d["splits"],d["splits"]])
        need,bad = wall_check(wall)
        line = segments(d)
        require(min(gap(nodes[k],*s) for s in line)<=2*TOL,"Divider door is not on its wall: "+k)
        leaf_need,leaf,_,_ = opening_check(d["door"],wall,need)
        dividers[k] = dict(splits=d["splits"],line=line[0],needed_min=ceil(need),door_needed_min=leaf_need,
                           bad=bad+["door:"+v for v in leaf])

    def cut(chosen):
        """Place the chosen walls. A wall may end on another chosen wall."""
        parts,waiting = {k:[p] for k,p in outline.items()},list(chosen)
        while waiting:
            for k in waiting:
                polys = parts[dividers[k]["splits"]]
                hit = next(((i,pair) for i,p in enumerate(polys) for pair in [split(p,*dividers[k]["line"])] if pair),None)
                if hit:
                    polys[hit[0]:hit[0]+1] = hit[1]
                    waiting.remove(k)
                    break
            else:
                return None
        return {k if len(v)==1 else f"{k}.{i+1}":(k,p) for k,v in parts.items() for i,p in enumerate(v)}

    def assess(chosen):
        parts = cut(chosen)
        if parts is None:
            return None
        area = {n:size(p)*scale**2+float(num(comps[k].get("other_floors_m2",0))) for n,(k,p) in parts.items()}
        spaces = [n for n,(k,_) in parts.items() if role_of(k)=="space"]
        root = {n:n for n in spaces}
        def find(n):
            while root[n]!=n:
                n = root[n]
            return n
        # A failed wall or opening joins the spaces on both sides.
        for wall,spot in links:
            touch = [n for n in spaces if parts[n][0] in m["barriers"][wall]["between"] and
                     (any(shared(*e,lines[wall]) for e in edges(parts[n][1])) if spot is None else
                      min(gap(spot,*e) for e in edges(parts[n][1]))<=2*TOL)]
            for n in touch[1:]:
                root[find(n)] = find(touch[0])
        shown,excess = {},0
        for n,(k,poly) in parts.items():
            group = [v for v in spaces if n in root and find(v)==find(n)] or [n]
            total = sum(area[v] for v in group)
            caps = [limit[parts[v][0]] for v in group if limit[parts[v][0]] is not None]
            top,bad = limit[k],[]
            if top is not None and area[n]>top+1e-6:
                bad = ["area"]
            elif caps and total>min(caps)+1e-6:
                bad = ["area_open"]
            if bad:
                excess += total-min(caps)
            shown[n] = dict(compartment=k,area_m2=round(area[n],2),effective_m2=round(total,2),limit_m2=top,issues=bad)
        found = list(building)
        care = [n for n in spaces if comps[parts[n][0]].get("use")=="health"] if turkey else []
        if care and m["sleeping_floor"] and not m.get("refuge_basis") and len({find(n) for n in care})<2 and \
                sum(size(parts[n][1])*scale**2 for n in care)>300:
            found.append("health_split")
        faults = (len(found)+sum(len(v["issues"]) for v in shown.values())+sum(len(v["issues"]) for v in rows.values())+
                  sum(len(v["issues"]) for v in walls.values())+sum(len(v["issues"]) for v in openings.values()))
        return (faults,round(excess,6)),dict(parts=shown,compartments=rows,barriers=walls,openings=openings,issues=found,
                    gaps=[],flags=sorted(k for k,v in openings.items() if v["issues"]))

    for k in sites:
        others = [v for v in sites if v!=k]
        require(any(assess([k,*c]) for n in range(min(2,len(others))+1) for c in combinations(others,n)),
                "Divider does not span its compartment: "+k)
    most = m.get("max_new_walls",3)
    require(type(most) is int and most>0,"Check max_new_walls")
    report["rejected"] = {k:dividers[k]["bad"] for k in sites if dividers[k]["bad"]}
    options = sorted(set(sites)-set(report["rejected"]))
    best,first = assess([])
    after,tried = first,0
    for count in range(1,min(most,len(options))+1):
        trials = []
        for chosen in combinations(options,count):
            tried += 1
            require(tried<=5000,"Reduce candidate walls")
            result = assess(list(chosen))
            if result:
                trials.append((result[0],chosen,result[1]))
        if trials:
            value,chosen,trial = min(trials,key=lambda t:t[:2])
            if value<best:
                best,after = value,trial
                report["proposed"] = list(chosen)
    # Labels are wide, so horizontal distances count for less.
    walls_drawn = [s for k in report["proposed"] for s in [dividers[k]["line"]]]
    taken = list(nodes.values())
    flat = lambda p:(p[0]/5,p[1])
    for shown,chosen in ((first,[]),(after,report["proposed"])):
        if chosen or shown is first:
            for n,(k,poly) in cut(chosen).items():
                if chosen and n==k:
                    continue
                xs,ys = zip(*poly)
                spots = [(min(xs)+(max(xs)-min(xs))*i/24,min(ys)+(max(ys)-min(ys))*j/24) for i in range(1,24) for j in range(1,24)]
                spots = [p for p in spots if inside(p,poly)] or [poly[0]]
                best_spot = max(spots,key=lambda p:min(
                    [gap(flat(p),flat(a),flat(b)) for a,b in edges(poly)+walls_drawn]+
                    [hypot((p[0]-q[0])/5,p[1]-q[1])/2 for q in taken]))
                shown["parts"][n]["centre_mm"] = [round(v,2) for v in best_spot]
                taken.append(best_spot)
    for n,p in after["parts"].items():
        p.setdefault("centre_mm",first["parts"].get(n,{}).get("centre_mm"))
    firm = any(v["binding"] for v in openings.values()) if advisory else best[0]
    return dict(report,advisory=advisory,
                status="COMPARTMENT_SCREEN_ISSUES_REMAIN" if firm else
                       "COMPARTMENT_SCREEN_ADVISORY" if best[0] else "COMPARTMENT_SCREEN_ONLY",
                dividers={k:dict(needed_min=v["needed_min"],door_needed_min=v["door_needed_min"]) for k,v in dividers.items()},
                basis={k:m[k] for k in ("country","building","sprinklered","building_height_m","structure_height_m","storey",
                       "basement_depth_m","top_basement","over_basement","floor_level_m","single_storey","sleeping_floor",
                       "fire_control_basis","refuge_basis","scale_denominator","rules","compartments","barriers","openings","dividers") if k in m},
                before=first,after_if_installed=after)

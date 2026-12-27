"""Screen smoke exhaust, natural vents and pressurisation on one floor. No fan or duct design."""
from itertools import combinations
from math import hypot
import re
from call_points import num, require
from compartments import cross, edges, gap, inside, size, xy

SPACES = ("parking","boiler","basement_storage","shelter","corridor","hotel_corridor","atrium","kitchen","generator","other")
SHAFTS = ("stair","lift","fire_lift")
OPENINGS = ("open","automatic","manual","both","fixed")
MODES = ("none","any","mechanical")
LIMITS = dict(closed_pa=50,open_pa=15,door_force_n=110,velocity_ms=1)


def value(d,key,low=0,strict=False):
    require(key in d,"Missing "+key)
    n = float(num(d[key]))
    require(n>low if strict else n>=low,"Check "+key)
    return n


def flag(d,key):
    require(type(d.get(key)) is bool,"State true or false for "+key)
    return d[key]


def label_spots(polys,points):
    """Place one label in each outline, away from edges and icons. Labels are wide."""
    flat = lambda p:(p[0]/5,p[1])
    taken,found = list(points),{}
    for k,poly in polys.items():
        xs,ys = zip(*poly)
        grid = [(min(xs)+(max(xs)-min(xs))*i/24,min(ys)+(max(ys)-min(ys))*j/24) for i in range(1,24) for j in range(1,24)]
        grid = [p for p in grid if inside(p,poly)] or [poly[0]]
        best = max(grid,key=lambda p:min([gap(flat(p),flat(a),flat(b)) for a,b in edges(poly)]+
                                         [hypot((p[0]-q[0])/5,p[1]-q[1])/2 for q in taken]))
        found[k] = [round(v,2) for v in best]
        taken.append(best)
    return found


def screen_smoke_control(m):
    require(m["kind"]=="smokecontrol","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites = m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited systems")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(m["nodes"]) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),"Duplicate, unknown or invalid ID")
    nodes = {k:xy(m["nodes"][k]) for k in ids}
    require(len(set(nodes.values()))==len(ids),"Duplicate system position")
    report = dict(kind="smokecontrol",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SMOKE_CONTROL_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("systems_verified") is True and m.get("sites_screened") is True,
            "Verify spaces, shafts, systems and candidates first")
    turkey = m["country"]=="TR"
    scale = value(m,"scale_denominator",strict=True)/1000
    old = late = False
    limits = LIMITS
    if turkey:
        require(m.get("regulation") in ("2007","2026"),"Choose the 2007 or 2026 regulation")
        require(m.get("building") in ("new","existing"),"Check building status")
        old,late = m["building"]=="existing",m["regulation"]=="2026"
        require(not (old and late),"Existing buildings keep the 2007 rules")
        home,built = flag(m,"dwelling"),value(m,"structure_height_m",strict=True)

    spaces,shafts = m["spaces"],m["shafts"]
    require(isinstance(spaces,dict) and isinstance(shafts,dict) and (spaces or shafts) and
            not set(spaces)&set(shafts) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in [*spaces,*shafts]),
            "Name each space and shaft once")
    outline,rooms = {},{}
    for k,s in spaces.items():
        kind = s.get("type")
        require(kind in SPACES,"Unknown space type: "+k)
        poly = outline[k] = [xy(p) for p in s["outline_mm"]]
        sides = edges(poly)
        require(len(poly)>2 and size(poly)>1 and not any(cross(*a,*b) for a,b in combinations(sides,2)),
                "Check space outline: "+k)
        area = size(poly)*scale**2
        total = value(s,"total_area_m2",strict=True) if "total_area_m2" in s else area
        require(total>=area-.01,"Total area is below the area on this floor: "+k)
        look,flow,vent = [],0,0
        if turkey:
            mode = "none"
            if kind in ("parking","boiler","basement_storage"):
                large = total>(1000 if late and kind=="parking" else 2000) and not (late and kind=="boiler")
                if large:
                    mode = "mechanical"
                    if late:
                        flow = area*(30 if kind=="basement_storage" and s.get("dust") is True else 18)
                    else:
                        flow = 10*area*value(s,"height_m",strict=True)
                elif kind=="parking" and s.get("car_lift") is True:
                    mode = "mechanical" if late else "any"
            elif kind=="shelter":
                mode = "any" if total>100 else "none"
            elif kind=="atrium":
                mode = "any"
            elif kind in ("kitchen","generator"):
                mode = "mechanical"
            elif kind in ("corridor","hotel_corridor"):
                if built>51.5 or kind=="hotel_corridor":
                    mode = "any"
                if built<=51.5 and s.get("smoke_stops_basis"):
                    mode = "none"
                    look.append("smoke_stops")
            if s.get("dust") is True:
                look.append("dust")
        else:
            mode = s.get("required")
            require(mode in MODES,"Enter the verified requirement: "+k)
        flow = max(flow,value(s,"needed_m3h") if "needed_m3h" in s else 0)
        vent = max(vent,value(s,"needed_vent_m2") if "needed_vent_m2" in s else 0)
        rooms[k] = dict(type=kind,mode=mode,area=area,total=total,flow=flow,vent=vent,look=look)

    wells = {}
    for k,s in shafts.items():
        kind = s.get("type")
        require(kind in SHAFTS,"Unknown shaft type: "+k)
        xy(s["at_mm"])
        vent = 0
        if not turkey:
            need = s.get("required")
            require(need in ("none","vent","pressure"),"Enter the verified requirement: "+k)
        elif kind=="fire_lift":
            need = "pressure"
        elif kind=="lift":
            need = "vent"
            if late:
                require(type(s.get("floors")) is int and s["floors"]>0,"State the floors joined by "+k)
                need = "vent" if s["floors"]>=4 else "none"
            if need=="vent":
                vent = max(.1,.025*value(s,"area_m2",strict=True))
        else:
            tall = value(s,"height_m",strict=True)
            require(type(s.get("basements")) is int and s["basements"]>=0,"State the basements served by "+k)
            if old:
                need = "vent" if tall>30.5 else "none"
                forced = tall>51.5 or home and built>51.5
                if home and 30.5<built<51.5:
                    forced |= flag(s,"only_stair")
            else:
                need = "vent"
                forced = tall>(30.5 if home else 21.5) if late else built>51.5 if home else tall>30.5
            if forced or s["basements"]>4:
                need = "pressure"
            if need=="vent" and late:
                vent = .025*value(s,"area_m2",strict=True)
        if need!="pressure" and "needed_vent_m2" in s:
            vent = max(vent,value(s,"needed_vent_m2"))
        wells[k] = dict(type=kind,need=need,vent=vent)

    if not turkey and any(m["systems"].get(k,{}).get("type")=="pressure" for k in ids):
        limits = {k:value(m["rules"],k,strict=True) for k in LIMITS}

    def common(d,bad,power=True):
        """Checks shared by exhaust and pressurisation fans."""
        if power:
            if not late and not flag(d,"generator"):
                bad.append("generator")
            if value(d,"cable_min")<60:
                bad.append("cable")
        require(d.get("activation") in ("automatic","remote","none"),"Check fan activation")

    def inspect(k):
        d = m["systems"].get(k)
        require(isinstance(d,dict) and d.get("type") in ("exhaust","vent","pressure"),"Describe each system: "+k)
        kind,serves,bad,look,weak = d["type"],d["serves"],[],[],[]
        if kind=="pressure":
            require(isinstance(serves,list) and serves and len(set(serves))==len(serves) and set(serves)<=set(shafts),
                    "A pressurisation fan serves shafts: "+k)
            common(d,bad)
            if late:
                if not str(d.get("standard_basis") or "").strip():
                    bad.append("standard")
            else:
                for key,name,low in (("closed_pa","closed_pa",True),("open_pa","open_pa",True),
                                     ("door_force_n","door_force",False),("velocity_ms","velocity",True)):
                    got = value(d,key)
                    if got<limits[key] if low else got>limits[key]:
                        bad.append(name)
                        weak.append([key,got,limits[key]])
                if "lobby_pa" in d and value(d,"lobby_pa")>=value(d,"closed_pa"):
                    bad.append("lobby_pressure")
                for key in ("relief","manual_switch"):
                    if not flag(d,key):
                        bad.append(key)
            if not flag(d,"intake_outside"):
                bad.append("intake_outside")
            if value(d,"intake_gap_m")<5:
                bad.append("intake_gap")
            if not flag(d,"intake_detector"):
                bad.append("intake_detector")
            if d["activation"]!="automatic":
                bad.append("activation")
            stairs = [float(num(shafts[s]["height_m"])) for s in serves if wells[s]["type"]=="stair"] if turkey else []
            if stairs:
                points = d.get("injection_points")
                require(type(points) is int and points>0,"Count the injection points")
                if built>51.5:
                    require(type(d.get("injection_floors")) is int and d["injection_floors"]>0,"State the floors between injection points")
                    if d["injection_floors"]>3:
                        bad.append("injection")
                elif max(stairs)>(21.5 if late else 25) and (points<2 or
                        points==2 and value(d,"injection_span_m")<max(stairs)/2):
                    bad.append("injection")
        else:
            require(isinstance(serves,dict) and serves and set(serves)<=set(spaces)|(set(shafts) if kind=="vent" else set()),
                    "Check what the system serves: "+k)
            for s in serves:
                value(serves,s,strict=True)
            if not flag(d,"outside"):
                bad.append("outside")
            if kind=="vent":
                require(d.get("opening") in OPENINGS,"Check how the vent opens")
                fine = {"open","automatic","manual","both"}
                for s in serves:
                    if s in wells and wells[s]["type"]!="stair":
                        fine &= {"open","automatic","both"}
                    elif s in wells and late:
                        fine &= {"both"}
                if d["opening"] not in fine:
                    bad.append("opening")
            else:
                types = {rooms[s]["type"] for s in serves}
                if types&{"parking","boiler","basement_storage","kitchen","generator"} and not flag(d,"independent"):
                    bad.append("independent")
                if types&{"kitchen","generator"} and value(d,"outlet_gap_m")<5:
                    bad.append("outlet_gap")
                if "kitchen" in types:
                    if flag(d,"damper"):
                        bad.append("kitchen_damper")
                    if value(d,"combustible_gap_cm")<50:
                        bad.append("combustible_gap")
                common(d,bad,types!={"kitchen"})
                if d["activation"]=="none" and types!={"kitchen"}:
                    bad.append("activation")
                if any(spaces[s].get("gas") is True for s in serves) and d.get("ex_proof") is not True:
                    bad.append("ex_proof")
        if kind!="vent":
            if turkey and not flag(d,"monitored") and not (kind=="exhaust" and types=={"kitchen"}):
                bad.append("monitored")
            if not flag(d,"tested") and k in existing:
                look.append("no_test")
        # Part 10 does not extend these to existing buildings.
        if old:
            look += [v for v in bad if v in ("generator","cable","monitored")]
            bad = [v for v in bad if v not in ("generator","cable","monitored")]
        firm = not old or kind=="pressure" or any(s in wells for s in serves)
        return dict(type=kind,serves=serves,issues=bad,reviews=look,weak=weak,binding=firm)

    checked = {k:inspect(k) for k in used+sites}

    def assess(active):
        shown,short = {},0
        for k,s in rooms.items():
            fans = [v for v in active if checked[v]["type"]=="exhaust" and k in checked[v]["serves"]]
            vents = [v for v in active if checked[v]["type"]=="vent" and k in checked[v]["serves"]]
            flow = sum(float(num(checked[v]["serves"][k])) for v in fans)
            free = sum(float(num(checked[v]["serves"][k])) for v in vents)
            bad,look = [],list(s["look"])
            if s["mode"]=="mechanical" and not fans:
                bad.append("no_exhaust")
                short += s["flow"] or 1
            elif s["mode"]=="any" and not fans and not vents:
                bad.append("no_smoke_control")
                short += 1
            elif fans and flow<s["flow"]-1e-6:
                bad.append("airflow")
                short += s["flow"]-flow
            elif vents and not fans and free<s["vent"]-1e-9:
                bad.append("vent_area")
                short += s["vent"]-free
            if s["mode"]!="none" and not bad and not (s["flow"] if fans else s["vent"]):
                look.append("design_size")
            shown[k] = dict(type=s["type"],required=s["mode"],area_m2=round(s["area"],2),total_area_m2=round(s["total"],2),
                            needed_m3h=round(s["flow"],1),airflow_m3h=round(flow,1),needed_vent_m2=round(s["vent"],3),
                            vent_m2=round(free,3),issues=bad,reviews=look,binding=not old)
        tubes = {}
        for k,s in wells.items():
            fans = [v for v in active if checked[v]["type"]=="pressure" and k in checked[v]["serves"]]
            vents = [v for v in active if checked[v]["type"]=="vent" and k in checked[v]["serves"]]
            free,bad = sum(float(num(checked[v]["serves"][k])) for v in vents),[]
            if s["need"]=="pressure" and not fans:
                bad.append("no_pressure")
                short += 1
            elif s["need"]=="vent" and not fans:
                if not vents:
                    bad.append("no_vent")
                    short += 1
                elif free<s["vent"]-1e-9:
                    bad.append("vent_area")
                    short += s["vent"]-free
            tubes[k] = dict(type=s["type"],required=s["need"],needed_vent_m2=round(s["vent"],3),vent_m2=round(free,3),
                            pressurised_by=fans,issues=bad,binding=not (old and s["type"]=="fire_lift"))
        rows = {k:{a:checked[k][a] for a in ("type","issues","reviews","weak","binding")} for k in active}
        everything = [*shown.values(),*tubes.values(),*rows.values()]
        return (sum(len(v["issues"]) for v in everything),round(short,6)),dict(spaces=shown,shafts=tubes,systems=rows,gaps=[],
            flags=sorted({k for k in rows if rows[k]["issues"]}|set(report["excluded"])),
            firm=any(v["issues"] and v["binding"] for v in everything))

    most = m.get("max_new_systems",3)
    require(type(most) is int and most>0,"Check max_new_systems")
    report["rejected"] = {k:checked[k]["issues"] for k in sites if checked[k]["issues"]}
    options = sorted(set(sites)-set(report["rejected"]))
    best,first = assess(used)
    after,tried = first,0
    for count in range(1,min(most,len(options))+1):
        trials = []
        for chosen in combinations(options,count):
            tried += 1
            require(tried<=5000,"Reduce candidate systems")
            score,trial = assess(used+list(chosen))
            trials.append((score,chosen,trial))
        score,chosen,trial = min(trials,key=lambda t:t[:2])
        if score<best:
            best,after = score,trial
            report["proposed"] = list(chosen)
    spots = label_spots(outline,nodes.values())
    for result in (first,after):
        for k,s in result["spaces"].items():
            s["label_mm"] = spots[k]
    return dict(report,advisory=old,regulation=m.get("regulation"),
                status="SMOKE_CONTROL_ISSUES_REMAIN" if after["firm"] else
                       "SMOKE_CONTROL_ADVISORY" if best[0] else "SMOKE_CONTROL_SCREEN_ONLY",
                basis={k:m[k] for k in ("country","regulation","building","dwelling","structure_height_m","scale_denominator",
                       "rules","spaces","shafts","systems") if k in m},
                before=first,after_if_installed=after)

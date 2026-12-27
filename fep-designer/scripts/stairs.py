"""Screen escape stair count, capacity and geometry over all floors. No certification."""
from fractions import Fraction as F
from itertools import combinations
from math import ceil
import re
from call_points import is_2026, num, require
from width import UNITS, positive, width_rules

TYPES = ("straight","winder","spiral","ramp")
AIR = ("none","natural","mechanical","pressurised")


def field(d,key,kind=None):
    """Read one measured field. Numbers become fractions."""
    require(key in d,"Missing stair data: "+key)
    value = d[key]
    if kind is None:
        value = F(num(value))
        require(value>=0,"Check "+key)
    else:
        require(type(value) is kind,"Check "+key)
    return value


def geometry(m,d,persons,floors_served,below,both):
    """Check one stair against the Turkish regulation. Return issues and points for the engineer."""
    new,kind,home = m["building"]=="new",d["type"],m["occupancy"]=="apartment"
    tall,built = (positive(m[k],"Check heights") for k in ("building_height_m","structure_height_m"))
    height,late = field(d,"height_m"),is_2026(m)
    widest = max(F(num(v)) for v in (d["width_cm"].values() if isinstance(d["width_cm"],dict) else [d["width_cm"]]))
    bad,look = [],[]
    def check(ok,name):
        if not ok and name not in bad:
            bad.append(name)
    if kind=="ramp":
        check(field(d,"slope_percent")<=(8 if late else 10),"slope")
        if late:
            check(field(d,"landing_cm")>=150 and field(d,"landing_width_cm")>=widest,"landing")
        else:
            check(field(d,"landing_cm")>=min(widest,F(100)),"landing")
    else:
        if kind=="spiral":
            fits = late or field(d,"noncombustible",bool)
            if new:
                fits = fits and persons<=25 and height<=F("9.5")
                if late:
                    young = m["occupancy"]=="education" and field(m,"young_pupils",bool)
                    fits = fits and m["occupancy"]!="health" and not young
            else:
                fits = (fits and persons<=100 and height<=F("51.5" if home else "30.5") and m["occupancy"]!="health"
                        and m.get("young_pupils") is not True and not (m.get("entertainment") is True and persons>50))
            check(fits,"type")
        if kind=="winder":
            if new:
                check((height if late else tall)<=F("15.5") and persons<=100,"type")
            else:
                check(m["occupancy"]!="health" and m.get("young_pupils") is not True,"type")
        check(field(d,"riser_mm")<=(175 if new or kind=="spiral" else 180),"riser")
        check(field(d,"tread_mm")>=(250 if new or kind=="spiral" else 200),"tread")
        if kind=="winder" and new:
            check(field(d,"narrow_tread_mm")>=(100 if home else 125),"narrow_tread")
        check(field(d,"headroom_cm")>=(250 if new and kind=="spiral" else 210),"headroom")
        if kind!="spiral":
            check(field(d,"landing_cm")>=widest,"landing")
            if new:
                check(field(d,"steps_min")>=4 and field(d,"steps_max")<=17,"steps")
                check(field(d,"landing_rise_cm")<=300,"landing_rise")
    require(d.get("place") in ("internal","external"),"Check stair place")
    if d["place"]=="external":
        check((height if late else tall)<=F("21.5" if new else "51.5" if home else "30.5"),"external_height")
        check(field(d,"opening_m")>=(3 if new else F("1.8")),"opening")
    else:
        # Articles 47/3 and 157 set the door rating. Article 38 asks for 90 minutes in every new stair.
        rated,tight = field(d,"door_min"),field(d,"smoke_tight",bool)
        low = built<F("30.5") if not new else floors_served<4 and not below
        if late:
            low = tall<=F("15.5") and not (below and floors_served>4)
        fits = rated>=(60 if low else 90) and tight
        sealed = field(d,"wall_min")>=120 and fits
        if new and sealed and rated<90:
            look.append("door_rating")
        if not new and rated and not fits:
            bad.append("door_rating")
        if not sealed:
            if new and not d.get("enclosure_basis"):
                bad.append("enclosure")
            else:
                look.append("enclosure")
        require(d.get("ventilation") in AIR,"Check stair ventilation")
        if new:
            pressure = built>F("51.5") if home else height>F("30.5")
            if late:
                pressure = height>F("30.5" if home else "21.5")
        else:
            pressure = height>F("51.5")
        if (pressure or below>4) and d["ventilation"]!="pressurised":
            bad.append("pressurisation")
        elif d["ventilation"]=="none" and (sealed if new else height>F("30.5")):
            bad.append("ventilation")
        if late and not field(d,"lobby",bool) and (built>=F("51.5") if home else height>F("30.5")):
            bad.append("lobby")
    if both:
        check(field(d,"basement_separated",bool),"basement_separation")
        lobby = field(d,"basement_lobby",bool)
        if new and floors_served>4 and not lobby:
            (look if home else bad).append("basement_lobby")
        look.append("converging")
    return bad,look


def screen_stairs(m):
    require(m["kind"]=="stairs","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,away = m["confirmed"],m["credited"],m["eligible"],m.get("elsewhere",[])
    require(all(isinstance(v,list) for v in (existing,used,sites,away)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited stairs")
    drawn = existing+sites
    require(len(set(drawn+away))==len(drawn+away) and set(drawn)<=set(m["nodes"]) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in drawn+away),"Duplicate, unknown or invalid ID")
    require(len({tuple(num(c) for c in m["nodes"][k]) for k in drawn})==len(drawn),"Duplicate stair position")
    report = dict(kind="stairs",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,elsewhere=away,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_STAIR_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("floors_verified") is True and m.get("sites_screened") is True,
            "Verify floor loads, stairs and candidates first")
    turkey = m["country"]=="TR"
    rules = dict(m,scope="floor")
    if turkey:
        require(m["occupancy"] in UNITS and m["building"] in ("new","existing") and type(m["sprinklered"]) is bool,
                "Check occupancy, building status and sprinklers")
        rules["high_rise"] = (positive(m["building_height_m"],"Check heights")>F("21.5") or
                              positive(m["structure_height_m"],"Check heights")>F("30.5"))
    new,late = turkey and m["building"]=="new",is_2026(m)
    old = turkey and not new

    # Floors run from the top down. Everyone moves towards the discharge floor.
    ids = [f["id"] for f in m["floors"]]
    require(len(set(ids))==len(ids)>1 and all(isinstance(i,str) and i.strip() for i in ids) and
            m["discharge_floor"] in ids and m["floor"] in ids,"List each floor once, from the top down")
    ground = ids.index(m["discharge_floor"])
    demand = {}
    for side in (range(ground),range(len(ids)-1,ground,-1)):
        load,count = F(0),1
        for i in side:
            floor = m["floors"][i]
            own = positive(floor.get("persons",0),"Check floor load")
            basis = floor.get("single_exit_basis")
            require(basis is None or isinstance(basis,str) and basis.strip(),"Explain the single stair")
            if late and basis:
                # Articles 48/4, 50/1 and 52. Other uses need their own provision.
                use,built = m["occupancy"],F(num(m["structure_height_m"]))
                top = F("12.5") if use in ("hotel","dormitory") else F("21.5")
                require(use in ("high_hazard","health","education","assembly") or built<top and
                        (use in ("apartment","hotel","dormitory") or own<50),
                        "Single stair not allowed at this height or load: "+ids[i])
            load = max(load,own)
            rate,_,needed,_ = width_rules(dict(rules,single_exit_basis=basis),own)
            count = max(count,needed)
            _,least,_,half = width_rules(dict(rules,single_exit_basis=basis),load)
            demand[ids[i]] = dict(own=own,load=load,count=count,least=least["stair"],
                                  half=half and count==2 if turkey else half,basis=basis)

    def inspect(k):
        d = m["stairs"][k]
        require(isinstance(d.get("basis"),str) and d["basis"].strip() and d.get("clear") is True and
                d.get("type") in TYPES,"Stair not verified: "+k)
        serves = d["serves"]
        require(isinstance(serves,list) and serves and len(set(serves))==len(serves) and
                set(serves)<=set(demand),"Check floors served: "+k)
        if isinstance(d["width_cm"],dict):
            require(set(d["width_cm"])==set(serves),"Give a width for each floor served: "+k)
        flights = {f:positive(d["width_cm"][f] if isinstance(d["width_cm"],dict) else d["width_cm"],
                              "Check clear width") for f in serves}
        per = rate["corridor" if d["type"]=="ramp" else "stair"]
        caps,least,broken,narrows = {},{},False,False
        for side in (range(ground-1,-1,-1),range(ground+1,len(ids))):
            way,gap = None,False
            for i in side:
                f = ids[i]
                if f not in serves:
                    gap = True
                    continue
                if gap:
                    broken = True
                    continue
                value = (min(flights[f],F(200)) if old else flights[f])/per
                narrows |= way is not None and way<value
                caps[f] = way = value if way is None else min(way,value)
                least[f] = demand[f]["least"]
                if d["type"]=="spiral" and turkey:
                    least[f] = max(least[f],F(100)) if new else least[f]+10
        bad,look = [],[]
        if broken:
            caps,bad = {},["continuity"]
        if narrows:
            bad.append("narrows")
        if any(flights[f]<least[f] for f in least):
            bad.append("min_width")
        out = d["discharge"]
        require(isinstance(out,dict) and out.get("type") in ("direct","lobby")+("protected",)*late,"Check stair discharge: "+k)
        door = positive(out["door_width_cm"],"Check discharge door")/rate["final_door"]
        if turkey:
            where = [ids.index(f) for f in serves]
            below = sum(i>ground for i in where)
            more,look = geometry(m,d,max(demand[f]["own"] for f in serves),len(serves)+1,below,
                                 0<below<len(serves))
            bad += more
            if new and out["type"]=="lobby":
                if len(serves)>1 and field(out,"distance_m")>(15 if m["sprinklered"] else 10):
                    bad.append("discharge_distance")
                if not field(out,"visible",bool):
                    bad.append("discharge_view")
        else:
            look = ["geometry"]
        return dict(flights=flights,caps=caps,least=least,per=per,bad=bad,look=look,door=door,
                    direct=out["type"]=="direct",open=out["type"]=="lobby",
                    lobby=d.get("place")=="external" or d.get("lobby") is True)

    checked = {k:inspect(k) for k in used+away+sites}
    require(m["floor"]==m["discharge_floor"] or all(m["floor"] in m["stairs"][k]["serves"] for k in used+sites),
            "Put stairs that do not reach this floor in elsewhere")

    def assess(active):
        floors,extra = [],{k:[] for k in active}
        needed,share_of = {k:{} for k in active},{k:F(0) for k in active}
        lack = short = F(0)
        for f in ids:
            if f not in demand:
                continue
            want = demand[f]
            caps = {k:checked[k]["caps"][f] for k in active if f in checked[k]["caps"]}
            total,bad = sum(caps.values(),F(0)),[]
            if len(caps)<want["count"]:
                bad.append("stair_count")
            if total<want["load"]:
                bad.append("capacity")
            lack += max(0,want["count"]-len(caps))
            short += max(F(0),want["load"]-total)
            weak = set()
            if want["half"] and len(caps)>1 and sorted(caps.values())[-2]<want["load"]/2:
                weak = {k for k,v in caps.items() if v<want["load"]/2}
            share = max(F(1,2) if want["half"] else F(0),F(1,max(want["count"],len(caps),1)))
            for k,v in caps.items():
                need = checked[k]["least"][f]
                if k in weak or "capacity" in bad:
                    need = max(need,want["load"]*share*checked[k]["per"])
                needed[k][f] = need
                if k in weak and "half_load" not in extra[k]:
                    extra[k].append("half_load")
                share_of[k] = max(share_of[k],min(v,want["load"]*v/total))
            floors.append(dict(id=f,persons=round(float(want["own"]),2),governing=round(float(want["load"]),2),
                               capacity=round(float(total),2),count=len(caps),required_count=want["count"],issues=bad))
        building = []
        arrive = {k:max(checked[k]["caps"].values()) for k in active if checked[k]["caps"]}
        if new and arrive:
            direct = [k for k in arrive if checked[k]["direct"]]
            if 2*len(direct)<len(arrive) or 2*sum(arrive[k] for k in direct)<sum(arrive.values()):
                # Protected corridors on every other stair replace direct exits (41/3 of 2026).
                if not late or any(checked[k]["open"] for k in arrive):
                    building.append("direct_half")
        if late and m["occupancy"]=="apartment" and F("30.5")<=F(num(m["structure_height_m"]))<F("51.5") and \
                not any(checked[k]["lobby"] for k in active):
            building.append("one_lobby")
        rows = {}
        for k in active:
            c = checked[k]
            found = c["bad"]+extra[k]
            if c["door"]<share_of[k] or late and num(m["stairs"][k]["discharge"]["door_width_cm"])<90:
                found.append("discharge_door")
            target = needed[k] or c["least"] or c["flights"]
            worst = max(target,key=lambda f:(target[f]-c["flights"][f],-ids.index(f)))
            here = c["caps"].get(m["floor"],min(c["caps"].values(),default=F(0)))
            rows[k] = dict(capacity=round(float(here),2),worst_floor=worst,width_cm=float(c["flights"][worst]),
                           needed_cm=ceil(target[worst]),short=c["flights"][worst]<target[worst],
                           floors={f:round(float(v),2) for f,v in c["caps"].items()},
                           issues=found,reviews=c["look"])
        value = (len(building)+sum(len(f["issues"]) for f in floors)+sum(len(r["issues"]) for r in rows.values()),
                 lack,short)
        return value,dict(floors=floors,stairs=rows,issues=building,gaps=[],
                          flags=sorted(k for k in active if rows[k]["issues"] and k not in away))

    most = m.get("max_new_stairs",3)
    require(type(most) is int and most>0,"Check max_new_stairs")
    report["rejected"] = {k:checked[k]["bad"] for k in sites if checked[k]["bad"]}
    options = sorted(set(sites)-set(report["rejected"]))
    best,before = assess(used+away)
    after,tried = before,0
    for size in range(1,min(most,len(options))+1):
        trials = []
        for chosen in combinations(options,size):
            tried += 1
            require(tried<=5000,"Reduce stair candidates")
            value,trial = assess(used+away+list(chosen))
            trials.append((value,chosen,trial))
        value,chosen,trial = min(trials,key=lambda t:t[:2])
        if value<best:
            best,after = value,trial
            report["proposed"] = list(chosen)
    return dict(report,status="STAIR_SCREEN_ISSUES_REMAIN" if best[0] else "STAIR_SCREEN_ONLY",
                basis={k:m[k] for k in ("country","occupancy","building","sprinklered","building_height_m",
                       "structure_height_m","young_pupils","entertainment","floors","discharge_floor","rules","stairs") if k in m},
                before=before,after_if_installed=after)

"""Screen gas detectors and automatic shut-off valves on one floor. No gas dispersion or explosion protection design."""
from itertools import combinations
from math import hypot
import re
from call_points import is_2026, require
from compartments import cross, edges, inside, size, xy
from smoke_control import flag, value

ROOMS = ("boiler","kitchen","generator","dispenser","tank","other")
STATION = ("dispenser","tank")


def room_duty(m,k,r,late):
    """Return what a room needs: detectors, count, valve and room issues."""
    turkey,kind,lpg = m["country"]=="TR",r["type"],r["gas"]=="lpg"
    def fails(key,name,must):
        return [name] if (must or key in r) and not flag(r,key) else []
    if not turkey:
        need,valve = flag(r,"required"),flag(r,"valve") if r["required"] else False
        count = r.get("min_detectors",1)
        require(type(count) is int and count>0,"Check min_detectors: "+k)
        return dict(required=need,needed=count if need else 0,valve=valve,
                    issues=[i for key,name in (("ventilated","ventilation"),("alarm","alarm"),("integrated","integrated"),("power_cut","power_cut"))
                            for i in fails(key,name,False)] if need else [])
    low = 2 if kind=="boiler" and not lpg else 1
    if kind=="kitchen":
        home,big = flag(r,"dwelling"),flag(r,"listed")
        require(type(r.get("persons_served")) is int and r["persons_served"]>=0,"Give persons_served: "+k)
        valve = not home and (big or r["persons_served"]>(50 if late else 100)) or lpg and flag(r,"basement")
        duty = valve or lpg and not home and flag(r,"industrial")
    else:
        duty = valve = kind in ("boiler",)+STATION
        require(duty or "required" in r,"State whether the gas company asks for detectors: "+k)
    if "required" in r:
        require(flag(r,"required") or not duty,"Turkish rules ask for detectors: "+k)
        if r["required"] and not valve:
            valve = flag(r,"valve") if "valve" in r else True
        duty = r["required"] or duty
    count = r.get("min_detectors",low)
    require(type(count) is int and count>=low,"Weaker than the Turkish rule: min_detectors")
    issues = []
    if duty:
        issues += fails("ventilated","ventilation",kind not in STATION)+fails("alarm","alarm",True)
        if kind=="boiler" and not lpg:
            issues += fails("integrated","integrated",late and value(r,"heat_kw",strict=True)>=2000)
        if kind in STATION:
            issues += fails("power_cut","power_cut",True)
        if kind=="boiler" and lpg and flag(r,"basement"):
            issues.append("lpg_basement")
    return dict(required=duty,needed=count if duty else 0,valve=valve,issues=issues)


def screen_gas_detection(m):
    require(m["kind"]=="gas","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,nodes = m["confirmed"],m["credited"],m["eligible"],m["nodes"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited devices")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    at = {k:xy(p) for k,p in nodes.items()}
    require(len({at[k] for k in ids})==len(ids),"Duplicate device position")
    report = dict(kind="gas",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],rule=m["rule"],
                  confirmed=existing,proposed=[],credited=used,excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SITE_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("sites_screened") is True,"Verify gas project, devices and candidates first")
    late,turkey = is_2026(m),m["country"]=="TR"
    scale,rule = value(m,"scale_denominator",strict=True)/1000,m["criteria"]
    require(isinstance(rule.get("basis"),str) and rule["basis"].strip(),"Give the basis of the criteria")
    reach = value(rule,"max_distance_m",strict=True)
    near = value(rule,"min_distance_m") if "min_distance_m" in rule else 0
    require(near<reach,"Check min_distance_m")
    alarm = value(rule,"max_alarm_lel",strict=True) if "max_alarm_lel" in rule else None

    rooms,shape,leaks,devices = m["rooms"],{},m["leaks"],m["devices"]
    require(rooms and leaks,"Give rooms with gas and their leak points")
    for k,r in rooms.items():
        require(r.get("type") in ROOMS and r.get("gas") in ("natural","lpg") and (r["type"] not in STATION or r["gas"]=="lpg"),
                "Check room and gas type: "+k)
        shape[k] = [xy(p) for p in r["outline_mm"]]
        require(len(shape[k])>2 and size(shape[k])>1,"Check outline: "+k)
        if r["gas"]=="natural":
            value(r,"ceiling_cm",strict=True)
        value(rule,"ceiling_gap_cm" if r["gas"]=="natural" else "floor_gap_cm",strict=True)
    duty = {k:room_duty(m,k,r,late) for k,r in rooms.items()}
    spots = {}
    for k,d in leaks.items():
        require(d.get("room") in rooms and inside(xy(d["at_mm"]),shape[d["room"]]),"Leak point outside its room: "+k)
        spots[k] = xy(d["at_mm"])
    require({d["room"] for d in leaks.values()}==set(rooms),"Give a leak point in every room")
    for k in ids:
        if k in used+sites:
            require(devices[k].get("type") in ("detector","valve"),"Check device type: "+k)
    detectors = [k for k in used+sites if devices[k]["type"]=="detector"]
    valves = [k for k in used+sites if devices[k]["type"]=="valve"]

    def far(d,leak):
        """Distance in metres, or None when a wall is in the way."""
        a,b = at[d],spots[leak]
        if any(cross(a,b,*e) for e in edges(shape[devices[d]["room"]])):
            return None
        middle = [(a[0]+(b[0]-a[0])*t/8,a[1]+(b[1]-a[1])*t/8) for t in range(1,8)]
        if a!=b and not all(inside(p,shape[devices[d]["room"]]) for p in middle):
            return None
        return round(hypot(a[0]-b[0],a[1]-b[1])*scale,2)

    # Hard faults remove the device from coverage. Soft faults can be corrected on site.
    hard,soft,seen = {},{},{}
    for k in detectors:
        d = devices[k]
        require(d.get("room") in rooms and inside(at[k],shape[d["room"]]),"Detector outside its room: "+k)
        require(all(devices[v]["type"]=="valve" for v in d.get("valves",[])),"Unknown valve: "+k)
        r = rooms[d["room"]]
        hard[k],soft[k] = [],[]
        if k in used and not flag(d,"works"):
            hard[k].append("works")
        if (turkey and r["type"] in ("boiler",)+STATION or "ex" in d) and not flag(d,"ex"):
            hard[k].append("ex")
        if d["gas"]!=r["gas"]:
            require(d["gas"] in ("natural","lpg"),"Check gas type: "+k)
            hard[k].append("gas")
        else:
            high = value(d,"height_cm",strict=True)
            if r["gas"]=="natural":
                if not r["ceiling_cm"]-rule["ceiling_gap_cm"]<=high<=r["ceiling_cm"]:
                    hard[k].append("height")
                elif "vent_top_cm" in r and high<=value(r,"vent_top_cm",strict=True):
                    hard[k].append("vent")
            elif high>(min(20,rule["floor_gap_cm"]) if turkey and r["type"] in STATION else rule["floor_gap_cm"]):
                hard[k].append("height")
        if alarm is not None and value(d,"alarm_lel",strict=True)>alarm:
            hard[k].append("threshold")
        seen[k] = {s:far(k,s) for s,v in leaks.items() if v["room"]==d["room"]}
        if any(v is not None and v<near for v in seen[k].values()):
            soft[k].append("near")
    serves = {}
    for k in valves:
        d = devices[k]
        require(isinstance(d.get("rooms"),list) and d["rooms"] and set(d["rooms"])<=set(rooms),"Check rooms of valve: "+k)
        require(all(devices[v]["type"]=="detector" for v in d.get("detectors",[])),"Unknown detector: "+k)
        require(not flag(d,"outside") or not any(inside(at[k],shape[r]) for r in d["rooms"]),"Valve is drawn inside the room: "+k)
        hard[k] = [f for f in ("works","fail_closed","outside") if (k in used or f!="works") and not flag(d,f)]
        soft[k] = ["reset"] if not flag(d,"reset") else []
        if any(rooms[r]["type"] in STATION for r in d["rooms"]) and turkey and not flag(d,"remote"):
            soft[k].append("remote")
        # LPG boiler rooms need the valve at the building entrance.
        serves[k] = [r for r in d["rooms"] if not (turkey and rooms[r]["type"]=="boiler" and rooms[r]["gas"]=="lpg") or flag(d,"entrance")]
        if len(serves[k])<len(d["rooms"]):
            soft[k].append("entrance")
    def linked(d,v):
        return d in devices[v].get("detectors",[]) or v in devices[d].get("valves",[])
    rejected = {k:hard[k]+soft[k] for k in sites if hard[k] or soft[k]}
    sites = sorted(set(sites)-set(rejected))

    def assess(new):
        active = list(used)+list(new)
        good = [k for k in active if not hard[k]]
        found,points,short,walk = {},{},0,0
        for k,r in rooms.items():
            need = duty[k]
            seers = sorted(d for d in good if d in seen and devices[d]["room"]==k)
            closers = sorted(v for v in good if v in serves and k in serves[v])
            lost = []
            for s in (s for s,v in leaks.items() if v["room"]==k):
                near_by = min(((seen[d][s],d) for d in seers if seen[d][s] is not None),default=None)
                hit = near_by if near_by and near_by[0]<=reach else None
                points[s] = dict(detector=hit and hit[1],distance_m=hit and hit[0])
                if need["required"]:
                    lost += [] if hit else [s]
                    walk += hit[0] if hit else 0
            tied = bool(closers) and all(any(linked(d,v) for v in closers) for d in seers)
            issues = (["count"] if len(seers)<need["needed"] else [])+(["coverage"] if lost else [])+(["valve"] if need["valve"] and not tied else [])
            short += max(0,need["needed"]-len(seers))+len(lost)+("valve" in issues)
            found[k] = dict(type=r["type"],gas=r["gas"],required=need["required"],valve_required=need["valve"],needed=need["needed"],
                            detectors=seers,valves=closers,undetected=lost,issues=issues+need["issues"])
        faults = {k:hard[k]+soft[k] for k in active}
        return (short,round(walk,2)),dict(rooms=found,leaks=points,devices=faults,gaps=[],flags=[k for k in active if faults[k]],
                                          undetected=sorted(s for r in found.values() for s in r["undetected"]))

    most = m.get("max_new_devices",4)
    require(type(most) is int and most>=0,"Check max_new_devices")
    score,before = assess([])
    after,chosen,tried = before,[],0
    for n in range(1,min(most,len(sites))+1):
        if not score[0]:
            break
        trials = []
        for extra in combinations(sites,n):
            tried += 1
            require(tried<=3000,"Reduce candidates or study fewer rooms")
            trials.append((assess(extra)[0],list(extra)))
        best,extra = min(trials)
        if best[0]<score[0]:
            score,chosen = best,extra
            after = assess(extra)[1]
    bad = after["flags"] or any(r["issues"] for r in after["rooms"].values())
    return dict(report,status="GAS_"+("ISSUES_REMAIN" if bad else "SCREEN_ONLY"),proposed=chosen,rejected=rejected,
                advice=sorted(k for k,v in duty.items() if not v["required"]),
                basis={k:m[k] for k in ("criteria","rooms","leaks","devices")},before=before,after_if_installed=after)

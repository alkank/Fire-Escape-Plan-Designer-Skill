"""Screen reach, number and condition of AEDs and first aid points on one floor. No certification."""
from itertools import combinations
from math import ceil, hypot
from call_points import analyse, num, require
from smoke_control import flag, value

# A device with one of the first group of faults gives no coverage. The others can be corrected on site.
UNUSABLE = {"aed":("ready","openable","always","clear_of_hazard"),"aid":("ready","openable","always")}
CORRECTABLE = {"aed":("visible","reachable","sign","cabinet","alarm","instructions","pediatric","registered"),
               "aid":("visible","reachable","sign","phones")}
# Facts about the position. The rest is only known after installation.
SITE = ("always","clear_of_hazard","visible","reachable")
HAZARDS = {"low":20,"hazardous":15,"very_hazardous":10}


def aed_duty(b):
    """Return deadline year and number of AEDs under the Turkish regulation of 2025 and the ministry guide of 2026."""
    def whole(key,low=0):
        require(type(b.get(key)) is int and b[key]>=low,"Give a whole number for "+key)
        return b[key]
    kind,floors = b.get("type"),whole("floors",1)
    due,count = None,1
    if kind=="workplace":
        n = whole("persons")
        due = 2026 if n>=500 else 2027 if n>=200 else 2028 if n>=100 else None
        count = max(ceil(n/1000) if n>=500 else 1,ceil(value(b,"campus_area_m2")/50000) if "campus_area_m2" in b else 1)
    elif kind in ("hotel","dormitory"):
        # The text says over 100 and 500 beds for hotels, 100 and 500 or more for dormitories.
        n = whole("beds")+(kind=="dormitory")
        due = 2026 if n>500 else 2027 if n>100 else None
        count = ceil(b["beds"]/500) if due==2026 else 1
    elif kind=="sports":
        area,seats,stands = value(b,"area_m2"),whole("seats"),whole("stands")
        if area>10000 or seats>10000:
            due,count = 2026,max(ceil(area/5000),ceil(seats/10000),stands)
        elif area>5000 or seats>1000:
            due = 2027
    elif kind=="fitness":
        area = value(b,"area_m2")
        if area>800:
            due,count = 2026,2 if floors>1 and area>2000 else 1
    elif kind=="mall":
        area = value(b,"area_m2",strict=True)
        if value(b,"sales_area_m2")>5000:
            due,count = 2026,ceil(area/10000)
    elif kind=="worship":
        area = value(b,"area_m2")
        if area>=10000:
            due,count = 2027,ceil(area/10000)
    elif kind=="terminal":
        gates,area = whole("platforms"),value(b,"area_m2")
        if flag(b,"listed"):
            due,count = 2026,max(1,ceil(gates/50),ceil(area/20000))
    elif kind=="event":
        n = whole("persons")
        if n>=1000:
            due,count = 2026,ceil(n/1000)
    elif kind=="petrol":
        due = 2028
    elif kind=="olympic":
        due = 2027
    else:
        require(kind=="other","Unknown building type")
    if not due:
        count = 1
    return dict(due=due,needed=max(count,ceil(floors/3)))


def reach_limit(m):
    """Return the longest walk in metres, with speed and lost time when the rule is a time."""
    c,aed = m["criteria"],m["kind"]=="aed"
    require(isinstance(c.get("basis"),str) and c["basis"].strip(),"Give the basis of the criteria")
    if "max_walk_m" in c:
        require("max_minutes" not in c,"Use one of max_walk_m and max_minutes")
        require(not aed or m["country"]!="TR","Turkish AED rule is a time")
        return value(c,"max_walk_m",strict=True),None
    minutes = value(c,"max_minutes",strict=True)
    require(not aed or m["country"]!="TR" or minutes<=3,"Weaker than the ministry guide: max_minutes")
    speed,lost = value(c,"walk_m_per_min",strict=True),value(c,"delay_s") if "delay_s" in c else 0
    trips = 2 if "round_trip" in c and flag(c,"round_trip") else 1
    limit = round((minutes-lost/60)*speed/trips,2)
    require(limit>0,"No time left for walking")
    return limit,lambda metres:round(metres*trips/speed+lost/60,2)


def screen_first_aid(m):
    kind = m["kind"]
    require(kind in UNUSABLE,"Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites = m["confirmed"],m["credited"],m["eligible"]
    require(len(set(used))==len(used) and set(used)<=set(existing),"Check credited devices")
    report = dict(kind=kind,floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],rule=m["rule"],
                  confirmed=existing,proposed=[],credited=used,excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status=f"PENDING_{kind.upper()}_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("sites_screened") is True,"Verify devices and candidates first")
    turkey = m["country"]=="TR"
    limit,minutes = reach_limit(m)
    scale,at = value(m,"scale_denominator",strict=True)/1000,m["nodes"]
    for a,b,metres in m["links"]:
        require(a in at and b in at,"Invalid walking link")
        straight = hypot(*(float(num(p)-num(q)) for p,q in zip(at[a],at[b])))
        require(float(num(metres))>=straight*scale*.99,"Link shorter than the drawing: "+a+"-"+b)

    wanted = CORRECTABLE[kind]
    if turkey:
        require("required" not in m["criteria"],"Turkish rules set the required features")
    else:
        wanted = m["criteria"].get("required",["visible","reachable","sign"])
        require(isinstance(wanted,list) and set(wanted)<=set(CORRECTABLE[kind]),"Check required features")
    faults = {k:[f for f in (*UNUSABLE[kind],*wanted) if not flag(m["devices"][k],f)] for k in used}
    rejected = {}
    for k in sites:
        bad = [f for f in SITE if f in (*UNUSABLE[kind],*wanted) and not flag(m["devices"][k],f)]
        if bad:
            rejected[k] = bad
    sites = sorted(set(sites)-set(rejected))
    others = m.get("elsewhere",{})
    for k,d in others.items():
        require(k in at and k not in existing+m["eligible"] and all(isinstance(d.get(v),str) and d[v].strip() for v in ("device","floor")),
                "Check device on another floor: "+k)
        require(d["floor"]!=m["floor"],"Draw devices of this floor on the plan: "+k)
        value(d,"distance_m",strict=True)

    b,duty = m.get("building",{}),None
    away = 0
    if kind=="aed":
        if turkey:
            duty = aed_duty(b)
        elif "min_devices" in b:
            require(type(b["min_devices"]) is int and b["min_devices"]>=0,"Check min_devices")
            duty = dict(due=None,needed=b["min_devices"])
        if duty:
            away = b.get("devices_elsewhere")
            require(type(away) is int and away>=len({(d["device"],d["floor"]) for d in others.values()}),
                    "Give the number of usable devices on other floors")
    elif turkey:
        require(b.get("hazard") in HAZARDS and all(type(b.get(k)) is int and b[k]>=0 for k in ("persons","first_aiders")),
                "Give hazard class, workers and first aiders")
        duty = dict(due=None,needed=ceil(b["persons"]/HAZARDS[b["hazard"]]))

    def policy(model,measure):
        def assess(new):
            active = [k for k in used if not set(faults[k])&set(UNUSABLE[kind])]+list(new)
            start = dict({k:num(d["distance_m"]) for k,d in others.items()},**{k:num(0) for k in active})
            missing,result = measure(start)
            reach,names = result["distance_m"],{k:d["device"] for k,d in others.items()}
            far = None
            if start:
                a,c,metres = max(m["links"],key=lambda l:float("inf") if None in (reach[l[0]],reach[l[1]]) else reach[l[0]]+reach[l[1]]+l[2])
                if None not in (reach[a],reach[c]):
                    total = round((reach[a]+reach[c]+metres)/2,2)
                    along = total-reach[a]
                    near = min((k for k in start),key=lambda k:(abs(walk(k,a)+float(start[k])-reach[a]),k))
                    far = dict(link=[a,c],at_m=round(along,2),distance_m=total,device=names.get(near,near),
                               minutes=minutes(total) if minutes else None)
            issues,have,needed = [],None,duty and duty["needed"]
            if duty:
                have = b["first_aiders"] if kind=="aid" else len(active)+away
                if have<needed:
                    issues.append("first_aiders" if kind=="aid" else "count")
            if not start:
                issues.append("no_device")
            result.update(devices={k:faults[k] for k in used},flags=[k for k in used if faults[k]],farthest=far,
                          have=have,needed=needed,issues=issues)
            return missing,result

        links = {}
        def walk(k,target):
            """Walking distance between two points, for naming the nearest device."""
            if k not in links:
                links[k] = measure({k:num(0)})[1]["distance_m"]
            d = links[k][target]
            return float("inf") if d is None else d

        most = m.get("max_new_devices",3)
        require(type(most) is int and most>=0,"Check max_new_devices")
        missing,before = assess([])
        after,chosen,tried = before,[],0
        for n in range(1,min(most,len(sites))+1):
            if not missing:
                break
            trials = []
            for extra in combinations(sites,n):
                tried += 1
                require(tried<=3000,"Reduce device candidates")
                trials.append((*assess(extra),list(extra)))
            left,trial,extra = min(trials,key=lambda t:(t[0],t[1]["farthest"]["distance_m"] if t[1]["farthest"] else float("inf"),t[2]))
            if left<missing:
                missing,after,chosen = left,trial,extra
        bad = missing or after["flags"] or after["issues"]
        return dict(report,status=f"{kind.upper()}_"+("ISSUES_REMAIN" if bad else "SCREEN_ONLY"),proposed=chosen,
                    rejected=rejected,limit_m=limit,due=f"{duty['due']}-12-31" if duty and duty["due"] else None,
                    basis={k:m[k] for k in ("criteria","building","elsewhere","devices") if k in m},
                    before=before,after_if_installed=after)

    return analyse(dict(m,limit_m=limit),policy)

"""Screen cut-off points for electricity, gas and emergency power on one floor. No electrical or gas design."""
from heapq import heappop, heappush
from itertools import combinations
from math import hypot
import re
from call_points import is_2026, num, require
from compartments import cross, edges, inside, size, xy
from smoke_control import flag, value

TYPES = ("mains","generator","ups","battery","solar","ev","boiler_power","gas","boiler_gas","lpg")
BOILER = ("boiler_power","boiler_gas")
LOADS = ("pump","smoke_control","pressurisation","emergency_lift","emergency_lighting","alarm","voice_alarm","other")
# A point with one of these faults does not count. sign, status and height can be corrected on site.
UNUSABLE = ("works","openable","clear")
SITE = ("openable","clear")
SEISMIC = ("1","1a","2","2a","3","3a","4","4a")


def screen_cutoffs(m):
    require(m["kind"]=="cutoff","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,nodes = m["confirmed"],m["credited"],m["eligible"],m["nodes"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited cut-off points")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    at = {k:xy(p) for k,p in nodes.items()}
    require(len({at[k] for k in ids})==len(ids),"Duplicate point position")
    report = dict(kind="cutoff",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],rule=m["rule"],
                  confirmed=existing,proposed=[],credited=used,excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SITE_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("verified_network") is True and m.get("sites_screened") is True,
            "Verify routes, circuits and candidates first")
    late = is_2026(m)
    turkey = m["country"]=="TR"
    rule = m["criteria"]
    require(isinstance(rule.get("basis"),str) and rule["basis"].strip(),"Give the basis of the criteria")
    limit = value(rule,"max_walk_m",strict=True) if "max_walk_m" in rule else None
    outdoors = "gas_outside" in rule and flag(rule,"gas_outside")
    height = rule.get("gas_height_cm")
    require(height is None or len(height)==2 and 0<num(height[0])<=num(height[1]),"Check gas_height_cm")

    supplies,loads,rooms = m["supplies"],m["loads"],{}
    for k,r in m.get("rooms",{}).items():
        rooms[k] = [xy(p) for p in r["outline_mm"]]
        require(len(rooms[k])>2 and size(rooms[k])>1,"Check outline: "+k)
    require(supplies and all(s.get("type") in TYPES for s in supplies.values()),"Check supply types")
    require(all("room" not in s or s["type"] in BOILER and s["room"] in rooms for s in supplies.values()),"Check boiler room")
    for k,d in loads.items():
        require(d.get("type") in LOADS and isinstance(d.get("supplies"),list) and d["supplies"] and set(d["supplies"])<=set(supplies) and
                set(d.get("upstream_of",[]))<=set(ids),"Check emergency load: "+k)
        d.get("battery") is None or flag(d,"battery")

    # Walks start where the fire service or trained staff arrive.
    starts = m["arrivals"]
    require(isinstance(starts,list) and starts and set(starts)<=set(nodes),"Give the arrival points")
    scale,links = value(m,"scale_denominator",strict=True)/1000,[]
    for a,b,metres in m["links"]:
        require(a in at and b in at and a!=b,"Invalid walking link")
        long = value(dict(length=metres),"length",strict=True)
        require(long>=hypot(at[a][0]-at[b][0],at[a][1]-at[b][1])*scale*.99,"Link shorter than the drawing: "+a+"-"+b)
        links.append((a,b,long))
    def enters(a,b,poly):
        middle = ((at[a][0]+at[b][0])/2,(at[a][1]+at[b][1])/2)
        return any(inside(p,poly) for p in (at[a],at[b],middle)) or any(cross(at[a],at[b],*e) for e in edges(poly))
    def walks(room=None):
        ways = {k:[] for k in nodes}
        for a,b,long in links:
            if room is None or not enters(a,b,rooms[room]):
                ways[a].append((b,long))
                ways[b].append((a,long))
        far,came,queue = {},{},[(0,k,None) for k in sorted(starts)]
        while queue:
            d,k,last = heappop(queue)
            if k in far:
                continue
            far[k],came[k] = d,last
            for other,long in ways[k]:
                if other not in far:
                    heappush(queue,(d+long,other,k))
        return far,came
    far,came = walks()
    past = {k:walks(k)[0] for k in rooms}

    points,places = m["points"],{}
    for k in used+sites:
        p = points[k]
        require(isinstance(p.get("isolates"),list) and p["isolates"] and len(set(p["isolates"]))==len(p["isolates"]) and
                set(p["isolates"])<=set(supplies),"Check what the point isolates: "+k)
        other = "floor" in p
        require(other==("extra_m" in p) and (not other or isinstance(p["floor"],str) and p["floor"].strip() and p["floor"]!=m["floor"]),
                "Give floor and extra_m only for a point on another floor: "+k)
        rest = value(p,"extra_m",strict=True) if other else 0
        total = round(far[k]+rest,2) if k in far else None
        path,spot = [],k if k in far else None
        while spot:
            path.append(spot)
            spot = came[spot]
        general = [f for f in UNUSABLE if (k in used or f in SITE) and not flag(p,f)]
        if total is None:
            general.append("unreachable")
        elif limit is not None and total>limit:
            general.append("walk")
        notes = [f for f in ("sign","status") if k in used and not flag(p,f)]
        if height and k in used and any(supplies[s]["type"]=="gas" for s in p["isolates"]) and \
                not num(height[0])<=num(p["height_cm"])<=num(height[1]):
            notes.append("height")
        special = {}
        for s in p["isolates"]:
            kind,room,bad = supplies[s]["type"],supplies[s].get("room"),[]
            if kind in BOILER:
                if room is None or other:
                    if not flag(p,"outside_room"):
                        bad.append("inside_room")
                elif inside(at[k],rooms[room]):
                    bad.append("inside_room")
                if room is not None and not bad and k in far and k not in past[room]:
                    bad.append("through_room")
            if kind=="solar" and (late or "fire_safe" in p) and not flag(p,"fire_safe"):
                bad.append("exposed")
            if kind=="lpg" and (turkey or "remote" in p) and not flag(p,"remote"):
                bad.append("remote")
            if kind=="gas" and outdoors and not flag(p,"outside"):
                bad.append("indoors")
            if bad:
                special[s] = bad
        # A load goes dark when every supply is cut and it is not fed before this switch.
        cuts = sorted(n for n,d in loads.items() if set(d["supplies"])<=set(p["isolates"]) and
                      k not in d.get("upstream_of",[]) and not d.get("battery"))
        last = "fire_service_only" in p and flag(p,"fire_service_only")
        places[k] = dict(walk_m=total,nodes=path[::-1],faults=general+notes,cuts=[] if last else cuts,
                         fire_service_cuts=cuts if last else [],isolates=p["isolates"],blocked=general,special=special)

    quake = "seismic_required" in m and flag(m,"seismic_required")
    if any(s["type"]=="gas" for s in supplies.values()) and turkey:
        if late:
            require(m.get("seismic_class") in SEISMIC,"Give the seismic design class")
            quake = m["seismic_class"] in ("1","1a","2","2a")
        else:
            require("seismic_required" in m,"State seismic_required under the 2007 regulation")
    asked = dict(gas=("seismic_shutoff","seismic",quake),boiler_gas=("plate_at_entrance","plate",turkey),solar=("plan_posted","plan",late))
    lacking = {}
    for k,s in supplies.items():
        key,name,must = asked.get(s["type"],("","",False))
        lacking[k] = [name] if (must or key in s) and not flag(s,key) else []

    rejected = {}
    for k in sites:
        p = places[k]
        why = list(p["blocked"])
        if p["cuts"]:
            why.append("fire_loads")
        if not why and set(p["special"])==set(p["isolates"]):
            why = sorted({f for v in p["special"].values() for f in v})
        if why:
            rejected[k] = why
    sites = sorted(set(sites)-set(rejected))

    def assess(new):
        active,found = list(used)+list(new),{}
        for s,v in supplies.items():
            holders = [k for k in active if s in places[k]["isolates"]]
            good = sorted(k for k in holders if not places[k]["blocked"] and s not in places[k]["special"])
            found[s] = dict(type=v["type"],points=good,faults={k:places[k]["special"][s] for k in holders if s in places[k]["special"]},
                            issues=([] if good else ["live"])+lacking[s])
        ready = [k for k in active if not places[k]["blocked"]]
        dark = [n for n,d in loads.items() if not d.get("battery") and
                all(any(s in places[k]["isolates"] and k not in d.get("upstream_of",[]) for k in ready) for s in d["supplies"])]
        return dict(supplies=found,live=sorted(s for s,v in found.items() if not v["points"]),
                    points={k:{f:places[k][f] for f in ("walk_m","nodes","faults","cuts","fire_service_cuts","isolates")} for k in active},
                    lost_if_all=sorted(dark),gaps=[],
                    flags=[k for k in active if places[k]["faults"] or places[k]["special"] or places[k]["cuts"]])

    most = m.get("max_new_points",3)
    require(type(most) is int and most>=0,"Check max_new_points")
    before = after = assess([])
    chosen,tried = [],0
    for n in range(1,min(most,len(sites))+1):
        if not after["live"]:
            break
        trials = []
        for extra in combinations(sites,n):
            tried += 1
            require(tried<=3000,"Reduce candidates")
            trials.append((len(assess(extra)["live"]),sum(places[k]["walk_m"] for k in extra),list(extra)))
        left,_,extra = min(trials)
        if left<len(after["live"]):
            after,chosen = assess(extra),extra
    bad = after["live"] or after["flags"] or any(s["issues"] for s in after["supplies"].values())
    return dict(report,status="CUTOFF_"+("ISSUES_REMAIN" if bad else "SCREEN_ONLY"),proposed=chosen,rejected=rejected,
                basis={k:m[k] for k in ("criteria","arrivals","supplies","points","loads","seismic_class","seismic_required") if k in m},
                before=before,after_if_installed=after)

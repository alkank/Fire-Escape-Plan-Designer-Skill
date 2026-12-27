"""Screen reach, size and condition of fire blankets on one floor. No certification."""
from datetime import date
from heapq import heappop, heappush
from itertools import combinations
from math import hypot
import re
from call_points import is_2026, require
from compartments import cross, edges, inside, size, xy
from smoke_control import flag, value

RISKS = ("cooking","bench","bin","electrical","clothing")
CLOTHING = (120,180)
# A blanket with one of these faults is not counted. The others can be corrected on site.
UNUSABLE = {"ready","clear","standard","expired","near"}


def sides(d,key):
    require(isinstance(d.get(key),list) and len(d[key])==2,"Give two sides in "+key)
    return sorted(value(dict(v=v),"v",strict=True) for v in d[key])


def day(text):
    require(isinstance(text,str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}",text),"Write dates as YYYY-MM-DD")
    return date.fromisoformat(text)


def screen_blankets(m):
    require(m["kind"]=="blanket","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,nodes = m["confirmed"],m["credited"],m["eligible"],m["nodes"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited blankets")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    at = {k:xy(p) for k,p in nodes.items()}
    require(len({at[k] for k in ids})==len(ids),"Duplicate blanket position")
    report = dict(kind="blanket",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],rule=m["rule"],
                  confirmed=existing,proposed=[],credited=used,excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SITE_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("sites_screened") is True,"Verify risks, blankets and candidates first")
    is_2026(m)
    today,scale,rule = day(m["survey_date"]),value(m,"scale_denominator",strict=True)/1000,m["criteria"]
    require(isinstance(rule.get("basis"),str) and rule["basis"].strip(),"Give the basis of the criteria")
    reach,near = value(rule,"max_walk_m",strict=True),value(rule,"min_from_source_m",strict=True)
    overlap = value(rule,"overlap_cm")
    require(isinstance(rule.get("hand_height_cm"),list) and len(rule["hand_height_cm"])==2,"Give a height range")
    low,high = (value(dict(v=v),"v",strict=True) for v in rule["hand_height_cm"])
    require(low<=high,"Check hand_height_cm")

    rooms,risks,devices = m["rooms"],m["risks"],m["devices"]
    require(rooms and risks,"Give rooms and risk points")
    shape = {k:[xy(p) for p in r["outline_mm"]] for k,r in rooms.items()}
    require(all(len(p)>2 and size(p)>1 for p in shape.values()),"Check room outline")
    need = {}
    for k,d in risks.items():
        require(d.get("type") in RISKS and d.get("room") in rooms and d.get("at") in nodes and
                inside(at[d["at"]],shape[d["room"]]),"Check type, room and point: "+k)
        flag(d,"extinguisher")
        if flag(d,"suitable"):
            need[k] = list(CLOTHING) if d["type"]=="clothing" else [v+2*overlap for v in sides(d,"size_cm")]
            if d["type"]=="cooking":
                value(d,"oil_l")

    # Links that leave a room are dropped, so nobody has to pass a doorway.
    ways = {k:{} for k in rooms}
    for a,b,metres in m["links"]:
        require(a in at and b in at and a!=b,"Invalid walking link")
        length = value(dict(v=metres),"v",strict=True)
        require(length>=hypot(at[a][0]-at[b][0],at[a][1]-at[b][1])*scale*.99,"Link shorter than the drawing: "+a+"-"+b)
        for k,p in shape.items():
            middle = [(at[a][0]+(at[b][0]-at[a][0])*t/8,at[a][1]+(at[b][1]-at[a][1])*t/8) for t in range(9)]
            if all(inside(q,p) for q in middle) and not any(cross(at[a],at[b],*e) for e in edges(p)):
                ways[k].setdefault(a,[]).append((b,length))
                ways[k].setdefault(b,[]).append((a,length))

    def walk(room,start):
        """Return distance and route from a risk point to every point in its room."""
        found,queue = {},[(0,[start])]
        while queue:
            d,route = heappop(queue)
            if route[-1] in found:
                continue
            found[route[-1]] = (round(d,2),route)
            for v,length in ways[room].get(route[-1],[]):
                if v not in found:
                    heappush(queue,(d+length,route+[v]))
        return found
    paths = {k:walk(risks[k]["room"],risks[k]["at"]) for k in need}

    faults = {}
    for k in used+sites:
        d = devices[k]
        require(d.get("room") in rooms and inside(at[k],shape[d["room"]]),"Blanket outside its room: "+k)
        value(d,"max_oil_l")
        bad = []
        if k in used:
            bad += [f for f in ("ready","standard","inspected") if not flag(d,f)]
            if day(d["replace_by"])<today:
                bad.append("expired")
        bad += [f for f in ("clear","visible") if not flag(d,f)]
        if k in used and not flag(d,"sign"):
            bad.append("sign")
        # EN 1869 blankets have edges between 100 and 180 cm.
        edge = sides(d,"size_cm")
        if not 100<=edge[0]<=edge[1]<=180 and "standard" not in bad:
            bad.append("standard")
        if not low<=value(d,"hand_height_cm",strict=True)<=high:
            bad.append("height")
        if any(r["room"]==d["room"] and r["type"]!="clothing" and
               hypot(at[k][0]-at[r["at"]][0],at[k][1]-at[r["at"]][1])*scale<near-1e-6 for r in risks.values()):
            bad.append("near")
        faults[k] = bad
    rejected = {k:faults[k] for k in sites if faults[k]}
    sites = sorted(set(sites)-set(rejected))

    def assess(new):
        good = [k for k in used if not set(faults[k])&UNUSABLE]+list(new)
        found,total = {},0
        for k,wanted in need.items():
            d = risks[k]
            local = sorted(v for v in good if devices[v]["room"]==d["room"])
            options = []
            for v in local:
                if v not in paths[k]:
                    continue
                metres,route = paths[k][v]
                edge = sides(devices[v],"size_cm")
                why = [name for name,bad in (("walk",metres>reach),("size",edge[0]<wanted[0] or edge[1]<wanted[1]),
                                             ("oil",d["type"]=="cooking" and d["oil_l"]>devices[v]["max_oil_l"])) if bad]
                options.append((len(why),metres,v,why,route))
            if options and not min(options)[0]:
                _,metres,v,_,route = min(options)
                found[k] = dict(device=v,distance_m=metres,route=route,reasons=[])
                total += metres
            else:
                found[k] = dict(device=None,distance_m=None,route=[],reasons=min(options)[3] if options else ["route"] if local else ["no_device"])
        lost = sorted(k for k,v in found.items() if v["reasons"])
        return (len(lost),round(total,2)),dict(risks=found,uncovered=lost,devices={k:faults[k] for k in used+list(new)},gaps=[],
                                               flags=[k for k in used if faults[k]])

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
    bare = sorted(k for k,d in risks.items() if not d["extinguisher"])
    return dict(report,status="BLANKET_"+("ISSUES_REMAIN" if after["uncovered"] or after["flags"] or bare else "SCREEN_ONLY"),
                proposed=chosen,rejected=rejected,other_means=sorted(set(risks)-set(need)),no_extinguisher=bare,
                basis={k:m[k] for k in ("survey_date","criteria","rooms","risks","devices")},before=before,after_if_installed=after)

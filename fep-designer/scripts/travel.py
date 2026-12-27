"""Screen travel distance, one-way travel and dead-end corridors on one floor. No certification."""
from heapq import heappop, heappush
from itertools import combinations
from math import hypot
import re
from call_points import INF, is_2026, num, require

# One-way and two-way metres without/with sprinklers. Ek-5/B, Ek-14 and Ek-6 of 2026 share these values.
DISTANCES = {"high_hazard":(10,20,20,35),"industrial":(15,25,30,60),"dormitory":(15,30,45,75),
             "retail":(15,25,45,60),"office":(15,30,45,75),"parking_storage":(15,25,45,60),
             "education":(15,30,45,75),"assembly":(15,25,45,60),"health":(15,25,30,45),
             "hotel":(15,20,30,45),"apartment":(15,30,30,75)}


def travel_limits(m):
    given = {k:num(v) for k,v in m.get("limits",{}).items()}
    keys = ("one_way_m","two_way_m","dead_end_m","inner_m")
    require(set(given)<=set(keys) and all(v>0 for v in given.values()), "Check travel limits")
    if m["country"]!="TR":
        require(set(keys[:3])<=set(given), "Enter verified one-way, two-way and dead-end limits")
        require("distance_factor" not in m, "Enter final limits")
        return {k:given.get(k) for k in keys}
    is_2026(m)  # Annex 6 of 2026 keeps the distances of 2007.
    use,building,wet = m["occupancy"],m["building"],m["sprinklered"]
    require(use in DISTANCES and building in ("new","existing") and type(wet) is bool,
            "Check occupancy, building status and sprinkler protection")
    one,uno,two,due = DISTANCES[use]
    factor = num(m.get("distance_factor",1))
    if factor!=1:
        # New industry 1.5. Existing industry 2, other protected existing buildings 1.5 (art. 147/4).
        most = num(2) if building=="existing" and use=="industrial" else (
               num(1.5) if building=="existing" or use=="industrial" else num(1))
        require(1<factor<=most and isinstance(m.get("factor_basis"),str) and
                m["factor_basis"].strip(), "Distance increase not established")
    if building=="existing":
        dead,inner = None,15
    else:
        dead = (20 if wet else 10) if use=="high_hazard" else (20 if wet else 15)
        inner = {"apartment":30 if wet else 20,"hotel":20 if wet else 15}.get(use)
    legal = dict(one_way_m=num(uno if wet else one)*factor,two_way_m=num(due if wet else two)*factor,
                 dead_end_m=None if dead is None else num(dead),
                 inner_m=None if inner is None else num(inner))
    for k,v in given.items():
        require(legal[k] is None and k=="dead_end_m" or legal[k] is not None and v<=legal[k],
                "Project limit exceeds the regulation: "+k)
    return {**legal,**given}


def screen_travel(m):
    require(m["kind"]=="travel","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites = m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited exits")
    doors = existing+sites
    nodes = m["nodes"]
    require(len(set(doors))==len(doors) and set(doors)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    require(len({tuple(num(c) for c in nodes[k]) for k in doors})==len(doors),"Duplicate exit position")
    report = dict(kind="travel",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_NETWORK_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("network_verified") is True and
            m.get("sites_screened") is True,"Verify walking network and exit candidates first")

    limits = travel_limits(m)
    scale = num(m["scale_denominator"])
    require(scale>0,"Check scale")
    adj = {k:{} for k in nodes}
    for a,b,metres in m["links"]:
        length = num(metres)
        require(a in nodes and b in nodes and a!=b and b not in adj[a] and length>0,
                "Invalid walking link")
        x,y = (float(num(p)-num(q)) for p,q in zip(nodes[a],nodes[b]))
        require(float(length)>=hypot(x,y)*float(scale)/1000*.99,
                "Link shorter than the drawing: "+a+"-"+b)
        adj[a][b] = adj[b][a] = length
    require(all(len(adj[k])==1 for k in doors),"Give each exit its own end node at the door")
    corridor = set()
    for a,b in m["corridors"]:
        require(a in adj and b in adj[a],"Corridor is not a walking link")
        corridor |= {a,b}
    corridor -= set(doors)
    unused = set(doors)-set(used)
    origins = m["origins"]
    ends = {k for k in nodes if k not in doors and len(set(adj[k])-unused)<2}
    require(origins and ends<=set(origins)<=set(nodes)-set(doors),
            "Include every network end as an origin")
    for k,start in origins.items():
        require(start["start"] in ("far_point","door"),"Check measurement start")
        if start["start"]=="door":
            require(limits["inner_m"] is not None and num(start["inner_m"])>0,
                    "Measure from the furthest point for this use")
    exits = m["exits"]
    for k in used+sites:
        d = exits[k]
        require(isinstance(d.get("basis"),str) and d["basis"].strip() and
                all(d.get(v) is True for v in ("safe_discharge","clear","openable")),
                "Exit not verified: "+k)

    def spread(sources,graph):
        dist,back = {k:INF for k in graph},{}
        queue = []
        for k in sources:
            dist[k] = num(0)
            heappush(queue,(num(0),k))
        while queue:
            d,u = heappop(queue)
            if d==dist[u]:
                for v,length in graph[u].items():
                    if d+length<dist[v]:
                        dist[v],back[v] = d+length,u
                        heappush(queue,(d+length,v))
        return dist,back

    def trace(k,back):
        path = [k]
        while path[-1] in back:
            path.append(back[path[-1]])
        return path

    def two_way_nodes(active,graph):
        """Nodes that no single point or shared exit group can cut off from every exit."""
        group = {k:exits.get(k,{}).get("group",k) for k in active}
        result = set(graph)-set(active)
        for cut in [("node",k) for k in graph if k not in active]+[("group",g) for g in set(group.values())]:
            stack = [k for k in active if cut!=("group",group[k])]
            seen = set(stack)
            while stack:
                for v in graph[stack.pop()]:
                    if v not in seen and cut!=("node",v):
                        seen.add(v)
                        stack.append(v)
            result &= seen|({cut[1]} if cut[0]=="node" else set())
        return result

    def assess(active,extra=None):
        # Doors that are not in use lead nowhere and are not occupied.
        idle = set(doors)-set(active)
        graph = {k:{v:d for v,d in links.items() if v not in idle}
                 for k,links in adj.items() if k not in idle}
        if extra:
            graph = {**graph,extra:{**graph[extra],"*":num(0)},"*":{extra:num(0)}}
            active = active+["*"]
        dist,back = spread(active,graph)
        choice = two_way_nodes(active,graph)
        stem,stem_back = spread(sorted(choice),graph)
        routes,paths,flags,score = {},[],set(),[0,0,num(0)]
        for k,start in origins.items():
            both = stem[k]<INF
            single = stem[k] if both else dist[k]
            limit = limits["two_way_m" if both else "one_way_m"]
            issues = []
            if dist[k]==INF:
                issues.append("unreachable")
                score[0] += 1
            else:
                if dist[k]>limit:
                    issues.append("travel")
                if both and single>limits["one_way_m"]:
                    issues.append("one_way")
            if start["start"]=="door" and num(start["inner_m"])>limits["inner_m"]:
                issues.append("inner")
            path = trace(k,back) if dist[k]<INF else []
            routes[k] = dict(mode="two_way" if both else "one_way",exit=path[-1] if path else None,
                             distance_m=None if dist[k]==INF else float(dist[k]),limit_m=float(limit),
                             one_way_m=None if single==INF else float(single),
                             one_way_limit_m=float(limits["one_way_m"]),
                             start=start["start"],path=path,issues=issues)
            score[1] += len(issues)
            if issues:
                flags.add(k)
        lone = {k:trace(k,stem_back if stem[k]<INF else back)
                for k in sorted(corridor-choice) if dist[k]<INF}
        passed = {v for path in lone.values() for v in path[1:]}
        dead_ends = []
        for k,path in lone.items():
            if k in passed:
                continue
            length = stem[k] if stem[k]<INF else dist[k]
            limit = limits["dead_end_m"]
            over = None if limit is None else length>limit
            dead_ends.append(dict(end=k,to=path[-1],length_m=float(length),
                                  limit_m=None if limit is None else float(limit),exceeds=over,path=path))
            if over:
                score[1] += 1
                score[2] += length-limit
                flags.add(k)
        gaps = []
        for a,b,metres in m["links"]:
            if a in idle or b in idle:
                continue
            length = num(metres)
            both = any(stem[k]<INF for k in (a,b) if k not in active)
            checks = [("travel",dist,limits["two_way_m" if both else "one_way_m"])]
            if both and not {a,b}<=choice|set(active):
                checks.append(("one_way",stem,limits["one_way_m"]))
            for name,field,limit in checks:
                left = max(num(0),limit-field[a])
                right = length-max(num(0),limit-field[b])
                if left<right:
                    gaps.append(dict(link=[a,b],from_m=float(left),to_m=float(right),
                                     check="unreachable" if dist[a]==dist[b]==INF else name))
                    score[1] += 1
                    score[2] += right-left
        for k,r in routes.items():
            paths.append(dict(origin=k,nodes=r["path"],ok=not r["issues"],distance_m=r["distance_m"]))
        pending = [d["end"] for d in dead_ends if d["exceeds"] is None]
        return tuple(score),dict(origins=routes,dead_ends=dead_ends,pending_dead_ends=pending,gaps=gaps,flags=sorted(flags),
                                 paths=paths)

    most = m.get("max_new_exits",3)
    require(type(most) is int and most>0,"Check max_new_exits")
    clear = (0,0,num(0))
    score,before = assess(used)
    best,after = score,before
    tried = 0
    for size in range(1,min(most,len(sites))+1):
        if best==clear:
            break
        ranked = []
        for group in combinations(sorted(sites),size):
            tried += 1
            require(tried<=5000,"Reduce exit candidates")
            value,trial = assess(used+list(group))
            worst = max((r["distance_m"] for r in trial["origins"].values() if r["distance_m"] is not None),
                        default=0)
            ranked.append((value,worst,group,trial))
        value,_,group,trial = min(ranked,key=lambda t:t[:3])
        if value<best:
            best,after = value,trial
            report["proposed"] = list(group)
    areas = []
    if best!=clear:
        for k in sorted(set(nodes)-set(doors)):
            value,_ = assess(used+report["proposed"],k)
            if value<best:
                areas.append((value,k))
    return dict(report,status="NETWORK_SCREEN_ONLY" if best==clear else "NETWORK_SCREEN_ISSUES_REMAIN",
                limits={k:None if v is None else float(v) for k,v in limits.items()},
                basis={k:m[k] for k in ("country","occupancy","building","sprinklered","distance_factor",
                       "factor_basis","scale_denominator","exits") if k in m},
                before=before,after_if_installed=after,
                search_areas=[dict(node=k,clears_all=v==clear) for v,k in sorted(areas)[:5]])

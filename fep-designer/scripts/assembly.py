"""Screen outdoor assembly areas on one site plan. No crowd simulation or blast and collapse design."""
from heapq import heappop, heappush
from itertools import combinations
from math import hypot
import re
from call_points import is_2026, num, require
from compartments import TOL, cross, edges, gap, inside, size, xy
from smoke_control import flag, label_spots, value

HAZARDS = ("fire_lane","traffic","gas","fuel","chemical","transformer","power_line","facade","other")
VEHICLES = ("fire_lane","traffic")
# An unsafe area loses its people. The other faults can be corrected on site.
UNSAFE = ("building","hazard","unavailable","enclosed")
CONDITIONS = dict(available="unavailable",street_link="enclosed",step_free="access",sign="sign",lit="lighting",headcount="headcount")
STEPS = 20000


def between(a,b,c,d):
    """Distance between two segments."""
    return 0 if cross(a,b,c,d) else min(gap(a,c,d),gap(b,c,d),gap(c,a,b),gap(d,a,b))


def lines(shape):
    """Segments of a point, line or outline."""
    points,closed = shape
    return edges(points) if closed else list(zip(points,points[1:])) or [(points[0],points[0])]


def apart(a,b):
    """Distance in mm between two shapes and whether they overlap."""
    near = min(between(*s,*t) for s in lines(a) for t in lines(b))
    def probes(shape):
        points,closed = shape
        found = points+[((p[0]+q[0])/2,(p[1]+q[1])/2) for p,q in lines(shape)]
        return found+[tuple(label_spots({"a":points},[])["a"])] if closed else found
    over = any(cross(*s,*t) for s in lines(a) for t in lines(b)) or \
        any(one[1] and any(inside(p,one[0]) for p in probes(other)) for one,other in ((a,b),(b,a)))
    return (0 if over else near),over


def outline(points,what):
    poly = [xy(p) for p in points]
    require(len(poly)>2 and size(poly)>1 and not any(cross(*a,*b) for a,b in combinations(edges(poly),2)),
            "Check outline: "+what)
    return poly


def screen_assembly(m):
    require(m["kind"]=="assembly","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,nodes = m["confirmed"],m["credited"],m["eligible"],m["nodes"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited areas")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    at = {k:xy(p) for k,p in nodes.items()}
    require(len({at[k] for k in ids})==len(ids),"Duplicate area position")
    report = dict(kind="assembly",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SITE_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("network_verified") is True and m.get("sites_screened") is True,
            "Verify outdoor routes, head counts and candidate areas first")
    is_2026(m)  # Neither Turkish regulation sets a distance or an area per person.
    scale = value(m,"scale_denominator",strict=True)/1000
    rule = m["criteria"]
    require(isinstance(rule.get("basis"),str) and rule["basis"].strip(),"Give the basis of the criteria")
    each = value(rule,"m2_per_person",strict=True)
    require("distance_m" in rule or "height_factor" in rule,"Give the distance from buildings")
    fixed,factor = (value(rule,k,strict=True) if k in rule else 0 for k in ("distance_m","height_factor"))
    longest = value(rule,"max_walk_m",strict=True) if "max_walk_m" in rule else None

    buildings,obstacles = {},{}
    require(isinstance(m["buildings"],dict) and m["buildings"],"Draw the buildings on and next to the site")
    for k,b in m["buildings"].items():
        buildings[k] = (outline(b["outline_mm"],k),True),max(fixed,factor*value(b,"height_m",strict=True))
    for k,h in m["hazards"].items():
        require(h.get("type") in HAZARDS and k not in buildings,"Unknown hazard type or repeated ID: "+k)
        given = [v for v in ("outline_mm","line_mm","at_mm") if v in h]
        require(len(given)==1,"Give one position for the hazard: "+k)
        if given==["outline_mm"]:
            shape = outline(h["outline_mm"],k),True
        else:
            shape = [xy(p) for p in (h["line_mm"] if given==["line_mm"] else [h["at_mm"]])],False
            require(len(shape[0])>1 or given==["at_mm"],"Check hazard line: "+k)
        obstacles[k] = shape,value(h,"clearance_m")

    def too_close(shape,k):
        """Clear distance to a hazard in metres when it is below the requirement."""
        other,need = obstacles[k]
        mm,over = apart(shape,other)
        return mm*scale if over or mm*scale<need-1e-6 else None

    adj,passes = {k:{} for k in nodes},{}
    for a,b,metres in m["links"]:
        length = num(metres)
        require(a in nodes and b in nodes and a!=b and b not in adj[a] and length>0,"Invalid walking link")
        require(float(length)>=hypot(at[a][0]-at[b][0],at[a][1]-at[b][1])*scale*.99,
                "Link shorter than the drawing: "+a+"-"+b)
        leg = [at[a],at[b]],False
        spots = [tuple(at[a][i]+(at[b][i]-at[a][i])*t/20 for i in (0,1)) for t in range(1,20)]
        for k,(shape,_) in buildings.items():
            require(not any(cross(*leg[0],*s) for s in lines(shape)) and not any(inside(p,shape[0]) for p in spots),
                    f"Link {a}-{b} crosses building {k}. Put exits on its outline")
        hit = [k for k in obstacles if too_close(leg,k) is not None]
        adj[a][b] = adj[b][a] = length
        passes[frozenset((a,b))] = [k for k in hit if m["hazards"][k]["type"] in VEHICLES]
        if len(passes[frozenset((a,b))])<len(hit):
            del adj[a][b],adj[b][a]

    exits,assigned = m["exits"],m["assigned"]
    require(isinstance(exits,dict) and exits and set(exits)<=set(nodes)-set(ids) and
            all(type(n) is int and n>0 for n in exits.values()),"Give the number of people leaving by each exit")
    require(set(assigned)<=set(exits) and set(assigned.values())<=set(existing),
            "Assign exits to confirmed areas")

    info = {}
    for k in used+sites:
        require(k in m["areas"],"Describe the area: "+k)
        d = m["areas"][k]
        poly = outline(d["outline_mm"],k)
        full,usable = size(poly)*scale**2,value(d,"usable_m2",strict=True)
        require(usable<=full*1.01,"Usable area is larger than the outline: "+k)
        require(inside(at[k],poly) or min(gap(at[k],*s) for s in edges(poly))<=TOL,"Put the area node inside its outline: "+k)
        close,bad = [],[]
        for b,(shape,need) in buildings.items():
            metres = apart((poly,True),shape)[0]*scale
            if metres<need-1e-6:
                close.append(dict(to=b,distance_m=round(metres,2),needed_m=round(need,2)))
                bad.append("building")
        for h,(_,need) in obstacles.items():
            metres = too_close((poly,True),h)
            if metres is not None:
                close.append(dict(to=h,distance_m=round(metres,2),needed_m=round(need,2)))
                bad.append("hazard")
        bad += [name for key,name in CONDITIONS.items() if not flag(d,key)]
        info[k] = dict(area_m2=round(full,2),usable_m2=usable,capacity=int(usable/each+1e-9),close=close,
                       faults=list(dict.fromkeys(bad)))
    rejected = {k:info[k]["faults"] for k in sites if info[k]["faults"]}
    sites = [k for k in sites if k not in rejected]
    safe = {k for k in info if not set(info[k]["faults"])&set(UNSAFE)}

    routes = {}
    for e in exits:
        dist,back,queue = {e:num(0)},{},[(num(0),e)]
        while queue:
            d,u = heappop(queue)
            if d>dist[u]:
                continue
            for v,length in adj[u].items():
                if v not in dist or d+length<dist[v]:
                    dist[v],back[v] = d+length,u
                    heappush(queue,(d+length,v))
        for a in info:
            if a in dist:
                path = [a]
                while path[-1]!=e:
                    path.append(back[path[-1]])
                routes[e,a] = float(dist[a]),path[::-1]

    def exit_faults(e,a):
        if a is None:
            return ["unassigned"]
        if a not in safe:
            return ["area"]
        if (e,a) not in routes:
            return ["unreachable"]
        return ["walk"] if longest is not None and routes[e,a][0]>longest else []

    def assess(active,plan):
        load = {k:sum(n for e,n in exits.items() if plan.get(e)==k) for k in active}
        areas,ways,reviews = {},{},[]
        for k in active:
            d = info[k]
            areas[k] = dict({v:d[v] for v in ("area_m2","usable_m2","capacity","close")},persons=load[k],
                            issues=d["faults"]+["capacity"]*(load[k]>d["capacity"]))
        for e,n in exits.items():
            a = plan.get(e)
            metres,path = routes.get((e,a),(None,[]))
            crossed = sorted({h for pair in zip(path,path[1:]) for h in passes[frozenset(pair)]})
            reviews += [f"crosses:{e}:{h}" for h in crossed]
            ways[e] = dict(persons=n,area=a,distance_m=metres,nodes=path,crosses=crossed,issues=exit_faults(e,a))
        idle = [k for k in active if not load[k] and areas[k]["issues"]]
        reviews += ["unused:"+k for k in idle]
        good = [k for k in active if k in safe]
        if len(good)==1:
            reviews.append("single_area")
        return dict(persons=sum(exits.values()),capacity=sum(info[k]["capacity"] for k in good),areas=areas,exits=ways,
                    issues=[] if good else ["no_area"],reviews=reviews,gaps=[],
                    flags=[k for k in active if areas[k]["issues"] and k not in idle]+[e for e in exits if ways[e]["issues"]])

    order = sorted(exits,key=lambda e:(-exits[e],e))
    complete = True

    def arrange(active):
        """Assign whole exits. Fewest people in trouble first, then fewest people moved, then the shortest walk."""
        nonlocal complete
        best,steps = None,0
        load,plan = dict.fromkeys(info,0),{}
        choices = {}
        for e in order:
            now = assigned.get(e)
            fit = [a for a in active if not exit_faults(e,a)]
            choices[e] = sorted(set(fit)|{now},key=lambda a:(a!=now,routes[e,a][0] if (e,a) in routes else 0,str(a)))
        def cost():
            trouble = sum(exits[e] for e,a in plan.items() if exit_faults(e,a) or load[a]>info[a]["capacity"])
            moved = sum(exits[e] for e,a in plan.items() if e in assigned and a!=assigned[e])
            return trouble,moved,sum(exits[e]*routes[e,a][0] for e,a in plan.items() if (e,a) in routes)
        def walk(i):
            nonlocal best,steps,complete
            steps += 1
            if steps>STEPS and best is not None:
                complete = False
                return
            now = cost()
            if best is not None and now>=best[0]:
                return
            if i==len(order):
                best = now,dict(plan)
                return
            e = order[i]
            for a in choices[e]:
                plan[e] = a
                if a in load:
                    load[a] += exits[e]
                walk(i+1)
                if a in load:
                    load[a] -= exits[e]
                del plan[e]
        walk(0)
        return best

    limit = m.get("max_new_areas",3)
    require(type(limit) is int and limit>=0,"Check max_new_areas")
    before = assess(used,assigned)
    chosen,best = [],arrange(used)
    for n in range(1,min(limit,len(sites))+1):
        if not best[0][0]:
            break
        found = min(((*arrange(used+list(extra)),list(extra)) for extra in combinations(sorted(sites),n)),
                    key=lambda f:(f[0],f[2]))
        if found[0][0]<best[0][0]:
            best,chosen = found[:2],found[2]
    plan = {e:a for e,a in sorted(best[1].items()) if a is not None}
    after = assess(used+chosen,plan)
    return dict(report,status="SITE_ISSUES_REMAIN" if after["flags"] or after["issues"] else "SITE_SCREEN_ONLY",
                proposed=chosen,assigned=plan,rejected=rejected,search_complete=complete,
                basis={k:m[k] for k in ("criteria","buildings","hazards","areas","assigned")},
                before=before,after_if_installed=after)

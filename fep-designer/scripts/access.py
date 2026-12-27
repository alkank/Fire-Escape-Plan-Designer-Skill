"""Screen step-free routes and refuge spaces for people who need help on one floor. No certification."""
from heapq import heappop, heappush
from itertools import combinations
from math import ceil, hypot
import re
from call_points import is_2026, num, require
from smoke_control import flag, value

PLACES = ("lobby","lift_lobby","stair","corridor","other")
METHODS = ("emergency_lift","evacuation_chair","carried","none")
FEATURES = ("sign","floor_mark","call","call_text")
# People cannot wait here. The other faults can be corrected on site.
UNSAFE = ("place","unprotected","blocks_route","space")


def optional(d,key):
    """Read a mounting height. None records that the item is missing."""
    require(key in d,"Missing "+key)
    return None if d[key] is None else value(d,key,strict=True)


def access_rules(m):
    """Return the measures to check. Turkish values apply to new buildings and may only be tightened."""
    given = m["criteria"]
    require(isinstance(given.get("basis"),str) and given["basis"].strip(),"Give the basis of the criteria")
    turkey,late = m["country"]=="TR",is_2026(m)
    legal = {}
    if turkey:
        require(m.get("building") in ("new","existing"),"Check building status")
        if m["building"]=="new":
            # Articles 44 and 47. Thresholds are not allowed in escape doors.
            legal = dict(door_width_cm=90 if late else 80,ramp_percent=8 if late else 10,threshold_mm=0)
    rules = {}
    for key in ("route_width_cm","door_width_cm","ramp_percent","threshold_mm"):
        n = value(dict(legal,**given),key,strict=key!="threshold_mm")
        if key in legal:
            require(n>=legal[key] if key=="door_width_cm" else n<=legal[key],"Weaker than the regulation: "+key)
        rules[key] = n
    rules["ramp_width_cm"] = value(given,"ramp_width_cm",strict=True) if "ramp_width_cm" in given else rules["route_width_cm"]
    space = given.get("space_cm",[90,140] if late else None)
    require(isinstance(space,list) and len(space)==2,"Give the wheelchair space")
    rules["space_cm"] = sorted(float(num(v)) for v in space)
    require(rules["space_cm"][0]>0 and (not late or rules["space_cm"][0]>=90 and rules["space_cm"][1]>=140),
            "Wheelchair space is smaller than required")
    required = given.get("required",list(FEATURES) if late else [])
    require(isinstance(required,list) and set(required)<=set(FEATURES) and (not late or set(required)==set(FEATURES)),
            "Check required equipment")
    rules["required"] = required
    for key in ("max_walk_m","persons_per_space"):
        rules[key] = value(given,key,strict=True) if key in given else None
    return rules


def place_people(people,room,ways):
    """Give refuge spaces to as many people as possible with the least walking. Exits have no limit."""
    plan,left,free = {},dict(people),dict(room)
    while True:
        # Shortest chain that may move people already placed to another refuge.
        dist = {("o",o):0 for o in left if left[o]}
        back = {}
        for _ in range(2*(len(people)+len(room))+1):
            moved = False
            for (o,t),metres in ways.items():
                for a,b,cost in ((("o",o),("t",t),metres),(("t",t),("o",o),-metres)):
                    if a in dist and (a[0]=="o" or plan.get((o,t))) and dist[a]+cost<dist.get(b,float("inf"))-1e-9:
                        dist[b],back[b],moved = dist[a]+cost,a,True
            if not moved:
                break
        ends = [("t",t) for t in room if free[t]>0 and ("t",t) in dist]
        if not ends:
            return plan,left
        path = [min(ends,key=lambda k:(dist[k],k))]
        while path[-1] in back:
            path.append(back[path[-1]])
        path.reverse()
        legs = list(zip(path,path[1:]))
        count = min([left[path[0][1]],free[path[-1][1]]]+[plan[b[1],a[1]] for a,b in legs if a[0]=="t"])
        for a,b in legs:
            key,sign = ((a[1],b[1]),1) if a[0]=="o" else ((b[1],a[1]),-1)
            plan[key] = plan.get(key,0)+sign*count
        left[path[0][1]] -= count
        free[path[-1][1]] -= count


def screen_access(m):
    require(m["kind"]=="access","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,nodes = m["confirmed"],m["credited"],m["eligible"],m["nodes"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited refuges")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    at = {k:tuple(float(num(c)) for c in p) for k,p in nodes.items()}
    require(all(len(p)==2 for p in at.values()) and len({at[k] for k in ids})==len(ids),"Check refuge positions")
    report = dict(kind="access",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                  rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                  excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_ACCESS_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("network_verified") is True and m.get("sites_screened") is True,
            "Verify the walking network, people and refuge candidates first")
    turkey,late = m["country"]=="TR",is_2026(m)
    rules,ground = access_rules(m),flag(m,"exit_floor")
    require(not (ground and sites),"Refuges are not proposed on the exit floor")
    lift = flag(m,"emergency_lift") if turkey else m.get("emergency_lift") is True
    building = []
    if turkey:
        # Article 63. Hospitals with beds need one in each protected area under the 2026 text.
        tall = 51.5 if flag(m,"dwelling") or not late else 30.5
        if value(m,"structure_height_m",strict=True)>tall and not lift and m["building"]=="new":
            building.append("emergency_lift")

    scale = value(m,"scale_denominator",strict=True)/1000
    adj = {k:{} for k in nodes}
    for a,b,metres in m["links"]:
        length = value(dict(length=metres),"length",strict=True)
        require(a in nodes and b in nodes and a!=b and b not in adj[a],"Invalid walking link")
        require(length>=hypot(at[a][0]-at[b][0],at[a][1]-at[b][1])*scale*.99,"Link shorter than the drawing: "+a+"-"+b)
        adj[a][b] = adj[b][a] = length
    elements,closed = {},{}
    for k,e in m["elements"].items():
        a,b = e["link"]
        require(a in adj and b in adj[a] and frozenset((a,b)) not in closed,"Use one element per walking link: "+k)
        kind,checks = e.get("type"),[]
        require(kind in ("door","ramp","passage","steps"),"Unknown element type: "+k)
        if kind=="steps":
            checks.append(("steps",None,None,False))
        else:
            width,need = value(e,"width_cm",strict=True),rules[dict(door="door_width_cm",ramp="ramp_width_cm").get(kind,"route_width_cm")]
            checks.append(("width",width,need,width>=need))
        if kind=="door":
            sill = value(e,"threshold_mm")
            checks.append(("threshold",sill,rules["threshold_mm"],sill<=rules["threshold_mm"]))
        if kind=="ramp":
            slope = value(e,"slope_percent")
            checks.append(("slope",slope,rules["ramp_percent"],slope<=rules["ramp_percent"]))
        failed = [dict(check=c,value=v,limit=n) for c,v,n,ok in checks if not ok]
        elements[k] = dict(type=kind,link=[a,b],failed=failed,issues=[f["check"] for f in failed])
        closed[frozenset((a,b))] = k if failed else None

    people,exits = m["origins"],m["exits"]
    require(isinstance(people,dict) and set(people)<=set(nodes)-set(ids) and
            all(type(n) is int and n>0 for n in people.values()),"Give the number of people who need help at each place")
    require(isinstance(exits,list) and len(set(exits))==len(exits) and set(exits)<=set(nodes)-set(ids)-set(people),
            "Check step-free exits")

    refuges = {}
    for k in used+sites:
        require(k in m["refuges"],"Describe the refuge: "+k)
        d = m["refuges"][k]
        require(d.get("place") in PLACES and d.get("method") in METHODS,"Check refuge place and evacuation method: "+k)
        require(type(d.get("spaces")) is int and d["spaces"]>0,"Check refuge spaces: "+k)
        size,area = sorted(float(num(v)) for v in d["space_cm"]),value(d,"area_m2",strict=True)
        require(len(size)==2 and size[0]>0 and d["spaces"]*size[0]*size[1]/1e4<=area+1e-9,"Spaces do not fit: "+k)
        require(d["method"]!="emergency_lift" or lift,"No emergency lift on this floor: "+k)
        bad = [name for name,ok in (("place",d["place"]!="other"),("unprotected",flag(d,"protected")),
               ("blocks_route",flag(d,"clear_of_route")),
               ("space",size[0]>=rules["space_cm"][0] and size[1]>=rules["space_cm"][1])) if not ok]
        if turkey and m["building"]=="new" and d["place"] in ("lobby","lift_lobby"):
            low,high = (3,6) if d["place"]=="lobby" else (6,10)
            if not low<=area<=high+2*late:
                bad.append("lobby_size")
        sign,call,text = (optional(d,v) for v in ("sign_cm","call_cm","call_text_cm"))
        def fits(n,low,high):
            return n is not None and (not late or low<=n<=high)
        missing = [name for name,ok in (("sign",fits(sign,120,160)),("floor_mark",flag(d,"floor_mark")),
                   ("call",fits(call,80,120)),("call_text",call is None or fits(text,120,160))) if not ok]
        bad += [v for v in missing if v in rules["required"]]
        if d["method"]=="none" or not flag(d,"team"):
            bad.append("plan")
        refuges[k] = dict(spaces=d["spaces"],place=d["place"],method=d["method"],issues=bad,
                          advice=[v for v in missing if v not in rules["required"]])
    safe = {k for k in refuges if not set(refuges[k]["issues"])&set(UNSAFE)}
    rejected = {k:refuges[k]["issues"] for k in sites if refuges[k]["issues"]}
    sites = [k for k in sites if k not in rejected]

    def spread(start,repair=False):
        """Shortest step-free routes. With repair, pass as few failed elements as possible."""
        dist,back,queue = {start:(0,0)},{},[((0,0),start)]
        while queue:
            d,u = heappop(queue)
            if d>dist[u]:
                continue
            for v,length in adj[u].items():
                fault = closed.get(frozenset((u,v))) is not None
                step = (d[0]+fault,d[1]+length)
                if (repair or not fault) and (v not in dist or step<dist[v]):
                    dist[v],back[v] = step,u
                    heappush(queue,(step,v))
        return dist,back

    def trace(k,back):
        path = [k]
        while path[-1] in back:
            path.append(back[path[-1]])
        return path[::-1]

    routes = {o:spread(o) for o in people}
    ratio = 0
    if rules["persons_per_space"]:
        load = m.get("floor_persons")
        require(type(load) is int and load>0,"Give the number of people on the floor")
        ratio = 0 if ground else ceil(load/rules["persons_per_space"])
    total,farthest = sum(people.values()),rules["max_walk_m"]

    def assess(active):
        good = [k for k in active if k in safe]
        room = dict({k:refuges[k]["spaces"] for k in good},**{k:total for k in exits})
        reach = {(o,t):routes[o][0][t][1] for o in people for t in room if t in routes[o][0]}
        ways = {k:d for k,d in reach.items() if farthest is None or d<=farthest+1e-9}
        plan,left = place_people(people,room,ways)
        origins = {}
        for o,n in people.items():
            why = []
            if left[o]:
                why = ["full" if any(k[0]==o for k in ways) else "walk" if any(k[0]==o for k in reach) else "unreachable"]
            origins[o] = dict(persons=n,unplaced=left[o],issues=why,to=[
                dict(target=t,persons=plan[o,t],distance_m=round(ways[o,t],2),nodes=trace(t,routes[o][1]))
                for t in room if plan.get((o,t))])
        spaces = sum(refuges[k]["spaces"] for k in good)
        issues = list(building)
        if not ground and not good and not exits and (late and m["building"]=="new" or people):
            issues.append("no_refuge")
        if spaces<ratio:
            issues.append("spaces")
        reviews = []
        if len(room)==1:
            reviews.append("single_exit" if exits else "single_refuge")
        lost = sum(left.values())
        walked = sum(n*ways[k] for k,n in plan.items() if n)
        return (lost,max(0,ratio-spaces),"no_refuge" in issues,walked),dict(
            people=total,needed=max(total,ratio),spaces=spaces,unplaced=lost,origins=origins,elements=elements,
            refuges={k:refuges[k] for k in active},issues=issues,reviews=reviews,gaps=[],
            flags=[k for k in active if refuges[k]["issues"]]+[o for o in people if origins[o]["issues"]])

    most = m.get("max_new_refuges",3)
    require(type(most) is int and most>=0,"Check max_new_refuges")
    best,before = assess(used)
    after,chosen,tried = before,[],0
    for n in range(1,min(most,len(sites))+1):
        if not any(best[:3]):
            break
        trials = []
        for extra in combinations(sorted(sites),n):
            tried += 1
            require(tried<=3000,"Reduce refuge candidates")
            trials.append((*assess(used+list(extra)),list(extra)))
        score,trial,extra = min(trials,key=lambda t:(t[0],t[2]))
        if score[:3]<best[:3]:
            best,after,chosen = score,trial,extra
    repairs = []
    goals = [k for k in used+chosen if k in safe]+exits
    for o,d in after["origins"].items():
        if d["issues"]==["unreachable"] and goals:
            dist,back = spread(o,True)
            found = min(((dist[t],t) for t in goals if t in dist),default=None)
            if found:
                path = trace(found[1],back)
                fix = [closed[frozenset(leg)] for leg in zip(path,path[1:]) if closed.get(frozenset(leg))]
                repairs.append(dict(origin=o,elements=fix,target=found[1],distance_m=round(found[0][1],2)))
    return dict(report,status="ACCESS_ISSUES_REMAIN" if after["flags"] or after["issues"] else "ACCESS_SCREEN_ONLY",
                proposed=chosen,rejected=rejected,repairs=repairs,limits=rules,
                basis={k:m[k] for k in ("criteria","building","dwelling","structure_height_m","emergency_lift","exit_floor",
                       "exits","origins","elements","refuges","floor_persons") if k in m},
                before=before,after_if_installed=after)

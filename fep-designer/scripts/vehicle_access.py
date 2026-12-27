"""Screen fire vehicle roads, turning areas and stopping positions on one site plan. No swept path or pavement design."""
from heapq import heapify, heappop, heappush
from itertools import combinations
from math import atan2, ceil, degrees, hypot
import re
from assembly import outline
from call_points import is_2026, require
from compartments import TOL, edges, gap, xy
from smoke_control import flag, value

# Article 22 of the Turkish fire regulations. Metres, tonnes and percent.
RULES = {"2007":dict(reach_m=45,width_m=4,height_m=4,load_t=15,axle_t=10,grade_pct=6,inner_m=11,outer_m=15,curve_m=100),
         "2026":dict(reach_m=45,width_m=4,height_m=4.5,load_t=15,axle_t=10,grade_pct=6,inner_m=11,outer_m=15,curve_m=100)}
MOST = ("reach_m","grade_pct","dead_end_m")
WEAK_WALL_M = 8
STRAIGHT = 15  # degrees of deflection that need no bend data
STEP_M = 2
OFF = .1  # mm on the sheet


def meets(a,b,c,d):
    """True when two segments cross."""
    def side(p,q,r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return side(a,b,c)*side(a,b,d)<=0 and side(c,d,a)*side(c,d,b)<=0 and \
        min(a[0],b[0])<=max(c[0],d[0]) and min(c[0],d[0])<=max(a[0],b[0]) and min(a[1],b[1])<=max(c[1],d[1]) and min(c[1],d[1])<=max(a[1],b[1])


def within(p,poly):
    odd = False
    for a,b in edges(poly):
        if (a[1]>p[1])!=(b[1]>p[1]) and p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]:
            odd = not odd
    return odd


def crosses_interior(a,b,poly):
    """Split at boundary intersections, including vertices on collinear edges."""
    x,y = a
    u,v = b[0]-x,b[1]-y
    cuts = {0.,1.}
    for c,d in edges(poly):
        if not meets(a,b,c,d):
            continue
        w,h = d[0]-c[0],d[1]-c[1]
        det = u*h-v*w
        if det:
            t = ((c[0]-x)*h-(c[1]-y)*w)/det
            if 0<t<1:
                cuts.add(t)
        else:
            for px,py in (c,d):
                t = (px-x)/u if abs(u)>abs(v) else (py-y)/v
                if 0<t<1:
                    cuts.add(t)
    ts = sorted(cuts)
    for lo,hi in zip(ts,ts[1:]):
        t = (lo+hi)/2
        point = (x+t*u,y+t*v)
        if within(point,poly) and all(gap(point,*edge)>1e-9 for edge in edges(poly)):
            return True
    return False


def around(p):
    return [(p[0]+x*OFF,p[1]+y*OFF) for x,y in ((1,.1),(.7,.8),(-.1,1),(-.8,.7),(-1,-.1),(-.7,-.8),(.1,-1),(.8,-.7))]


def nook(a,b,c,q):
    """True when q lies off the corner b, away from both walls."""
    return (q[0]-b[0])*(a[0]-b[0])+(q[1]-b[1])*(a[1]-b[1])<=0 and (q[0]-b[0])*(c[0]-b[0])+(q[1]-b[1])*(c[1]-b[1])<=0


def limits(m,late):
    """Return the limits. Turkish values may only be tightened, other countries must supply their own."""
    own = dict(m.get("criteria",{}))
    require(not own or isinstance(own.get("basis"),str) and own["basis"].strip(),"Give the basis of the criteria")
    given = {k:value(own,k,strict=True) for k in own if k!="basis"}
    if m["country"]!="TR":
        for key in ("reach_m","width_m","height_m","load_t","axle_t","grade_pct","inner_m","outer_m","dead_end_m"):
            require(key in given,"Missing "+key)
        return given
    rule = dict(RULES["2026" if late else "2007"])
    for k,v in given.items():
        require(k not in ("dead_end_m","dead_end_width_m"),"Turkish rules set the dead-end limits")
        require(k not in rule or (v<=rule[k] if k in MOST else v>=rule[k]),"Weaker than the Turkish rule: "+k)
        rule[k] = v
    return rule


def turning_ok(d,turkey):
    require(d.get("shape") in ("circle","Y","T"),"Use circle, Y or T for a turning area")
    if not turkey:
        return flag(d,"adequate")
    if d["shape"]=="circle":
        return value(d,"diameter_m")>=30 and value(d,"road_m")>=8
    return value(d,"arm_m")>=20 and value(d,"arm_width_m")>=6 and (d["shape"]=="Y" or value(d,"road_m")>=8)


def screen_vehicle_access(m):
    require(m["kind"]=="vehicle","Check analysis type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]),"Use a two-letter country code")
    existing,used,sites,nodes = m["confirmed"],m["credited"],m["eligible"],m["nodes"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check credited positions")
    ids = existing+sites
    require(len(set(ids))==len(ids) and set(ids)<=set(nodes) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in nodes),"Duplicate, unknown or invalid ID")
    at = {k:xy(p) for k,p in nodes.items()}
    require(len(set(at.values()))==len(at),"Duplicate node position")
    report = dict(kind="vehicle",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],rule=m["rule"],
                  confirmed=existing,proposed=[],credited=used,excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SITE_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="analysis" and m.get("sites_screened") is True,"Verify roads, positions and candidates first")
    late,turkey = is_2026(m),m["country"]=="TR"
    scale,rule = value(m,"scale_denominator",strict=True)/1000,limits(m,late)

    shape = {k:outline(b["outline_mm"],k) for k,b in m["buildings"].items()}
    study = [k for k,b in m["buildings"].items() if flag(b,"study")]
    require(study,"Mark the building to study")
    reach,reviews = {},[]
    for k in study:
        b = m["buildings"][k]
        wet = flag(b,"sprinklered")
        flag(b,"hydrants")
        reach[k] = rule["reach_m"]*(2 if turkey and late and wet else 1)
        if reach[k]>rule["reach_m"]:
            reviews.append("sprinklers:"+k)
        if b.get("ladder"):
            require("ladder_min_m" in rule and "ladder_max_m" in rule and rule["ladder_min_m"]<rule["ladder_max_m"],
                    "Give the ladder range of the local fire service")

    barriers,walls = {},[]
    for k,d in m.get("barriers",{}).items():
        line = [xy(p) for p in d["line_mm"]]
        require(len(line)>1 and all(a!=b for a,b in zip(line,line[1:])),"Check barrier: "+k)
        bad = []
        if flag(d,"weak"):
            if sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(line,line[1:]))*scale<WEAK_WALL_M:
                bad.append("short")
            bad += [f for f in ("marked","clear") if not flag(d,f)]
        if bad or not d["weak"]:
            # Lengthen the ends a little to close drawing gaps.
            for i,j in ((0,1),(-1,-2)):
                mm = hypot(line[i][0]-line[j][0],line[i][1]-line[j][1])
                line[i] = tuple(line[i][v]+(line[i][v]-line[j][v])*TOL/mm for v in (0,1))
            walls += list(zip(line,line[1:]))
        barriers[k] = bad

    # Roads. Any fault closes a road for the check.
    roads,faults,links = m["roads"],{},{k:[] for k in at}
    entries = m["entries"]
    require(isinstance(entries,list) and entries and set(entries)<=set(at),"Give the points where vehicles enter from the public road")
    pairs = set()
    for k,d in roads.items():
        a,b = d["nodes"]
        require(a in at and b in at and a!=b and frozenset((a,b)) not in pairs,"Check road nodes: "+k)
        pairs.add(frozenset((a,b)))
        if "passage" not in d or not flag(d,"passage"):
            require(not any(crosses_interior(at[a],at[b],poly) for poly in shape.values()),
                    "Road crosses a building: "+k)
        faults[k] = [name for name,bad in (("clear",not flag(d,"clear")),("gate","gate_opens" in d and not flag(d,"gate_opens")),
            ("width",value(d,"width_m")<rule["width_m"]),("height",value(d,"height_m")<rule["height_m"]),
            ("load",value(d,"load_t")<rule["load_t"] or value(d,"axle_t")<rule["axle_t"]),("grade",value(d,"grade_pct")>rule["grade_pct"]),
            ("curve","curve_m" in d and "curve_m" in rule and value(d,"curve_m")<rule["curve_m"]),
            ("wall",any(meets(at[a],at[b],*w) for w in walls))) if bad]
        links[a].append((b,k))
        links[b].append((a,k))
    span = {k:hypot(*(at[d["nodes"][0]][i]-at[d["nodes"][1]][i] for i in (0,1)))*scale for k,d in roads.items()}
    new = {k for k,d in roads.items() if "proposed" in d and flag(d,"proposed")}
    tight = {}
    for k,d in m.get("bends",{}).items():
        require(k in at,"Unknown bend: "+k)
        tight[k] = ["bend"] if value(d,"inner_m")<rule["inner_m"] or value(d,"outer_m")<rule["outer_m"] else []

    def turn_ok(a,b,c):
        """True when a vehicle can go from a over b to c."""
        one,two = (atan2(q[1]-p[1],q[0]-p[0]) for p,q in ((at[a],at[b]),(at[b],at[c])))
        if abs((degrees(two-one)+180)%360-180)<=STRAIGHT:
            return True
        require(b in tight,"Give the bend radii at "+b)
        return not tight[b]

    def drive(open_roads):
        """Shortest way from the public road to every node, with as little new road as possible."""
        best,done,queue = {},set(),[(0,0,e,"",[],[e]) for e in entries]
        while queue:
            built,length,node,last,way,seen = heappop(queue)
            if (node,last) in done:
                continue
            done.add((node,last))
            best.setdefault(node,(built,length,way))
            for other,k in links[node]:
                if k in open_roads and k!=last and other not in seen and (len(seen)<2 or turn_ok(seen[-2],node,other)):
                    heappush(queue,(built+(span[k] if k in new else 0),length+span[k],other,k,way+[k],seen+[other]))
        return best

    areas = {}
    for k,d in m.get("turnings",{}).items():
        require(k in at,"Unknown turning area: "+k)
        areas[k] = turning_ok(d,turkey),"proposed" in d and flag(d,"proposed")

    def dead_ends(open_roads,planned):
        """Find ends without a second way out, their reversing length and what they lack."""
        def linked(start,skip):
            seen,stack = {start},[start]
            while stack:
                for v,k in links[stack.pop()]:
                    if k in open_roads and k!=skip and v not in seen:
                        seen.add(v)
                        stack.append(v)
            return seen
        bridge = {k for k in open_roads for a,b in [roads[k]["nodes"]] if any(not linked(v,k)&set(entries) for v in (a,b))}
        found,helped = [],set()
        for end in sorted(at):
            ways = [(v,k) for v,k in links[end] if k in open_roads]
            if len(ways)!=1 or end in entries or not linked(end,None)&set(entries):
                continue
            node,path,back,chain = end,[],0,[end]
            stop = None
            while node not in entries:
                if stop is None and node in areas and areas[node][0] and (planned or not areas[node][1]):
                    stop = back,len(path),node
                step = [(v,k) for v,k in links[node] if k in bridge and k not in path and
                        linked(v,k)&set(entries)]
                if not step or any(k in open_roads and k not in bridge for _,k in links[node]):
                    break
                node = step[0][0]
                path.append(step[0][1])
                back += span[step[0][1]]
                chain.append(node)
            length = round(back,2)
            free,count,helper = stop or (back,len(path),None)
            issues = []
            if turkey and not late:
                if any(value(roads[k],"width_m")<8 for k in path):
                    issues.append("dead_end_width")
            else:
                most,wide = (20,6) if turkey else (rule["dead_end_m"],rule.get("dead_end_width_m",0))
                if free>=most-1e-6:
                    issues.append("turning")
                elif any(value(roads[k],"width_m")<wide for k in path[:count]):
                    issues.append("dead_end_width")
                if helper and areas[helper][1]:
                    helped.add(helper)
            found.append(dict(end=end,length_m=length,roads=path,issues=issues))
        return found,helped

    # Hose routes go around buildings and closed walls. Points stand slightly off the lines, so a route never slips through a corner.
    solid,turns = [e for v in shape.values() for e in edges(v)],[]
    for v in shape.values():
        for a,b,c in zip(v[-1:]+v[:-1],v,v[1:]+v[:1]):
            solo = min((gap(b,*w) for w in walls),default=9)>1
            turns += [q for q in around(b) if not any(within(q,o) for o in shape.values()) and (not solo or nook(a,b,c,q))]
    for a,b in walls:
        solid.append((a,b))
        turns += [q for p in (a,b) for q in around(p) if not any(within(q,o) for o in shape.values())]
    turns = list(dict.fromkeys(turns))
    def visible(a,b):
        return not any(meets(a,b,*e) for e in solid)
    facade = {}
    for k in study:
        facade[k] = []
        for a,b in edges(shape[k]):
            mm = hypot(b[0]-a[0],b[1]-a[1])
            n = max(1,ceil(mm*scale/STEP_M))
            along = (b[0]-a[0])/mm,(b[1]-a[1])/mm
            out = min(((-along[1],along[0]),(along[1],-along[0])),
                      key=lambda v:within(((a[0]+b[0])/2+v[0]*OFF,(a[1]+b[1])/2+v[1]*OFF),shape[k]))
            for t in range(n):
                p = tuple(round(a[i]+(b[i]-a[i])*t/n,3) for i in (0,1))
                facade[k].append((p,tuple(p[i]+(along[i]+out[i])*OFF for i in (0,1)),mm*scale/n))
    require(len(turns)<=300 and sum(map(len,facade.values()))<=1000,"Simplify the outlines or study fewer buildings")
    near = [[] for _ in turns]
    for (i,p),(j,q) in combinations(enumerate(turns),2):
        if visible(p,q):
            near[i].append((j,hypot(p[0]-q[0],p[1]-q[1])))
            near[j].append((i,hypot(p[0]-q[0],p[1]-q[1])))
    sight = {(k,p):(off,[(j,hypot(off[0]-q[0],off[1]-q[1])) for j,q in enumerate(turns) if visible(q,off)])
             for k,v in facade.items() for p,off,_ in v}

    def hose(start):
        """Distance in metres and route from a position to every facade point."""
        dist,back = {},{}
        queue = [(hypot(start[0]-q[0],start[1]-q[1]),j,-1) for j,q in enumerate(turns) if visible(start,q)]
        heapify(queue)
        while queue:
            d,j,prev = heappop(queue)
            if j in dist:
                continue
            dist[j],back[j] = d,prev
            for v,length in near[j]:
                if v not in dist:
                    heappush(queue,(d+length,v,j))
        found = {}
        for key,(off,seen) in sight.items():
            options = [(dist[j]+length,j) for j,length in seen if j in dist]
            if visible(start,off):
                options.append((hypot(start[0]-off[0],start[1]-off[1]),-1))
            if options:
                d,j = min(options)
                route = [key[1]]
                while j>=0:
                    route.append(tuple(round(v,2) for v in turns[j]))
                    j = back[j]
                found[key] = round(d*scale,2),[start]+route[::-1]
        return found

    good_roads = {k for k in roads if not faults[k]}
    ways = drive(good_roads-new),drive(good_roads)
    spots,hard = {},{}
    for k in used+sites:
        d = m["positions"][k]
        bad = [name for name,wrong in (("load",value(d,"load_t")<rule["load_t"]),("clear",not flag(d,"clear"))) if wrong]
        if k not in ways[k in sites]:
            bad.append("no_route")
        hard[k] = bool(bad)
        spots[k] = bad+(["no_parking"] if k in used and not flag(d,"no_parking") else [])
    rejected = {k:spots[k] for k in sites if spots[k]}
    sites = sorted(set(sites)-set(rejected))
    reached = {k:hose(at[k]) for k in used+sites if not hard[k]}

    def assess(chosen,planned):
        active = [k for k in used if not hard[k]]+list(chosen)
        built = sorted({r for k in chosen for r in ways[1][k][2] if r in new})
        found,missing,ladders = {},0,0
        for k in study:
            b,lost,far = m["buildings"][k],[],None
            for p,_,part in facade[k]:
                hit = min(((*reached[s][k,p],s) for s in active if (k,p) in reached[s]),default=None)
                if hit is None or hit[0]>reach[k]+1e-6:
                    lost.append((p,part))
                if hit and (far is None or hit[0]>far["distance_m"]):
                    far = dict(at_mm=list(p),distance_m=hit[0],position=hit[2],route_mm=[list(v) for v in hit[1]])
            short = round(sum(part for _,part in lost),2)
            issues = ["reach"] if lost else []
            if lost and turkey and late and b["hydrants"]:
                issues = []
            if b.get("ladder"):
                fit = [s for s in active if flag(m["positions"][s],"ladder") and
                       rule["ladder_min_m"]<=min(gap(at[s],*e) for e in edges(shape[k]))*scale<=rule["ladder_max_m"]]
                if not fit:
                    issues.append("ladder")
                    ladders += 1
            missing += short if "reach" in issues else 0
            found[k] = dict(limit_m=reach[k],uncovered_m=short,uncovered_mm=[list(p) for p,_ in lost],farthest=far,issues=issues)
        ends,helped = dead_ends((good_roads-new)|set(built),planned)
        flags = [k for k in list(used)+list(chosen) if spots[k]]+[d["end"] for d in ends if d["issues"] and d["end"] not in used or
                                                                 d["issues"] and not spots.get(d["end"])]
        return (round(missing,2),ladders,sum(len(d["issues"]) for d in ends),round(sum(span[k] for k in built),2)),dict(
            buildings=found,roads={k:faults[k] for k in roads if k not in new or k in built},barriers=barriers,
            positions={k:spots[k] for k in list(used)+list(chosen)},dead_ends=ends,gaps=[],flags=list(dict.fromkeys(flags))),built,sorted(helped)

    most = m.get("max_new_positions",3)
    require(type(most) is int and most>=0,"Check max_new_positions")
    score,before,_,_ = assess([],False)
    chosen,tried = [],0
    for n in range(1,min(most,len(sites))+1):
        if not any(score[:2]):
            break
        trials = []
        for extra in combinations(sites,n):
            tried += 1
            require(tried<=2000,"Reduce candidate positions")
            trials.append((assess(extra,True)[0],list(extra)))
        best,extra = min(trials)
        if best[:2]<score[:2]:
            score,chosen = best,extra
    _,after,built,helped = assess(chosen,True)
    for k in study:
        if m["buildings"][k]["hydrants"] and turkey and late and after["buildings"][k]["uncovered_m"]:
            reviews.append("hydrants:"+k)
    bad = after["flags"] or any(after["roads"].values()) or any(barriers.values()) or \
        any(b["issues"] for b in after["buildings"].values()) or any(d["issues"] for d in after["dead_ends"])
    return dict(report,status="VEHICLE_"+("ISSUES_REMAIN" if bad else "SCREEN_ONLY"),proposed=chosen,new_roads=built,new_turnings=helped,
                rejected=rejected,bends={k:v for k,v in tight.items() if v},reviews=reviews,limits=rule,
                basis={k:m[k] for k in ("criteria","buildings","barriers","entries","roads","bends","turnings","positions") if k in m},
                before=before,after_if_installed=after)

"""Estimate evacuation time with a queue network of people. A pre-check, not a certificate."""
import argparse
from base64 import b64encode
from collections import deque
from heapq import heappop, heappush
from html import escape
from itertools import combinations
import json
from math import hypot, inf
from pathlib import Path
import re
from call_points import num, require

# Hydraulic model values as given in CFPA-E Guideline 19:2023, tables 9 to 11.
A = .266                       # m2 per person
K = 1.4                        # corridor, ramp, door
STEPS = ((165/330,1.23),(165/305,1.16),(178/279,1.08),(191/254,1.0))  # riser / tread
EDGE = dict(door=.15,stair=.15,corridor=.2,ramp=.2)   # unused strip on each side, m
FREE = .85                     # free speed is 0.85 k (density below 0.54)
PACKED = 3.5                   # people per m2 that fill a link
MOST = 5000
NEAR = 5                       # s, our own rule: exits this close to the nearest one are shared


class BothWays(ValueError):
    pass


def text(v,msg):
    require(isinstance(v,str) and v.strip(),msg)
    return v


def amount(v,msg,low=0):
    v = float(num(v))
    require(v>=low,msg)
    return v


def step_factor(d,name):
    if "k" in d:
        text(d.get("k_basis"),"Give the source of k: "+name)
        k = amount(d["k"],"Check k: "+name)
        require(0<k<=K,"Check k: "+name)
        return k
    riser,tread = amount(d["riser_mm"],"Check riser",1),amount(d["tread_mm"],"Check tread",1)
    slope = riser/tread
    require(slope<=STEPS[-1][0]+1e-9,"Stair steeper than the published values, enter k with its source: "+name)
    if slope<=STEPS[0][0]:
        return STEPS[0][1]
    for (a,x),(b,y) in zip(STEPS,STEPS[1:]):
        if slope<=b+1e-9:
            return x+(y-x)*(slope-a)/(b-a)


def network(m,chosen=()):
    """Nodes, links and ends with the chosen candidates in place."""
    links = {k:dict(d) for k,d in m["links"].items()}
    exits = list(m["exits"])
    for c in chosen:
        d = m["candidates"][c]
        links.update({k:dict(v) for k,v in d.get("links",{}).items()})
        exits += d.get("exits",[])
        for k,w in d.get("widths_cm",{}).items():
            links[k]["width_cm"] = max(w,links[k]["width_cm"])
    nodes,scale,found = m["nodes"],float(num(m["scale_denominator"])),{}
    require(scale>0,"Check scale")
    for k,d in links.items():
        a,b = d["nodes"]
        require(a in nodes and b in nodes and a!=b,"Unknown link end: "+k)
        kind = d["type"]
        require(kind in EDGE,"Unknown link type: "+k)
        width = amount(d["width_cm"],"Check clear width: "+k)/100-2*EDGE[kind]
        require(width>=.1,"Too narrow to pass: "+k)
        same = nodes[a]["floor"]==nodes[b]["floor"]
        drawn = hypot(*(p-q for p,q in zip(nodes[a]["at"],nodes[b]["at"])))*scale/1000 if same else 0
        if kind=="door":
            require(same and drawn<=3,"Put the nodes of a door next to it and add a corridor link: "+k)
            length = 0
        else:
            length = amount(d["length_m"],"Check length: "+k)
            require(length>0 and length>=drawn*.99,"Link shorter than the drawing: "+k)
        factor = step_factor(d,k) if kind=="stair" else K
        found[k] = dict(a=a,b=b,type=kind,length=length,width=width,k=factor,flow=factor/(4*A)*width,
                        room=1 if kind=="door" else max(1,int(PACKED*length*width)))
    return found,exits


def check(m):
    require(m["kind"]=="evacuation" and m["lang"] in ("en","tr"),"Check analysis type and language")
    for k in ("drawing","dimensions","project"):
        text(m.get(k),"Missing "+k)
    require(m.get("network_verified") is True and m.get("loads_verified") is True,"Verify the network and the number of people first")
    text(m["timing"].get("basis"),"Give the source of the detection, alarm and start times")
    for k in ("detection_s","alarm_s"):
        amount(m["timing"][k],"Check "+k)
    nodes,floors = m["nodes"],m["floors"]
    refuges,candidates = m.get("refuges",[]),m.get("candidates",{})
    ids = list(nodes)+list(m["links"])+[k for c in candidates.values() for k in c.get("links",{})]
    require(len(ids)==len(set(ids)) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in [*ids,*floors,*candidates,*m["spaces"]]),"Duplicate or invalid ID")
    for f in floors.values():
        require(len(f["size_mm"])==2 and all(amount(v,"Check sheet size",1) for v in f["size_mm"]),"Check sheet size")
    for k,d in nodes.items():
        require(d["floor"] in floors and len(d["at"])==2 and all(0<=float(num(v))<=s for v,s in zip(d["at"],floors[d["floor"]]["size_mm"])),"Node outside its sheet: "+k)
    extra = [k for c in candidates.values() for k in c.get("exits",[])]
    ends = m["exits"]+refuges+extra
    require(m["exits"] and len(ends)==len(set(ends)) and set(ends)<=set(nodes),"Check exits and refuges")
    for k,c in candidates.items():
        text(c.get("basis"),"Candidate not verified: "+k)
        require(c.get("links") or c.get("widths_cm"),"Empty candidate: "+k)
        require(set(c.get("widths_cm",{}))<=set(m["links"]) and all(amount(w,"Check width")>m["links"][l]["width_cm"] for l,w in c.get("widths_cm",{}).items()),
                "A candidate can only widen an existing link: "+k)
    network(m)
    for k in candidates:
        network(m,[k])
    amount(m.get("share_within_s",NEAR),"Check share_within_s")
    total = 0
    require(m["spaces"],"No people")
    for k,s in m["spaces"].items():
        require(s["node"] in nodes and s["node"] not in ends,"Check the node of "+k)
        require(type(s["persons"]) is int and s["persons"]>0,"Check the number of people: "+k)
        total += s["persons"]
        amount(s["inner_m"],"Check the walk inside "+k)
        a,b = s["start_s"]
        require(amount(a,"Check start times")<=amount(b,"Check start times"),"Check start times: "+k)
        require(0<float(num(s.get("speed_factor",1)))<=1,"Check speed factor: "+k)
        if "to" in s:
            require(set(s["to"])<=set(m["exits"]+refuges) and all(type(v) is int and v>0 for v in s["to"].values()) and
                    sum(s["to"].values())==s["persons"],"Assign everyone in the space to an exit or refuge: "+k)
    require(total<=MOST,f"Split the model, at most {MOST} people")
    names = [s["id"] for s in m["scenarios"]]
    require(names and len(names)==len(set(names)) and all(text(n,"Name each scenario") for n in names),"Give each scenario its own name")
    for s in m["scenarios"]:
        require(set(s.get("blocked",[]))<=set(ids),"Unknown blocked item: "+s["id"])
    limit = m.get("available_s")
    if limit is not None:
        text(limit.get("basis"),"Give the source of the available time")
        amount(limit["margin_s"],"Check the safety margin")
        keys = set(limit)-{"basis","margin_s"}
        require(keys and keys<=set(floors)|{"building"} and all(amount(limit[k],"Check available time")>0 for k in keys),"Check available time")


def routes(nodes,links,ends,targets,blocked):
    """Next link and node towards the nearest target by free walking time."""
    near = {k:[] for k in nodes}
    for k,d in links.items():
        if k not in blocked and d["a"] not in blocked and d["b"] not in blocked:
            cost = d["length"]/(FREE*d["k"])
            near[d["a"]].append((d["b"],k,cost))
            near[d["b"]].append((d["a"],k,cost))
    best,step,queue = {},{},[(0,t) for t in sorted(targets) if t not in blocked]
    best.update({t:0 for _,t in queue})
    while queue:
        cost,u = heappop(queue)
        if cost>best[u]:
            continue
        for v,k,c in near[u]:
            if v not in ends and cost+c<best.get(v,inf):
                best[v],step[v] = cost+c,(k,u)
                heappush(queue,(cost+c,v))
    return step,best


def run(m,links,exits,scenario):
    """Move every person through the network, event by event."""
    nodes,refuges,blocked = m["nodes"],m.get("refuges",[]),set(scenario.get("blocked",[]))
    ends = set(exits+refuges)|{k for c in m.get("candidates",{}).values() for k in c.get("exits",[])}
    begin = float(num(m["timing"]["detection_s"]))+float(num(m["timing"]["alarm_s"]))
    trees = {t:routes(nodes,links,ends,[t],blocked) for t in exits+refuges}
    tree,far = routes(nodes,links,ends,exits,blocked)
    near,known = float(num(m.get("share_within_s",NEAR))),{}

    def follow(node,step):
        way,at,downhill = [],node,True
        while at in step:
            k,to = step[at]
            downhill &= to in ends or tree.get(at)==(k,to) or far[to]<far[at]
            way.append(k)
            at = to
        return (tuple(way),at,downhill) if way and node not in blocked else None

    def nearby(node):
        """Routes to the nearest exit and to those hardly further. Always towards an exit, so no opposing flows."""
        if node not in known:
            found = [follow(node,tree)]
            if found[0]:
                for t in exits:
                    if t!=found[0][1] and trees[t][1].get(node,inf)<=far[node]+near:
                        way = follow(node,trees[t][0])
                        if way and way[2]:
                            found.append(way)
                flow = [min(links[k]["flow"] for k in w[0]) for w in found]
                found = [(w,f/sum(flow)) for w,f in zip(found,flow)]
            known[node] = found
        return known[node]

    people,trapped,events,used = [],{},[],{}
    for name,s in m["spaces"].items():
        n,given,shared = s["persons"],dict.fromkeys(s.get("to",{}),0),[0]*len(nearby(s["node"]))
        speed = float(num(s.get("speed_factor",1)))
        for i in range(n):
            target = found = None
            if "to" in s:
                target = max(given,key=lambda t:(s["to"][t]*(i+1)/n-given[t],t))
                given[target] += 1
                found = follow(s["node"],trees[target][0])
            if found is None and target not in refuges and nearby(s["node"])[0]:
                j = max(range(len(shared)),key=lambda j:(nearby(s["node"])[j][1]*(sum(shared)+1)-shared[j],-j))
                shared[j] += 1
                found = nearby(s["node"])[j][0]
            if found is None:
                trapped[name] = trapped.get(name,0)+1
                continue
            # The last to start is also the furthest away.
            part = i/(n-1) if n>1 else 1
            a,b = map(float,s["start_s"])
            start = begin+a+(b-a)*part+float(s["inner_m"])*part/(FREE*K*speed)
            at = s["node"]
            for k in found[0]:
                other = links[k]["b"] if links[k]["a"]==at else links[k]["a"]
                if used.setdefault(k,(at,other))!=(at,other):
                    raise BothWays("People use this link both ways, change the assigned exits: "+k)
                at = other
            people.append(dict(space=name,floor=nodes[s["node"]]["floor"],way=found[0],end=found[1],speed=speed,at=-1,times=[start],left=None))
            heappush(events,(start,len(events),"arrive",len(people)-1))
    state = {k:dict(line=deque(),free=0.0,inside=0,moving=0,wake=None,most_waiting=0,longest=0.0,most_inside=0,persons=0,last=None) for k in links}
    serial = len(events)

    def push(t,what,who):
        nonlocal serial
        serial += 1
        heappush(events,(t,serial,what,who))

    def admit(first,t):
        todo = [first]
        while todo:
            k = todo.pop()
            s,d = state[k],links[k]
            while s["line"] and s["inside"]<d["room"]:
                if s["free"]>t+1e-9:
                    if s["wake"] is None or s["wake"]<=t+1e-9:
                        s["wake"] = s["free"]
                        push(s["free"],"wake",k)
                    break
                who,since = s["line"].popleft()
                p = people[who]
                if p["at"]>=0:
                    before = p["way"][p["at"]]
                    state[before]["inside"] -= 1
                    todo.append(before)
                p["at"] += 1
                s["free"] = max(s["free"],t)+1/d["flow"]
                s["inside"] += 1
                s["moving"] += 1
                s["persons"] += 1
                s["last"] = t
                s["most_inside"] = max(s["most_inside"],s["inside"])
                s["longest"] = max(s["longest"],t-since)
                if d["type"]=="stair" and p["left"] is None:
                    p["left"] = t
                time = 0
                if d["length"]:
                    crowd = s["moving"]/(d["length"]*d["width"])
                    time = d["length"]/(d["k"]*min(FREE,max(.5,1-A*crowd))*p["speed"])
                p["times"] += [t,t+time]
                push(t+time,"arrive",who)

    while events:
        t,_,what,who = heappop(events)
        if what=="wake":
            admit(who,t)
            continue
        p = people[who]
        if p["at"]>=0:
            state[p["way"][p["at"]]]["moving"] -= 1
        if p["at"]==len(p["way"])-1:
            k = p["way"][-1]
            state[k]["inside"] -= 1
            p["done"] = t
            p["left"] = t if p["left"] is None else p["left"]
            admit(k,t)
            continue
        k = p["way"][p["at"]+1]
        state[k]["line"].append((who,t))
        admit(k,t)
        state[k]["most_waiting"] = max(state[k]["most_waiting"],len(state[k]["line"]))
    require(all("done" in p for p in people),"The flow is stuck, change the assigned exits: "+scenario["id"])

    out = [p for p in people if p["end"] in exits]
    waiting = [p for p in people if p["end"] in refuges]
    lost = {nodes[m["spaces"][k]["node"]]["floor"] for k in trapped}
    lost.update(nodes[p["end"]]["floor"] for p in waiting)
    clear = {f:None if f in lost else round(max(p["left"] for p in people if p["floor"]==f),1)
             for f in m["floors"] if any(nodes[s["node"]]["floor"]==f for s in m["spaces"].values())}
    total = None if trapped or waiting or not people else round(max(p["done"] for p in people),1)
    issues,over,limit = [],0,m.get("available_s")
    if trapped:
        issues.append("no_route")
    if waiting:
        issues.append("rescue_pending")
    if limit:
        margin = float(limit["margin_s"])
        for name,key,got in [("building_time","building",total)]+[("floor_time:"+f,f,v) for f,v in clear.items()]:
            if key in limit and got is not None and got+margin>float(limit[key]):
                issues.append(name)
                over += got+margin-float(limit[key])
    return dict(id=scenario["id"],blocked=sorted(blocked),total_s=total,floors=clear,evacuated=len(out),trapped=trapped,
                exit_times_s=sorted(round(p["done"],1) for p in out),
                waiting_at_refuges={k:sum(p["end"]==k for p in people) for k in refuges if any(p["end"]==k for p in people)},
                exits={k:dict(persons=sum(p["end"]==k for p in out),last_s=round(max((p["done"] for p in out if p["end"]==k),default=0),1)) for k in exits},
                links={k:dict(persons=s["persons"],flow_per_s=round(links[k]["flow"],2),most_waiting=s["most_waiting"],longest_wait_s=round(s["longest"],1),most_inside=s["most_inside"],
                              last_entry_s=None if s["last"] is None else round(s["last"],1)) for k,s in state.items()},
                ok=False if issues else True if limit else None,issues=issues,over_s=round(over,1),
                people=[(p["way"],p["space"],[round(t,1) for t in p["times"]]) for p in people])


def simulate(m):
    check(m)
    limit = m.get("available_s")

    def assess(chosen):
        links,exits = network(m,chosen)
        found = [run(m,links,exits,s) for s in m["scenarios"]]
        count = sum(len(s["issues"]) for s in found)
        value = (sum(sum(s["trapped"].values()) for s in found),count,round(sum(s["over_s"] for s in found),1))
        return value,dict(issues=count,worst_s=None if any(s["total_s"] is None for s in found) else max(s["total_s"] for s in found),scenarios=found)

    best,before = assess(())
    after,proposed,options,rejected = before,[],{},{}
    sites = sorted(m.get("candidates",{}))
    for size in range(1,min(3,len(sites))+1):
        if size>1 and not any(best[:2]):
            break
        trials = []
        for chosen in combinations([k for k in sites if k not in rejected],size):
            require(len(options)<200,"Reduce candidates")
            try:
                value,trial = assess(chosen)
            except BothWays as e:
                if size==1:
                    rejected[chosen[0]] = str(e)
                continue
            options["+".join(chosen)] = dict(issues=trial["issues"],worst_s=trial["worst_s"])
            # A faster result elsewhere must not hide a newly stranded group.
            if not any(n>old["trapped"].get(room,0)
                       for old,new in zip(before["scenarios"],trial["scenarios"])
                       for room,n in new["trapped"].items()):
                trials.append((value,trial["worst_s"] or inf,chosen,trial))
        if trials:
            value,_,chosen,trial = min(trials,key=lambda t:t[:3])
            if value<best:
                best,after,proposed = value,trial,list(chosen)
    tested = {k for s in m["scenarios"] for k in s.get("blocked",[])}
    return dict(kind="evacuation",status="DRAFT_ESTIMATE",lang=m["lang"],project=m["project"],drawing=m["drawing"],dimensions=m["dimensions"],
                persons=sum(s["persons"] for s in m["spaces"].values()),timing=m["timing"],available_s=limit,proposed=proposed,
                before=before,after=after,options=options,rejected=rejected,untested_exits=[k for k in m["exits"] if k not in tested])


STYLE = """*{box-sizing:border-box}body{font:14px/1.45 system-ui,Arial,sans-serif;color:#1b1b1b;margin:0 auto;padding:20px;max-width:1200px;background:#fff}
h1{font-size:24px;margin:0}h2{font-size:18px;margin:26px 0 6px}p{margin:6px 0}.note{border:2px solid #c00000;color:#a00000;font-weight:700;padding:8px 12px}
.table{overflow-x:auto;padding-right:1px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #bbb;padding:5px 7px;text-align:left;vertical-align:top}th{background:#e8eeec}
.bad{color:#c00000;font-weight:700}.new{color:#1f5fa8;font-weight:700}.bar{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:8px 0}
button,select{font:inherit;padding:6px 12px;min-height:36px}#t{flex:1 1 220px}#clock{font-weight:700;font-variant-numeric:tabular-nums;min-width:15em}
.floors{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,480px),1fr));gap:14px}figure{margin:0}figcaption{font-weight:700}
.sheet{position:relative;border:1px solid #bbb}.sheet svg,.sheet canvas{display:block;width:100%;height:auto}.sheet canvas{position:absolute;inset:0;height:100%}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px}.charts svg{width:100%;height:auto}
@media print{@page{size:A4 landscape;margin:12mm}.bar{display:none}.sheet canvas{display:none}tr,figure{break-inside:avoid}h2{break-after:avoid}}"""

PLAYER = """const D=JSON.parse(document.getElementById('data').textContent),$=i=>document.getElementById(i);let now=0,on=false,last=0;
const S=()=>D.runs[$('stage').value][+$('case').value],place=(f,a,b,u)=>{const p=D.nodes[a],q=D.nodes[b];
if(p[0]!==q[0])return u<.5?p:q;return[p[0],p[1]+(q[1]-p[1])*u,p[2]+(q[2]-p[2])*u]};
function draw(){const r=S(),c={};let left=r.lost.reduce((n,x)=>n+x[1],0),wait=0;document.querySelectorAll('canvas').forEach(e=>{const w=e.clientWidth*devicePixelRatio,h=e.clientHeight*devicePixelRatio;
if(e.width!==Math.round(w)||e.height!==Math.round(h)){e.width=Math.round(w);e.height=Math.round(h)}const g=e.getContext('2d');g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,e.width,e.height);g.scale(e.width/e.dataset.w,e.height/e.dataset.h);c[e.dataset.floor]=g});
const dot=(p,i,col)=>{const g=c[p[0]],n=i%90,a=n*2.4,d=.45*Math.sqrt(n);g.fillStyle=col;g.beginPath();g.arc(p[1]+d*Math.cos(a),p[2]+d*Math.sin(a),.9,0,7);g.fill()};const rows={};
r.people.forEach((p,i)=>{const w=r.ways[p[0]],t=now*10;if(t>=p[p.length-1]){const end=w[w.length-1];if(D.refuges.includes(end)){left++;dot(D.nodes[end],i,'#713d9a')}return}left++;let at=w[0];
for(let j=0;j<(p.length-2)/2;j++){const a=p[2+2*j],b=p[3+2*j];if(t<a){const q=t>=(j?p[1+2*j]:p[1]);if(q){wait++;rows[at]=(rows[at]||0)+1}dot(D.nodes[at],q?rows[at]:i,q?'#b34400':'#4a4a4a');return}
if(t<b){dot(place(0,w[j],w[j+1],(t-a)/(b-a)),i,'#1f5fa8');return}at=w[j+1]}});
r.lost.forEach(x=>{for(let i=0;i<x[1];i++)dot(D.nodes[x[0]],i,'#c00000')});
for(const k in rows)if(rows[k]>=5){const p=D.nodes[k],g=c[p[0]];g.font='bold 5px Arial';g.lineWidth=1.2;g.strokeStyle='#fff';g.fillStyle='#b34400';g.strokeText(rows[k],p[1]+5,p[2]-5);g.fillText(rows[k],p[1]+5,p[2]-5)}
r.shut.forEach(p=>{const g=c[p[0]];g.strokeStyle='#c00000';g.lineWidth=1.4;g.beginPath();g.moveTo(p[1]-4,p[2]-4);g.lineTo(p[1]+4,p[2]+4);g.moveTo(p[1]+4,p[2]-4);g.lineTo(p[1]-4,p[2]+4);g.stroke()});
$('t').value=now;const s=Math.round(now);$('clock').textContent=Math.floor(s/60)+':'+String(s%60).padStart(2,'0')+' • '+D.words[0]+' '+left+' • '+D.words[1]+' '+wait;
document.querySelectorAll('[data-new]').forEach(e=>e.style.display=$('stage').value==='after'?'':'none')}
function reset(){now=0;$('t').max=S().end;draw()}function tick(n){if(!on)return;now=Math.min(+$('t').max,now+(n-last)/1000*+$('speed').value);last=n;draw();if(now>=+$('t').max)stop();else requestAnimationFrame(tick)}
function stop(){on=false;$('play').textContent=D.words[2]}$('play').onclick=()=>{if(on)return stop();if(now>=+$('t').max)now=0;on=true;last=performance.now();$('play').textContent=D.words[3];requestAnimationFrame(tick)};
$('t').oninput=()=>{now=+$('t').value;draw()};$('case').onchange=$('stage').onchange=()=>{stop();reset()};window.onresize=draw;reset();"""


def clock(s):
    if s is None:
        return "—"
    s = round(s)
    return f"{s//60}:{s%60:02d}"


def page(m,r,bases):
    """Return the result as one HTML document without outside files."""
    tr = r["lang"]=="tr"
    say = lambda a,b: a if tr else b
    nodes,limit,new = m["nodes"],r["available_s"],r["proposed"]
    show = lambda v: str(v).replace(".",",") if tr else str(v)
    stages = [("before",say("Mevcut","Existing"))]+([("after",say("Öneriyle","With proposal"))] if new else [])

    def table(head,rows):
        body = "".join("<tr>"+"".join(c if c.startswith("<td") else f"<td>{escape(c)}</td>" for c in map(str,row))+"</tr>" for row in rows)
        return '<div class="table"><table><thead><tr>'+"".join(f"<th>{escape(h)}</th>" for h in head)+f"</tr></thead><tbody>{body}</tbody></table></div>"

    def verdict(s):
        words = []
        for i in s["issues"]:
            if i=="rescue_pending":
                words.append(say("Bekleme noktasında kurtarma bekleniyor","Rescue pending at refuge"))
            elif i=="no_route":
                words.append(say("Çıkış yolu olmayan: ","No way out: ")+", ".join(f"{k} ({n})" for k,n in s["trapped"].items()))
            else:
                words.append(say("Bina süresi yetmiyor","Building time too long") if i=="building_time" else say("Kat süresi yetmiyor: ","Floor time too long: ")+i.split(":")[1])
        if words:
            return f'<td class="bad">{escape(" • ".join(words))}</td>'
        return f'<td>{escape(say("Girilen sürenin içinde","Within the time entered") if limit else say("Karşılaştırılacak süre girilmedi","No time entered to compare with"))}</td>'

    rows,waits = [],[]
    links = {s:network(m,new if s=="after" else ())[0] for s,_ in stages}
    kinds = dict(door=say("kapı","door"),corridor=say("koridor","corridor"),stair=say("merdiven","stair"),ramp=say("rampa","ramp"))
    for stage,title in stages:
        for s in r[stage]["scenarios"]:
            rows.append([title,s["id"],clock(s["total_s"]),", ".join(f"{k} {clock(v)}" for k,v in s["floors"].items()),", ".join(f"{k}: {d['persons']}" for k,d in s["exits"].items()),
                         ", ".join(f"{k}: {n}" for k,n in s["waiting_at_refuges"].items()) or "—"])
            rows[-1].append(verdict(s))
            for k,d in sorted(s["links"].items(),key=lambda x:(-x[1]["longest_wait_s"],x[0]))[:3]:
                if d["longest_wait_s"]>=1:
                    waits.append([title,s["id"],f"{k} ({kinds[links[stage][k]['type']]})",show(d["flow_per_s"]),d["most_waiting"],clock(d["longest_wait_s"])])

    def chart(i):
        found = [(r[s]["scenarios"][i],t,c,dash) for (s,t),c,dash in zip(stages,("#4a4a4a","#1f5fa8"),("none","6 3"))]
        lines = [([s["exit_times_s"],r["persons"]-s["evacuated"]],t,c,d) for s,t,c,d in found]
        mark = float(limit["building"])-float(limit["margin_s"]) if limit and "building" in limit else None
        far = max([v[0][-1] for v,*_ in lines if v[0]]+[mark or 1])*1.05
        x,y = lambda t:50+t/far*400,lambda n:170-n/r["persons"]*140
        out = [f'<figure><figcaption>{escape(found[0][0]["id"])}</figcaption><svg viewBox="0 0 470 215" role="img" aria-label="{escape(say("Zamana göre içeride kalan kişi","People still inside over time"),quote=True)}" font-family="Arial" font-size="11">']
        for n in (0,r["persons"]/2,r["persons"]):
            out.append(f'<path d="M50 {y(n):.1f}H450" stroke="#ddd"/><text x="45" y="{y(n)+4:.1f}" text-anchor="end">{round(n)}</text>')
        gap = next((g for g in (10,30,60,120,300,600,1800) if far/g<=6),3600)
        for j in range(int(far//gap)+1):
            out.append(f'<text x="{x(gap*j):.1f}" y="185" text-anchor="middle">{clock(gap*j)}</text>')
        for (done,lost),title,color,dash in lines:
            n,d = len(done)+lost,f"M50 {y(len(done)+lost):.1f}"
            for t in done:
                n -= 1
                d += f"H{x(t):.1f}V{y(n):.1f}"
            out.append(f'<path d="{d}{"H450" if lost else ""}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
        if mark is not None and mark>0:
            out.append(f'<path d="M{x(mark):.1f} 24V170" stroke="#c00000" stroke-width="1.5"/><text x="{x(mark):.1f}" y="18" fill="#c00000" text-anchor="{"end" if x(mark)>330 else "start"}">{escape(say("süre − pay ","time − margin ")+clock(mark))}</text>')
        for j,(_,title,color,dash) in enumerate(lines):
            out.append(f'<path d="M{50+150*j} 204h22" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/><text x="{78+150*j}" y="208">{escape(title)}</text>')
        return "".join(out)+"</svg></figure>"

    def sheet(f):
        w,h = m["floors"][f]["size_mm"]
        out = [f'<figure><figcaption>{escape(f)}</figcaption><div class="sheet"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Arial" font-size="4" font-weight="bold">']
        if f in bases:
            out.append(f'<image href="{escape(bases[f],quote=True)}" width="{w}" height="{h}" opacity=".45"/>')
        added = {k for c in new for k in m["candidates"][c].get("links",{})}|{k for c in new for k in m["candidates"][c].get("widths_cm",{})}
        halo = 'stroke="white" stroke-width=".8" paint-order="stroke"'
        for k,d in links[stages[-1][0]].items():
            (fa,*a),(fb,*b) = ([nodes[v]["floor"],*nodes[v]["at"]] for v in (d["a"],d["b"]))
            color,extra = ("#1f5fa8",' stroke-dasharray="3 1.5" data-new="1"') if k in added else ("#006b47","")
            if fa==fb==f:
                if k in added and k in m["links"]:
                    out.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="#006b47" stroke-width="1"/>')
                out.append(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="{color}" stroke-width="1"{extra}/>')
                out.append(f'<text x="{(a[0]+b[0])/2}" y="{(a[1]+b[1])/2+6}" text-anchor="middle" fill="{color}" {halo}{' data-new="1"' if k in added and k not in m["links"] else ""}>{escape(k)}</text>')
            elif f in (fa,fb):
                x,y = a if fa==f else b
                out.append(f'<text x="{x}" y="{y+11}" text-anchor="middle" fill="{color}" {halo}>{escape(k)} ⇄ {escape(fb if fa==f else fa)}</text>')
        chosen = {k for c in new for k in m["candidates"][c].get("exits",[])}
        for k,d in nodes.items():
            if d["floor"]==f and k in set(m["exits"])|chosen|set(m.get("refuges",[])):
                color = "#1f5fa8" if k in chosen else "#006b47"
                extra = ' data-new="1"' if k in chosen else ""
                out.append(f'<rect x="{d["at"][0]-2}" y="{d["at"][1]-2}" width="4" height="4" fill="{color}"{extra}/><text x="{d["at"][0]}" y="{d["at"][1]-4}" text-anchor="middle" fill="{color}" {halo}{extra}>{escape(k)}</text>')
        return "".join(out)+f'</svg><canvas data-floor="{escape(f)}" data-w="{w}" data-h="{h}"></canvas></div></figure>'

    data = dict(refuges=m.get("refuges",[]),nodes={k:[d["floor"],*d["at"]] for k,d in nodes.items()},words=[say("içeride","inside"),say("kuyrukta","queueing"),say("Oynat","Play"),say("Durdur","Pause")],runs={})
    for stage,_ in stages:
        data["runs"][stage] = []
        for s in r[stage]["scenarios"]:
            ways,people = {},[]
            for way,space,times in s["people"]:
                at = [m["spaces"][space]["node"]]
                for k in way:
                    d = links[stage][k]
                    at.append(d["b"] if d["a"]==at[-1] else d["a"])
                people.append([ways.setdefault(tuple(at),len(ways))]+[round(t*10) for t in times])
            shut = []
            for k in s["blocked"]:
                for f,*at in ([data["nodes"][k]] if k in nodes else [data["nodes"][links[stage][k][v]] for v in "ab"] if k in links[stage] else []):
                    shut.append([f,*at])
            if len(shut)>1:
                shut = [list(v) for v in dict.fromkeys(map(tuple,shut))]
            data["runs"][stage].append(dict(shut=shut,ways=list(ways),people=people,lost=[[m["spaces"][k]["node"],n] for k,n in s["trapped"].items()],
                                           end=max([p[-1]/10 for p in people]+[1])))
    packed = json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    options = lambda items:"".join(f'<option value="{escape(str(v),quote=True)}">{escape(t)}</option>' for v,t in items)
    html = [f'<h1>{escape(say("Tahliye simülasyonu","Evacuation simulation"))}</h1><p>{escape(r["project"])} • {r["persons"]} {say("kişi","people")}</p>',
            f'<p class="note">{escape(say("Bu sonuç yapay zeka ile üretilmiştir. Yetkili mühendis onayı olmadan kullanılmamalıdır. Tahmindir, uygunluk belgesi değildir.","This result was generated by AI. It should not be used without approval from an authorized engineer. It is an estimate. Not a certificate."))}</p>',
            f'<h2>{escape(say("Sonuç","Result"))}</h2><p>{escape(say("Süreler yangının başlangıcından itibaren dakika:saniye olarak verilir. Kat süresi, o katta bulunanların tamamının merdivene veya dışarıya geçtiği andır.","Times are minutes:seconds from the start of the fire. A floor is clear when everyone who started there has entered a stair or left."))}</p>',
            table([say("Durum","Stage"),say("Senaryo","Scenario"),say("Toplam","Total"),say("Kat boşalması","Floor clear"),say("Çıkışlara göre kişi","People per exit"),say("Bekleme noktasında","At refuges"),say("Karşılaştırma","Comparison")],rows)]
    if new:
        enough = not r["after"]["issues"]
        html.append(f'<p class="new">{escape((say("Önerilen: ","Proposed: ") if enough else say("Öneri yetmiyor, en iyi seçenek: ","Not enough, best option: "))+", ".join(new))}</p>')
    if any(s["waiting_at_refuges"] for stage,_ in stages for s in r[stage]["scenarios"]):
        html.append(f'<p class="bad">{escape(say("Bekleme noktasındaki kişiler tahliye edilmiş sayılmaz. Onlar için ayrı kurtarma planı gerekir.","People at refuges are not evacuated. They need a separate rescue plan."))}</p>')
    if r["untested_exits"]:
        html.append(f'<p class="bad">{escape(say("Kaybı denenmeyen çıkışlar: ","Exits never lost in a scenario: ")+", ".join(r["untested_exits"]))}</p>')
    html.append(f'<h2>{escape(say("Canlandırma","Playback"))}</h2><div class="bar"><select id="stage" aria-label="{say("Durum","Stage")}">{options(stages)}</select><select id="case" aria-label="{say("Senaryo","Scenario")}">{options(enumerate(s["id"] for s in m["scenarios"]))}</select>'
                f'<button id="play" type="button">{data["words"][2]}</button><select id="speed" aria-label="{say("Hız","Speed")}">{options([(5,"5×"),(1,"1×"),(20,"20×")])}</select><input id="t" type="range" min="0" step="0.1" value="0" aria-label="{say("Zaman","Time")}"><span id="clock"></span></div>'
                f'<p>{escape(say("Gri: henüz hareket etmedi. Mavi: yürüyor. Turuncu: kuyrukta. Mor: kurtarma bekliyor. Kırmızı: çıkış yolu yok. Kırmızı çarpı: kapalı. Noktalar yaklaşık konumdur.","Grey: not moving yet. Blue: walking. Orange: queueing. Purple: awaiting rescue. Red: no way out. Red cross: blocked. Dots show approximate positions."))}</p>')
    html.append('<div class="floors">'+"".join(map(sheet,m["floors"]))+"</div>")
    html.append(f'<h2>{escape(say("İçeride kalan kişi","People still inside"))}</h2><div class="charts">'+"".join(chart(i) for i in range(len(m["scenarios"])))+"</div>")
    if waits:
        html.append(f'<h2>{escape(say("En uzun kuyruklar","Longest queues"))}</h2>'+table([say("Durum","Stage"),say("Senaryo","Scenario"),say("Yer","Place"),say("Kapasite (kişi/sn)","Capacity (people/s)"),say("En çok bekleyen","Most waiting"),say("En uzun bekleme","Longest wait")],waits))
    if r["options"]:
        html.append(f'<h2>{escape(say("Adayların etkisi","Effect of candidates"))}</h2>'+table([say("Aday","Candidate"),say("En kötü toplam","Worst total"),say("Kalan eksik","Shortfalls left")],
                    [[say("Mevcut","Existing"),clock(r["before"]["worst_s"]),r["before"]["issues"]]]+[[k,clock(d["worst_s"]),d["issues"]] for k,d in r["options"].items()]))
    if r["rejected"]:
        html.append("<p>"+escape(say("Elenen aday (aynı yolda karşılıklı akış): ","Rejected candidate (opposing flows on one link): ")+", ".join(r["rejected"]))+"</p>")
    t = r["timing"]
    facts = [[say("Çizim / ölçü kaynağı","Drawing / dimensions"),r["drawing"]+" / "+r["dimensions"]],[say("Algılama","Detection"),show(t["detection_s"])+say(" sn"," s")],[say("Alarm","Alarm"),show(t["alarm_s"])+say(" sn"," s")],[say("Sürelerin kaynağı","Source of times"),t["basis"]]]
    if limit:
        facts += [[say("Kullanılabilir süre","Available time"),", ".join(f'{say("bina","building") if k=="building" else k} {show(v)} {say("sn","s")}' for k,v in limit.items() if k not in ("basis","margin_s"))+" • "+say("güvenlik payı ","safety margin ")+show(limit["margin_s"])+say(" sn"," s")],[say("Sürenin kaynağı","Source of available time"),limit["basis"]]]
    html.append(f'<h2>{escape(say("Girdiler","Inputs"))}</h2>'+table([say("Konu","Item"),say("Değer","Value")],facts)+
                table([say("Alan","Space"),say("Düğüm","Node"),say("Kişi","People"),say("Harekete geçme (sn)","Start (s)"),say("İç yürüyüş (m)","Walk inside (m)"),say("Hız çarpanı","Speed factor")],
                      [[k,s["node"],s["persons"],"–".join(map(show,s["start_s"])),show(s["inner_m"]),show(s.get("speed_factor",1))] for k,s in m["spaces"].items()]))
    html.append(f'<h2>{escape(say("Modelin sınırları","Limits of the model"))}</h2><p>{escape(say("Akış ve hız değerleri CFPA-E Kılavuz 19:2023 tablo 9–11’deki hidrolik modelden gelir. Duman, ısı, panik, geri dönenler, itfaiyenin ters yönde girişi ve kapı arızası hesaba katılmaz. Çıkış atanmayan kişiler en yakın açık çıkışa gider. Yürüme süresi en fazla " + show(m.get("share_within_s",NEAR)) + " sn uzun olan çıkışlar kapasiteye göre paylaşılır. Gerçek davranış farklı olabilir.","Flow and speed values come from the hydraulic model in CFPA-E Guideline 19:2023, tables 9 to 11. Smoke, heat, panic, people turning back, firefighters entering against the flow and door failure are not modelled. People without an assigned exit take the nearest open one. Exits at most " + show(m.get("share_within_s",NEAR)) + " s further away are shared by capacity. Real behaviour can differ."))}</p>')
    return (f'<!DOCTYPE html>\n<html lang="{r["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(r["project"])}</title><style>{STYLE}</style></head><body>'
            +"".join(html)+f'<script type="application/json" id="data">{packed}</script><script>{PLAYER}</script></body></html>\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model",type=Path)
    p.add_argument("out",type=Path)
    args = p.parse_args()
    m = json.loads(args.model.read_text(encoding="utf-8-sig"))
    result = simulate(m)
    bases = {}
    for f,d in m["floors"].items():
        if "base" in d:
            path = args.model.parent/d["base"]
            kind = {".svg":"svg+xml",".png":"png",".jpg":"jpeg",".jpeg":"jpeg"}.get(path.suffix.lower())
            require(kind,"Use an SVG, PNG or JPG base drawing: "+f)
            bases[f] = f"data:image/{kind};base64,"+b64encode(path.read_bytes()).decode()
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"evacuation.html").write_text(page(m,result,bases),encoding="utf-8")
    for stage in ("before","after"):
        for s in result[stage]["scenarios"]:
            s.pop("people",None)
    (args.out/"evacuation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()

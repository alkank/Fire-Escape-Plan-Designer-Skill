"""Review manual fire alarm call point access on one measured floor."""
import argparse
from decimal import Decimal as D
from heapq import heappop, heappush
import json
from pathlib import Path
import re
from xml.dom import minidom

INK = "http://www.inkscape.org/namespaces/inkscape"
ICON = Path(__file__).resolve().parents[1] / "assets" / "F005.svg"
INF = D("Infinity")



def require(value, msg):
    if not value:
        raise ValueError(msg)


def is_2026(m):
    """True under the Turkish fire regulation of 2026. A missing value means the 2007 one."""
    if m.get("country")!="TR":
        require("regulation" not in m,"regulation is for Türkiye only")
        return False
    require(m.get("regulation","2007") in ("2007","2026"),"Choose the 2007 or 2026 regulation")
    late = m.get("regulation")=="2026"
    # Article 141. An owner who chooses the new rules is assessed as a new building.
    require(not late or m.get("building")!="existing","Existing buildings keep the 2007 rules")
    return late


def num(x):
    require(type(x) in (int, float) and D(str(x)).is_finite(), "Invalid number")
    return D(str(x))


def analyse(m, policy=None):
    for key in ("floor","drawing","dimensions","rule","country"):
        require(isinstance(m.get(key), str) and m[key].strip(), "Missing "+key)
    require(m.get("verified_network") is True, "Confirm measured same-floor network first")
    limit = num(m["limit_m"])
    require(re.fullmatch(r"[A-Z]{2}",m["country"]), "Use a two-letter country code")
    require(0 < limit and (policy is not None or m["country"].upper() != "TR" or limit <= 60), "Check applicable limit")
    nodes = m["nodes"]
    require(isinstance(nodes,dict) and nodes, "No nodes")
    adj = {v:[] for v in nodes}
    edges, seen = [], set()
    for k,v in nodes.items():
        require(re.fullmatch("[A-Za-z0-9_-]+",k) and len(v)==2, "Invalid node")
        for x in v:
            num(x)
    for a,b,metres in m["links"]:
        pair = frozenset((a,b))
        length = num(metres)
        require(a in nodes and b in nodes and a != b and pair not in seen and length>0,
                "Invalid walking link")
        seen.add(pair)
        adj[a].append((b,length))
        adj[b].append((a,length))
        edges.append((a,b,length))
    require(edges and all(adj.values()), "Resolve isolated points or missing paths first")
    existing = m["confirmed"]
    eligible = m["eligible"]
    require(isinstance(existing,list) and isinstance(eligible,list), "Expected lists")
    ids = existing + eligible
    require(len({tuple(nodes[k]) for k in ids if k in nodes})==len(ids) and len(ids)==len(set(ids)) and set(ids)<=set(nodes), "Invalid or overlapping points")
    if policy is None:
        require(set(eligible)<=set(m["escape_route"])<=set(nodes), "Candidate outside escape route")

    def measure(points):
        dist = dict.fromkeys(nodes, INF)
        q = []
        # A dict gives the walk already needed to reach a device outside this drawing.
        for k,start in (points if isinstance(points,dict) else dict.fromkeys(points,D(0))).items():
            dist[k] = start
            heappush(q,(start,k))
        while q:
            du,u = heappop(q)
            if du != dist[u]:
                continue
            for v,length in adj[u]:
                alt = du+length
                if alt < dist[v]:
                    dist[v] = alt
                    heappush(q,(alt,v))
        gaps = []
        missing = D(0)
        for a,b,length in edges:
            left = max(D(0),limit-dist[a])
            right = length-max(D(0),limit-dist[b])
            if left < right:
                missing += right-left
                gaps.append(dict(link=[a,b],from_m=float(left),to_m=float(right),
                                 worst_m=None if dist[a]==INF else float((dist[a]+dist[b]+length)/2)))
        return missing,dict(uncovered_m=float(missing),gaps=gaps,
                    distance_m={k:None if d==INF else float(d) for k,d in dist.items()})

    if policy is not None:
        return policy(m, measure)
    requested=m.get("credited",existing)
    require(isinstance(requested,list) and len(set(requested))==len(requested)
            and set(requested)<=set(existing),"Check credited call points")
    def accessible(k):
        attrs=m.get("site_checks",{}).get(k,{})
        for key in ("visible","accessible"):
            require(attrs.get(key) is None or type(attrs[key]) is bool,"Invalid site check")
        return k in m["escape_route"] and attrs.get("accessible") is not False
    credited=[k for k in requested if accessible(k)]
    candidates=[k for k in eligible if accessible(k)]
    missing,before = measure(credited)
    after, chosen = before, []
    while missing:
        best = None
        for k in sorted(set(candidates)-set(chosen)):
            cost,report = measure(credited+chosen+[k])
            if cost < missing and (best is None or cost < best[0]):
                best = cost,k,report
        if best is None:
            break
        missing,k,after = best
        chosen.append(k)
    checks = {}
    for k in existing:
        attrs = m.get("site_checks",{}).get(k,{})
        height = attrs.get("height_cm")
        checks[k] = dict(on_escape_route=k in m["escape_route"],
                         visible=attrs.get("visible"), accessible=attrs.get("accessible"),
                         height_cm=height,
                         tr_height_in_range=(110 <= num(height) <= 130)
                         if height is not None and m["country"]=="TR" else None)
    return dict(site_checks=checks, status="DRAFT_NETWORK_ONLY",floor=m["floor"],source=m["drawing"],
                evidence=m["dimensions"],rule=m["rule"],limit_m=float(limit),
                confirmed=existing,credited=credited,excluded=sorted(set(existing)-set(credited)),
                off_route_check=sorted(set(existing)-set(m["escape_route"])),proposed=chosen,before=before,after_if_installed=after)


def draw_routes(element,doc,layers,m,r,stage,tr,vb):
    """Draw measured routes per stage. Red marks a route or corridor over its limit."""
    after = stage!="before"
    if after and not r["proposed"]:
        return
    red = "#c00000"
    def line(layer,path,**attrs):
        return element(layer,"polyline",points=" ".join(f"{m['nodes'][k][0]},{m['nodes'][k][1]}" for k in path),
                       fill="none",data_case=stage,**attrs)
    for item in r[stage].get("dead_ends",[]):
        if item["exceeds"]:
            node = line(layers["travel-gaps"],item["path"],stroke=red,stroke_width=5,stroke_opacity=.25,
                        data_check="dead_end")
            element(node,"title").appendChild(doc.createTextNode(
                f"{item['end']} > {item['to']} / {item['length_m']:g} m > {item['limit_m']:g} m"))
    known = {p["origin"]:p for p in r["before"].get("paths",[])}
    for item in r[stage].get("paths",[]):
        k = item["origin"]
        if not item["nodes"] or after and item==known[k]:
            continue
        layer = layers["travel-proposed" if after else "travel-existing"]
        color = red if not item["ok"] else "#1f5fa8" if after else "#006b47"
        line(layer,item["nodes"],stroke=color,stroke_width=1,data_origin=k,
             stroke_dasharray="3 1.5" if after else "none")
        route = r[stage]["origins"][k]
        x,y = m["nodes"][k]
        left = x>vb[2]/2
        x += -9 if left else 9
        y += 5 if after else -2
        require(4<=y<=vb[3]-1,"Route label clipped")
        value,limit = route["distance_m"],route["limit_m"]
        text = f"{k} {value:g}"+(f" > {limit:g}" if "travel" in route["issues"] else "")+" m"
        if "one_way" in route["issues"]:
            text += (" • tek yön " if tr else " • one-way ")+f"{route['one_way_m']:g} > {route['one_way_limit_m']:g} m"
        if "inner" in route["issues"]:
            text += " • oda içi aşım" if tr else " • room limit"
        label = element(layer,"text",x=x,y=y,font_size=3.5,font_weight="bold",text_anchor="end" if left else "start",fill=color,
                        stroke="white",stroke_width=.8,paint_order="stroke")
        label.appendChild(doc.createTextNode(text.replace(".",",") if tr else text))


def draw_widths(element,doc,layers,m,r,stage,tr,vb):
    """Label exit capacity and insufficient widths. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "exits" not in result or after and not r["proposed"]:
        return
    def write(layer,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1,"Width label clipped")
        side = "start" if x<vb[2]*.15 else "end" if x>vb[2]*.85 else "middle"
        label = element(layer,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":side,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:g}" if n==int(n) else f"{n:.1f}"
        return text.replace(".",",") if tr else text
    parts = (dict(final_door="dış kapı",door="kapı",stair="merdiven",corridor="koridor") if tr else
             dict(final_door="final door",door="door",stair="stair",corridor="corridor"))
    checks = (dict(half_load="yükün yarısından az",leaf_width="kanat > 120 cm",height="yükseklik",swing="açılış yönü",
                   panic="panik kolu",shape="merdiven tipi") if tr else
              dict(half_load="under half the load",leaf_width="leaf > 120 cm",height="height",swing="swing",
                   panic="panic hardware",shape="stair type"))
    if m.get("regulation")=="2026":
        checks["leaf_width"] = "kanat 90–120 cm değil" if tr else "leaf not 90–120 cm"
    people = "kişi" if tr else "people"
    for k in r["proposed"] if after else r["credited"]:
        item = result["exits"][k]
        x,y = m["nodes"][k]
        notes = [f"{parts[p['type']]} {show(p['width_cm'])} < {p['needed_cm']} cm" for p in item["parts"] if p["short"]]
        notes += [checks[v] for v in dict.fromkeys(i.split(":")[-1] for i in item["issues"]) if v in checks]
        lines = [f"{k} {show(item['capacity'])} {people}"]+notes
        color = "#c00000" if notes else "#1f5fa8" if after else "#006b47"
        for i,text in enumerate(lines):
            write(layers["width-proposed" if after else "width-existing"],x,y+14.5+4.5*i if after else y-8.5-4.5*(len(lines)-1-i),text,color,
                  data_exit=k)
    x,y = m["review_label"]
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    text = (f"{title}: {show(result['persons'])} {people} • kapasite {show(result['capacity'])} • çıkış {result['count']}/{result['required_count']}" if tr else
            f"{title}: {show(result['persons'])} {people} • capacity {show(result['capacity'])} • exits {result['count']}/{result['required_count']}")
    if "separation" in result["issues"]:
        text += (" • çıkış aralığı " if tr else " • separation ")+f"{show(result['separation_m'])} < {show(result['required_separation_m'])} m"
    write(layers["width-gaps"],x,y+(12 if after else 6),text,"#c00000" if result["issues"] or result["flags"] else "#006b47",text_anchor="start")


STAIR_CHECKS = {
    "continuity":("çıkışa kadar sürmüyor","not continuous"),"narrows":("çıkışa doğru daralıyor","narrows towards exit"),
    "half_load":("yükün yarısından az","under half the load"),"type":("merdiven tipi uygun değil","stair type not allowed"),
    "riser":("basamak yüksekliği","riser"),"tread":("basamak genişliği","tread"),"narrow_tread":("dar basamak ucu","narrow tread end"),
    "headroom":("baş kurtarma","headroom"),"landing":("sahanlık","landing"),"steps":("sahanlık arası basamak","steps per flight"),
    "landing_rise":("sahanlık kot farkı","landing rise"),"slope":("rampa eğimi","ramp slope"),
    "enclosure":("korunum","enclosure"),"ventilation":("havalandırma","ventilation"),"pressurisation":("basınçlandırma","pressurisation"),
    "external_height":("dış merdiven yüksekliği","external stair height"),"opening":("yakın duvar boşluğu","nearby opening"),
    "basement_separation":("bodrum ayrımı","basement separation"),"basement_lobby":("bodrum güvenlik holü","basement lobby"),
    "discharge_distance":("dışarıya uzaklık","distance to outside"),"discharge_view":("çıkış görünmüyor","exit not visible"),
    "door_rating":("kapı dayanımı","door rating"),"lobby":("yangın güvenlik holü","fire safety lobby"),
    "discharge_door":("dış kapı dar","final door too narrow")}


def draw_stairs(element,doc,layers,m,r,stage,tr,vb):
    """Label stair capacity on this floor and list floors with a shortfall. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "stairs" not in result or after and not r["proposed"]:
        return
    def write(layer,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1,"Stair label clipped")
        side = "start" if x<vb[2]*.15 else "end" if x>vb[2]*.85 else "middle"
        label = element(layer,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":side,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:g}" if n==int(n) else f"{n:.1f}"
        return text.replace(".",",") if tr else text
    people = "kişi" if tr else "people"
    for k in r["proposed"] if after else r["credited"]:
        item = result["stairs"][k]
        x,y = m["nodes"][k]
        notes = []
        if item["short"]:
            notes.append((f"kat {item['worst_floor']}: " if tr else f"floor {item['worst_floor']}: ")+
                         f"{show(item['width_cm'])} < {item['needed_cm']} cm")
        notes += [STAIR_CHECKS[v][0 if tr else 1] for v in item["issues"] if v in STAIR_CHECKS]
        lines = [f"{k} {show(item['capacity'])} {people}"]+notes
        color = "#c00000" if notes else "#1f5fa8" if after else "#006b47"
        for i,text in enumerate(lines):
            write(layers["stairs-proposed" if after else "stairs-existing"],x,
                  y+14.5+4.5*i if after else y-8.5-4.5*(len(lines)-1-i),text,color,data_stair=k)
    # This floor first, then the floors that fail.
    floors = sorted((f for f in result["floors"] if f["id"]==m["floor"] or f["issues"]),key=lambda f:f["id"]!=m["floor"])
    lines = []
    for f in floors[:5]:
        text = (f"Kat {f['id']}: esas yük {show(f['governing'])} {people} • kapasite {show(f['capacity'])} • merdiven {f['count']}/{f['required_count']}" if tr else
                f"Floor {f['id']}: governing load {show(f['governing'])} {people} • capacity {show(f['capacity'])} • stairs {f['count']}/{f['required_count']}")
        lines.append((text,bool(f["issues"])))
    if len(floors)>5:
        lines.append((f"+{len(floors)-5} kat daha" if tr else f"+{len(floors)-5} more floors",True))
    if "direct_half" in result["issues"]:
        lines.append(("Merdivenlerin yarısı doğrudan dışarı açılmıyor" if tr else "Fewer than half the stairs open directly outside",True))
    if "one_lobby" in result["issues"]:
        lines.append(("En az bir merdivende yangın güvenlik holü yok" if tr else "No stair has a fire safety lobby",True))
    hidden = [k for k in r["elsewhere"] if result["stairs"][k]["issues"]]
    if hidden:
        lines.append((("Pafta dışında eksik: " if tr else "Shortfalls not on this sheet: ")+", ".join(hidden),True))
    x,y = m["review_label"]
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    count = len(result["stairs"])
    top = 0
    if after:
        old = r["before"]
        shown = sum(f["id"]==m["floor"] or bool(f["issues"]) for f in old["floors"])
        top = 5*(min(shown,5)+(shown>5)+len(old["issues"])+1+
                 any(old["stairs"][k]["issues"] for k in r["elsewhere"]))
    red = bool(result["issues"] or any(f["issues"] for f in result["floors"]) or any(s["issues"] for s in result["stairs"].values()))
    lines.insert(0,(f"{title}: {count} merdiven" if tr else f"{title}: {count} stairs",red))
    for i,(text,bad) in enumerate(lines):
        write(layers["stairs-gaps"],x,y+6+top+5*i,text,"#c00000" if bad else "#006b47",text_anchor="start")


FIRE_CHECKS = {
    "continuity":("birleşimler açık","open joints"),"self_closing":("kendiliğinden kapanmıyor","not self-closing"),
    "smoke":("duman sızdırıyor","not smoke-tight"),"held_open":("açık bırakılmış","held open"),
    "not_verified":("doğrulanmadı","not verified"),"seal":("geçiş yalıtımı","penetration seal"),"damper":("yangın damperi","fire damper"),
    "open_boundary":("sınır açık","open boundary"),"slab":("döşeme dayanımı","slab rating"),"floors":("3 kattan çok","over 3 floors"),
    "area_open":("komşuya açık","open to next space"),"sprinklers":("yağmurlama gerekli","sprinklers required"),
    "health_split":("yatılan kat en az 2 kompartıman olmalı","sleeping floor needs 2 compartments")}


def draw_compartments(element,doc,layers,m,r,stage,tr,vb):
    """Draw compartment walls, areas and fire doors. Red marks a shortfall, amber advice for an existing building."""
    result,after = r[stage],stage!="before"
    if "parts" not in result or after and not r["proposed"]:
        return
    wrong,fine,new = "#b34400" if r["advisory"] else "#c00000","#006b47","#1f5fa8"
    layer = layers["compartment-proposed" if after else "compartment-existing"]
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Compartment label clipped")
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":"middle",**attrs})
        label.appendChild(doc.createTextNode(text))
    def line(where,points,color,**attrs):
        element(where,"polyline",points=" ".join(f"{x},{y}" for x,y in points),fill="none",stroke=color,data_case=stage,**attrs)
    def show(n):
        text = f"{n:g}" if n==int(n) else f"{n:.1f}"
        return text.replace(".",",") if tr else text
    def words(found):
        return [FIRE_CHECKS[v][0 if tr else 1] for v in found if v in FIRE_CHECKS]
    unit = "dk" if tr else "min"
    if not after:
        for k,b in m["barriers"].items():
            wall = result["barriers"].get(k)
            if wall is None:
                line(layer,b["line_mm"],"#6b6b6b",stroke_width=.6,data_wall=k)
                continue
            line(layer,b["line_mm"],wrong if wall["issues"] else fine,stroke_width=1.4,data_wall=k)
            notes = [f"{show(wall['rating_min'])} < {wall['needed_min']} {unit}"] if "rating" in wall["issues"] else []
            notes += words(wall["issues"])
            if notes:
                # Keep the label away from door icons on the same wall.
                spots = [(x+(xx-x)*t/8,y+(yy-y)*t/8) for (x,y),(xx,yy) in zip(b["line_mm"],b["line_mm"][1:]) for t in range(1,8)]
                x,y = max(spots,key=lambda p:min([abs(p[0]-q[0])/4+abs(p[1]-q[1]) for q in m["nodes"].values()],default=0))
                write(layer,x,y-2,f"{k} "+", ".join(notes),wrong)
        for k,d in result["openings"].items():
            notes = [f"{show(d['rating_min'])} < {d['needed_min']} {unit}"] if "rating" in d["issues"] else []
            notes += words(d["issues"])
            color = "#c00000" if d["binding"] else wrong if notes else fine
            lines = [f"{k} {show(d['rating_min'])} {unit}"] if not notes else [f"{k} "+notes[0]]+notes[1:]
            x,y = m["nodes"][k]
            for i,text in enumerate(lines):
                write(layer,x,y-8.5-4.5*(len(lines)-1-i),text,color,data_opening=k)
        for c in result["compartments"].values():
            for part in c["open"]:
                line(layers["compartment-gaps"],part,wrong,stroke_width=2,stroke_dasharray="2 1",data_open="1")
    else:
        for k in r["proposed"]:
            wall = r["dividers"][k]
            line(layer,m["dividers"][k]["line_mm"],new,stroke_width=1.4,stroke_dasharray="4 1.5",data_wall=k)
            x,y = m["nodes"][k]
            write(layer,x,y+14.5,(f"duvar {wall['needed_min']}, kapı {wall['door_needed_min']} dk" if tr else
                                  f"wall {wall['needed_min']}, door {wall['door_needed_min']} min"),new)
    for n,p in result["parts"].items():
        own = p["compartment"]
        if after and n==own:
            continue
        if result["compartments"][own]["role"]!="space":
            if result["compartments"][own]["issues"]:
                x,y = m.get("label_mm",{}).get(n,p["centre_mm"])
                write(layer,x,y,n+" "+", ".join(words(result["compartments"][own]["issues"])),wrong,data_part=n)
            continue
        bad = p["issues"]+([] if after else result["compartments"][own]["issues"])
        text = f"{n} {show(p['area_m2'])}"
        if "area" in p["issues"]:
            text += f" > {show(p['limit_m2'])}"
        elif "area_open" in p["issues"]:
            text += f" ({show(p['effective_m2'])})"
        x,y = m.get("label_mm",{}).get(n,p["centre_mm"])
        for i,v in enumerate([text+" m²"]+words(bad)):
            write(layer,x,y+4.5*i,v,wrong if bad else new if after else fine,data_part=n)
    walls = sum(bool(v["issues"]) for v in result["barriers"].values())
    doors = sum(bool(v["issues"]) for v in result["openings"].values())
    areas = sum(bool(v["issues"]) for v in result["parts"].values())
    other = sum(bool(v["issues"]) for v in result["compartments"].values())
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    text = (f"{title} eksikler: alan {areas} • duvar {walls} • kapı ve geçiş {doors} • sınır ve döşeme {other}" if tr else
            f"{title} shortfalls: areas {areas} • walls {walls} • doors and penetrations {doors} • boundaries and slabs {other}")
    for v in words(result["issues"]):
        text += " • "+v
    if r["advisory"]:
        text += " • mevcut bina, idare görüşü" if tr else " • existing building, authority opinion"
    x,y = m["review_label"]
    write(layers["compartment-gaps"],x,y+(12 if after else 6),text,
          wrong if walls+doors+areas+other or result["issues"] else fine,text_anchor="start")


SMOKE_CHECKS = {
    "no_exhaust":("mekanik tahliye yok","no mechanical exhaust"),"no_smoke_control":("duman kontrolü yok","no smoke control"),
    "no_pressure":("basınçlandırma yok","not pressurised"),"no_vent":("havalandırma yok","no vent"),
    "independent":("bağımsız değil","not independent"),"outside":("dışarı atmıyor","not discharged outside"),
    "generator":("jeneratör beslemesi yok","no generator supply"),"cable":("kablo 60 dk altında","cable below 60 min"),
    "activation":("devreye girme","activation"),"monitored":("izlenmiyor","not monitored"),"ex_proof":("ex-proof değil","not explosion-proof"),
    "outlet_gap":("egzoz girişe 5 m'den yakın","outlet within 5 m of intake"),"kitchen_damper":("yangın damperi olmamalı","remove fire damper"),
    "combustible_gap":("yanıcıya 50 cm'den yakın","within 50 cm of combustibles"),"opening":("açılma düzeni","opening device"),
    "standard":("standart belgesi yok","no standard report"),"lobby_pressure":("hol basıncı yüksek","lobby pressure too high"),
    "relief":("basınç tahliyesi yok","no pressure relief"),"manual_switch":("el anahtarı yok","no manual switch"),
    "intake_outside":("hava dışarıdan alınmıyor","intake not outside"),"intake_gap":("emiş egzoza 5 m'den yakın","intake within 5 m of exhaust"),
    "intake_detector":("emişte dedektör yok","no intake detector"),"injection":("üfleme noktaları","injection points")}


def draw_smoke_control(element,doc,layers,m,r,stage,tr,vb):
    """Draw served spaces, shafts and fan checks. Red marks a shortfall, amber advice for an existing building."""
    result,after = r[stage],stage!="before"
    if "spaces" not in result or after and not r["proposed"]:
        return
    fine,new = "#006b47","#1f5fa8"
    layer = layers["smokecontrol-proposed" if after else "smokecontrol-existing"]
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Smoke control label clipped")
        side = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":side,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.0f}" if n==int(n) else f"{n:.3f}".rstrip("0")
        return text.replace(".",",") if tr else text
    def tone(item):
        return ("#c00000" if item["binding"] else "#b34400") if item["issues"] else new if after else fine
    def words(found):
        return [SMOKE_CHECKS[v][0 if tr else 1] for v in found if v in SMOKE_CHECKS]
    unit = "m³/sa" if tr else "m³/h"
    def area_text(item):
        sign = "<" if "vent_area" in item["issues"] else "≥"
        return f"{show(item['vent_m2'])} {sign} {show(item['needed_vent_m2'])} m²"
    old = r["before"]
    for k,s in result["spaces"].items():
        if after and s==old["spaces"][k]:
            continue
        x,y = m.get("label_mm",{}).get(k,s["label_mm"])
        if not after:
            element(layer,"polygon",points=" ".join(f"{a},{b}" for a,b in m["spaces"][k]["outline_mm"]),fill=tone(s),
                    fill_opacity=.06,stroke=tone(s),stroke_width=.8,data_case=stage,data_space=k)
        text = k
        if s["airflow_m3h"] and s["needed_m3h"]:
            text += f" {show(s['airflow_m3h'])} {'<' if 'airflow' in s['issues'] else '≥'} {show(s['needed_m3h'])} {unit}"
        elif s["needed_m3h"]:
            text += f" 0 < {show(s['needed_m3h'])} {unit}"
        elif s["vent_m2"] and s["needed_vent_m2"]:
            text += " "+area_text(s)
        for i,v in enumerate([text]+words(s["issues"])):
            write(layer,x,y+(9.5 if after else 0)+4.5*i,v,tone(s),data_space=k)
    for k,s in result["shafts"].items():
        if after and s==old["shafts"][k]:
            continue
        x,y = m["shafts"][k]["at_mm"]
        if not after:
            element(layer,"rect",x=x-2,y=y-2,width=4,height=4,fill=tone(s),data_case=stage,data_shaft=k)
        text = k
        if s["issues"] and "vent_area" not in s["issues"]:
            text += " "+", ".join(words(s["issues"]))
        elif s["pressurised_by"]:
            text += " basınçlandırmalı" if tr else " pressurised"
        elif s["vent_m2"] and s["needed_vent_m2"]:
            text += " "+area_text(s)
        write(layer,x,y+(11 if after else 6.5),text,tone(s),data_shaft=k)
    limits = {"closed_pa":"Pa","open_pa":"Pa","door_force_n":"N","velocity_ms":"m/s"}
    about = {"closed_pa":"","open_pa":" (kapı açık)" if tr else " (door open)","door_force_n":"","velocity_ms":""}
    for k in r["proposed"] if after else r["confirmed"]:
        x,y = m["nodes"][k]
        if k not in result["systems"]:
            write(layer,x,y-8.5,k+(" doğrulanmadı" if tr else " not verified"),"#b34400",data_system=k)
            continue
        s = result["systems"][k]
        notes = [f"{show(got)} {'>' if key=='door_force_n' else '<'} {show(want)} {limits[key]}{about[key]}" for key,got,want in s["weak"]]
        notes += words(s["issues"])
        serves = m["systems"][k]["serves"]
        if s["type"]=="pressure":
            head = k+" → "+", ".join(serves)
        else:
            measure = unit if s["type"]=="exhaust" else "m²"
            head = f"{k} {show(sum(serves.values()))} {measure}"
        lines = [head] if not notes else [k+" "+notes[0]]+notes[1:]
        for i,text in enumerate(lines):
            write(layer,x,y+14.5+4.5*i if after else y-8.5-4.5*(len(lines)-1-i),text,tone(s),data_system=k)
    count = [sum(bool(v["issues"]) for v in result[g].values()) for g in ("spaces","shafts","systems")]
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    text = (f"{title} eksikler: mekân {count[0]} • merdiven ve asansör kuyusu {count[1]} • sistem {count[2]}" if tr else
            f"{title} shortfalls: spaces {count[0]} • stairs and lift shafts {count[1]} • systems {count[2]}")
    if r["regulation"]:
        text += f" • {r['regulation']} yönetmeliği" if tr else f" • {r['regulation']} regulation"
    if r["advisory"]:
        text += " • mevcut bina" if tr else " • existing building"
    x,y = m["review_label"]
    write(layers["smokecontrol-gaps"],x,y+(12 if after else 6),text,
          "#c00000" if result["firm"] else "#b34400" if sum(count) else fine,text_anchor="start")


ASSEMBLY_CHECKS = {
    "unavailable":("her zaman açık değil","not always available"),"enclosed":("sokağa bağlı değil","no link to a street"),
    "access":("basamaksız erişim yok","no step-free access"),"sign":("levha görünmüyor","sign not visible"),
    "lighting":("aydınlatma yok","not lit"),"headcount":("sayım görevlisi yok","no headcount lead"),
    "unassigned":("alan atanmamış","no area assigned"),"unreachable":("güvenli yol yok","no safe route"),
    "area":("alan kullanılamaz","area not usable"),"no_area":("kullanılabilir alan yok","no usable area")}
HAZARD_NAMES = {
    "fire_lane":("itfaiye yolu","fire service route"),"traffic":("araç yolu","vehicle road"),"gas":("gaz","gas"),"fuel":("yakıt","fuel"),
    "chemical":("kimyasal","chemicals"),"transformer":("trafo","transformer"),"power_line":("elektrik hattı","power line"),
    "facade":("düşen parça","falling parts"),"other":("tehlike","hazard")}


def draw_assembly(element,doc,layers,m,r,stage,tr,vb):
    """Draw buildings, hazards, assembly areas and outdoor routes. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "areas" not in result:
        return
    old = r["before"]
    if after and (not r["proposed"] and all(old["exits"][e]["area"]==v["area"] for e,v in result["exits"].items())):
        return
    fine,new,wrong = "#006b47","#1f5fa8","#c00000"
    layer = layers["assembly-proposed" if after else "assembly-existing"]
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Assembly label clipped")
        side = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":side,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.0f}" if n==int(n) else f"{n:.2f}".rstrip("0")
        return text.replace(".",",") if tr else text
    def words(found):
        return [ASSEMBLY_CHECKS[v][0 if tr else 1] for v in found if v in ASSEMBLY_CHECKS]
    def shape(points,**attrs):
        element(layer,"polygon",points=" ".join(f"{x},{y}" for x,y in points),data_case=stage,**attrs)
    people = "kişi" if tr else "people"
    if not after:
        for k,b in m["buildings"].items():
            shape(b["outline_mm"],fill="#6b6b6b",fill_opacity=.12,stroke="#6b6b6b",stroke_width=.6,data_building=k)
            xs,ys = zip(*b["outline_mm"])
            write(layer,(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,f"{k} {show(b['height_m'])} m","#4a4a4a")
        for k,h in m["hazards"].items():
            amber = "#b34400"
            points = h.get("outline_mm") or h.get("line_mm") or [h["at_mm"]]
            if "outline_mm" in h:
                shape(points,fill=amber,fill_opacity=.1,stroke=amber,stroke_width=.6,stroke_dasharray="2 1",data_hazard=k)
            elif "line_mm" in h:
                element(layer,"polyline",points=" ".join(f"{x},{y}" for x,y in points),fill="none",stroke=amber,stroke_width=.8,
                        stroke_dasharray="2 1",data_case=stage,data_hazard=k)
            else:
                element(layer,"circle",cx=points[0][0],cy=points[0][1],r=1.8,fill=amber,data_case=stage,data_hazard=k)
            x,y = m.get("label_mm",{}).get(k,[points[0][0],points[0][1]-3])
            write(layer,x,y,k+" "+HAZARD_NAMES[h["type"]][0 if tr else 1],amber)
    for e,v in result["exits"].items():
        if after and v["area"]==old["exits"][e]["area"]:
            continue
        color = wrong if v["issues"] else new if after else fine
        if v["nodes"]:
            element(layer,"polyline",points=" ".join(f"{m['nodes'][k][0]},{m['nodes'][k][1]}" for k in v["nodes"]),fill="none",
                    stroke=color,stroke_width=1,stroke_dasharray="3 1.5" if after else "none",data_case=stage,data_exit=e)
        x,y = m["nodes"][e]
        if not after:
            element(layer,"circle",cx=x,cy=y,r=1.5,fill=color,data_case=stage,data_exit=e)
    for e,v in result["exits"].items():
        if after and v["area"]==old["exits"][e]["area"]:
            continue
        color = wrong if v["issues"] else new if after else fine
        text = f"{e} → {v['area'] or '?'}"
        if v["distance_m"] is not None:
            text += f" {show(v['distance_m'])}"+(f" > {show(m['criteria']['max_walk_m'])}" if "walk" in v["issues"] else "")+" m"
        x,y = m["nodes"][e]
        rows = [text+("" if after else f" • {v['persons']} {people}")]+words(v["issues"])
        x,y = m.get("label_mm",{}).get(e,[x,y-8.5])
        for i,t in enumerate(rows):
            write(layer,x,y+19.5+4.5*i if after else y-4.5*(len(rows)-1-i),t,color,data_exit=e)
    for k,a in result["areas"].items():
        planned = k in r["proposed"]
        if after and not planned and a==old["areas"][k]:
            continue
        idle = not a["persons"] and bool(a["issues"])
        color = wrong if a["issues"] and not (after and idle) else new if after else fine
        if planned or not after:
            shape(m["areas"][k]["outline_mm"],fill=color,fill_opacity=.12,stroke=color,stroke_width=.9,
                  stroke_dasharray="3 1.5" if planned else "none",data_area=k)
        text = f"{k} {a['persons']} {'>' if 'capacity' in a['issues'] else '/'} {a['capacity']} {people}"
        notes = [f"{v['to']} {show(v['distance_m'])} < {show(v['needed_m'])} m" for v in a["close"]]+words(a["issues"])
        rows = [text]+(notes if planned or not after else [])
        if after and idle:
            rows = [k+(" artık kullanılmıyor" if tr else " no longer used")]
        xs,ys = zip(*m["areas"][k]["outline_mm"])
        x,y = m.get("label_mm",{}).get(k,[(min(xs)+max(xs))/2,max(ys)+5])
        for i,v in enumerate(rows):
            write(layer,x,y+4.5*i+(0 if planned or not after else 4.5*(1+len(old["areas"][k]["close"])+
                  len(words(old["areas"][k]["issues"])))),v,color,data_area=k)
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    areas = sum(k in result["flags"] for k in result["areas"])
    exits = sum(bool(v["issues"]) for v in result["exits"].values())
    text = (f"{title}: {result['persons']} kişi • güvenli alan kapasitesi {result['capacity']} • eksik alan {areas} • eksik çıkış {exits}" if tr else
            f"{title}: {result['persons']} people • safe area capacity {result['capacity']} • areas with faults {areas} • exits with faults {exits}")
    x,y = m["review_label"]
    write(layers["assembly-gaps"],x,y+(12 if after else 6),", ".join([text]+words(result["issues"])),
          wrong if areas+exits or result["issues"] else fine,text_anchor="start")


ACCESS_CHECKS = {
    "place":("yeri uygun değil","unsuitable place"),"unprotected":("yangından korunmuyor","not fire protected"),
    "blocks_route":("kaçış yolunu daraltıyor","narrows the escape route"),"space":("yer ölçüsü küçük","space too small"),
    "lobby_size":("hol alanı sınır dışında","lobby size outside limits"),"sign":("işaret yok veya yüksekliği yanlış","sign missing or at wrong height"),
    "floor_mark":("zemin işareti yok","no floor marking"),"call":("yardım çağrısı yok veya yüksekliği yanlış","help call missing or at wrong height"),
    "call_text":("çağrı talimatı yok veya yüksekliği yanlış","call instructions missing or at wrong height"),"plan":("tahliye ekibi veya yöntemi yok","no evacuation method or team"),
    "unreachable":("engelsiz yol yok","no step-free route"),"full":("yer yetmiyor","not enough spaces"),"walk":("yol çok uzun","route too long"),
    "no_refuge":("kullanılabilir bekleme noktası yok","no usable refuge"),"spaces":("yer sayısı az","too few spaces"),
    "emergency_lift":("acil durum asansörü yok","no emergency lift")}


def draw_access(element,doc,layers,m,r,stage,tr,vb):
    """Draw step-free routes, obstacles and refuge spaces. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "refuges" not in result or after and not r["proposed"] and not r["repairs"]:
        return
    fine,new,wrong,old = "#006b47","#1f5fa8","#c00000",r["before"]
    layer = layers["access-proposed" if after else "access-existing"]
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Access label clipped")
        side = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":side,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.2f}".rstrip("0").rstrip(".")
        return text.replace(".",",") if tr else text
    def words(found):
        return [ACCESS_CHECKS[v][0 if tr else 1] for v in found]
    def spot(k,x,y):
        return m.get("label_mm",{}).get(k,[x,y])
    people = "kişi" if tr else "people"
    for o,v in result["origins"].items():
        if after and v==old["origins"][o]:
            continue
        color = wrong if v["issues"] else new if after else fine
        for t in v["to"]:
            element(layer,"polyline",points=" ".join(f"{m['nodes'][k][0]},{m['nodes'][k][1]}" for k in t["nodes"]),fill="none",
                    stroke=new if after else fine,stroke_width=1,stroke_dasharray="3 1.5" if after else "none",data_case=stage,data_origin=o)
    if not after:
        kinds = dict(door=("kapı","door"),ramp=("rampa","ramp"),passage=("geçiş","passage"),steps=("basamak","steps"))
        for k,e in result["elements"].items():
            (x,y),(xx,yy) = (m["nodes"][v] for v in e["link"])
            color = wrong if e["issues"] else fine
            element(layer,"circle",cx=(x+xx)/2,cy=(y+yy)/2,r=1.4,fill="white",stroke=color,stroke_width=.7,data_case=stage,data_element=k)
            if e["failed"]:
                element(layer,"line",x1=x,y1=y,x2=xx,y2=yy,stroke=wrong,stroke_width=.8,stroke_dasharray="1.5 1",data_case=stage)
                facts = []
                for f in e["failed"]:
                    if f["check"]=="slope":
                        facts.append(f"%{show(f['value'])} > %{show(f['limit'])}" if tr else f"{show(f['value'])}% > {show(f['limit'])}%")
                    elif f["check"]=="width":
                        facts.append(f"{show(f['value'])} < {show(f['limit'])} cm")
                    elif f["check"]=="threshold":
                        facts.append(("eşik " if tr else "threshold ")+f"{show(f['value'])} mm")
                x,y = spot(k,(x+xx)/2,(y+yy)/2-3)
                write(layer,x,y,f"{k} {kinds[e['type']][0 if tr else 1]} "+", ".join(facts),wrong)
        for k in m["exits"]:
            x,y = m["nodes"][k]
            element(layer,"rect",x=x-2,y=y-2,width=4,height=4,fill=fine,data_case=stage,data_exit=k)
            x,y = spot(k,x,y+7)
            write(layer,x,y,k+(" engelsiz çıkış" if tr else " step-free exit"),fine)
    for o,v in result["origins"].items():
        if after and v==old["origins"][o]:
            continue
        color = wrong if v["issues"] else new if after else fine
        x,y = m["nodes"][o]
        if not after:
            element(layer,"circle",cx=x,cy=y,r=1.5,fill=color,data_case=stage,data_origin=o)
        rows = [] if after else [f"{o} {v['persons']} {people}"]
        rows += [f"{o} → {t['target']} {show(t['distance_m'])} m" for t in v["to"]]
        if not after or v["issues"]:
            rows += words(v["issues"])
        x,y = spot(o,x,y-8.5)
        for i,t in enumerate(rows):
            write(layer,x,y+19.5+4.5*i if after else y-4.5*(len(rows)-1-i),t,color,data_origin=o)
    taken = {}
    for v in result["origins"].values():
        for t in v["to"]:
            taken[t["target"]] = taken.get(t["target"],0)+t["persons"]
    for k,d in result["refuges"].items():
        planned = k in r["proposed"]
        if after and not planned:
            continue
        text = f"{k} {taken.get(k,0)}/{d['spaces']} "+("yer" if tr else "spaces")
        x,y = m["nodes"][k]
        x,y = spot(k,x,y-8-4.5*len(d["issues"]))
        for i,t in enumerate([text]+words(d["issues"])):
            write(layer,x,y+4.5*i,t,wrong if d["issues"] else new if after else fine,data_refuge=k)
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    text = (f"{title}: yardım gereken {result['people']} kişi • bekleme yeri {result['spaces']} • yersiz kalan {result['unplaced']}" if tr else
            f"{title}: {result['people']} people need help • refuge spaces {result['spaces']} • without a place {result['unplaced']}")
    x,y = m["review_label"]
    write(layers["access-gaps"],x,y+(12 if after else 6),", ".join([text]+words(result["issues"])),
          wrong if result["flags"] or result["issues"] else fine,text_anchor="start")
    if after:
        for i,v in enumerate(r["repairs"]):
            names = ", ".join(v["elements"])
            write(layers["access-gaps"],x,y+18+6*i,(f"{names} düzeltilirse {v['origin']} → {v['target']} {show(v['distance_m'])} m" if tr else
                  f"Correct {names} to open {v['origin']} → {v['target']} {show(v['distance_m'])} m"),"#b34400",text_anchor="start")


AID_CHECKS = {
    "ready":("kullanıma hazır değil","not ready for use"),"openable":("hemen açılamıyor","cannot be opened at once"),
    "always":("her saatte ulaşılamıyor","not available at all hours"),"clear_of_hazard":("patlama riski olan alanda","in an explosion risk area"),
    "visible":("görünmüyor","not visible"),"reachable":("yüksekliği uygun değil","height out of reach"),
    "sign":("işareti eksik","sign missing"),"cabinet":("koruyucu dolabı eksik","protective cabinet missing"),
    "alarm":("dolap alarmı eksik","cabinet alarm missing"),"instructions":("kullanım talimatı eksik","instructions missing"),
    "pediatric":("çocuk pedi eksik","child pads missing"),"registered":("OED-Net kaydı yok","not registered in OED-Net"),
    "phones":("acil telefonlar yazılı değil","emergency numbers missing"),"count":("cihaz sayısı yetersiz","too few devices"),
    "first_aiders":("ilk yardımcı yetersiz","too few first aiders"),"no_device":("kullanılabilir nokta yok","no usable device")}


def draw_first_aid(element,doc,layers,m,r,stage,tr,vb):
    """Name devices with faults, the farthest point and the totals. Red marks a shortfall."""
    result,after,kind = r[stage],stage!="before",r["kind"]
    if "devices" not in result or after and not r["proposed"]:
        return
    fine,new,wrong = "#006b47","#1f5fa8","#c00000"
    gaps = layers[kind+"-gaps"]
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"First aid label clipped")
        side = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":side,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.2f}".rstrip("0").rstrip(".")
        return text.replace(".",",") if tr else text
    def words(found):
        return [AID_CHECKS[v][0 if tr else 1] for v in found]
    spots = m.get("label_mm",{})
    if not after:
        for k,bad in result["devices"].items():
            x,y = m.get("marker_mm",{}).get(k,m["nodes"][k])
            x,y = spots.get(k,[x,y-8.5-4.5*len(bad)])
            for i,t in enumerate([k]+words(bad)):
                write(layers[kind+"-existing"],x,y+4.5*i,t,wrong if bad else fine,data_device=k)
        for k,d in m.get("elsewhere",{}).items():
            x,y = m["nodes"][k]
            element(layers[kind+"-existing"],"circle",cx=x,cy=y,r=1.6,fill="white",stroke=fine,stroke_width=.8,data_case=stage,data_device=k)
            x,y = spots.get(k,[x,y-4])
            write(layers[kind+"-existing"],x,y,f"{d['device']} • "+("kat " if tr else "floor ")+f"{d['floor']} • +{show(d['distance_m'])} m",fine)
    far,limit = result["farthest"],m["criteria"].get("max_minutes")
    color = wrong if result["uncovered_m"] else new if after else fine
    bound = f"{show(limit)} "+("dk" if tr else "min") if limit else f"{show(r['limit_m'])} m"
    if far:
        a,b = far["link"]
        length = next(v for u,w,v in m["links"] if [u,w]==[a,b])
        x,y = (p+(q-p)*far["at_m"]/length for p,q in zip(m["nodes"][a],m["nodes"][b]))
        element(gaps,"circle",cx=round(x,3),cy=round(y,3),r=1.3,fill=color,data_case=stage,data_check="farthest")
        text = f"{far['device']} → {show(far['distance_m'])} m"
        x,y = spots.get("farthest-after" if after else "farthest",[x,y+(11 if after else 6)])
        write(gaps,round(x,3),round(y,3),text,color)
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    if kind=="aed":
        name = "OED" if tr else "AED"
        have = f" {result['have']}/{result['needed']}" if result["needed"] is not None else ""
    else:
        name = "İlk yardımcı" if tr else "First aiders"
        have = f" {result['have']}/{result['needed']}"
        if result["needed"] is None:
            name,have = "İlk yardım" if tr else "First aid",""
    rows = [name+have,f"{show(result['uncovered_m'])} m yol {bound} dışında" if tr else f"{show(result['uncovered_m'])} m of route beyond {bound}"]
    if far:
        rows.append(("en uzak nokta " if tr else "farthest point ")+f"{show(far['distance_m'])} m"+
                    (f", {show(far['minutes'])} "+("dk" if tr else "min") if far["minutes"] is not None else ""))
    x,y = m["review_label"]
    write(gaps,x,y+(12 if after else 6),f"{title}: "+" • ".join(rows+words(result["issues"])),
          wrong if result["uncovered_m"] or result["flags"] or result["issues"] else fine,text_anchor="start")
    if r["due"] and not after:
        day = ".".join(reversed(r["due"].split("-")))
        write(gaps,x,y+18,("OED için son tarih: " if tr else "AED deadline: ")+(day if tr else r["due"]),"#b34400",text_anchor="start")


CUTOFF_NAMES = {
    "mains":("Şebeke elektriği","Mains"),"generator":("Jeneratör","Generator"),"ups":("Kesintisiz güç kaynağı","UPS"),
    "battery":("Batarya","Battery storage"),"solar":("Güneş paneli","Solar panels"),"ev":("Araç şarjı","EV charging"),
    "boiler_power":("Kazan dairesi elektriği","Boiler room power"),"gas":("Ana gaz","Main gas"),
    "boiler_gas":("Kazan dairesi gazı","Boiler room gas"),"lpg":("LPG","LPG")}
CUTOFF_CHECKS = {
    "works":("çalışmıyor","not working"),"openable":("hemen açılamıyor","not opened at once"),"clear":("önü kapalı","blocked"),
    "unreachable":("yol yok","no route"),"walk":("yol uzun","walk too long"),"sign":("işaret yok","no sign"),
    "status":("açık/kapalı konumu belli değil","on/off position unclear"),"height":("yükseklik uygun değil","wrong height"),
    "inside_room":("kazan dairesinin içinde","inside the boiler room"),"through_room":("yol kazan dairesinden geçiyor","route crosses the boiler room"),
    "exposed":("yangından korunmuyor","exposed to fire"),"remote":("uzaktan kapanmıyor","no remote closing"),"indoors":("bina içinde","inside the building"),
    "seismic":("deprem kesicisi yok","no seismic shut-off"),"plate":("girişte vana yeri levhası yok","no valve plate at the entrance"),
    "plan":("yerleşim planı asılı değil","no layout plan posted")}
CUTOFF_LOADS = {
    "pump":("yangın pompası","fire pump"),"smoke_control":("duman tahliyesi","smoke exhaust"),"pressurisation":("basınçlandırma","pressurisation"),
    "emergency_lift":("acil durum asansörü","emergency lift"),"emergency_lighting":("acil aydınlatma","emergency lighting"),
    "alarm":("yangın alarmı","fire alarm"),"voice_alarm":("acil anons","voice alarm"),"other":("acil yük","emergency load")}


def draw_cutoffs(element,doc,layers,m,r,stage,tr,vb):
    """Draw walks to the cut-off points and list supplies that stay live. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "supplies" not in result or after and not r["proposed"]:
        return
    fine,new,wrong = "#006b47","#1f5fa8","#c00000"
    layer,gaps = layers["cutoff-proposed" if after else "cutoff-existing"],layers["cutoff-gaps"]
    side = 0 if tr else 1
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Cut-off label clipped")
        anchor = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":anchor,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.2f}".rstrip("0").rstrip(".")
        return text.replace(".",",") if tr else text
    def words(found):
        return [CUTOFF_CHECKS[v][side] for v in found]
    def name(s):
        kind = m["supplies"][s]["type"]
        same = sum(v["type"]==kind for v in m["supplies"].values())>1
        return CUTOFF_NAMES[kind][side]+(f" {s}" if same else "")
    def dark(found):
        return ", ".join(dict.fromkeys(CUTOFF_LOADS[m["loads"][n]["type"]][side] for n in found))
    spots = m.get("label_mm",{})
    if not after:
        for k,room in m.get("rooms",{}).items():
            element(layer,"polygon",points=" ".join(f"{x},{y}" for x,y in room["outline_mm"]),fill="#b34400",fill_opacity=.08,
                    stroke="#b34400",stroke_width=.6,stroke_dasharray="2 1",data_room=k,data_case=stage)
            xs,ys = zip(*room["outline_mm"])
            x,y = spots.get(k,[(min(xs)+max(xs))/2,max(ys)-2])
            write(layer,x,y,"Kazan dairesi" if tr else "Boiler room","#b34400")
        for k in m["arrivals"]:
            x,y = m["nodes"][k]
            element(layer,"circle",cx=x,cy=y,r=1.6,fill=fine,data_case=stage,data_arrival=k)
            x,y = spots.get(k,[x,y+6])
            write(layer,x,y,"Müdahale girişi" if tr else "Arrival point",fine)
    for k in r["proposed"] if after else r["credited"]:
        p = result["points"][k]
        special = [name(s)+": "+", ".join(words(v["faults"][k])) for s,v in result["supplies"].items() if k in v["faults"]]
        rows = [k+(f" {show(p['walk_m'])} m" if p["walk_m"] is not None else "")+
                ((" • kat " if tr else " • floor ")+m["points"][k]["floor"] if "floor" in m["points"][k] else "")]
        rows += [name(s) for s in p["isolates"]]
        bad = words(p["faults"])+special
        if p["cuts"]:
            bad.append(("bunu da keser: " if tr else "also cuts: ")+dark(p["cuts"]))
        if p["fire_service_cuts"]:
            rows.append("yalnızca itfaiye" if tr else "fire service only")
        color = new if after else fine
        if len(p["nodes"])>1:
            element(layer,"polyline",points=" ".join(f"{m['nodes'][n][0]},{m['nodes'][n][1]}" for n in p["nodes"]),fill="none",
                    stroke=wrong if {"walk"}&set(p["faults"]) else color,stroke_width=.8,stroke_dasharray="3 1.5" if after else "none",
                    data_case=stage,data_point=k)
        x,y = m.get("marker_mm",{}).get(k,m["nodes"][k])
        x,y = spots.get(k,[x,y+15 if after else y-8.5-4.5*(len(rows)+len(bad)-1)])
        for i,t in enumerate(rows+bad):
            write(layer,x,y+4.5*i,t,color if i<len(rows) else wrong,data_point=k)
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    count,live = len(result["supplies"]),result["live"]
    rows = [(f"{title}: {count} kaynağın {len(live)} tanesi kesilemiyor" if live else f"{title}: {count} kaynağın hepsi kesiliyor") if tr else
            (f"{title}: {len(live)} of {count} supplies cannot be cut off" if live else f"{title}: all {count} supplies can be cut off")]
    if live:
        rows[0] += " • "+", ".join(map(name,live))
    lacks = [name(s)+": "+", ".join(words(i for i in v["issues"] if i!="live")) for s,v in result["supplies"].items() if set(v["issues"])-{"live"}]
    x,y = m["review_label"]
    y += 12 if after else 6
    write(gaps,x,y,rows[0],wrong if live else fine,text_anchor="start")
    if not after:
        y += 6
        if lacks:
            y += 6
            write(gaps,x,y," • ".join(lacks),wrong,text_anchor="start")
    last = after or not r["proposed"]
    if last and result["lost_if_all"]:
        write(gaps,x,m["review_label"][1]+24,("Hepsi kapatılırsa durur: " if tr else "Stops when everything is cut: ")+dark(result["lost_if_all"]),
              "#b34400",text_anchor="start")


GAS_ROOMS = {"boiler":("Kazan dairesi","Boiler room"),"kitchen":("Mutfak","Kitchen"),"generator":("Jeneratör odası","Generator room"),
             "dispenser":("LPG dispenseri","LPG dispenser"),"tank":("LPG tankı","LPG tank"),"other":("Gazlı mahal","Room with gas")}
GAS_CHECKS = {
    "works":("çalışmıyor","not working"),"ex":("patlama korumasız","not explosion protected"),"gas":("yanlış gaz türü","wrong gas type"),
    "height":("yükseklik uygun değil","wrong height"),"vent":("üst menfezin altında","below the upper vent"),"threshold":("alarm eşiği yüksek","alarm level too high"),
    "near":("kaçak noktasına çok yakın","too close to the leak point"),"fail_closed":("elektrik kesilince kapanmıyor","stays open without power"),
    "outside":("mahallin içinde","inside the room"),"reset":("elle kurma yok","no manual reset"),"remote":("uzaktan kapanmıyor","no remote closing"),
    "entrance":("bina girişinde değil","not at the building entrance"),"count":("dedektör eksik","too few detectors"),
    "coverage":("algılanmayan kaçak noktası","leak point not covered"),"valve":("otomatik gaz kesme yok","no automatic shut-off"),
    "ventilation":("havalandırma yok","no ventilation"),"alarm":("alarm duyulmuyor","alarm not heard"),
    "integrated":("entegre alarm cihazı yok","no integrated alarm unit"),"power_cut":("elektrik kesilmiyor","power not cut"),
    "lpg_basement":("bodrumda LPG","LPG in basement")}


def draw_gas(element,doc,layers,m,r,stage,tr,vb):
    """Draw rooms, leak points, detector reach and valve links. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "rooms" not in result or after and not r["proposed"]:
        return
    fine,new,wrong,plain = "#006b47","#1f5fa8","#c00000","#4a4a4a"
    layer,gaps = layers["gas-proposed" if after else "gas-existing"],layers["gas-gaps"]
    side,spots = 0 if tr else 1,m.get("label_mm",{})
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Gas label clipped")
        anchor = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":anchor,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.2f}".rstrip("0").rstrip(".")
        return text.replace(".",",") if tr else text
    def words(found):
        return [GAS_CHECKS[v][side] for v in found]
    if not after:
        for k,room in m["rooms"].items():
            state = result["rooms"][k]
            color = wrong if state["issues"] else fine if state["required"] else plain
            element(layer,"polygon",points=" ".join(f"{x},{y}" for x,y in room["outline_mm"]),fill=color,fill_opacity=.05,
                    stroke=color,stroke_width=.7,data_room=k,data_case=stage)
            xs,ys = zip(*room["outline_mm"])
            x,y = spots.get(k,[(min(xs)+max(xs))/2,max(ys)+5])
            name = GAS_ROOMS[room["type"]][side]+" • "+(("doğalgaz" if tr else "natural gas") if room["gas"]=="natural" else "LPG")
            if state["required"]:
                name += (" • dedektör " if tr else " • detectors ")+f"{len(state['detectors'])}/{state['needed']}"
            else:
                name += " • zorunluluk bulunmadı" if tr else " • no duty found"
            for i,t in enumerate([name]+words(state["issues"])):
                write(layer,x,y+4.5*i,t,wrong if i else color,data_room=k)
    for k in r["proposed"] if after else r["credited"]:
        d,bad = m["devices"][k],words(result["devices"][k])
        x,y = m["nodes"][k]
        color = new if after else wrong if bad else fine
        if d["type"]=="detector":
            element(layer,"circle",cx=x,cy=y,r=round(m["criteria"]["max_distance_m"]*1000/m["scale_denominator"],3),fill="none",stroke=color,
                    stroke_width=.4,stroke_dasharray="2 1.5",data_case=stage,data_reach=k)
            text = f"{k} {show(d['height_cm'])} cm"
        else:
            text = k+(" otomatik vana" if tr else " automatic valve")
        x,y = m.get("marker_mm",{}).get(k,[x,y])
        x,y = spots.get(k,[x,y+15 if after else y-7-4.5*len(bad)])
        for i,t in enumerate([text]+bad):
            write(layer,x,y+4.5*i,t,wrong if i else color,data_device=k)
    # Control links. Only new ones are drawn for the proposal.
    active = r["credited"]+(r["proposed"] if after else [])
    for v in active:
        for d in active:
            if m["devices"][v]["type"]=="valve" and m["devices"][d]["type"]=="detector" and (not after or {v,d}&set(r["proposed"])) and \
                    (d in m["devices"][v].get("detectors",[]) or v in m["devices"][d].get("valves",[])):
                (x,y),(xx,yy) = m["nodes"][d],m["nodes"][v]
                element(layer,"path",d=f"M{x} {y}Q{(x+xx)/2} {(y+yy)/2+(14 if after else 9)} {xx} {yy}",fill="none",stroke=new if after else fine,
                        stroke_width=.6,stroke_dasharray="1 1",data_case=stage,data_link=d+"-"+v)
    for k,v in result["leaks"].items():
        lost = k in result["undetected"]
        if after and v==r["before"]["leaks"][k]:
            continue
        x,y = m["leaks"][k]["at_mm"]
        color = wrong if lost else new if after else fine
        s = 1.8
        element(gaps if lost else layer,"path",d=f"M{x-s} {y-s}L{x+s} {y+s}M{x-s} {y+s}L{x+s} {y-s}",stroke=color,stroke_width=.9,
                data_case=stage,data_leak=k)
        x,y = spots.get(k+"-after" if after else k,[x,y+(11 if after else 6)])
        write(gaps if lost else layer,x,y,k+(f" {show(v['distance_m'])} m" if v["detector"] else ""),color,data_leak=k)
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    duty = [v for v in result["rooms"].values() if v["required"]]
    bad = sum(bool(v["issues"]) for v in duty)
    points = sum(result["rooms"][v["room"]]["required"] for v in m["leaks"].values())
    text = (f"{title}: eksik mahal {bad}/{len(duty)} • algılanmayan kaçak noktası {len(result['undetected'])}/{points}" if tr else
            f"{title}: rooms with faults {bad}/{len(duty)} • leak points not covered {len(result['undetected'])}/{points}")
    left = sorted({i for v in duty for i in v["issues"]}) if after else []
    x,y = m["review_label"]
    write(gaps,x,y+(12 if after else 6)," • ".join([text]+words(left)),wrong if bad else fine,text_anchor="start")


BLANKET_RISKS = {"cooking":("Ocak","Cooking"),"bench":("Tezgâh","Bench"),"bin":("Çöp kovası","Waste bin"),
                 "electrical":("Elektrikli cihaz","Electrical appliance"),"clothing":("Giysi tutuşması","Burning clothes")}
BLANKET_CHECKS = {
    "ready":("kullanılmış veya hasarlı","used or damaged"),"clear":("yangında ulaşılamaz","cut off by the fire"),"standard":("EN 1869 dışında","not to EN 1869"),
    "expired":("değişim tarihi geçti","past its replacement date"),"near":("ısı kaynağına çok yakın","too close to the heat source"),
    "inspected":("kontrolü yapılmamış","not inspected"),"visible":("görünmüyor","not visible"),"sign":("işaret yok","no sign"),
    "height":("yükseklik uygun değil","wrong height"),"walk":("battaniye uzak","blanket too far"),"size":("battaniye küçük","blanket too small"),
    "oil":("yağ miktarı fazla","too much oil"),"route":("odada yol yok","no route in the room"),"no_device":("odada kullanılabilir battaniye yok","no usable blanket in the room")}


def draw_blankets(element,doc,layers,m,r,stage,tr,vb):
    """Draw risk points and the walk to their blanket. Red marks a shortfall."""
    result,after = r[stage],stage!="before"
    if "risks" not in result or after and not r["proposed"]:
        return
    fine,new,wrong,plain = "#006b47","#1f5fa8","#c00000","#4a4a4a"
    layer,gaps = layers["blanket-proposed" if after else "blanket-existing"],layers["blanket-gaps"]
    side,spots = 0 if tr else 1,m.get("label_mm",{})
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Blanket label clipped")
        anchor = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":anchor,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.2f}".rstrip("0").rstrip(".")
        return text.replace(".",",") if tr else text
    def words(found):
        return [BLANKET_CHECKS[v][side] for v in found]
    if not after:
        for k,room in m["rooms"].items():
            element(layer,"polygon",points=" ".join(f"{x},{y}" for x,y in room["outline_mm"]),fill="none",stroke=plain,
                    stroke_width=.5,data_room=k,data_case=stage)
    for k,v in result["risks"].items():
        if after and v==r["before"]["risks"][k]:
            continue
        lost = bool(v["reasons"])
        color,where = wrong if lost else new if after else fine,gaps if lost else layer
        if v["route"]:
            element(where,"path",d="M"+"L".join(f"{m['nodes'][p][0]} {m['nodes'][p][1]}" for p in v["route"]),fill="none",
                    stroke=color,stroke_width=.8,stroke_dasharray="2 1",data_case=stage,data_route=k)
        x,y = m["nodes"][m["risks"][k]["at"]]
        element(where,"path",d=f"M{x} {y-2.6}L{x+2.6} {y+2}H{x-2.6}Z",fill=color,stroke="white",stroke_width=.3,data_case=stage,data_risk=k)
        x,y = spots.get(k+"-after" if after else k,[x,y+(16 if after else 7)])
        rows = [k+" "+BLANKET_RISKS[m["risks"][k]["type"]][side]+(f" → {v['device']} {show(v['distance_m'])} m" if v["device"] else "")]
        for i,t in enumerate(rows+words(v["reasons"])):
            write(where,x,y+4.5*i,t,color,data_risk=k)
    if not after:
        for k in r["other_means"]:
            x,y = m["nodes"][m["risks"][k]["at"]]
            element(layer,"path",d=f"M{x} {y-2.6}L{x+2.6} {y+2}H{x-2.6}Z",fill=plain,stroke="white",stroke_width=.3,data_case=stage,data_risk=k)
            x,y = spots.get(k,[x,y+7])
            write(layer,x,y,k+" "+BLANKET_RISKS[m["risks"][k]["type"]][side]+(" • battaniye uygun değil" if tr else " • blanket not suitable"),plain,data_risk=k)
        for k,found in result["devices"].items():
            bad = words(found)
            x,y = m.get("marker_mm",{}).get(k,m["nodes"][k])
            x,y = spots.get(k,[x,y-8.5-4.5*len(bad)])
            for i,t in enumerate([k]+bad):
                write(layer,x,y+4.5*i,t,wrong if bad else fine,data_device=k)
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    rows = [f"{title}: "+("battaniyesiz risk noktası" if tr else "risk points without a blanket")+f" {len(result['uncovered'])}/{len(result['risks'])}"]
    if result["flags"]:
        rows.append(("kusurlu battaniye " if tr else "blankets with faults ")+str(len(result["flags"])))
    if r["no_extinguisher"]:
        rows.append(("söndürücüsüz nokta " if tr else "points without an extinguisher ")+str(len(r["no_extinguisher"])))
    x,y = m["review_label"]
    write(gaps,x,y+(12 if after else 6)," • ".join(rows),wrong if result["uncovered"] or len(rows)>1 else fine,text_anchor="start")


VEHICLE_CHECKS = {
    "clear":("park veya engel var","parked cars or obstacle"),"gate":("kapı açılamıyor","gate cannot be opened"),"width":("genişlik","width"),
    "height":("serbest yükseklik","clear height"),"load":("taşıma gücü","load capacity"),"grade":("eğim","gradient"),"curve":("düşey kurp","vertical curve"),
    "wall":("duvar kesiyor","blocked by a wall"),"no_route":("araç yolu yok","no vehicle route"),"no_parking":("park yasağı yok","no parking ban"),"turning":("manevra alanı yok","no turning area"),
    "dead_end_width":("çıkmaz yol dar","dead end too narrow"),"reach":("cepheye ulaşılamıyor","facade out of reach"),"ladder":("merdivenli araç konumu yok","no ladder position"),
    "short":("8 m'den kısa","shorter than 8 m"),"marked":("kırmızı işaret yok","no red mark"),"bend":("dönemeç dar","bend too tight")}


def draw_vehicles(element,doc,layers,m,r,stage,tr,vb):
    """Draw roads, walls, reach along the facade and dead ends. Red marks a shortfall."""
    result,after,old = r[stage],stage!="before",r["before"]
    if "buildings" not in result or after and not (r["proposed"] or r["new_turnings"]):
        return
    fine,new,wrong,plain = "#006b47","#1f5fa8","#c00000","#4a4a4a"
    layer,gaps = layers["vehicle-proposed" if after else "vehicle-existing"],layers["vehicle-gaps"]
    side,spots,mm = 0 if tr else 1,m.get("label_mm",{}),1000/m["scale_denominator"]
    def write(where,x,y,text,color,**attrs):
        require(4<=y<=vb[3]-1 and 0<=x<=vb[2],"Vehicle label clipped")
        anchor = "start" if x<vb[2]*.12 else "end" if x>vb[2]*.88 else "middle"
        label = element(where,"text",x=x,y=y,font_size=3.5,font_weight="bold",fill=color,data_case=stage,
                        stroke="white",stroke_width=.8,paint_order="stroke",**{"text_anchor":anchor,**attrs})
        label.appendChild(doc.createTextNode(text))
    def show(n):
        text = f"{n:.1f}".rstrip("0").rstrip(".")
        return text.replace(".",",") if tr else text
    def words(found):
        return [VEHICLE_CHECKS[v][side] for v in found]
    def line(where,points,color,wide,**attrs):
        element(where,"polyline",points=" ".join(f"{x},{y}" for x,y in points),fill="none",stroke=color,stroke_width=wide,data_case=stage,**attrs)
    for k,bad in result["roads"].items():
        d = m["roads"][k]
        if after and k not in r["new_roads"]:
            continue
        color = wrong if bad else new if after else fine
        ends = [m["nodes"][v] for v in d["nodes"]]
        line(layer,ends,color,round(d["width_m"]*mm,3),stroke_opacity=.22,data_road=k)
        line(layer,ends,color,.5,stroke_dasharray="4 1.5")
        x,y = spots.get(k,[(ends[0][i]+ends[1][i])/2+(0 if i==0 else d["width_m"]*mm/2+4.5) for i in (0,1)])
        for i,t in enumerate([f"{k} {show(d['width_m'])} m"]+words(bad)):
            write(layer,x,y+4.5*i,t,color,data_road=k)
    if not after:
        for k,b in m["buildings"].items():
            element(layer,"polygon",points=" ".join(f"{x},{y}" for x,y in b["outline_mm"]),fill="#6b6b6b",fill_opacity=.12,stroke="#6b6b6b",
                    stroke_width=.6,data_building=k,data_case=stage)
        for k,bad in result["barriers"].items():
            d = m["barriers"][k]
            color = wrong if bad else fine if d["weak"] else plain
            line(layer,d["line_mm"],color,1.2,data_barrier=k)
            x,y = spots.get(k,[d["line_mm"][0][0],d["line_mm"][0][1]-3])
            write(layer,x,y,k+" "+(("zayıf duvar" if tr else "weak wall") if d["weak"] else ("duvar" if tr else "wall"))+
                  "".join(" • "+t for t in words(bad)),color,data_barrier=k)
        for k in m["entries"]:
            x,y = m["nodes"][k]
            element(layer,"circle",cx=x,cy=y,r=2,fill="white",stroke=fine,stroke_width=1,data_case=stage,data_entry=k)
            x,y = spots.get(k,[x,y-5])
            write(layer,x,y,k+(" giriş" if tr else " entry"),fine)
    for k in r["new_turnings"] if after else [k for k,d in m.get("turnings",{}).items() if not d.get("proposed")]:
        x,y = spots.get("turning-"+k,[m["nodes"][k][0],m["nodes"][k][1]+(17 if after else 12)])
        write(layer,x,y,k+(" manevra alanı " if tr else " turning area ")+{"circle":"O"}.get(m["turnings"][k]["shape"],m["turnings"][k]["shape"]),new if after else fine)
    for k,b in result["buildings"].items():
        xs,ys = zip(*m["buildings"][k]["outline_mm"])
        color = wrong if b["issues"] else new if after else fine
        for x,y in b["uncovered_mm"]:
            element(gaps,"circle",cx=x,cy=y,r=1.1,fill=wrong if "reach" in b["issues"] else "#b34400",data_case=stage,data_facade=k)
        far = b["farthest"]
        rows = [k+(" sınır " if tr else " limit ")+show(b["limit_m"])+" m"]
        if far:
            line(gaps if b["uncovered_m"] else layer,far["route_mm"],wrong if b["uncovered_m"] else color,.6,stroke_dasharray="1.5 1",data_hose=k)
            rows = [f"{k} {far['position']} → {show(far['distance_m'])} {'>' if far['distance_m']>b['limit_m'] else '≤'} {show(b['limit_m'])} m"]
        x,y = spots.get(k+"-after" if after else k,[(min(xs)+max(xs))/2,(min(ys)+max(ys))/2+(9 if after else -4.5)])
        for i,t in enumerate(rows+words(b["issues"])):
            write(gaps if b["issues"] else layer,x,y+4.5*i,t,color,data_building=k)
    for d in result["dead_ends"]:
        if not d["issues"] or after and d in old["dead_ends"]:
            continue
        x,y = spots.get("end-"+d["end"],[m["nodes"][d["end"]][0],m["nodes"][d["end"]][1]+(21 if after else 16)])
        write(gaps,x,y,("çıkmaz " if tr else "dead end ")+show(d["length_m"])+" m • "+" • ".join(words(d["issues"])),wrong,data_end=d["end"])
    for k,bad in result["positions"].items():
        if after and k not in r["proposed"]:
            continue
        x,y = m.get("marker_mm",{}).get(k,m["nodes"][k])
        x,y = spots.get(k,[x,y-8.5-4.5*len(bad)])
        if not after:
            for i,t in enumerate([k]+words(bad)):
                write(layer,x,y+4.5*i,t,wrong if bad else fine,data_position=k)
    lost = sum(b["uncovered_m"] for b in result["buildings"].values())
    title = ("Öneriyle" if after else "Mevcut") if tr else ("With proposal" if after else "Existing")
    rows = [f"{title}: "+("ulaşılamayan cephe" if tr else "facade out of reach")+f" {show(lost)} m"]
    for n,one in ((sum(map(bool,result["roads"].values())),("kusurlu yol","roads with faults")),(sum(bool(d["issues"]) for d in result["dead_ends"]),("uygunsuz çıkmaz yol","unsuitable dead ends")),
                  (sum(map(bool,result["barriers"].values())),("kusurlu zayıf duvar","weak walls with faults")),(sum(map(bool,result["positions"].values())),("kusurlu konum","positions with faults"))):
        if n:
            rows.append(f"{one[side]} {n}")
    bad = len(rows)>1 or any(b["issues"] for b in result["buildings"].values())
    x,y = m["review_label"]
    write(gaps,x,y+(12 if after else 6)," • ".join(rows),wrong if bad else fine,text_anchor="start")


EQUIPMENT_ICONS = {"travel":"TX.svg","width":"TX.svg","stairs":"ST.svg","compartment":"FD.svg","smokecontrol":"SC.svg","assembly":"E007.svg","access":"REF.svg","aed":"AED.svg","aid":"AID.svg","cutoff":"CUT.svg","gas":"GD.svg","blanket":"BL.svg","vehicle":"FV.svg","vacie":"VACIE.svg","speaker":"VAS.svg","panel":"FACP.svg","tank":"FWT.svg","pump":"FP.svg","outlet":"FHO.svg","fdc":"FDC.svg","hydrant":"HYD.svg","sprinkler":"SPK.svg","siren":"FS.svg","strobe":"VAD.svg","smoke":"SD.svg","heat":"HD.svg","exit":"E001.svg","light":"EL.svg","mcp":"F005.svg","ext":"F001.svg","cab":"F002.svg"}


def render(base,m,r,review,kind="mcp",warning=True):
    prefix = kind + "-"
    layer_ids = tuple(prefix+suffix for suffix in ("existing","proposed","gaps"))
    icon_file = EQUIPMENT_ICONS[kind]
    doc = minidom.parseString(base)
    root = doc.documentElement
    root.setAttribute("xmlns:inkscape",INK)
    def element(parent,tag,**attrs):
        node = doc.createElementNS("http://www.w3.org/2000/svg",tag)
        for k,v in attrs.items():
            node.setAttribute(k.replace("_","-"),str(v))
        parent.appendChild(node)
        return node
    indexed = {e.getAttribute("id"):e for e in doc.getElementsByTagName("*") if e.hasAttribute("id")}
    require(all(k in indexed for k in ("draft","ai-notice")), "Keep the draft and notice groups")
    require("review-warning" not in indexed or (review and not warning),"Use a clean base without review marks")
    require("guides" not in indexed, "Complete the dimensioned base first")
    vb = list(map(float,root.getAttribute("viewBox").replace(","," ").split()))
    require(len(vb)==4 and vb[:2]==[0,0] and all(root.getAttribute(k).endswith("mm")
            and float(root.getAttribute(k)[:-2])==n for k,n in zip(("width","height"),vb[2:])),
            "Use origin 0 0 and one viewBox unit per mm")
    tr = m.get("lang")=="tr"
    for k in [p+"-"+suffix for p in EQUIPMENT_ICONS
              for suffix in ("existing","proposed","gaps")]:
        if k not in layer_ids and (k not in indexed or indexed[k].hasAttribute("data-equipment") or indexed[k].getElementsByTagName("*")):
            if not review and k.endswith(("-proposed","-gaps")) and k in indexed:
                raise ValueError("Proposal layer in draft base")
            continue
        if k in indexed:
            old=indexed[k]
            require(old.parentNode is root and not old.getElementsByTagName("*"),
                    "Use a clean base without previous equipment artwork")
            root.removeChild(old)
    layers={}
    names = (["Mevcut butonlar","Önerilen butonlar","Açık kalan yollar"] if tr else
             ["Existing call points","Proposed call points","Uncovered segments"])
    if kind=="ext":
        names = (["Mevcut tüpler","Önerilen tüpler","Tüp erişim açıkları"] if tr else
                 ["Existing extinguishers","Proposed extinguishers","Extinguisher gaps"])
    if kind=="cab":
        names = (["Mevcut dolaplar","Önerilen dolaplar","Hortum erişim açıkları"] if tr else
                 ["Existing cabinets","Proposed cabinets","Hose reach gaps"])
    if kind=="exit":
        names = (["Mevcut yönlendirme levhaları","Önerilen yönlendirme levhaları","Görüş kontrolleri"] if tr else
                 ["Existing exit signs","Proposed exit signs","Sightline checks"])
    if kind=="light":
        names = (["Mevcut acil aydınlatma","Önerilen acil aydınlatma","Aydınlık kontrolleri"] if tr else
                 ["Existing emergency lighting","Proposed emergency lighting","Illuminance checks"])
    if kind=="smoke":
        names = (["Mevcut duman dedektörleri","Önerilen duman dedektörleri","Duman kapsama kontrolü"] if tr else
                 ["Existing smoke detectors","Proposed smoke detectors","Smoke coverage review"])
    if kind=="sprinkler":
        names = (["Mevcut sprinkler başlıkları","Önerilen sprinkler başlıkları","Sprinkler yerleşim kontrolü"] if tr else
                 ["Existing sprinkler heads","Proposed sprinkler heads","Sprinkler grid review"])
    if kind=="panel":
        names = (["Mevcut yangın alarm panelleri","Önerilen yangın alarm panelleri","Panel izleme ve yerleşim kontrolleri"] if tr else
                 ["Existing fire alarm panels","Proposed fire alarm panels","Panel monitoring and site checks"])
    if kind=="travel":
        names = (["Mevcut çıkışlar ve kaçış güzergâhları","Önerilen çıkışlar ve güzergâhlar","Kaçış mesafesi ve çıkmaz koridor aşımları"] if tr else
                 ["Existing exits and escape routes","Proposed exits and routes","Travel distance and dead-end exceedances"])
    if kind=="width":
        names = (["Mevcut çıkış genişlikleri","Önerilen çıkışların genişlikleri","Çıkış sayısı ve genişlik eksikleri"] if tr else
                 ["Existing exit widths","Proposed exit widths","Exit count and width shortfalls"])
    if kind=="stairs":
        names = (["Mevcut kaçış merdivenleri","Önerilen kaçış merdivenleri","Merdiven kapasitesi ve özellik eksikleri"] if tr else
                 ["Existing escape stairs","Proposed escape stairs","Stair capacity and geometry shortfalls"])
    if kind=="compartment":
        names = (["Mevcut kompartımanlar ve yangın kapıları","Önerilen yangın duvarları ve kapıları","Kompartıman eksikleri"] if tr else
                 ["Existing compartments and fire doors","Proposed fire walls and doors","Compartment shortfalls"])
    if kind=="smokecontrol":
        names = (["Mevcut duman tahliyesi ve basınçlandırma","Önerilen duman tahliyesi ve basınçlandırma","Duman kontrolü eksikleri"] if tr else
                 ["Existing smoke exhaust and pressurisation","Proposed smoke exhaust and pressurisation","Smoke control shortfalls"])
    if kind=="assembly":
        names = (["Mevcut toplanma alanları ve yolları","Önerilen toplanma alanları ve yolları","Toplanma alanı eksikleri"] if tr else
                 ["Existing assembly areas and routes","Proposed assembly areas and routes","Assembly area shortfalls"])
    if kind=="access":
        names = (["Mevcut engelsiz güzergâhlar ve bekleme noktaları","Önerilen bekleme noktaları ve güzergâhlar","Engelli erişimi eksikleri"] if tr else
                 ["Existing step-free routes and refuges","Proposed refuges and routes","Access shortfalls"])
    if kind=="aed":
        names = (["Mevcut OED cihazları","Önerilen OED cihazları","OED erişim ve sayı eksikleri"] if tr else
                 ["Existing AEDs","Proposed AEDs","AED reach and count shortfalls"])
    if kind=="aid":
        names = (["Mevcut ilk yardım noktaları","Önerilen ilk yardım noktaları","İlk yardım erişimi eksikleri"] if tr else
                 ["Existing first aid points","Proposed first aid points","First aid reach shortfalls"])
    if kind=="cutoff":
        names = (["Mevcut enerji ve gaz kesme noktaları","Önerilen kesme noktaları","Kesilemeyen kaynaklar"] if tr else
                 ["Existing power and gas cut-offs","Proposed cut-offs","Supplies that stay live"])
    if kind=="gas":
        names = (["Mevcut gaz dedektörleri ve otomatik vanalar","Önerilen gaz dedektörleri ve vanalar","Gaz algılama ve kesme eksikleri"] if tr else
                 ["Existing gas detectors and automatic valves","Proposed gas detectors and valves","Gas detection and shut-off shortfalls"])
    if kind=="blanket":
        names = (["Mevcut yangın battaniyeleri","Önerilen yangın battaniyeleri","Yangın battaniyesi eksikleri"] if tr else
                 ["Existing fire blankets","Proposed fire blankets","Fire blanket shortfalls"])
    if kind=="vehicle":
        names = (["Mevcut itfaiye yolları ve konumları","Önerilen itfaiye yolları ve konumları","İtfaiye erişimi eksikleri"] if tr else
                 ["Existing fire vehicle roads and positions","Proposed fire vehicle roads and positions","Fire vehicle access shortfalls"])
    if kind=="vacie":
        names = (["Mevcut acil anons santralleri","Önerilen acil anons santralleri","Anons yönlendirmesi ve kapasite kontrolleri"] if tr else
                 ["Existing voice alarm controllers","Proposed voice alarm controllers","Voice alarm routing and capacity"])
    if kind=="speaker":
        names = (["Mevcut acil anons hoparlörleri","Önerilen acil anons hoparlörleri","Duyulabilirlik ve konuşma anlaşılırlığı"] if tr else
                 ["Existing voice alarm speakers","Proposed voice alarm speakers","Audibility and speech intelligibility"])
    if kind=="tank":
        names = (["Mevcut yangın su depoları","Önerilen yangın su depoları","Yangın suyu rezervi ve yerleşim kontrolleri"] if tr else
                 ["Existing fire water tanks","Proposed fire water tanks","Fire water reserve and site checks"])
    if kind=="pump":
        names = (["Mevcut yangın pompaları","Önerilen yangın pompaları","Pompa kapasitesi ve yerleşim kontrolleri"] if tr else
                 ["Existing fire pumps","Proposed fire pumps","Fire pump capacity and site checks"])
    if kind=="outlet":
        names = (["Mevcut itfaiye su alma ağızları","Önerilen itfaiye su alma ağızları","Su alma ağzı erişimi ve kontrolleri"] if tr else
                 ["Existing standpipe outlets","Proposed standpipe outlets","Standpipe outlet reach and checks"])
    if kind=="fdc":
        names = (["Mevcut itfaiye su verme bağlantıları","Önerilen itfaiye su verme bağlantıları","Bağlantı erişimi ve sistem kontrolü"] if tr else
                 ["Existing fire department connections","Proposed fire department connections","Inlet access and system checks"])
    if kind=="hydrant":
        names = (["Mevcut yangın hidrantları","Önerilen yangın hidrantları","Hidrant erişimi ve aralıkları"] if tr else
                 ["Existing fire hydrants","Proposed fire hydrants","Hydrant reach and spacing"])
    if kind=="siren":
        names = (["Mevcut yangın sirenleri","Önerilen yangın sirenleri","Duyulabilirlik kontrolü"] if tr else
                 ["Existing fire sounders","Proposed fire sounders","Audibility checks"])
    if kind=="strobe":
        names = (["Mevcut yangın flaşörleri","Önerilen yangın flaşörleri","Görsel uyarı kontrolü"] if tr else
                 ["Existing alarm strobes","Proposed alarm strobes","Visual warning checks"])
    if kind=="heat":
        names = (["Mevcut ısı dedektörleri","Önerilen ısı dedektörleri","Isı kapsama kontrolü"] if tr else
                 ["Existing heat detectors","Proposed heat detectors","Heat coverage review"])
    for k,label in sorted(zip(layer_ids,names), key=lambda pair: pair[0] != layer_ids[2]):
        if not review and k!=layer_ids[0]:
            continue
        layer=element(root,"g",id=k,data_equipment=kind)
        layer.setAttribute("inkscape:groupmode","layer")
        layer.setAttribute("inkscape:label",label)
        layers[k]=layer
    if review:
        gaps=layers[layer_ids[2]]
        for stage,color,stroke in (("before","#7548ad",2),("after_if_installed","#b34400",1)):
            if kind=="travel":
                color="#c00000"
                draw_routes(element,doc,layers,m,r,stage,tr,vb)
            if kind=="width":
                color="#c00000"
                draw_widths(element,doc,layers,m,r,stage,tr,vb)
            if kind=="stairs":
                color="#c00000"
                draw_stairs(element,doc,layers,m,r,stage,tr,vb)
            if kind=="compartment":
                color="#b34400" if r.get("advisory") else "#c00000"
                draw_compartments(element,doc,layers,m,r,stage,tr,vb)
            if kind=="smokecontrol":
                color="#c00000"
                draw_smoke_control(element,doc,layers,m,r,stage,tr,vb)
            if kind=="assembly":
                color="#c00000"
                draw_assembly(element,doc,layers,m,r,stage,tr,vb)
            if kind=="access":
                color="#c00000"
                draw_access(element,doc,layers,m,r,stage,tr,vb)
            if kind in ("aed","aid"):
                color="#c00000"
                draw_first_aid(element,doc,layers,m,r,stage,tr,vb)
            if kind=="cutoff":
                color="#c00000"
                draw_cutoffs(element,doc,layers,m,r,stage,tr,vb)
            if kind=="gas":
                color="#c00000"
                draw_gas(element,doc,layers,m,r,stage,tr,vb)
            if kind=="blanket":
                color="#c00000"
                draw_blankets(element,doc,layers,m,r,stage,tr,vb)
            if kind=="vehicle":
                color="#c00000"
                draw_vehicles(element,doc,layers,m,r,stage,tr,vb)
            for cell in r[stage].get("unresolved", []):
                x,y,w,h=cell["box_mm"]
                require(x>=0 and y>=0 and x+w<=vb[2]+1e-6 and y+h<=vb[3]+1e-6,
                        "Coverage box outside sheet")
                rect=element(gaps,"rect",x=x,y=y,width=w,height=h,fill=color,fill_opacity=.13,
                             stroke=color,stroke_width=.25,data_case=stage,
                             stroke_dasharray="1 1" if stage=="before" else "none")
                element(rect,"title").appendChild(doc.createTextNode(cell["zone"]+" / "+cell["reason"]))
            for point in r[stage].get("flags", []):
                x,y=m["nodes"][point]
                require(7<=x<=vb[2]-7 and 7<=y<=vb[3]-7,"Review point clipped")
                ring=element(gaps,"circle",cx=x,cy=y,r=7 if stage=="before" else 6,
                             stroke=color,stroke_width=.7,fill="none",data_case=stage,
                             stroke_dasharray="2 1" if stage=="before" else "none")
                element(ring,"title").appendChild(doc.createTextNode(point))
            for segment in r[stage].get("spacing_segments",[]):
                a,b=segment
                x,y=m["nodes"][a]
                xx,yy=m["nodes"][b]
                element(gaps,"line",x1=x,y1=y,x2=xx,y2=yy,stroke=color,stroke_width=stroke+2,
                        stroke_opacity=.35,data_case=stage,data_check="spacing")
            for gap in r[stage]["gaps"]:
                a,b=gap["link"]
                length=next(v for u,w,v in m["links"] if (u,w)==(a,b))
                def at(t):
                    return [x+(y-x)*t/length for x,y in zip(m["nodes"][a],m["nodes"][b])]
                x,y=at(gap["from_m"])
                xx,yy=at(gap["to_m"])
                element(gaps,"line",x1=x,y1=y,x2=xx,y2=yy,stroke=color,stroke_width=stroke,
                        stroke_dasharray="2 1",data_case=stage)
    if review and warning:
        # Label the review sheet in its reserved space.
        x,y=m["review_label"]
        require(0<num(x)<vb[2] and 0<num(y)<vb[3],"Invalid review label position")
        text=element(root,"text",id="review-warning",x=x,y=y,font_size=4,font_weight="bold",fill="#792400")
        text.appendChild(doc.createTextNode("TEKNİK ÖNERİ • ASILMAZ" if tr else "DESIGN REVIEW • DO NOT POST"))
    icon = minidom.parse(str(ICON.with_name(icon_file))).documentElement
    for i,keys in enumerate([r["confirmed"],r["proposed"]] if review else [r["confirmed"]]):
        for k in keys:
            tx,ty=m["nodes"][k]
            x,y=m.get("marker_mm",{}).get(k,[tx,ty])
            num(x)
            num(y)
            if (tx,ty)!=(x,y):
                element(layers[layer_ids[i]],"line",x1=tx,y1=ty,x2=x,y2=y,
                        stroke="#323232",stroke_width=.35)
            require(6<=x<=vb[2]-6 and 6<=y<=vb[3]-6,"Marker clipped")
            g=element(layers[layer_ids[i]],"g",id=prefix+str(i)+"-"+k,
                      transform=f"translate({x} {y})")
            if kind=="panel" and m.get("panels",{}).get(k,{}).get("role") in ("main","secondary","repeater"):
                role=m["panels"][k]["role"]
                g.setAttribute("data-role",role)
                label={"main":"Ana panel","repeater":"Tekrarlayıcı panel","secondary":"Tali panel"} if tr else {"main":"Main panel","repeater":"Repeater","secondary":"Secondary panel"}
                element(g,"title").appendChild(doc.createTextNode(k+" / "+label[role]))
            side=0
            if kind=="exit" and m["devices"][k]["direction"]!="none":
                side=-1 if "left" in m["devices"][k]["direction"] else 1
                require(0<=x+14*side<=vb[2], "Arrow clipped")
            if i:
                element(g,"rect",x=-14 if side==-1 else -5.5,y=-5.5,
                        width=19.5 if side else 11,height=11,fill="white",
                        stroke="#924600",stroke_width=.65,stroke_dasharray="1.5 1")
            if kind=="cab" and k not in m["reels"]:
                element(g,"rect",x=-5,y=-4,width=10,height=8,fill="white",stroke="#962019",stroke_width=.5)
                label=element(g,"text",x=0,y=1.4,font_size=3.8,text_anchor="middle",fill="#962019")
                label.appendChild(doc.createTextNode("YD" if tr else "FHC"))
            if kind=="exit":
                code=m["devices"][k]["symbol"]
                require(code in ("E001","E002"), "Confirm exit pictogram")
                icon=minidom.parse(str(ICON.with_name(code+".svg"))).documentElement
                element(g,"title").appendChild(doc.createTextNode(k+" / "+m["devices"][k]["direction"]))
            if kind=="gas":
                valve=m.get("devices",{}).get(k,{}).get("type")=="valve"
                icon=minidom.parse(str(ICON.with_name("GV.svg" if valve else "GD.svg"))).documentElement
            sign=doc.importNode(icon,True)
            for meta in list(sign.getElementsByTagName("sodipodi:namedview")):
                sign.removeChild(meta)
            for child in [sign,*sign.getElementsByTagName("*")]:
                for prop in ("inkscape:groupmode","inkscape:label"):
                    if child.hasAttribute(prop):
                        child.removeAttribute(prop)
                if child.hasAttribute("id"):
                    child.removeAttribute("id")
            for attr,value in dict(x="-4",y="-4",width="8",height="8").items():
                sign.setAttribute(attr,value)
            if kind!="cab" or k in m["reels"]:
                g.appendChild(sign)
            if kind=="exit":
                direction=m["devices"][k]["direction"]
                if direction!="none":
                    angle={"right":0,"down-right":45,"down":90,"down-left":135,
                           "left":180,"up-left":225,"up":270,"up-right":315}[direction]
                    element(g,"rect",x=9.0*side-3.8,y=-3.8,width=7.6,height=7.6,fill="#006b47")
                    element(g,"path",d="M-2.8 -0.6H0V-2.3L2.8 0 0 2.3V0.6H-2.8Z",
                            fill="white", transform=f"translate({9.0*side} 0) rotate({angle})")
            if i:
                require(y+11<=vb[3], "Proposal label clipped")
                tag=element(g,"text",x=0,y=10,font_size=4,text_anchor="middle",
                            font_weight="bold",fill="#792400",stroke="white",stroke_width=1,
                            paint_order="stroke")
                tag.appendChild(doc.createTextNode(("ÖNERİ " if tr else "PROPOSED ")+k))
    return doc.toxml(encoding="utf-8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("model",type=Path)
    p.add_argument("base",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    m=json.loads(args.model.read_text(encoding="utf-8-sig"))
    report=analyse(m)
    base=args.base.read_bytes()
    review=render(base,m,report,True)
    draft=render(base,m,dict(report,confirmed=report["credited"]),False)
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"review.svg").write_bytes(review)
    (args.out/"existing-draft.svg").write_bytes(draft)
    (args.out/"coverage.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),
                                          encoding="utf-8")


if __name__=="__main__":
    main()

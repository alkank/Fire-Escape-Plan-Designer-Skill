"""Conservative geometric screening for verified point detector design inputs."""
from decimal import Decimal as D
import re

from call_points import num, require


def point(pair):
    require(isinstance(pair,list) and len(pair)==2, "Expected x,y in sheet mm")
    return tuple(map(num,pair))


def screen_detectors(m):
    for field in ("floor","drawing","dimensions","rule","country"):
        require(isinstance(m.get(field),str) and m[field].strip(), "Missing "+field)
    require(m["kind"] in ("smoke","heat") and re.fullmatch("[A-Z]{2}",m["country"]),
            "Check detector type and jurisdiction")
    existing=m["confirmed"]
    credited=m["credited"]
    eligible=m["eligible"]
    require(all(isinstance(ids,list) for ids in (existing,credited,eligible)), "Expected ID lists")
    ids=existing+eligible
    require(len(ids)==len(set(ids)) and len(credited)==len(set(credited)) and
            set(credited)<=set(existing), "Duplicate or unconfirmed device")
    require(all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids), "Invalid device ID")
    xy={k:point(m["nodes"][k]) for k in ids}
    require(len(set(xy.values()))==len(ids), "Coincident devices in the same model")
    report=dict(kind=m["kind"],floor=m["floor"],source=m["drawing"],rule=m["rule"],
                dimensions=m["dimensions"],confirmed=existing,credited=credited,
                excluded=sorted(set(existing)-set(credited)),proposed=[])
    if m["mode"]=="inventory":
        require(not eligible,"Inventory only. Do not supply proposals.")
        return dict(report,status="PENDING_DESIGN_INPUTS",
                    before=dict(gaps=[],coverage=None),after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("ceiling_verified") is True,"Verify detector and mounting constraints")
    scale=num(m["scale_denominator"])/1000
    require(scale>0 and isinstance(m["zones"],dict) and m["zones"],"Check scale and zones")
    require(set(m["device_zone"])==set(ids) and
            set(m["device_zone"].values())<=set(m["zones"]),"Assign each site to one known zone")
    sections=[]
    before=dict(gaps=[],unresolved=[],unresolved_m2=0)
    after=dict(gaps=[],unresolved=[],unresolved_m2=0)
    results={}
    for zone,z in m["zones"].items():
        require(zone.strip() and z.get("unobstructed") is True and
                all(isinstance(z.get(k),str) and z[k].strip()
                    for k in ("model","basis","suitability")), "Unverified ceiling section")
        require(z["type"]==m["kind"], "Detector type mismatch")
        require(0<num(z["height_m"])<=num(z["max_height_m"]), "Check permitted mounting height")
        x,y,w,h=map(num,z["box_mm"])
        require(min(x,y)>=0 and min(w,h)>0, "Invalid ceiling box")
        for a,b,c,d in sections:
            require(x>=a+c or a>=x+w or y>=b+d or b>=y+h,
                    "Overlapping ceiling zones. Split levels into separate runs.")
        sections.append((x,y,w,h))
        radius=num(z["radius_m"])
        area=num(z["max_area_m2"])
        require(radius>0 and area>0,"Verify radius and allowed area per device")
        nx,ny=z["grid"]
        require(type(nx) is int and type(ny) is int and min(nx,ny)>0 and nx*ny<=10000,
                "Provide positive grid counts up to 10000 cells per run")
        dx,dy=w/nx,h/ny
        total=w*h*scale*scale
        capacity=int(area*nx*ny//total)
        require(capacity>0, "Use smaller cells")
        boxes=[(x+i*dx,y+j*dy,dx,dy) for i in range(nx) for j in range(ny)]
        members=[k for k in ids if m["device_zone"][k]==zone]
        order={}
        for k in members:
            px,py=xy[k]
            require(x<=px<=x+w and y<=py<=y+h,"Device outside its ceiling section")
            if k not in credited and k not in eligible:
                continue
            distances=[]
            for i,(a,b,c,d) in enumerate(boxes):
                far_x=max(abs(px-a),abs(px-a-c))
                far_y=max(abs(py-b),abs(py-b-d))
                if (far_x**2+far_y**2)*scale**2<=radius**2:
                    distances.append((far_x**2+far_y**2,i))
            order[k]=[i for _,i in sorted(distances)]
        free=set(range(len(boxes)))
        assignment={}
        def assign(k):
            cells=[i for i in order[k] if i in free][:capacity]
            assignment[k]=cells
            free.difference_update(cells)

        def record(stage):
            for i in sorted(free):
                stage["unresolved"].append(dict(zone=zone,box_mm=list(map(float,boxes[i])),
                                                  reason="not_fully_assigned"))
            remaining=float(total*len(free)/(nx*ny))
            stage["unresolved_m2"]+=remaining
            return remaining

        for k in sorted(set(credited)&set(members),key=lambda key:(len(order[key]),key)):
            assign(k)
        first=record(before)
        choices=set(eligible)&set(members)
        selected=[]
        while choices and free:
            gain,k=min((-min(capacity,sum(i in free for i in order[k])),k) for k in choices)
            if gain==0:
                break
            assign(k)
            choices.remove(k)
            selected.append(k)
        report["proposed"].extend(selected)
        last=record(after)
        results[zone]=dict(inputs=z,area_m2=float(total),before_unresolved_m2=first,
                           minimum_by_area=int((total/area).to_integral_value(rounding="ROUND_CEILING")),
                           after_unresolved_m2=last,proposed=selected,
                           assigned_m2={k:float(total*len(v)/(nx*ny)) for k,v in assignment.items()})
    return dict(report,status="GEOMETRY_SCREEN_ONLY",zones=results, before=before,
                after_if_installed=after,scale_denominator=m["scale_denominator"])

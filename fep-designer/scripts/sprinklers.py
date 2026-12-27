"""Compare installed heads against a vetted, centred rectangular sprinkler layout."""
import re
from call_points import num, require


def screen_sprinklers(m):
    for key in ("country","dimensions","drawing","floor","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used=m["confirmed"],m["credited"]
    require(m["kind"]=="sprinkler" and not m.get("eligible"),"Use sprinkler grid sites only")
    require(isinstance(existing,list) and isinstance(used,list) and
            all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in existing) and
            len(set(existing))==len(existing) and len(set(used))==len(used)
            and set(used)<=set(existing),"Check installed head IDs")
    coords={}
    for k in existing:
        x,y=m["nodes"][k]
        coords[k]=(num(x),num(y))
    require(len(set(coords.values()))==len(existing),"Duplicate head position")
    result=dict(kind=m["kind"],source=m["drawing"],floor=m["floor"],rule=m["rule"],
                dimensions=m["dimensions"],confirmed=existing,credited=used,
                excluded=sorted(set(existing)-set(used)),proposed=[],proposal_mm={},
                hydraulic_verification="REQUIRED")
    if m["mode"]=="inventory":
        return dict(result,status="PENDING_DESIGN_INPUTS",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("ceiling_verified") is True,"Verify ceiling and every grid site")
    scale=num(m["scale_denominator"])/1000
    zones=m["zones"]
    require(scale>0 and isinstance(zones,dict) and zones,"Check scale and zones")
    require(set(m["device_zone"])==set(existing) and
            set(m["device_zone"].values())<=set(zones),"Assign each head to a known zone")
    before=dict(gaps=[],unresolved=[],unresolved_m2=0)
    after=dict(gaps=[],unresolved=[],unresolved_m2=0)
    sections=[]
    details={}
    for name,z in zones.items():
        require(re.fullmatch("[A-Za-z0-9_-]+",name) and z.get("unobstructed") is True and
                all(isinstance(z.get(key),str) and z[key].strip() for key in
                    ("basis","hazard","model","orientation")),"Check hazard, product and ceiling")
        x,y,w,h=map(num,z["box_mm"])
        require(min(x,y)>=0 and min(w,h)>0,"Check section dimensions")
        for a,b,c,d in sections:
            require(x>=a+c or a>=x+w or y>=b+d or y+h<=b,"Overlapping sections")
        sections.append((x,y,w,h))
        nx,ny=z["grid"]
        require(type(nx) is int and type(ny) is int and min(nx,ny)>0 and nx*ny<=10000,
                "Check grid counts")
        dx,dy=w/nx,h/ny
        sx,sy=dx*scale,dy*scale
        area=sx*sy
        low,high=num(z["min_spacing_m"]),num(z["max_spacing_m"])
        wall_min,wall_max=num(z["min_wall_m"]),num(z["max_wall_m"])
        require(0<low<=high and 0<=wall_min<=wall_max and wall_max>0 and
                num(z["max_area_m2"])>0,"Check approved limits")
        issues=[]
        if any(n>1 and not low<=s<=high for n,s in ((nx,sx),(ny,sy))):
            issues.append("spacing")
        if any(not wall_min<=s/2<=wall_max for s in (sx,sy)):
            issues.append("wall_distance")
        if area>num(z["max_area_m2"]):
            issues.append("area")
        # Round only to reconcile decimal representation of repeating grid centres.
        def key(a,b):
            return round(a,6),round(b,6)
        cells={key(x+(i*2+1)*dx/2,y+(j*2+1)*dy/2):(i,j)
               for j in range(ny) for i in range(nx)}
        require(len(cells)==nx*ny,"Grid too fine")
        installed={}
        off_grid=[]
        for k,(a,b) in coords.items():
            if m["device_zone"][k]!=name:
                continue
            require(x<=a<=x+w and y<=b<=y+h,"Head outside section")
            pos=key(a,b)
            require(pos not in installed,"Coincident heads")
            installed[pos]=k
            if pos not in cells:
                off_grid.append(k)
        if off_grid:
            issues.append("off_grid")
        selected=[]
        for pos,(i,j) in cells.items():
            head=installed.get(pos)
            if not issues and head in used:
                continue
            reason=",".join(issues) if issues else ("unavailable" if head else "missing")
            cell=dict(zone=name,reason=reason,box_mm=list(map(float,(x+i*dx,y+j*dy,dx,dy))))
            before["unresolved"].append(cell)
            if issues or head:
                after["unresolved"].append(cell)
                continue
            ident=f"SPK_{name}_{i+1}_{j+1}"
            require(ident not in m["nodes"],"Reserved proposal ID in source")
            selected.append(ident)
            result["proposal_mm"][ident]=list(map(float,pos))
        result["proposed"].extend(selected)
        details[name]=dict(inputs=z,grid_count=nx*ny,cell_area_m2=float(area),
                           pitch_m=[float(sx),float(sy)],issues=issues,off_grid=off_grid,
                           proposed=selected)
    for stage in (before,after):
        stage["unresolved_m2"]=sum(details[c["zone"]]["cell_area_m2"] for c in stage["unresolved"])
    return dict(result,status="GRID_REVIEW_ONLY",zones=details,scale_denominator=m["scale_denominator"],
                before=before,after_if_installed=after)

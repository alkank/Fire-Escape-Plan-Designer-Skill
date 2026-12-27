"""Screen documented fire pump sets at one verified common operating head."""
import re
from call_points import is_2026, num, require


def screen_pumps(m):
    require(m["kind"]=="pump","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid pump ID")
    coords=set()
    for k in ids:
        x,y=m["nodes"][k]
        coords.add((num(x),num(y)))
    require(len(coords)==len(ids),"Duplicate pump position")
    report=dict(kind="pump",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,proposed=[],hydraulic_verification="REQUIRED")
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_DESIGN_INPUTS",credited=used,
                    excluded=sorted(set(existing)-set(used)),
                    before=dict(gaps=[],coverage=None),after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("parallel_operation_verified") is True,"Check sites and operating scenarios")
    tr=m["country"]=="TR"
    demand=num(m["demand_lpm"])
    head=num(m["required_head_m"])
    anchor=m["review_node"]
    require(demand>0 and head>0 and anchor in m["nodes"],"Check duty point and review location")
    for v in m["nodes"][anchor]:
        num(v)
    records=m["pumps"]
    require(set(records)==set(ids),"Supply a record for each pump")
    issues={}
    for k,p in records.items():
        require(p["role"] in ("duty","standby","jockey"),"Unknown pump role")
        failures=[]
        if k in existing and k not in used:
            failures.append("unavailable")
        if not isinstance(p.get("basis"),str) or not p["basis"].strip():
            failures.append("evidence")
        for key in ("access","suction","power","controls","room"):
            if p.get(key) is not True:
                failures.append(key)
        if p["role"]!="jockey":
            rated=num(p["rated_lpm"])
            flow=num(p["at_head_lpm"])
            require(rated>0 and flow>0 and num(p["at_head_m"])==head,"Verify common operating head")
            if tr:
                h,h0,h150=map(num,(p["rated_head_m"],p["shutoff_m"],p["head_150_m"]))
                require(min(h,h0,h150)>0,"Verify pump curve")
                if h0*100>140*h or h150*100<65*h or flow*100>(150 if is_2026(m) else 130)*rated:
                    failures.append("curve")
        if failures:
            issues[k]=failures
    valid=[k for k in used if k not in issues]
    excluded=sorted(set(existing)-set(valid))

    def stage(active):
        duty=[records[k] for k in active if records[k]["role"]=="duty"]
        backup=[records[k] for k in active if records[k]["role"]=="standby"]
        def total(group,key):
            return sum((num(p[key]) for p in group),num(0))
        flow=total(duty,"at_head_lpm")
        reserve=total(backup,"at_head_lpm")
        errors=[]
        if flow<demand:
            errors.append("duty_flow")
        if tr:
            if len(duty)==1:
                main=duty[0]
                if not any(p["rated_lpm"]==main["rated_lpm"] and
                           p["rated_head_m"]==main["rated_head_m"] and
                           p["at_head_lpm"]>=main["at_head_lpm"] for p in backup):
                    errors.append("matching_standby")
            elif len(duty)>1 and (reserve*2<flow or
                    total(backup,"rated_lpm")*2<total(duty,"rated_lpm")):
                errors.append("standby_capacity")
        else:
            minimum=num(m["minimum_standby_lpm"])
            require(minimum>=0,"Check local reserve")
            if reserve<minimum:
                errors.append("standby_capacity")
        return dict(gaps=[],flags=sorted(set(excluded+([anchor] if errors else []))),
                    duty_lpm=float(flow),standby_lpm=float(reserve),shortfalls=errors)

    before=stage(valid)
    after=before
    options=m["options"]
    require(isinstance(options,list),"Supply ordered sets of proposed IDs")
    for group in options:
        require(isinstance(group,list) and group and len(group)==len(set(group))
                and set(group)<=set(sites) and all(records[k]["role"]!="jockey" for k in group),
                "Check proposed fire pump set")
        if after["shortfalls"] and not set(group).intersection(issues):
            trial=stage(valid+group)
            if not trial["shortfalls"]:
                report["proposed"]=group
                after=trial
    return dict(report,status="PUMP_SET_SCREEN_ONLY",credited=valid,excluded=excluded,issues=issues,
                pumps=records,required_head_m=float(head),demand_lpm=float(demand),
                before=before,after_if_installed=after)

"""Review usable fire water reserves for a single verified hydraulic network."""
import re
from call_points import is_2026, num, require


def required_volume(m):
    d=m["demand"]
    require(isinstance(d.get("basis"),str) and d["basis"].strip(),"Document water demand")
    tr=m["country"]=="TR"
    category=d["system"]
    require(category in ("combined","cabinet_only","hydrant_only","special_hydrant","other"),
            "Identify the applicable system")
    minimum={"low":30,"medium":60,"high":90}.get(d.get("hazard"))
    floor=num(0)
    if tr and category in ("hydrant_only","special_hydrant"):
        floor=num(171 if category=="hydrant_only" else 342)
        if category=="hydrant_only" and is_2026(m):
            require(minimum is not None,"Give the hazard class for the hydrant reserve")
            floor=num(1.9)*minimum
    if d["method"]=="hydraulic":
        volume=num(d["required_m3"])
        require(volume>0 and volume>=floor,"Check hydraulic volume and the legal minimum")
        return volume
    require(d["method"]=="preliminary" and "required_m3" not in d,
            "Use the hydraulic result when available")
    flow,minutes=num(d["flow_lpm"]),num(d["minutes"])
    require(flow>0 and minutes>0,"Verify simultaneous flow and duration")
    if tr:
        require(category in ("combined","cabinet_only"),"Supply verified hydraulic demand")
        require(minimum is not None and minutes>=minimum,"Check the legal duration")
    return flow*minutes/1000


def screen_tanks(m):
    require(m["kind"]=="tank","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid tank ID")
    coords=set()
    for k in ids:
        x,y=m["nodes"][k]
        coords.add((num(x),num(y)))
    require(len(coords)==len(ids),"Duplicate tank position")
    report=dict(kind="tank",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,proposed=[],hydraulic_verification="REQUIRED")
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_DESIGN_INPUTS",credited=used,
                    excluded=sorted(set(existing)-set(used)),
                    before=dict(gaps=[],coverage=None),after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("network_verified") is True,"Verify sites and hydraulic connectivity")
    target=required_volume(m)
    anchor=m["review_node"]
    x,y=m["nodes"][anchor]
    num(x)
    num(y)
    records=m["tanks"]
    require(set(records)==set(ids),"Supply one record per tank")
    issues={}
    capacities={}
    for k,t in records.items():
        gross,reserve,dead=map(num,(t["gross_m3"],t["fire_m3"],t["unusable_fire_m3"]))
        require(0<=dead<=reserve<=gross and gross>0,"Check tank volume breakdown")
        failures=[]
        if k in existing and k not in used:
            failures.append("unavailable")
        if not isinstance(t.get("basis"),str) or not t["basis"].strip():
            failures.append("evidence")
        for key in ("protected_reserve","connected","suction","access","structure"):
            if t.get(key) is not True:
                failures.append(key)
        if reserve==dead:
            failures.append("no_usable_volume")
        if failures:
            issues[k]=failures
        capacities[k]=reserve-dead

    valid=[k for k in used if k not in issues]
    excluded=sorted(set(existing)-set(valid))

    def stage(active):
        volume=sum((capacities[k] for k in active),num(0))
        gap=max(target-volume,num(0))
        flags=sorted(set(excluded+([anchor] if gap else [])))
        return dict(gaps=[],flags=flags,usable_m3=float(volume),shortfall_m3=float(gap),
                    credited_m3={k:float(capacities[k]) for k in active})

    before=stage(valid)
    after=before
    options=m["options"]
    require(isinstance(options,list),"Supply ordered site options")
    for group in options:
        require(isinstance(group,list) and group and len(group)==len(set(group))
                and set(group)<=set(sites),"Check candidate tank set")
        if after["shortfall_m3"] and not set(group).intersection(issues):
            trial=stage(valid+group)
            if not trial["shortfall_m3"]:
                report["proposed"]=group
                after=trial
    return dict(report,status="VOLUME_SCREEN_ONLY",credited=valid,excluded=excluded,issues=issues,
                tanks=records,demand=m["demand"],required_m3=float(target),
                before=before,after_if_installed=after)

"""Screen documented receiver points, independently for sounders and visual alarms."""
import re
from call_points import num, require


def listener_target(point,turkey):
    """Use the same listener criteria for warning tones and speech."""
    margin=num(point["margin_db"])
    require(margin>=0,"Negative margin")
    minimum=num(point["min_dba"])
    if turkey:
        require(point.get("space") in ("sleep","bath","shower","other") and
                num(point.get("height_m"))==num(1.5),"Verify receiver height and room use")
        margin=max(margin,15)
        if point["space"]!="other":
            minimum=max(minimum,75)
    return float(max(minimum,num(point["ambient_dba"])+margin))


def screen_alarms(m):
    kind=m["kind"]
    require(kind in ("siren","strobe"),"Check alarm type")
    for key in ("floor","drawing","dimensions","rule","country"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)), "Use ID lists")
    points=m.get("points",{})
    require(isinstance(points,dict),"Check receiver points")
    ids=existing+sites+list(points)
    require(all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids)
            and len(set(ids))==len(ids) and len(set(used))==len(used)
            and set(used)<=set(existing),"Duplicate or unknown ID")
    coords={}
    for k in ids:
        x,y=m["nodes"][k]
        coords[k]=(num(x),num(y))
    require(len(set(coords[k] for k in existing+sites))==len(existing+sites),"Duplicate mounting site")
    report=dict(kind=kind,floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,credited=used,excluded=sorted(set(existing)-set(used)),
                proposed=[])
    if m["mode"]=="inventory":
        require(not sites,"Inventory cannot include candidates")
        return dict(report,status="PENDING_DESIGN_INPUTS",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="coverage" and points and m.get("sites_screened") is True,
            "Screen mounting sites and define receiver points")
    checks=m["checks"]
    require(set(checks)<=set(used+sites),"Check device IDs")
    passed={k:set() for k in used+sites}
    needed={}
    for p,data in points.items():
        if kind=="siren":
            needed[p]=listener_target(data,m["country"]=="TR")
        else:
            require(num(data["height_m"])>=0,"Check viewing height")
    if kind=="siren" and m["country"]=="TR":
        levels=m.get("level_3m_dba",{})
        require(isinstance(levels,dict) and all(k in levels and 75<=num(levels[k])<=120
                for k in used+sites),"Verify sounder output at 3 m or use inventory mode")
        report["level_3m_dba"]=levels
    for k,row in checks.items():
        require(set(row)<=set(points),"Unknown receiver")
        for p,test in row.items():
            require(isinstance(test.get("basis"),str) and test["basis"].strip(),"Document each assessment")
            if kind=="siren":
                ok=num(test["received_dba"])>=num(needed[p])
            else:
                flags=[test[x] for x in ("inside_volume","clear_view","ambient_ok")]
                require(all(type(v) is bool for v in flags),"Use verified visual checks")
                ok=all(flags)
            if ok:
                passed[k].add(p)

    def stage(devices):
        covered=set().union(*(passed[k] for k in devices))
        flags=sorted(set(points)-covered)
        pending=[p for p in flags if not devices or any(p not in checks.get(k,{}) for k in devices)]
        return dict(gaps=[],flags=flags,pending=pending,covered=sorted(covered))

    before=stage(used)
    free=set(before["flags"])
    remaining=set(sites)
    while free and remaining:
        winner=min(remaining,key=lambda k:(-len(free & passed[k]),k))
        if not free & passed[winner]:
            break
        report["proposed"].append(winner)
        remaining.remove(winner)
        free-=passed[winner]
    return dict(report,status="POINT_SCREEN_ONLY",points=points,checks=checks,
                required_dba=needed if kind=="siren" else None,before=before,
                after_if_installed=stage(used+report["proposed"]))

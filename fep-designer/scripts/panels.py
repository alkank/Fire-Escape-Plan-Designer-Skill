"""Check monitoring periods for a single documented fire alarm system."""
import re
from call_points import num, require


def screen_panels(m):
    require(m["kind"]=="panel","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid panel ID")
    coords=set()
    for k in ids:
        x,y=m["nodes"][k]
        coords.add((num(x),num(y)))
    require(len(coords)==len(ids),"Duplicate panel position")
    report=dict(kind="panel",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,proposed=[])
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_MONITORING_DATA",credited=used,
                    excluded=sorted(set(existing)-set(used)),
                    before=dict(gaps=[],coverage=None),after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("schedule_verified") is True,"Check sites and full staffing schedule")
    periods=m["periods"]
    require(isinstance(periods,list) and periods and all(isinstance(v,str) and v.strip() for v in periods)
            and len(periods)==len(set(periods)),"Check monitoring periods")
    anchor=m["review_node"]
    x,y=m["nodes"][anchor]
    num(x)
    num(y)
    records=m["panels"]
    require(set(records)==set(ids),"Supply one record per panel")
    rooms={}
    issues={}
    for k,p in records.items():
        role=p["role"]
        room=p["room"]
        shifts=p["staffed"]
        require(role in ("main","repeater","secondary") and isinstance(room,str) and room.strip(),
                "Check panel role and room")
        require(isinstance(shifts,list) and set(shifts)<=set(periods),"Unknown staffing period")
        require(rooms.setdefault(room,set(shifts))==set(shifts),"Conflicting schedules for one room")
        failures=[]
        if k in existing and k not in used:
            failures.append("unavailable")
        if not isinstance(p.get("basis"),str) or not p["basis"].strip():
            failures.append("evidence")
        for key in ("accessible","power","compatible","signals_verified"):
            if p.get(key) is not True:
                failures.append(key)
        if role=="main":
            if p.get("capacity_verified") is not True:
                failures.append("capacity")
            for circuit in p.get("circuits",[]):
                load,limit=circuit["load"],circuit["limit"]
                require(type(load) is int and type(limit) is int and load>=0 and limit>0,
                        "Check circuit device counts")
                if load>limit:
                    failures.append("circuit_overload")
                    break
        if not shifts:
            failures.append("unstaffed")
        if failures:
            issues[k]=failures

    valid=[k for k in used if k not in issues]
    excluded=sorted(set(existing)-set(valid))

    def stage(active):
        main=[k for k in active if records[k]["role"]=="main"]
        repeaters=[k for k in active if records[k]["role"]=="repeater"]
        missing=[]
        monitors={}
        if len(main)==1:
            room=records[main[0]]["room"]
            for shift in periods:
                monitors[shift]=[main[0]] if shift in rooms[room] else [
                    k for k in repeaters if records[k]["room"]!=room and shift in rooms[records[k]["room"]]]
                if not monitors[shift]:
                    missing.append(shift)
        else:
            missing=list(periods)
        flags=sorted(set(excluded+([anchor] if missing else [])))
        return dict(gaps=[],flags=flags,main=main,monitors=monitors,unmonitored=missing)

    before=stage(valid)
    after=before
    options=m["options"]
    require(isinstance(options,list),"Supply ordered panel options")
    for group in options:
        require(isinstance(group,list) and group and len(group)==len(set(group))
                and set(group)<=set(sites),"Invalid candidate set")
        if after["unmonitored"] and not set(group).intersection(issues):
            trial=stage(valid+group)
            if not trial["unmonitored"]:
                report["proposed"]=group
                after=trial
    return dict(report,status="MONITORING_SCREEN_ONLY",credited=valid,excluded=excluded,issues=issues,
                panels=records,periods=periods,before=before,after_if_installed=after)

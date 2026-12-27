"""Screen voice alarm control equipment and simultaneous loudspeaker line loads."""
import re
from call_points import num, require


def screen_vacie(m):
    require(m["kind"]=="vacie","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid controller ID")
    coords=set()
    for k in ids:
        x,y=m["nodes"][k]
        coords.add((num(x),num(y)))
    require(len(coords)==len(ids),"Duplicate controller site")
    report=dict(kind="vacie",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,proposed=[],credited=used,
                excluded=sorted(set(existing)-set(used)))
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_ROUTING_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("routing_verified") is True,"Verify controller sites and activation scenarios")
    lines=m["lines"]
    scenarios=m["scenarios"]
    units=m["controllers"]
    require(lines and scenarios and set(units)==set(used+sites),"Check lines, controllers and scenarios")
    zones=set()
    for line,data in lines.items():
        require(line.strip() and data["zone"].strip() and num(data["load_w"])>0,
                "Check zones and speaker loads")
        zones.add(data["zone"])
        x,y=m["nodes"][data["point"]]
        num(x)
        num(y)
    addressed=set()
    for name,active in scenarios.items():
        require(name.strip() and isinstance(active,list) and active and set(active)<=zones,
                "Check active announcement zones")
        addressed.update(active)
    require(addressed==zones,"Every zone needs a scenario")
    issues={}
    for k,d in units.items():
        require(type(d["max_zones"]) is int and d["max_zones"]>0 and
                num(d["available_w"])>0 and d["outputs_w"] and
                all(key.strip() and num(v)>0 for key,v in d["outputs_w"].items()),
                "Verify controller, amplifier and output limits")
        failures=[key for key in ("access","power_backup","supervision","alarm_interface",
                  "automatic_message","live_mic","emergency_priority") if d.get(key) is not True]
        if not isinstance(d.get("basis"),str) or not d["basis"].strip():
            failures.append("evidence")
        if failures:
            issues[k]=failures

    def stage(active,routes):
        require(set(routes)<=set(lines),"Unknown loudspeaker line")
        assigned={k:{} for k in active}
        faults={k:list(issues[k]) for k in active if k in issues}
        missing=sorted(set(lines)-set(routes))
        for line,(k,port) in routes.items():
            require(k in assigned and port in units[k]["outputs_w"],"Check controller routing")
            require(port not in assigned[k],"Use one aggregated load per output")
            assigned[k][port]=line
            if num(lines[line]["load_w"])>num(units[k]["outputs_w"][port]):
                faults.setdefault(k,[]).append("output:"+port)
        loads={}
        for k,ports in assigned.items():
            served={lines[line]["zone"] for line in ports.values()}
            if len(served)>units[k]["max_zones"]:
                faults.setdefault(k,[]).append("zone_count")
            loads[k]={}
            for name,event in scenarios.items():
                load=sum((num(lines[l]["load_w"]) for l in ports.values()
                          if lines[l]["zone"] in event),num(0))
                loads[k][name]=float(load)
                if load>num(units[k]["available_w"]):
                    faults.setdefault(k,[]).append("amplifier:"+name)
        affected=sorted(set(missing)|{l for k in faults for l in assigned[k].values()})
        flags=set(faults)|{lines[l]["point"] for l in affected}
        return dict(gaps=[],flags=sorted(flags),routes=routes,missing_lines=missing,
                    affected_lines=affected,faults=faults,loads_w=loads)

    before=stage(used,m["routes"])
    after=before
    trials=[]
    for option in m["options"]:
        group=option["add"]
        require(isinstance(group,list) and group and len(group)==len(set(group)) and
                set(group)<=set(sites) and option.get("compatible") is True,
                "Verify each candidate set and routing")
        trial=stage(used+group,option["routes"])
        require(set(group)<={k for k,port in option["routes"].values()},"Unused proposed controller")
        trials.append(trial)
        if after["flags"] and not trial["flags"]:
            report["proposed"]=group
            after=trial
    report["credited"]=[k for k in used if k not in before["faults"]]
    report["excluded"]=sorted(set(existing)-set(report["credited"]))
    return dict(report,status="ROUTING_SCREEN_ONLY",lines=lines,scenarios=scenarios,
                controllers=units,issues=issues,before=before,trials=trials,after_if_installed=after)

"""Screen whole voice alarm configurations using documented receiver results."""
import re
from call_points import num, require


def screen_speakers(m):
    require(m["kind"]=="speaker","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    points=m.get("points",{})
    ids=existing+sites
    keys=ids+list(points)
    require(len(set(keys))==len(keys) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in keys),
            "Duplicate or invalid ID")
    coords={}
    for k in keys:
        x,y=m["nodes"][k]
        coords[k]=(num(x),num(y))
    require(len({coords[k] for k in ids})==len(ids),"Duplicate speaker site")
    report=dict(kind="speaker",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,credited=used,excluded=sorted(set(existing)-set(used)),
                proposed=[])
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_ACOUSTIC_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and points and m.get("sites_screened") is True and
            m.get("routing_verified") is True,"Verify mounting sites and emergency zones")
    tr=m["country"]=="TR"
    records=m["speakers"]
    budgets=m["available_w"]
    require(set(records)==set(used+sites),"Document each usable speaker and candidate")
    require(all(num(v)>0 for v in budgets.values()),"Check amplifier budgets")
    issues={}
    for k,d in records.items():
        require(d["line"] in budgets and num(d["tap_w"])>0 and d["zone"].strip(),"Check speaker data")
        failures=[key for key in ("emergency_priority","compatible","power_verified")
                  if d.get(key) is not True]
        if tr and not 75<=num(d["level_3m_dba"])<=120:
            failures.append("device_level")
        if failures:
            issues[k]=failures
    targets={}
    for k,p in points.items():
        margin=num(p["margin_db"])
        threshold=num(p["min_sti"])
        require(margin>=0 and 0<threshold<=1 and p["zone"].strip(),"Check receiver criteria")
        level=max(num(p["min_dba"]),num(p["ambient_dba"])+max(margin,15 if tr else 0))
        if tr:
            require(num(p["height_m"])==num(1.5) and p["space"] in ("sleep","bath","shower","other"),
                    "Verify Article 81 receiver height and room use")
            if p["space"]!="other":
                level=max(level,75)
        targets[k]=float(level)

    def stage(active,case):
        require(isinstance(case.get("basis"),str) and case["basis"].strip(),
                "Document the complete acoustic scenario")
        readings=case["readings"]
        require(set(readings)<=set(points),"Unknown listener")
        loads={line:num(0) for line in budgets}
        zones=set()
        for k in active:
            d=records[k]
            loads[d["line"]]+=num(d["tap_w"])
            if k not in issues:
                zones.add(d["zone"])
        overloaded=sorted(line for line,v in loads.items() if v>num(budgets[line]))
        faults=sorted(k for k in active if k in issues or records[k]["line"] in overloaded)
        failures={}
        for k,p in points.items():
            obs=readings.get(k,{})
            errors=[]
            if p["zone"] not in zones:
                errors.append("zone")
            if obs.get("dba") is None or obs.get("sti") is None:
                errors.append("pending")
            if obs.get("dba") is not None and num(obs["dba"])<num(targets[k]):
                errors.append("level")
            if obs.get("sti") is not None:
                sti=num(obs["sti"])
                require(0<=sti<=1,"Invalid speech transmission index")
                if sti<num(p["min_sti"]):
                    errors.append("intelligibility")
            if errors:
                failures[k]=errors
        return dict(gaps=[],flags=sorted(faults+list(failures)),failures=failures,
                    overloaded=overloaded,loads_w={k:float(v) for k,v in loads.items()},
                    active=active,assessment=case)

    before=stage(used,m["baseline"])
    report["credited"]=[k for k in used if k not in issues and records[k]["line"] not in before["overloaded"]]
    report["excluded"]=sorted(set(existing)-set(report["credited"]))
    after=before
    trials=[]
    for option in m["options"]:
        group=option["add"]
        require(isinstance(group,list) and group and len(group)==len(set(group)) and
                set(group)<=set(sites),"Check proposed arrangement")
        trial=stage(used+group,option)
        trials.append(trial)
        if after["flags"] and not trial["flags"]:
            report["proposed"]=group
            after=trial
    return dict(report,status="RECEIVER_SCREEN_ONLY",points=points,required_dba=targets,
                issues=issues,available_w=budgets,speakers=records,before=before,
                trials=trials,after_if_installed=after)

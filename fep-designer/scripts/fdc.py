"""Review exterior fire department inlets and verified apparatus access routes."""
import re
from call_points import analyse, num, require


def screen_fdc(m):
    require(m["kind"]=="fdc","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid ID")
    positions=set()
    for k in ids:
        x,y=m["nodes"][k]
        positions.add((num(x),num(y)))
    require(len(positions)==len(ids),"Duplicate inlet position")
    report=dict(kind="fdc",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,hydraulic_verification="REQUIRED")
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_SITE_DATA",credited=used,proposed=[],
                    excluded=sorted(set(existing)-set(used)),
                    before=dict(gaps=[],coverage=None),after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("applicability_verified") is True,"Verify applicability and apparatus sites")
    tr=m["country"]=="TR"
    limit=num(m["limit_m"])
    require(not tr or limit<=18,"Check Article 97 vehicle access limit")
    trucks=m["apparatus"]
    require(isinstance(trucks,list) and trucks and set(trucks)<=set(m["nodes"]),
            "Document apparatus positions")
    systems=m["required"]
    require(isinstance(systems,dict) and systems and set(systems.values())<=set(m["nodes"])
            and all(s.strip() for s in systems),"Map each required inlet to a review point")
    require(set(m["site_checks"])==set(ids),"Provide one record per inlet")

    def evaluate(model,measure):
        _,network=measure(trucks)
        distances=network["distance_m"]
        issues={}
        assigned={}
        for k in ids:
            info=m["site_checks"][k]
            slot=info["serves"]
            require(slot in systems,"Unknown inlet requirement")
            assigned[k]=slot
            failures=[]
            if k in existing and k not in used:
                failures.append("unavailable")
            if distances[k] is None or num(distances[k])>limit:
                failures.append("apparatus_access")
            if not isinstance(info.get("basis"),str) or not info["basis"].strip():
                failures.append("evidence")
            for field in ("clear","system_verified"):
                if info.get(field) is not True:
                    failures.append(field)
            if tr:
                if info.get("dn_mm") is None or num(info["dn_mm"])<100:
                    failures.append("dn_mm")
                if info.get("storz_65_count")!=2:
                    failures.append("storz_65_count")
                for field in ("check_valve","automatic_drain"):
                    if info.get(field) is not True:
                        failures.append(field)
            elif info.get("local_spec_verified") is not True:
                failures.append("local_spec_verified")
            if failures:
                issues[k]=failures

        valid=[k for k in used if k not in issues]
        def stage(active):
            missing=sorted(set(systems)-{assigned[k] for k in active})
            flags={systems[s] for s in missing}|(set(existing)&set(issues))
            return dict(gaps=[],flags=sorted(flags),missing=missing)
        before=stage(valid)
        proposed=[]
        for slot in before["missing"]:
            choices=[k for k in sites if assigned[k]==slot and k not in issues]
            if choices:
                proposed.append(min(choices,key=lambda k:(distances[k],k)))
        return dict(report,status="INLET_ACCESS_ONLY",credited=valid,proposed=proposed,
                    excluded=sorted(set(existing)-set(valid)),issues=issues,
                    site_checks=m["site_checks"],required=systems,apparatus=trucks,
                    limit_m=float(limit),distance_m={k:distances[k] for k in ids},
                    before=before,after_if_installed=stage(valid+proposed))
    return analyse(m,evaluate)

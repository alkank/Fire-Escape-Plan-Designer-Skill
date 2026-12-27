"""Screen firefighter standpipe hose outlets on a verified single-floor network."""
import re
from call_points import analyse, num, require


def screen_outlets(m):
    require(m["kind"]=="outlet","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid outlet ID")
    coords=set()
    for k in ids:
        x,y=m["nodes"][k]
        coords.add((num(x),num(y)))
    require(len(coords)==len(ids),"Duplicate outlet position")
    report=dict(kind="outlet",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,proposed=[],hydraulic_verification="REQUIRED")
    if m["mode"]=="inventory":
        require(not sites,"No proposals in inventory")
        return dict(report,status="PENDING_DESIGN_INPUTS",credited=used,
                    excluded=sorted(set(existing)-set(used)),
                    before=dict(gaps=[],coverage=None),after_if_installed=dict(gaps=[],coverage=None))

    require(m["mode"]=="coverage" and m.get("sites_screened") is True and
            m.get("applicability_verified") is True,"Review floor requirements and sites")
    tr=m["country"]=="TR"
    require(not tr or num(m["limit_m"])<=60,"Check Article 94 reach limit")
    require(set(m["site_checks"])==set(ids),"Supply evidence for each outlet")
    issues={}
    for k in ids:
        info=m["site_checks"][k]
        failures=[]
        if k in existing and k not in used:
            failures.append("unavailable")
        if not isinstance(info.get("basis"),str) or not info["basis"].strip():
            failures.append("evidence")
        if info.get("accessible") is not True:
            failures.append("access")
        if info.get("standpipe") not in ("wet","dry"):
            failures.append("standpipe")
        if tr:
            if info.get("protected") is not True:
                failures.append("protected_location")
            if info.get("storz_mm") not in (50,65) or info.get("compatible") is not True:
                failures.append("coupling")
            if type(info.get("shared_supply")) is not bool:
                failures.append("supply_unknown")
            elif info["shared_supply"] and info.get("direct_riser") is not True:
                failures.append("direct_riser")
        elif info.get("local_spec_verified") is not True:
            failures.append("local_spec_verified")
        if failures:
            issues[k]=failures

    def evaluate(model,measure):
        valid=[k for k in used if k not in issues]
        candidates=set(sites)-set(issues)
        remaining,before=measure(valid)
        selected=[]
        after=before
        while remaining and candidates:
            best=None
            for k in sorted(candidates):
                score,stage=measure(valid+selected+[k])
                if score<remaining and (best is None or score<best[0]):
                    best=score,k,stage
            if best is None:
                break
            remaining,k,after=best
            candidates.remove(k)
            selected.append(k)
        excluded=sorted(set(existing)-set(valid))
        before["flags"]=after["flags"]=excluded
        report.update(status="FLOOR_NETWORK_ONLY",credited=valid,excluded=excluded,
                      issues=issues,site_checks=m["site_checks"],limit_m=m["limit_m"],
                      proposed=selected,before=before,after_if_installed=after)
        return report
    return analyse(m,evaluate)

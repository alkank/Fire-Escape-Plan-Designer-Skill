"""Outdoor hydrant screening on a verified perimeter and hose deployment network."""
import re
from call_points import analyse, is_2026, num, require

TR_SPACING = {"very_high":50, "high":100, "medium":125, "low":150}
TR_SPACING_2026 = {"high":50, "medium":100, "low":150}


def screen_hydrants(m):
    require(m["kind"]=="hydrant","Check equipment type")
    for key in ("country","floor","drawing","dimensions","rule"):
        require(isinstance(m.get(key),str) and m[key].strip(),"Missing "+key)
    existing,used,sites=m["confirmed"],m["credited"],m["eligible"]
    require(all(isinstance(v,list) for v in (existing,used,sites)) and
            len(set(used))==len(used) and set(used)<=set(existing),"Check operational IDs")
    ids=existing+sites
    require(len(set(ids))==len(ids) and all(re.fullmatch("[A-Za-z0-9_-]+",k) for k in ids),
            "Duplicate or invalid site IDs")
    positions=set()
    for k in ids:
        x,y=m["nodes"][k]
        positions.add((num(x),num(y)))
    require(len(positions)==len(ids),"Duplicate location")
    report=dict(kind="hydrant",floor=m["floor"],source=m["drawing"],dimensions=m["dimensions"],
                rule=m["rule"],confirmed=existing,credited=used,proposed=[],
                excluded=sorted(set(existing)-set(used)),hydraulic_verification="REQUIRED")
    if m["mode"]=="inventory":
        require(not sites,"No proposals during inventory")
        return dict(report,status="PENDING_SITE_DATA",before=dict(gaps=[],coverage=None),
                    after_if_installed=dict(gaps=[],coverage=None))
    require(m["mode"]=="coverage" and m.get("sites_screened") is True,
            "Check fire service access and connection sites")
    require(isinstance(m.get("reach_basis"),str) and m["reach_basis"].strip(),
            "Document hose deployment limit independently of spacing")
    spacing=num(m["spacing_m"])
    risk=m["risk"]
    require(spacing>0 and isinstance(risk,str) and risk.strip(),"Check spacing and risk")
    late=is_2026(m)
    if m["country"]=="TR":
        table=TR_SPACING_2026 if late else TR_SPACING
        require(risk in table and spacing<=table[risk],"Check hydrant spacing limit")
    ring=m["perimeter"]
    require(isinstance(ring,list) and len(set(ring))==len(ring)>=3 and set(ids)<=set(ring),
            "Use one verified site circuit without repeating the first node")
    review=[]
    for k in used+sites:
        info=m["site_checks"][k]
        require(all(info.get(field) is True for field in ("vehicle_access","connection_clear"))
                and isinstance(info.get("basis"),str) and info["basis"].strip(),
                "Unverified fire service access")
        distance=num(info["building_m"])
        require(distance>0,"Check distance to protected building")
        if m["country"]=="TR":
            require(info.get("above_ground") is True,"Verify above-ground hydrant")
            if not (3 if late else 5)<=distance<=15:
                review.append(k)
                if k in sites:
                    require(isinstance(info.get("offset_basis"),str) and info["offset_basis"].strip(),
                            "Document project-specific offset exception")
    lengths={frozenset((a,b)):num(v) for a,b,v in m["links"]}
    circuit=list(zip(ring,ring[1:]+ring[:1]))
    require(all(frozenset(pair) in lengths for pair in circuit),"Incomplete perimeter")

    def evaluate(model,measure):
        def inspect(active):
            missing,stage=measure(active)
            start=ring.index(active[0]) if active else 0
            spans=[]
            segments=[]
            excess=num(0)
            run=[]
            distance=num(0)
            for a,b in circuit[start:]+circuit[:start]:
                run.append([a,b])
                distance+=lengths[frozenset((a,b))]
                if b in active or not active and b==ring[0]:
                    if not active or distance>spacing:
                        segments.extend(run)
                        excess+=distance-spacing if active else distance
                        spans.append(dict(path=[run[0][0]]+[v for _,v in run],length_m=float(distance)))
                    run=[]
                    distance=num(0)
            stage.update(spacing_segments=segments,spacing_issues=spans)
            return (excess,missing),stage

        score,before=inspect(used)
        after=before
        selected=[]
        while any(score):
            options=[]
            for k in sorted(set(sites)-set(selected)):
                cost,stage=inspect(used+selected+[k])
                if cost<score:
                    options.append((cost,k,stage))
            if not options:
                break
            score,k,after=min(options)
            selected.append(k)
        return dict(report,status="SITE_NETWORK_ONLY",before=before,after_if_installed=after,
                    risk=risk,spacing_m=float(spacing),reach_m=m["limit_m"],
                    reach_basis=m["reach_basis"],offset_review=review,site_checks=m["site_checks"],
                    perimeter=ring,selected_sites=selected)

    result=analyse(m,evaluate)
    result["proposed"]=result.pop("selected_sites")
    return result

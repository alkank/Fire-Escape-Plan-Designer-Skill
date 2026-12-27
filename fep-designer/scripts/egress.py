"""Point-based screening of exit signs and emergency luminaires, not certification."""
from decimal import Decimal as D
import re
from call_points import num, require


def duration(m):
    if m["country"] == "TR":
        n = m["occupant_load"]
        require(type(n) is int and n > 0, "Verify occupant load")
        minimum = 120 if n > 200 else 60
        return max(num(m.get("minutes", minimum)), D(minimum))
    minutes = num(m["minutes"])
    require(minutes > 0, "Supply the local duration")
    return minutes


def signage(m, minutes):
    tr = m["country"] == "TR"
    targets = set(m["targets"])
    require(m.get("routes_verified") is True, "Confirm exit routes and sightlines")
    review, coverage = {}, {}
    for k,d in m["devices"].items():
        require(d["symbol"] in ("E001","E002") and d["direction"] in (
            "none","up","down","left","right","up-left","up-right","down-left","down-right"),
            "Confirm pictogram and arrow independently")
        issues = []
        if num(d["minutes"]) < minutes:
            issues.append("duration")
        if d.get("direction_verified") is not True:
            issues.append("direction")
        if tr:
            h = num(d["height_cm"])
            mode = d["mode"]
            require(h > 0 and mode in ("external","edge","internal","back"),"Verify sign dimensions and lighting")
            maximum = h * (1 if mode in ("external","edge") else 2)
            if h < 15:
                issues.append("height")
            if not 200 <= num(d["mount_cm"]) <= 240:
                issues.append("mount")
            if mode=="external":
                for key,val in [("luminance_cd_m2",2),("contrast",D("0.5"))]:
                    if d.get(key) is None or num(d[key]) < val:
                        issues.append(key)
        else:
            maximum = num(d["view_limit_m"])
            require(maximum > 0, "Supply a verified viewing limit")
        if d.get("serviceable") is not True:
            issues.append("operation")
        views = d["views_m"]
        require(isinstance(views,dict) and set(views)<=targets, "Unknown approach")
        visible = set()
        for point,distance in views.items():
            distance = num(distance)
            require(distance >= 0,"Negative viewing distance")
            if distance <= maximum:
                visible.add(point)
        coverage[k] = visible if not issues else set()
        review[k] = dict(issues=issues, limit_m=float(maximum),
                         too_far=sorted(set(views)-visible), covered=sorted(coverage[k]))

    def assess(ids):
        uncovered = sorted(targets-set().union(*(coverage[k] for k in ids)))
        return (len(uncovered),),dict(gaps=[],flags=uncovered,uncovered_approaches=uncovered)
    return assess,review


def lighting(m, minutes):
    targets = set(m["targets"])
    mode = m["mode"]
    require(mode in ("photometry","preliminary"), "Select a lighting mode")
    if mode=="photometry":
        require(m.get("photometric_basis","").strip() and m.get("route_centreline") is True,
                "Document photometry and one route centreline")
        if m["country"]=="TR":
            initial,end,ratio = D(1),D("0.5"),D(40)
        else:
            initial,end,ratio = map(num,m["limits"])
        require(min(initial,end)>0 and ratio>=1,"Invalid lighting limits")
    checks = {}
    contributions = {}
    for k,d in m["devices"].items():
        issues = []
        if num(d["minutes"]) < minutes:
            issues.append("duration")
        if d.get("automatic") is not True:
            issues.append("automatic")
        if d.get("serviceable") is not True:
            issues.append("operation")
        if mode=="preliminary":
            data = set(d["near"])
            require(data<=targets,"Unknown location")
        else:
            data = d["lux"]
            require(set(data)==targets,"Provide both lux values at every point, including known zeros")
            for pair in data.values():
                require(len(pair)==2 and min(map(num,pair))>=0,"Invalid lux pair")
        contributions[k]=data
        checks[k]=dict(issues=issues)

    def assess(ids):
        valid = [k for k in ids if not checks[k]["issues"]]
        if mode=="preliminary":
            unassigned = sorted(targets-set().union(*(contributions[k] for k in valid)))
            return (len(unassigned),),dict(gaps=[],flags=sorted(targets),
                unassigned_locations=unassigned,photometry="PENDING_ALL_POINTS")
        readings = {t:[sum((num(contributions[k][t][i]) for k in valid),D(0))
                       for i in range(2)] for t in sorted(targets)}
        flags=set()
        reasons={}
        deficit=D(0)
        ratios=[]
        excess=D(0)
        for i,limit in enumerate((initial,end)):
            values=[pair[i] for pair in readings.values()]
            low,high=min(values),max(values)
            ratios.append(float(high/low) if low else None)
            excess+=max(D(0),high-ratio*low)
            for t,pair in readings.items():
                if pair[i]<limit:
                    reasons.setdefault(t,[]).append(("initial_lux","end_lux")[i])
                    deficit+=limit-pair[i]
                if high>low*ratio and pair[i] in (low,high):
                    reasons.setdefault(t,[]).append(("initial_uniformity","end_uniformity")[i])
        flags.update(reasons)
        return (deficit,excess),dict(gaps=[],flags=sorted(flags),issues=reasons,
                  sampled_lux={t:list(map(float,pair)) for t,pair in readings.items()},
                  max_min_ratios=ratios,limits=[float(initial),float(end),float(ratio)])
    return assess,checks


def screen(m):
    for key in ("floor","drawing","dimensions","rule","country"):
        require(isinstance(m.get(key),str) and m[key].strip(), "Missing "+key)
    require(re.fullmatch("[A-Z]{2}",m["country"]) and m.get("sites_screened") is True,
            "Check country and mounting sites")
    existing,candidates=m["confirmed"],m["eligible"]
    require(isinstance(existing,list) and isinstance(candidates,list),"Use ID lists")
    all_ids=existing+candidates
    require(len(all_ids)==len(set(all_ids)) and set(all_ids)==set(m["devices"]),
            "Duplicate device or missing record")
    targets=m["targets"]
    require(isinstance(targets,list) and targets and len(targets)==len(set(targets)),
            "Supply unique viewing or sampling points")
    for k in all_ids+targets:
        require(re.fullmatch("[A-Za-z0-9_-]+",k) and len(m["nodes"][k])==2,"Invalid point")
        for coord in m["nodes"][k]:
            num(coord)
    minutes=duration(m)
    assess,checks=(signage if m["kind"]=="exit" else lighting)(m,minutes)
    credited=[k for k in existing if not checks[k]["issues"]]
    score,before=assess(credited)
    after,chosen=before,[]
    while any(score):
        options=[]
        for k in sorted(set(candidates)-set(chosen)):
            if checks[k]["issues"]:
                continue
            value,report=assess(credited+chosen+[k])
            if value<score:
                options.append((value,k,report))
        if not options:
            break
        score,k,after=min(options)
        chosen.append(k)
    return dict(status="SAMPLED_REVIEW_ONLY",kind=m["kind"],source=m["drawing"],
                floor=m["floor"],evidence=m["dimensions"],rule=m["rule"],
                minimum_minutes=float(minutes),confirmed=existing,credited=credited,
                excluded=sorted(set(existing)-set(credited)),proposed=chosen,site_checks=checks,
                mode=m.get("mode","sightlines"),photometric_basis=m.get("photometric_basis"),
                before=before,after_if_installed=after)

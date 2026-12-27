"""Synthetic smoke control only. Air flows and pressures are not design values."""
import copy
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from smoke_control import screen_smoke_control


def fan(serves,**changes):
    return dict(dict(type="exhaust",serves=serves,independent=True,outside=True,generator=True,cable_min=60,
                     activation="automatic",monitored=True,tested=True),**changes)


def pressure(*serves,**changes):
    return dict(dict(type="pressure",serves=list(serves),closed_pa=50,open_pa=15,door_force_n=110,velocity_ms=1,relief=True,
                     intake_outside=True,intake_gap_m=5,intake_detector=True,manual_switch=True,injection_points=2,
                     injection_span_m=20,generator=True,cable_min=60,activation="automatic",monitored=True,tested=True),**changes)


def fixture():
    # Car park of 2400 m2 over all floors, 960 m2 of it on this floor, with a weak stair pressurisation fan.
    return dict(kind="smokecontrol",country="TR",lang="tr",floor="B1",drawing="fixture",dimensions="synthetic",
        rule="m.60, 88, 89",mode="analysis",review_label=[45,205],scale_denominator=200,regulation="2007",
        systems_verified=True,sites_screened=True,building="new",dwelling=False,structure_height_m=40,
        nodes={"F1":[60,90],"P1":[250,80],"X":[200,150]},confirmed=["F1","P1"],credited=["F1","P1"],eligible=["X"],
        spaces={"OT":{"type":"parking","outline_mm":[[40,70],[240,70],[240,190],[40,190]],"height_m":3,"total_area_m2":2400}},
        shafts={"M1":{"type":"stair","at_mm":[295,80],"height_m":36,"basements":0,"area_m2":18}},
        systems={"F1":fan({"OT":40000}),"P1":pressure("M1",closed_pa=40),"X":fan({"OT":32000})})


def shaft(**changes):
    """One shaft without any system."""
    m=fixture()
    m.update(nodes={},confirmed=[],credited=[],eligible=[],spaces={},systems={})
    m["shafts"]["M1"].update(changes)
    return m


def space(kind,**changes):
    """One space of 960 m2 without any system."""
    m=fixture()
    m.update(nodes={},confirmed=[],credited=[],eligible=[],shafts={},systems={})
    m["spaces"]={"A":dict(type=kind,outline_mm=[[40,70],[240,70],[240,190],[40,190]],height_m=3,**changes)}
    return m


def add(m,k,system,at=(100,100)):
    m["nodes"][k]=list(at)
    m["confirmed"].append(k)
    m["credited"].append(k)
    m["systems"][k]=system
    return m


def before(m):
    return screen_smoke_control(m)["before"]


def of(m,group,k):
    return before(m)[group][k]["issues"]


class TestSmokeControl(unittest.TestCase):
    def test_airflow_and_proposal(self):
        m=fixture()
        r=screen_smoke_control(m)
        s=r["before"]["spaces"]["OT"]
        # 960 m2 on this floor x 3 m x 10 changes per hour
        self.assertEqual((s["area_m2"],s["needed_m3h"],s["airflow_m3h"],s["issues"]),(960,28800,40000,[]))
        m["spaces"]["OT"]["height_m"]=6
        r=screen_smoke_control(m)
        s=r["before"]["spaces"]["OT"]
        self.assertEqual((s["needed_m3h"],s["issues"]),(57600,["airflow"]))
        self.assertEqual(r["proposed"],["X"])
        self.assertEqual(r["after_if_installed"]["spaces"]["OT"]["issues"],[])
        # The new fan cannot repair the weak pressurisation fan.
        self.assertEqual((r["before"]["systems"]["P1"]["issues"],r["status"]),(["closed_pa"],"SMOKE_CONTROL_ISSUES_REMAIN"))
        self.assertEqual(r["before"]["flags"],["P1"])
        m["systems"]["P1"]["closed_pa"]=50
        self.assertEqual(screen_smoke_control(m)["status"],"SMOKE_CONTROL_SCREEN_ONLY")

    def test_area_thresholds_2007(self):
        for kind in ("parking","boiler","basement_storage"):
            self.assertEqual(of(space(kind,total_area_m2=2000),"spaces","A"),[])
            self.assertEqual(of(space(kind,total_area_m2=2000.1),"spaces","A"),["no_exhaust"])
        self.assertEqual(of(space("shelter",total_area_m2=960),"spaces","A"),["no_smoke_control"])
        m=space("shelter")
        m["scale_denominator"]=60
        self.assertEqual(of(m,"spaces","A"),[])

    def test_area_thresholds_2026(self):
        def new(kind,**k):
            return dict(space(kind,**k),regulation="2026")
        self.assertEqual(of(new("parking",total_area_m2=1000),"spaces","A"),[])
        s=before(new("parking",total_area_m2=1001))["spaces"]["A"]
        # 300 litres a minute for each m2 is 18 m3/h.
        self.assertEqual((s["issues"],s["needed_m3h"]),(["no_exhaust"],17280))
        self.assertEqual(of(new("boiler",total_area_m2=5000),"spaces","A"),[])
        self.assertEqual(before(new("basement_storage",total_area_m2=2001))["spaces"]["A"]["needed_m3h"],17280)
        self.assertEqual(before(new("basement_storage",total_area_m2=2001,dust=True))["spaces"]["A"]["needed_m3h"],28800)

    def test_natural_vent_is_not_mechanical(self):
        m=add(space("parking",total_area_m2=2500),"V",dict(type="vent",serves={"A":5},opening="open",outside=True))
        self.assertEqual(of(m,"spaces","A"),["no_exhaust"])
        for kind in ("atrium","hotel_corridor"):
            m=space(kind)
            self.assertEqual(of(m,"spaces","A"),["no_smoke_control"])
            add(m,"V",dict(type="vent",serves={"A":5},opening="manual",outside=True))
            self.assertEqual(before(m)["spaces"]["A"]["issues"],[])
            self.assertEqual(before(m)["spaces"]["A"]["reviews"],["design_size"])
            m["spaces"]["A"]["needed_vent_m2"]=6
            self.assertEqual(of(m,"spaces","A"),["vent_area"])
            m["systems"]["V"]["opening"]="fixed"
            self.assertEqual(of(m,"systems","V"),["opening"])

    def test_corridor_in_tall_building(self):
        self.assertEqual(of(dict(space("corridor"),structure_height_m=51.5),"spaces","A"),[])
        self.assertEqual(of(dict(space("corridor"),structure_height_m=51.6),"spaces","A"),["no_smoke_control"])
        m=space("hotel_corridor",smoke_stops_basis="every 30 m")
        self.assertEqual((of(m,"spaces","A"),before(m)["spaces"]["A"]["reviews"]),([],["smoke_stops"]))
        self.assertEqual(of(dict(m,structure_height_m=60),"spaces","A"),["no_smoke_control"])

    def test_car_lift(self):
        m=space("parking",car_lift=True)
        self.assertEqual(of(m,"spaces","A"),["no_smoke_control"])
        self.assertEqual(of(dict(m,regulation="2026"),"spaces","A"),["no_exhaust"])

    def test_exhaust_quality(self):
        for change,issue in ((dict(independent=False),"independent"),(dict(outside=False),"outside"),(dict(generator=False),"generator"),
                             (dict(cable_min=59),"cable"),(dict(activation="none"),"activation"),(dict(monitored=False),"monitored")):
            m=add(space("parking",total_area_m2=2500),"F",fan({"A":30000},**change))
            self.assertEqual(of(m,"systems","F"),[issue])
        m["systems"]["F"]=fan({"A":30000},tested=False)
        self.assertEqual((of(m,"systems","F"),before(m)["systems"]["F"]["reviews"]),([],["no_test"]))
        m["spaces"]["A"]["gas"]=True
        self.assertEqual(of(m,"systems","F"),["ex_proof"])
        m["systems"]["F"]["ex_proof"]=True
        self.assertEqual(of(m,"systems","F"),[])
        # The atrium system may share equipment.
        m=add(space("atrium"),"F",fan({"A":30000},independent=False))
        self.assertEqual(of(m,"systems","F"),[])

    def test_kitchen_and_generator_room(self):
        self.assertEqual(of(space("kitchen"),"spaces","A"),["no_exhaust"])
        hood=fan({"A":4000},outlet_gap_m=5,damper=False,combustible_gap_cm=50,generator=False,cable_min=0,activation="none",monitored=False)
        m=add(space("kitchen"),"F",hood)
        self.assertEqual((of(m,"systems","F"),of(m,"spaces","A")),([],[]))
        for change,issue in ((dict(outlet_gap_m=4.9),"outlet_gap"),(dict(damper=True),"kitchen_damper"),(dict(combustible_gap_cm=49),"combustible_gap")):
            m["systems"]["F"]=dict(hood,**change)
            self.assertEqual(of(m,"systems","F"),[issue])
        m=add(space("generator"),"F",fan({"A":4000},outlet_gap_m=4))
        self.assertEqual(of(m,"systems","F"),["outlet_gap"])

    def test_stair_limits_new(self):
        def need(**k):
            top={a:k.pop(a) for a in ("dwelling","structure_height_m","regulation") if a in k}
            return before(dict(shaft(**k),**top))["shafts"]["M1"]["required"]
        self.assertEqual([need(height_m=h) for h in (30.5,30.6)],["vent","pressure"])
        self.assertEqual([need(height_m=45,dwelling=True,structure_height_m=h) for h in (51.5,51.6)],["vent","pressure"])
        self.assertEqual([need(height_m=20,basements=b) for b in (4,5)],["vent","pressure"])
        self.assertEqual([need(height_m=h,regulation="2026") for h in (21.5,21.6)],["vent","pressure"])
        self.assertEqual([need(height_m=h,regulation="2026",dwelling=True) for h in (30.5,30.6)],["vent","pressure"])

    def test_stair_limits_existing(self):
        def need(**k):
            top={a:k.pop(a) for a in ("dwelling","structure_height_m") if a in k}
            return before(dict(shaft(**k),building="existing",**top))["shafts"]["M1"]["required"]
        self.assertEqual([need(height_m=h) for h in (30.5,30.6,51.5,51.6)],["none","vent","vent","pressure"])
        self.assertEqual(need(height_m=20,basements=5),"pressure")
        self.assertEqual(need(height_m=45,dwelling=True,structure_height_m=52),"pressure")
        self.assertEqual([need(height_m=35,dwelling=True,structure_height_m=40,only_stair=v) for v in (False,True)],["vent","pressure"])
        with self.assertRaises(ValueError):
            need(height_m=35,dwelling=True,structure_height_m=40)
        # The new regulation keeps the 2007 rules for existing buildings.
        with self.assertRaises(ValueError):
            before(dict(shaft(),building="existing",regulation="2026"))

    def test_stair_vent(self):
        m=shaft(height_m=20)
        self.assertEqual(of(m,"shafts","M1"),["no_vent"])
        add(m,"V",dict(type="vent",serves={"M1":.3},opening="manual",outside=True))
        self.assertEqual((of(m,"shafts","M1"),of(m,"systems","V")),([],[]))
        m["regulation"]="2026"
        # 18 m2 x 0.025 is 0.45 m2, and the vent must open automatically and by hand.
        self.assertEqual((of(m,"shafts","M1"),of(m,"systems","V")),(["vent_area"],["opening"]))
        m["systems"]["V"].update(serves={"M1":.45},opening="both")
        self.assertEqual((of(m,"shafts","M1"),of(m,"systems","V")),([],[]))
        m["shafts"]["M1"]["height_m"]=36
        self.assertEqual(of(m,"shafts","M1"),["no_pressure"])

    def test_lifts(self):
        m=shaft(type="lift",area_m2=3.6,floors=3)
        self.assertEqual(before(m)["shafts"]["M1"]["needed_vent_m2"],.1)
        m["shafts"]["M1"]["area_m2"]=8
        self.assertEqual((before(m)["shafts"]["M1"]["needed_vent_m2"],of(m,"shafts","M1")),(.2,["no_vent"]))
        m["regulation"]="2026"
        self.assertEqual(of(m,"shafts","M1"),[])
        m["shafts"]["M1"]["floors"]=4
        self.assertEqual(of(m,"shafts","M1"),["no_vent"])
        add(m,"P",pressure("M1"))
        self.assertEqual(of(dict(m,regulation="2007"),"shafts","M1"),[])
        self.assertEqual(of(shaft(type="fire_lift",height_m=9),"shafts","M1"),["no_pressure"])

    def test_pressure_quality(self):
        for change,issue in ((dict(closed_pa=49),"closed_pa"),(dict(open_pa=14),"open_pa"),(dict(door_force_n=111),"door_force"),
                             (dict(velocity_ms=.9),"velocity"),(dict(relief=False),"relief"),(dict(intake_outside=False),"intake_outside"),
                             (dict(intake_gap_m=4),"intake_gap"),(dict(intake_detector=False),"intake_detector"),
                             (dict(manual_switch=False),"manual_switch"),(dict(activation="remote"),"activation"),
                             (dict(lobby_pa=50),"lobby_pressure"),(dict(injection_points=1),"injection"),(dict(injection_span_m=17.9),"injection")):
            m=add(shaft(),"P",pressure("M1",**change))
            self.assertEqual(of(m,"systems","P"),[issue],change)
        m=add(shaft(height_m=25),"P",pressure("M1",injection_points=1))
        self.assertEqual(of(m,"systems","P"),[])
        self.assertEqual(of(dict(m,regulation="2026"),"systems","P"),["standard","injection"])
        tall=dict(add(shaft(),"P",pressure("M1",injection_points=9,injection_floors=4)),structure_height_m=52)
        self.assertEqual(of(tall,"systems","P"),["injection"])
        tall["systems"]["P"]["injection_floors"]=3
        self.assertEqual(of(tall,"systems","P"),[])

    def test_pressure_2026_follows_standard(self):
        m=dict(add(shaft(),"P",pressure("M1",standard_basis="EN 12101-6 report")),regulation="2026")
        for k in ("closed_pa","open_pa","door_force_n","velocity_ms","relief","manual_switch","generator"):
            del m["systems"]["P"][k]
        self.assertEqual(of(m,"systems","P"),[])

    def test_uncredited_system_does_not_count(self):
        m=add(space("parking",total_area_m2=2500),"F",fan({"A":30000}))
        self.assertEqual(of(m,"spaces","A"),[])
        m["credited"]=[]
        b=before(m)
        self.assertEqual((b["spaces"]["A"]["issues"],b["flags"]),(["no_exhaust"],["F"]))

    def test_defective_candidate_is_rejected(self):
        m=fixture()
        m["spaces"]["OT"]["height_m"]=6
        m["systems"]["X"]["cable_min"]=30
        r=screen_smoke_control(m)
        self.assertEqual((r["proposed"],r["rejected"]),([],{"X":["cable"]}))

    def test_smallest_set(self):
        m=fixture()
        m["spaces"]["OT"]["height_m"]=9  # 86400 needed, 46400 missing
        m["nodes"].update(Y=[150,150],Z=[100,150])
        m["eligible"]=["X","Y","Z"]
        m["systems"].update(Y=fan({"OT":15000}),Z=fan({"OT":47000}))
        self.assertEqual(screen_smoke_control(m)["proposed"],["Z"])
        del m["systems"]["Z"], m["nodes"]["Z"]
        m["eligible"]=["X","Y"]
        self.assertEqual(screen_smoke_control(m)["proposed"],["X","Y"])

    def test_existing_building_spaces_are_advice(self):
        m=dict(space("parking",total_area_m2=2500),building="existing")
        r=screen_smoke_control(m)
        self.assertEqual((r["status"],r["before"]["spaces"]["A"]["binding"]),("SMOKE_CONTROL_ADVISORY",False))
        r=screen_smoke_control(dict(shaft(height_m=52),building="existing"))
        self.assertEqual((r["status"],r["before"]["shafts"]["M1"]["binding"]),("SMOKE_CONTROL_ISSUES_REMAIN",True))

    def test_other_country(self):
        m=add(dict(space("parking"),country="GB"),"F",fan({"A":9000}))
        with self.assertRaises(ValueError):
            before(m)
        m["spaces"]["A"].update(required="mechanical",needed_m3h=9001)
        self.assertEqual(of(m,"spaces","A"),["airflow"])
        s=dict(add(shaft(),"P",pressure("M1",closed_pa=44)),country="GB")
        s["shafts"]["M1"]["required"]="pressure"
        s["rules"]=dict(closed_pa=45,open_pa=10,door_force_n=100,velocity_ms=.75)
        self.assertEqual(of(s,"systems","P"),["closed_pa","door_force"])

    def test_bad_input(self):
        def changed(f):
            m=copy.deepcopy(fixture())
            f(m)
            return m
        for f in (lambda m:m.update(systems_verified=False),lambda m:m.pop("regulation"),lambda m:m.update(regulation="2015"),
                  lambda m:m["spaces"]["OT"].update(type="garage"),lambda m:m["spaces"]["OT"].update(total_area_m2=900),
                  lambda m:m["spaces"]["OT"].pop("height_m"),lambda m:m["shafts"]["M1"].update(type="chute"),
                  lambda m:m["shafts"]["M1"].pop("basements"),lambda m:m["systems"]["F1"].update(serves={"M1":5}),
                  lambda m:m["systems"]["F1"].update(serves={"Q":5}),lambda m:m["systems"]["F1"].update(serves={}),
                  lambda m:m["systems"]["P1"].update(serves=["OT"]),lambda m:m["systems"]["P1"].pop("open_pa"),
                  lambda m:m["systems"]["F1"].update(type="window"),lambda m:m["systems"]["F1"].update(serves={"OT":0}),
                  lambda m:m["systems"].pop("X"),lambda m:m.update(credited=["Q"]),lambda m:m.update(spaces={},shafts={}),
                  lambda m:m["shafts"].update(OT=m["shafts"]["M1"]),lambda m:m.update(dwelling=None)):
            with self.assertRaises(ValueError):
                screen_smoke_control(changed(f))

    def test_layers(self):
        for lang,flow,pa in (("tr","OT 40000 &lt; 57600 m³/sa","P1 40 &lt; 50 Pa"),("en","OT 40000 &lt; 57600 m³/h","P1 40 &lt; 50 Pa")):
            m=dict(fixture(),lang=lang)
            m["spaces"]["OT"]["height_m"]=6
            reports,review,draft=run([m],base(lang))
            self.assertEqual(reports["smokecontrol"]["proposed"],["X"])
            groups={g.getAttribute("id"):g for g in minidom.parseString(review).getElementsByTagName("g")}
            text=groups["smokecontrol-existing"].toxml()
            self.assertIn(flow,text)
            self.assertIn(pa,text)
            self.assertIn("72000",groups["smokecontrol-proposed"].toxml())
            self.assertIn(b"smokecontrol-0-F1",draft)
            for tag in (b"smokecontrol-proposed",b"smokecontrol-gaps",b"data-space"):
                self.assertNotIn(tag,draft)

    def test_missing_pressurisation_is_drawn_at_the_shaft(self):
        review=run([shaft()],base("tr"))[1].decode()
        self.assertIn('data-shaft="M1"',review)
        self.assertIn("M1 basınçlandırma yok",review)

    def test_stair_model_must_agree(self):
        from test_stairs import good
        s=good()
        m=dict(fixture(),floor=s["floor"],drawing=s["drawing"],lang=s["lang"],spaces={},eligible=[],confirmed=["P"],credited=["P"],
               nodes={"P":[250,80]},systems={"P":pressure("A")},
               shafts={"A":{"type":"stair","at_mm":[270,80],"height_m":20,"basements":0,"area_m2":18}})
        with self.assertRaisesRegex(ValueError,"stair"):
            run([s,m],base(s["lang"]))
        s["stairs"]["A"]["ventilation"]="pressurised"
        run([s,m],base(s["lang"]))

    def test_inventory(self):
        r,review,draft=run([dict(fixture(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["smokecontrol"]["status"],"PENDING_SMOKE_CONTROL_DATA")
        self.assertIn(b"smokecontrol-0-F1",review)
        self.assertNotIn(b"smokecontrol-0-F1",draft)

    def test_guide_examples(self):
        for name in ("smoke-control.md","smoke-control.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            self.assertEqual(run(m,base(m[0]["lang"]))[0]["smokecontrol"]["proposed"],["X"])


if __name__=="__main__":
    unittest.main()

"""Synthetic step-free routes and refuges only. Values are not design values."""
import copy
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from access import screen_access


def refuge(spaces=2,**changes):
    return dict(dict(place="lobby",spaces=spaces,space_cm=[90,140],area_m2=6,protected=True,clear_of_route=True,
                     sign_cm=140,floor_mark=True,call_cm=100,call_text_cm=140,method="evacuation_chair",team=True),**changes)


def fixture():
    # 1:200. R1 holds 2 of the 3 people. The door D1 is too narrow. X is a screened new position.
    return dict(kind="access",country="TR",lang="tr",regulation="2026",floor="2",drawing="fixture",dimensions="synthetic",
        rule="2026 m.35, 44, 47, 74, 76",mode="analysis",review_label=[250,180],scale_denominator=200,
        network_verified=True,sites_screened=True,building="new",dwelling=False,structure_height_m=12,
        emergency_lift=False,exit_floor=False,
        criteria={"route_width_cm":90,"basis":"fixture"},
        nodes={"A":[60,100],"B":[200,100],"C1":[90,100],"C2":[130,100],"C3":[170,100],"R1":[90,70],"X":[170,70],"R2":[130,140]},
        links=[["A","C1",6],["C1","C2",8],["C2","C3",8],["C3","B",6],["C1","R1",6],["C3","X",6],["C2","R2",8]],
        elements={"D1":{"link":["C2","R2"],"type":"door","width_cm":80,"threshold_mm":0}},
        origins={"A":1,"B":2},exits=[],confirmed=["R1"],credited=["R1"],eligible=["X"],
        refuges={"R1":refuge(),"X":refuge()})


def good():
    m=fixture()
    m["origins"]={"A":1,"B":1}
    m["eligible"]=[]
    return m


def before(m):
    return screen_access(m)["before"]


class AccessTest(unittest.TestCase):
    def test_everyone_has_a_space(self):
        r=screen_access(good())
        s=r["before"]
        self.assertEqual((s["people"],s["spaces"],s["unplaced"],s["flags"],s["issues"]),(2,2,0,[],[]))
        self.assertEqual(s["origins"]["B"]["to"],[dict(target="R1",persons=1,distance_m=28,nodes=["B","C3","C2","C1","R1"])])
        self.assertEqual((r["proposed"],r["status"],s["reviews"]),([],"ACCESS_SCREEN_ONLY",["single_refuge"]))

    def test_missing_space_adds_a_refuge(self):
        r=screen_access(fixture())
        self.assertEqual((r["before"]["unplaced"],r["before"]["origins"]["B"]["issues"]),(1,["full"]))
        after=r["after_if_installed"]
        self.assertEqual((r["proposed"],after["unplaced"],after["flags"]),(["X"],0,[]))
        self.assertEqual([(t["target"],t["persons"]) for t in after["origins"]["B"]["to"]],[("X",2)])

    def test_assignment_places_the_most_people(self):
        # The nearest choice for B would take the only space that A can reach.
        m=good()
        m["refuges"]["R1"]["spaces"]=1
        m.update(confirmed=["R1","R2"],credited=["R1","R2"])
        m["refuges"]["R2"]=refuge(1)
        m["elements"]={"S":{"link":["C1","C2"],"type":"steps"}}
        m["links"]=[l for l in m["links"] if l[1]!="R2"]+[["C2","R2",12],["R1","B",23]]
        m["nodes"]["R2"]=[130,140]
        s=before(m)
        self.assertEqual((s["unplaced"],s["origins"]["A"]["to"][0]["target"],s["origins"]["B"]["to"][0]["target"]),(0,"R1","R2"))

    def test_obstacles_close_the_route(self):
        for e,name in (({"type":"steps"},"steps"),({"type":"door","width_cm":89,"threshold_mm":0},"width"),
                       ({"type":"door","width_cm":90,"threshold_mm":5},"threshold"),
                       ({"type":"ramp","width_cm":120,"slope_percent":8.5},"slope"),
                       ({"type":"ramp","width_cm":85,"slope_percent":6},"width"),
                       ({"type":"passage","width_cm":85},"width")):
            m=good()
            m["elements"]["E"]=dict(e,link=["C1","C2"])
            r=screen_access(m)
            s=r["before"]
            self.assertEqual((s["elements"]["E"]["issues"],s["origins"]["B"]["issues"],s["origins"]["A"]["issues"]),
                             ([name],["unreachable"],[]))
            self.assertEqual(r["repairs"],[dict(origin="B",elements=["E"],target="R1",distance_m=28)])
            self.assertEqual(r["status"],"ACCESS_ISSUES_REMAIN")
        m["elements"]["E"]["width_cm"]=90
        self.assertEqual(before(m)["origins"]["B"]["issues"],[])

    def test_ramp_width(self):
        m=good()
        m["elements"]={"P":{"link":["C1","C2"],"type":"ramp","width_cm":95,"slope_percent":6}}
        self.assertEqual(before(m)["elements"]["P"]["issues"],[])
        m["criteria"]["ramp_width_cm"]=100
        self.assertEqual(before(m)["elements"]["P"]["issues"],["width"])

    def test_an_unused_obstacle_is_only_reported(self):
        s=before(good())
        self.assertEqual((s["elements"]["D1"]["issues"],s["flags"]),(["width"],[]))

    def test_regulation_values(self):
        m=good()
        m["regulation"]="2007"
        m["criteria"].update(space_cm=[90,140])
        m["elements"]={"D":{"link":["C1","C2"],"type":"door","width_cm":80,"threshold_mm":0},
                       "P":{"link":["C2","C3"],"type":"ramp","width_cm":100,"slope_percent":10}}
        self.assertEqual(before(m)["unplaced"],0)
        # The project may be stricter than the regulation but not weaker.
        m["criteria"].update(door_width_cm=90)
        self.assertEqual(before(m)["elements"]["D"]["issues"],["width"])
        for key,v in (("door_width_cm",75),("ramp_percent",12),("threshold_mm",10)):
            with self.assertRaises(ValueError):
                screen_access(dict(m,criteria=dict(m["criteria"],**{key:v})))
        # An existing building needs its own documented values.
        with self.assertRaises(ValueError):
            screen_access(dict(m,building="existing"))
        m["criteria"].update(door_width_cm=75,ramp_percent=12,threshold_mm=10)
        self.assertEqual(before(dict(m,building="existing"))["unplaced"],0)

    def test_refuge_conditions(self):
        for change,name,unsafe in ((dict(space_cm=[85,140]),"space",True),(dict(space_cm=[140,90]),None,False),
                                   (dict(protected=False),"unprotected",True),(dict(clear_of_route=False),"blocks_route",True),
                                   (dict(place="other"),"place",True),(dict(sign_cm=None),"sign",False),(dict(sign_cm=170),"sign",False),
                                   (dict(floor_mark=False),"floor_mark",False),(dict(call_cm=None),"call",False),
                                   (dict(call_cm=125),"call",False),(dict(call_text_cm=110),"call_text",False),
                                   (dict(method="none"),"plan",False),(dict(team=False),"plan",False),
                                   (dict(area_m2=8),None,False),(dict(area_m2=8.5),"lobby_size",False),
                                   (dict(place="lift_lobby",area_m2=12),None,False),(dict(place="lift_lobby",area_m2=5),"lobby_size",False),
                                   (dict(place="stair",area_m2=20),None,False)):
            m=good()
            m["refuges"]["R1"].update(change)
            s=before(m)
            self.assertEqual(s["refuges"]["R1"]["issues"],[name] if name else [],change)
            self.assertEqual(s["unplaced"],2 if unsafe else 0,change)
            self.assertEqual("R1" in s["flags"],bool(name))

    def test_2007_has_no_equipment_rule(self):
        m=good()
        m["regulation"]="2007"
        m["criteria"]["space_cm"]=[90,140]
        m["refuges"]["R1"].update(sign_cm=None,call_cm=None,call_text_cm=None,floor_mark=False)
        s=before(m)
        self.assertEqual((s["refuges"]["R1"]["issues"],s["refuges"]["R1"]["advice"]),([],["sign","floor_mark","call"]))
        m["criteria"]["required"]=["call"]
        self.assertEqual(before(m)["refuges"]["R1"]["issues"],["call"])
        m["refuges"]["R1"]["area_m2"]=7
        self.assertIn("lobby_size",before(m)["refuges"]["R1"]["issues"])

    def test_upper_floor_needs_a_refuge_in_2026(self):
        m=good()
        m.update(origins={},confirmed=[],credited=[],eligible=["X"])
        r=screen_access(m)
        self.assertEqual((r["before"]["issues"],r["proposed"],r["after_if_installed"]["issues"]),(["no_refuge"],["X"],[]))
        m.update(exit_floor=True,eligible=[])
        self.assertEqual(before(m)["issues"],[])
        m.update(exit_floor=False,regulation="2007")
        m["criteria"]["space_cm"]=[90,140]
        self.assertEqual(before(m)["issues"],[])

    def test_exit_floor(self):
        m=good()
        m.update(exit_floor=True,exits=["R2"],confirmed=[],credited=[],origins={"A":4,"B":3})
        self.assertEqual(before(m)["origins"]["A"]["issues"],["unreachable"])
        m["elements"]["D1"]["width_cm"]=90
        s=before(m)
        self.assertEqual((s["unplaced"],s["origins"]["A"]["to"][0]["target"],s["reviews"]),(0,"R2",["single_exit"]))
        with self.assertRaises(ValueError):
            screen_access(dict(m,eligible=["X"]))

    def test_space_ratio(self):
        m=good()
        m.update(floor_persons=401)
        m["criteria"]["persons_per_space"]=200
        s=before(m)
        self.assertEqual((s["needed"],s["issues"]),(3,["spaces"]))
        m["eligible"]=["X"]
        r=screen_access(m)
        self.assertEqual((r["proposed"],r["after_if_installed"]["issues"]),(["X"],[]))

    def test_walk_limit(self):
        m=good()
        m["criteria"]["max_walk_m"]=20
        self.assertEqual(before(m)["origins"]["B"]["issues"],["walk"])
        m["eligible"]=["X"]
        self.assertEqual(screen_access(m)["after_if_installed"]["origins"]["B"]["to"][0]["target"],"X")

    def test_emergency_lift(self):
        for regulation,home,height,needed in (("2026",False,30.5,False),("2026",False,31,True),("2026",True,51.5,False),
                                              ("2026",True,52,True),("2007",False,51.5,False),("2007",False,52,True)):
            m=good()
            m.update(regulation=regulation,dwelling=home,structure_height_m=height)
            m["criteria"]["space_cm"]=[90,140]
            self.assertEqual("emergency_lift" in before(m)["issues"],needed,(regulation,home,height))
            m["emergency_lift"]=True
            self.assertEqual(before(m)["issues"],[])
        m=good()
        m["refuges"]["R1"]["method"]="emergency_lift"
        with self.assertRaises(ValueError):
            screen_access(m)

    def test_faulty_candidate_is_rejected(self):
        m=fixture()
        m["refuges"]["X"]["call_cm"]=None
        r=screen_access(m)
        self.assertEqual((r["proposed"],r["rejected"]),([],{"X":["call"]}))

    def test_not_credited(self):
        m=good()
        m["credited"]=[]
        s=before(m)
        self.assertEqual((s["issues"],s["unplaced"]),(["no_refuge"],2))

    def test_other_country(self):
        m=good()
        for k in ("regulation","dwelling","structure_height_m","emergency_lift","building"):
            m.pop(k)
        m.update(country="US",rule="IBC 1009")
        with self.assertRaises(ValueError):
            screen_access(m)
        m["criteria"]={"route_width_cm":91.5,"door_width_cm":81.5,"ramp_percent":8.33,"threshold_mm":13,"space_cm":[76.2,121.9],
                       "required":["sign","call"],"persons_per_space":200,"basis":"IBC 1009"}
        m["floor_persons"]=150
        m["refuges"]["R1"].update(space_cm=[76.2,121.9],floor_mark=False)
        self.assertEqual(before(m)["flags"],[])

    def test_invalid_models(self):
        for f in (lambda m:m["links"][0].__setitem__(2,3),lambda m:m.update(network_verified=False),
                  lambda m:m.update(sites_screened=False),lambda m:m["criteria"].pop("basis"),
                  lambda m:m["criteria"].pop("route_width_cm"),lambda m:m["origins"].update(A=0),
                  lambda m:m["origins"].update(A=True),lambda m:m["origins"].update(Q=1),lambda m:m["origins"].update(R1=1),
                  lambda m:m["refuges"].pop("X"),lambda m:m["refuges"]["R1"].pop("protected"),
                  lambda m:m["refuges"]["R1"].pop("sign_cm"),lambda m:m["refuges"]["R1"].update(spaces=0),
                  lambda m:m["refuges"]["R1"].update(spaces=5),lambda m:m["refuges"]["R1"].update(place="roof"),
                  lambda m:m["refuges"]["R1"].update(method="lift"),lambda m:m.update(exits=["R1"]),
                  lambda m:m["elements"]["D1"].update(link=["A","B"]),lambda m:m["elements"]["D1"].update(type="gate"),
                  lambda m:m["elements"]["D1"].pop("width_cm"),lambda m:m["elements"].update(D2={"link":["R2","C2"],"type":"steps"}),
                  lambda m:m["criteria"].update(space_cm=[80,140]),lambda m:m["criteria"].update(required=["tea"]),
                  lambda m:m["criteria"].update(persons_per_space=200),lambda m:m.update(credited=["Q"]),
                  lambda m:m.update(regulation="2015"),lambda m:m.pop("structure_height_m"),lambda m:m.pop("exit_floor")):
            m=copy.deepcopy(fixture())
            f(m)
            with self.assertRaises(ValueError):
                screen_access(m)

    def test_layers(self):
        for lang,refuge_text,wall,summary in (("tr","R1 2/2 yer","D1 kapı 80 &lt; 90 cm","Mevcut: yardım gereken 3 kişi"),
                                              ("en","R1 2/2 spaces","D1 door 80 &lt; 90 cm","Existing: 3 people need help")):
            r,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(refuge_text,groups["access-existing"])
            self.assertIn(wall,groups["access-existing"])
            self.assertIn("#c00000",groups["access-existing"])
            self.assertIn("B → X 12 m",groups["access-proposed"])
            self.assertIn(summary,groups["access-gaps"])
            self.assertIn(b"access-0-R1",draft)
            for tag in (b"access-proposed",b"access-gaps",b"data-refuge",b"data-origin"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        r,review,draft=run([dict(fixture(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["access"]["status"],"PENDING_ACCESS_DATA")
        self.assertIn(b"access-0-R1",review)
        self.assertNotIn(b"access-0-R1",draft)

    def test_guide_examples(self):
        for name in ("access.md","access.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            self.assertEqual(run(m,base(m[0]["lang"]))[0]["access"]["proposed"],["X"])


if __name__=="__main__":
    unittest.main()

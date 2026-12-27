"""Synthetic fire vehicle routes only. Values are not design values."""
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from vehicle_access import screen_vehicle_access

ROAD = dict(width_m=4,height_m=4.5,load_t=15,axle_t=10,grade_pct=3,clear=True)
SPOT = dict(load_t=15,clear=True,no_parking=True)
TEE = dict(shape="T",arm_m=20,arm_width_m=6,road_m=8)


def site():
    # 1:500, so 10 mm is 5 m. The building is 40 by 20 m. D sees its near sides. X needs two new roads.
    return dict(kind="vehicle",country="TR",regulation="2026",lang="tr",floor="site",drawing="fixture",dimensions="synthetic",rule="fixture",
        mode="analysis",review_label=[40,215],scale_denominator=500,sites_screened=True,
        buildings={"A":{"outline_mm":[[160,120],[240,120],[240,160],[160,160]],"study":True,"sprinklered":False,"hydrants":False}},
        nodes={"E":[60,180],"D":[150,180],"F":[260,180],"X":[260,140]},entries=["E"],
        roads={"R1":dict(ROAD,nodes=["E","D"]),"R2":dict(ROAD,nodes=["D","F"],proposed=True),"R3":dict(ROAD,nodes=["F","X"],proposed=True)},
        bends={"F":{"inner_m":11,"outer_m":15}},turnings={"D":dict(TEE),"X":dict(TEE,proposed=True)},
        positions={"D":dict(SPOT),"X":dict(SPOT)},confirmed=["D"],credited=["D"],eligible=["X"])


class VehicleTest(unittest.TestCase):
    def test_second_position(self):
        r=screen_vehicle_access(site())
        a=r["before"]["buildings"]["A"]
        self.assertEqual((a["limit_m"],a["issues"]),(45,["reach"]))
        self.assertAlmostEqual(a["uncovered_m"],47.3,delta=2.1)
        self.assertEqual((r["proposed"],r["new_roads"],r["new_turnings"],r["status"]),(["X"],["R2","R3"],["X"],"VEHICLE_SCREEN_ONLY"))
        self.assertEqual(r["after_if_installed"]["buildings"]["A"]["uncovered_m"],0)

    def test_distance_goes_around_the_building(self):
        far=screen_vehicle_access(site())["before"]["buildings"]["A"]["farthest"]
        # 142.4 mm around the left and 132.2 mm around the right to the same corner, so they meet at 137.3 mm on the top side.
        self.assertEqual((far["at_mm"][1],far["position"]),(120,"D"))
        self.assertAlmostEqual(far["distance_m"],68.6,delta=1)

    def test_sprinklers_double_the_distance_in_2026_only(self):
        m=site()
        m["buildings"]["A"]["sprinklered"]=True
        r=screen_vehicle_access(m)
        self.assertEqual((r["before"]["buildings"]["A"]["limit_m"],r["proposed"],r["reviews"]),(90,[],["sprinklers:A"]))
        m["regulation"]="2007"
        self.assertEqual(screen_vehicle_access(m)["before"]["buildings"]["A"]["limit_m"],45)

    def test_hydrants_in_2026_only(self):
        m=site()
        m["buildings"]["A"]["hydrants"]=True
        r=screen_vehicle_access(m)
        self.assertEqual((r["before"]["buildings"]["A"]["issues"],r["proposed"],r["reviews"]),([],[],["hydrants:A"]))
        m["regulation"]="2007"
        self.assertEqual(screen_vehicle_access(m)["before"]["buildings"]["A"]["issues"],["reach"])

    def test_road_faults_close_the_road(self):
        for change,fault in (({"width_m":3.9},"width"),({"height_m":4.4},"height"),({"load_t":14},"load"),({"axle_t":9},"load"),
                             ({"grade_pct":6.5},"grade"),({"curve_m":99},"curve"),({"clear":False},"clear"),({"gate_opens":False},"gate")):
            m=site()
            m["roads"]["R1"].update(change)
            r=screen_vehicle_access(m)
            self.assertEqual((r["before"]["roads"]["R1"],r["before"]["positions"]["D"],r["proposed"]),([fault],["no_route"],[]))
            self.assertEqual(r["status"],"VEHICLE_ISSUES_REMAIN")
        m=site()
        m["regulation"]="2007"
        m["roads"]["R1"].update(height_m=4,width_m=8)
        self.assertEqual(screen_vehicle_access(m)["before"]["roads"]["R1"],[])

    def test_dead_ends_2026(self):
        m=site()
        m["turnings"].pop("D")
        s=screen_vehicle_access(m)["before"]
        self.assertEqual((s["dead_ends"],s["positions"]["D"]),([{"end":"D","length_m":45,"roads":["R1"],"issues":["turning"]}],[]))
        m["nodes"]["E"]=[111,180]
        s=screen_vehicle_access(m)["before"]
        self.assertEqual((s["dead_ends"][0]["length_m"],s["dead_ends"][0]["issues"]),(19.5,["dead_end_width"]))
        m["roads"]["R1"]["width_m"]=6
        self.assertEqual(screen_vehicle_access(m)["before"]["dead_ends"][0]["issues"],[])

    def test_turning_areas(self):
        for area,good in ((dict(TEE,arm_m=19.9),False),(dict(TEE,road_m=7),False),(dict(shape="Y",arm_m=20,arm_width_m=6),True),
                          (dict(shape="Y",arm_m=20,arm_width_m=5.9),False),(dict(shape="circle",diameter_m=30,road_m=8),True),
                          (dict(shape="circle",diameter_m=29,road_m=8),False)):
            m=site()
            m["turnings"]["D"]=area
            self.assertEqual(not screen_vehicle_access(m)["before"]["dead_ends"][0]["issues"],good)

    def test_dead_ends_2007(self):
        m=site()
        m["regulation"]="2007"
        self.assertEqual(screen_vehicle_access(m)["before"]["dead_ends"][0]["issues"],["dead_end_width"])
        m["roads"]["R1"]["width_m"]=8
        self.assertEqual(screen_vehicle_access(m)["before"]["dead_ends"][0]["issues"],[])

    def test_loop_is_not_a_dead_end(self):
        m=site()
        m["nodes"]["G"]=[60,250]
        m["entries"]=["E","G"]
        m["roads"]["R4"]=dict(ROAD,nodes=["D","G"])
        m["bends"]["D"]={"inner_m":11,"outer_m":15}
        self.assertEqual(screen_vehicle_access(m)["before"]["dead_ends"],[])

    def test_tight_bend(self):
        m=site()
        m["bends"]["F"]["inner_m"]=10
        r=screen_vehicle_access(m)
        self.assertEqual((r["rejected"],r["bends"]),({"X":["no_route"]},{"F":["bend"]}))
        m["bends"]={}
        with self.assertRaises(ValueError):
            screen_vehicle_access(m)

    def test_position_faults(self):
        m=site()
        m["positions"]["D"]["load_t"]=12
        s=screen_vehicle_access(m)["before"]
        self.assertEqual((s["positions"]["D"],s["buildings"]["A"]["farthest"]),(["load"],None))
        m=site()
        m["positions"]["D"]["no_parking"]=False
        r=screen_vehicle_access(m)
        self.assertEqual((r["before"]["positions"]["D"],r["proposed"],r["status"]),(["no_parking"],["X"],"VEHICLE_ISSUES_REMAIN"))

    def test_walls(self):
        # A garden wall between D and the building makes the hose route longer.
        m=site()
        m["barriers"]={"W":{"line_mm":[[100,170],[230,170]],"weak":False}}
        long=screen_vehicle_access(m)["before"]["buildings"]["A"]["uncovered_m"]
        self.assertGreater(long,60)
        m["barriers"]["W"].update(weak=True,marked=True,clear=True)
        r=screen_vehicle_access(m)
        self.assertEqual(r["before"]["barriers"],{"W":[]})
        self.assertLess(r["before"]["buildings"]["A"]["uncovered_m"],50)
        m["barriers"]["W"].update(marked=False)
        self.assertEqual(screen_vehicle_access(m)["before"]["barriers"],{"W":["marked"]})
        m["barriers"]["W"].update(marked=True,line_mm=[[100,170],[115,170]])
        self.assertEqual(screen_vehicle_access(m)["before"]["barriers"],{"W":["short"]})

    def test_hose_cannot_slip_through_a_wall(self):
        # The wall bends and ends on the building, so only the lower left part stays open to D.
        m=site()
        m["nodes"]["E"]=[135,180]
        def lost(line):
            m["barriers"]={"W":{"line_mm":line,"weak":False}}
            return screen_vehicle_access(m)["before"]["buildings"]["A"]
        ring=lost([[160,140],[130,140],[130,200],[270,200],[270,160],[240,160]])
        # Only the lower side and half of the left side can be reached.
        self.assertAlmostEqual(ring["uncovered_m"],120-40-10,delta=4.1)
        self.assertEqual(ring["farthest"]["position"],"D")

    def test_road_through_a_wall(self):
        m=site()
        m["barriers"]={"W":{"line_mm":[[100,170],[100,190]],"weak":False}}
        s=screen_vehicle_access(m)["before"]
        self.assertEqual((s["roads"]["R1"],s["positions"]["D"]),(["wall"],["no_route"]))
        m["barriers"]["W"].update(weak=True,marked=True,clear=True)
        self.assertEqual(screen_vehicle_access(m)["before"]["roads"]["R1"],[])

    def test_ladder(self):
        m=site()
        m["criteria"]={"basis":"fixture","ladder_min_m":8,"ladder_max_m":12}
        m["buildings"]["A"]["ladder"]=True
        m["positions"]["D"]["ladder"]=True
        m["positions"]["X"]["ladder"]=False
        r=screen_vehicle_access(m)
        self.assertNotIn("ladder",r["before"]["buildings"]["A"]["issues"])
        m["positions"]["D"]["ladder"]=False
        m["positions"]["X"]["ladder"]=True
        r=screen_vehicle_access(m)
        self.assertEqual((r["before"]["buildings"]["A"]["issues"],r["after_if_installed"]["buildings"]["A"]["issues"]),(["reach","ladder"],[]))
        m["criteria"]["ladder_min_m"]=11
        self.assertEqual(screen_vehicle_access(m)["after_if_installed"]["buildings"]["A"]["issues"],["ladder"])

    def test_project_limits_only_tighten(self):
        m=site()
        m["criteria"]={"basis":"fire service","width_m":5}
        self.assertEqual(screen_vehicle_access(m)["before"]["roads"]["R1"],["width"])
        m["criteria"]["width_m"]=3.5
        with self.assertRaises(ValueError):
            screen_vehicle_access(m)

    def test_other_country(self):
        m=site()
        m.update(country="DE",lang="en")
        m.pop("regulation")
        with self.assertRaises((ValueError,KeyError)):
            screen_vehicle_access(m)
        m["criteria"]=dict(basis="fixture",reach_m=30,width_m=3,height_m=3.5,load_t=16,axle_t=10,grade_pct=10,inner_m=10,outer_m=14,dead_end_m=50)
        m["roads"]["R1"]["load_t"]=m["positions"]["D"]["load_t"]=16
        m["turnings"]={}
        s=screen_vehicle_access(m)["before"]
        self.assertEqual((s["buildings"]["A"]["limit_m"],s["roads"]["R1"],s["dead_ends"][0]["issues"]),(30,[],[]))

    def test_invalid_models(self):
        for change in (lambda m:m.update(sites_screened=False),lambda m:m.update(credited=["X"]),lambda m:m.update(entries=[]),lambda m:m.update(entries=["Q"]),
                       lambda m:m["buildings"]["A"].update(study=False),lambda m:m["buildings"]["A"].pop("sprinklered"),
                       lambda m:m["roads"]["R1"].update(nodes=["E","Q"]),lambda m:m["roads"]["R1"].pop("load_t"),lambda m:m["roads"]["R1"].pop("clear"),
                       lambda m:m["nodes"].update(D=[200,140]),lambda m:m["nodes"].update(E=[60,140],D=[300,140]),lambda m:m["positions"].pop("D"),
                       lambda m:m["turnings"].update(D={"shape":"L"}),lambda m:m["turnings"].update(Q=dict(TEE)),
                       lambda m:m["buildings"]["A"].update(ladder=True),lambda m:m.update(max_new_positions=-1),
                       lambda m:m["roads"].update(R9=dict(ROAD,nodes=["D","E"]))):
            m=site()
            change(m)
            with self.assertRaises((ValueError,KeyError)):
                screen_vehicle_access(m)

    def test_layers(self):
        for lang,text in (("tr","Mevcut: ulaşılamayan cephe"),("en","Existing: facade out of reach")):
            r,review,draft=run([dict(site(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(text,groups["vehicle-gaps"])
            self.assertIn("vehicle-1-X",groups["vehicle-proposed"])
            self.assertIn('data-road="R2"',groups["vehicle-proposed"])
            self.assertIn(b"vehicle-0-D",draft)
            for tag in (b"vehicle-proposed",b"vehicle-gaps"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        r,review,draft=run([dict(site(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["vehicle"]["status"],"PENDING_SITE_DATA")
        self.assertIn(b"vehicle-0-D",review)
        self.assertNotIn(b"vehicle-0-D",draft)

    def test_guide_examples(self):
        for name in ("vehicle-access.md","vehicle-access.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            r=run(m,base(m[0]["lang"]))[0]["vehicle"]
            self.assertEqual((r["before"]["buildings"]["A"]["issues"],r["proposed"],r["status"]),(["reach"],["X"],"VEHICLE_SCREEN_ONLY"))


if __name__=="__main__":
    unittest.main()

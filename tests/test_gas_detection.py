"""Synthetic gas detectors and shut-off valves only. Values are not design values."""
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from gas_detection import screen_gas_detection

DET = dict(type="detector",gas="natural",height_cm=290,works=True,ex=True)
VALVE = dict(type="valve",works=True,fail_closed=True,outside=True,reset=True)


def gas():
    # 1:100, so 10 mm is 1 m. The boiler room is 10 by 6 m. D sees L1 only. The second leak point needs X.
    return dict(kind="gas",country="TR",regulation="2026",lang="tr",floor="0",drawing="fixture",dimensions="synthetic",rule="fixture",
        mode="analysis",review_label=[40,190],scale_denominator=100,sites_screened=True,
        criteria={"basis":"fixture","max_distance_m":4,"ceiling_gap_cm":30,"floor_gap_cm":30},
        rooms={"BR":{"type":"boiler","gas":"natural","outline_mm":[[100,90],[200,90],[200,150],[100,150]],"ceiling_cm":300,
                     "vent_top_cm":270,"heat_kw":500,"ventilated":True,"alarm":True,"basement":False}},
        leaks={"L1":{"room":"BR","at_mm":[120,120]},"L2":{"room":"BR","at_mm":[180,120]}},
        nodes={"D":[130,120],"X":[170,120],"Y":[150,120],"V":[60,120]},
        devices={"D":dict(DET,room="BR"),"X":dict(DET,room="BR"),"Y":dict(DET,room="BR"),
                 "V":dict(VALVE,rooms=["BR"],detectors=["D","X","Y"])},
        confirmed=["D","V"],credited=["D","V"],eligible=["X","Y"])


def kitchen(**change):
    m=gas()
    m["rooms"]={"BR":dict(dict(type="kitchen",gas="natural",outline_mm=m["rooms"]["BR"]["outline_mm"],ceiling_cm=300,ventilated=True,
                               alarm=True,basement=False,dwelling=False,listed=False,persons_served=60),**change)}
    return m


class GasTest(unittest.TestCase):
    def test_second_detector(self):
        r=screen_gas_detection(gas())
        s=r["before"]["rooms"]["BR"]
        self.assertEqual((s["detectors"],s["needed"],s["issues"],r["before"]["undetected"]),(["D"],2,["count","coverage"],["L2"]))
        self.assertEqual((r["proposed"],r["status"]),(["X"],"GAS_SCREEN_ONLY"))
        self.assertEqual(r["after_if_installed"]["rooms"]["BR"]["issues"],[])
        self.assertEqual(r["after_if_installed"]["leaks"]["L2"],{"detector":"X","distance_m":1})

    def test_detector_faults(self):
        for change,fault in (({"works":False},"works"),({"ex":False},"ex"),({"gas":"lpg"},"gas"),({"height_cm":269},"height"),
                             ({"height_cm":301},"height")):
            m=gas()
            m["devices"]["D"].update(change)
            s=screen_gas_detection(m)["before"]
            self.assertEqual((s["devices"]["D"],s["undetected"]),([fault],["L1","L2"]))
        m=gas()
        m["criteria"]["ceiling_gap_cm"]=60
        m["devices"]["D"]["height_cm"]=265
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],["vent"])
        m=gas()
        m["criteria"]["max_alarm_lel"]=20
        m["devices"]["D"]["alarm_lel"]=25
        m["devices"]["X"]["alarm_lel"]=m["devices"]["Y"]["alarm_lel"]=10
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],["threshold"])

    def test_lpg_is_detected_low(self):
        m=gas()
        m["rooms"]["BR"].update(gas="lpg")
        for k in "DXY":
            m["devices"][k].update(gas="lpg",height_cm=30)
        m["devices"]["V"]["entrance"]=True
        self.assertEqual(screen_gas_detection(m)["before"]["rooms"]["BR"]["needed"],1)
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],[])
        m["devices"]["D"]["height_cm"]=31
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],["height"])
        m["devices"]["V"]["entrance"]=False
        self.assertIn("valve",screen_gas_detection(m)["before"]["rooms"]["BR"]["issues"])
        m["rooms"]["BR"]["basement"]=True
        self.assertIn("lpg_basement",screen_gas_detection(m)["before"]["rooms"]["BR"]["issues"])

    def test_valve_faults(self):
        for key in ("works","fail_closed","outside"):
            m=gas()
            m["devices"]["V"][key]=False
            r=screen_gas_detection(m)
            self.assertEqual((r["before"]["devices"]["V"],r["after_if_installed"]["rooms"]["BR"]["issues"]),([key],["valve"]))
        m=gas()
        m["devices"]["V"]["reset"]=False
        r=screen_gas_detection(m)
        self.assertEqual((r["after_if_installed"]["rooms"]["BR"]["issues"],r["after_if_installed"]["flags"],r["status"]),([],["V"],"GAS_ISSUES_REMAIN"))
        m=gas()
        m["devices"]["V"]["detectors"]=["D"]
        self.assertEqual(screen_gas_detection(m)["after_if_installed"]["rooms"]["BR"]["issues"],["valve"])
        m["devices"]["X"]["valves"]=["V"]
        self.assertEqual(screen_gas_detection(m)["after_if_installed"]["rooms"]["BR"]["issues"],[])

    def test_new_valve(self):
        m=gas()
        m.update(confirmed=["D"],credited=["D"],eligible=["X","V"])
        self.assertEqual(screen_gas_detection(m)["proposed"],["V","X"])
        m["max_new_devices"]=1
        r=screen_gas_detection(m)
        self.assertEqual((r["proposed"],r["status"]),(["X"],"GAS_ISSUES_REMAIN"))

    def test_rejected_candidate(self):
        m=gas()
        m["devices"]["X"]["height_cm"]=150
        r=screen_gas_detection(m)
        self.assertEqual((r["rejected"],r["proposed"]),({"X":["height"]},["Y"]))

    def test_wall_blocks_detection(self):
        # An L-shaped room. The straight line from D to the leak leaves the room.
        m=gas()
        m["rooms"]["BR"]["outline_mm"]=[[100,90],[200,90],[200,150],[170,150],[170,100],[130,100],[130,150],[100,150]]
        m["leaks"]={"L":{"room":"BR","at_mm":[180,120]}}
        m["nodes"].update(D=[120,120],X=[185,120],Y=[150,95])
        m["criteria"]["max_distance_m"]=9
        r=screen_gas_detection(m)
        self.assertEqual((r["before"]["undetected"],r["proposed"]),(["L"],["X"]))

    def test_minimum_distance(self):
        m=gas()
        m["criteria"]["min_distance_m"]=1.5
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],["near"])

    def test_room_faults(self):
        for key,issue in (("ventilated","ventilation"),("alarm","alarm")):
            m=gas()
            m["rooms"]["BR"][key]=False
            r=screen_gas_detection(m)
            self.assertEqual((r["after_if_installed"]["rooms"]["BR"]["issues"],r["status"]),([issue],"GAS_ISSUES_REMAIN"))
        m=gas()
        m["rooms"]["BR"]["heat_kw"]=2000
        with self.assertRaises(ValueError):
            screen_gas_detection(m)
        m["rooms"]["BR"]["integrated"]=False
        self.assertIn("integrated",screen_gas_detection(m)["before"]["rooms"]["BR"]["issues"])

    def test_kitchen_duty(self):
        def required(regulation="2026",**change):
            m=kitchen(**change)
            m["regulation"]=regulation
            s=screen_gas_detection(m)["before"]["rooms"]["BR"]
            return s["required"],s["valve_required"]
        self.assertEqual(required(),(True,True))
        self.assertEqual(required(persons_served=50),(False,False))
        self.assertEqual(required("2007"),(False,False))
        self.assertEqual(required("2007",persons_served=101),(True,True))
        self.assertEqual(required(persons_served=10,listed=True),(True,True))
        self.assertEqual(required(dwelling=True),(False,False))
        self.assertEqual(required(persons_served=10,gas="lpg",industrial=True),(True,False))
        self.assertEqual(required(persons_served=10,gas="lpg",industrial=False,basement=True),(True,True))

    def test_room_without_duty(self):
        m=kitchen(persons_served=20)
        m.update(confirmed=[],credited=[],eligible=["X"])
        r=screen_gas_detection(m)
        self.assertEqual((r["proposed"],r["before"]["rooms"]["BR"]["issues"],r["advice"],r["status"]),([],[],["BR"],"GAS_SCREEN_ONLY"))
        m["rooms"]["BR"]["required"]=True
        self.assertEqual(screen_gas_detection(m)["proposed"],["X"])

    def test_filling_station(self):
        m=gas()
        m["rooms"]={"BR":{"type":"dispenser","gas":"lpg","outline_mm":m["rooms"]["BR"]["outline_mm"],"alarm":True,"power_cut":True}}
        for k in "DXY":
            m["devices"][k].update(gas="lpg",height_cm=20)
        m["devices"]["V"]["remote"]=True
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],[])
        m["devices"]["D"]["height_cm"]=21
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["D"],["height"])
        m["rooms"]["BR"]["power_cut"]=False
        self.assertIn("power_cut",screen_gas_detection(m)["before"]["rooms"]["BR"]["issues"])
        m["devices"]["V"]["remote"]=False
        self.assertEqual(screen_gas_detection(m)["before"]["devices"]["V"],["remote"])

    def test_other_country(self):
        m=gas()
        m.update(country="DE",lang="en")
        m.pop("regulation")
        m["rooms"]["BR"]={k:m["rooms"]["BR"][k] for k in ("type","gas","outline_mm","ceiling_cm")}
        with self.assertRaises(ValueError):
            screen_gas_detection(m)
        m["rooms"]["BR"].update(required=True,min_detectors=2,valve=False)
        s=screen_gas_detection(m)["before"]["rooms"]["BR"]
        self.assertEqual((s["needed"],s["issues"]),(2,["count","coverage"]))

    def test_invalid_models(self):
        for change in (lambda m:m.update(sites_screened=False),lambda m:m.update(credited=["X"]),lambda m:m.update(rooms={}),
                       lambda m:m.update(leaks={}),lambda m:m["criteria"].update(basis=" "),lambda m:m["criteria"].pop("max_distance_m"),
                       lambda m:m["criteria"].pop("ceiling_gap_cm"),lambda m:m["criteria"].update(min_distance_m=5),
                       lambda m:m["rooms"]["BR"].update(type="attic"),lambda m:m["rooms"]["BR"].update(gas="town"),
                       lambda m:m["rooms"]["BR"].pop("ceiling_cm"),lambda m:m["rooms"]["BR"].update(required=False),
                       lambda m:m["rooms"]["BR"].update(min_detectors=1),lambda m:m["rooms"]["BR"].pop("alarm"),
                       lambda m:m["leaks"]["L1"].update(at_mm=[90,120]),lambda m:m["leaks"]["L1"].update(room="Z"),
                       lambda m:m["nodes"].update(D=[90,120]),lambda m:m["devices"].pop("D"),lambda m:m["devices"]["D"].update(type="fan"),
                       lambda m:m["devices"]["V"].update(rooms=[]),lambda m:m["devices"]["V"].update(detectors=["Z"]),
                       lambda m:m["devices"]["D"].update(valves=["X"]),lambda m:m["devices"]["V"].pop("fail_closed"),
                       lambda m:m["nodes"].update(V=[150,130]),lambda m:m.update(max_new_devices=-1)):
            m=gas()
            change(m)
            with self.assertRaises((ValueError,KeyError)):
                screen_gas_detection(m)

    def test_layers(self):
        for lang,text in (("tr","Mevcut: eksik mahal 1/1 • algılanmayan kaçak noktası 1/2"),("en","Existing: rooms with faults 1/1 • leak points not covered 1/2")):
            r,review,draft=run([dict(gas(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(text,groups["gas-gaps"])
            self.assertIn("gas-1-X",groups["gas-proposed"])
            self.assertIn(b"gas-0-V",draft)
            for tag in (b"gas-proposed",b"gas-gaps"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        r,review,draft=run([dict(gas(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["gas"]["status"],"PENDING_SITE_DATA")
        self.assertIn(b"gas-0-D",review)
        self.assertNotIn(b"gas-0-D",draft)

    def test_guide_examples(self):
        for name in ("gas-detection.md","gas-detection.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            r=run(m,base(m[0]["lang"]))[0]["gas"]
            self.assertEqual((r["before"]["undetected"],r["proposed"],r["status"]),(["L2"],["X"],"GAS_SCREEN_ONLY"))


if __name__=="__main__":
    unittest.main()

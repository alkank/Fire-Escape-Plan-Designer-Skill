"""Synthetic AED and first aid points only. Values are not design values."""
import copy
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from first_aid import aed_duty, screen_first_aid

GOOD = dict(ready=True,openable=True,always=True,clear_of_hazard=True,visible=True,reachable=True,sign=True,
            cabinet=True,alarm=True,instructions=True,pediatric=True,registered=True)
KIT = dict(ready=True,openable=True,always=True,visible=True,reachable=True,sign=True,phones=True)


def aed():
    # 1:1000, so 1 mm is 1 m. K covers 180 m in 3 minutes at 60 m/min. B is 210 m away.
    return dict(kind="aed",country="TR",lang="tr",floor="1",drawing="fixture",dimensions="synthetic",rule="fixture",
        mode="analysis",review_label=[250,180],scale_denominator=1000,verified_network=True,sites_screened=True,
        criteria={"max_minutes":3,"walk_m_per_min":60,"basis":"fixture"},
        nodes={"A":[50,100],"K":[90,100],"C":[200,100],"X":[250,100],"B":[300,100]},
        links=[["A","K",40],["K","C",110],["C","X",50],["X","B",50]],
        confirmed=["K"],credited=["K"],eligible=["X"],devices={"K":dict(GOOD),"X":dict(GOOD)},
        building={"type":"workplace","persons":600,"floors":1,"devices_elsewhere":0})


def aid():
    m=aed()
    m.update(kind="aid",criteria={"max_walk_m":180,"basis":"fixture"},devices={"K":dict(KIT),"X":dict(KIT)},
             building={"hazard":"hazardous","persons":31,"first_aiders":3})
    return m


class FirstAidTest(unittest.TestCase):
    def test_gap_adds_a_device(self):
        for m in (aed(),aid()):
            r=screen_first_aid(m)
            self.assertEqual((r["before"]["uncovered_m"],r["before"]["farthest"]["distance_m"]),(30,210))
            self.assertEqual([(g["link"],g["from_m"],g["to_m"]) for g in r["before"]["gaps"]],[(["X","B"],20,50)])
            after=r["after_if_installed"]
            self.assertEqual((r["proposed"],after["uncovered_m"],after["farthest"]["distance_m"]),(["X"],0,80))
            self.assertTrue(r["status"].endswith("_SCREEN_ONLY"))

    def test_time_criteria(self):
        r=screen_first_aid(aed())
        self.assertEqual((r["limit_m"],r["before"]["farthest"]["minutes"]),(180,3.5))
        for change,limit in (({"delay_s":30},150),({"round_trip":True},90),({"max_minutes":2},120)):
            m=aed()
            m["criteria"].update(change)
            self.assertEqual(screen_first_aid(m)["limit_m"],limit)
        m=aed()
        m["criteria"].update(delay_s=30)
        self.assertEqual(screen_first_aid(m)["before"]["farthest"]["minutes"],4)

    def test_device_faults(self):
        for key in ("ready","openable","always","clear_of_hazard"):
            m=aed()
            m["devices"]["K"][key]=False
            s=screen_first_aid(m)["before"]
            self.assertEqual((s["devices"]["K"],s["uncovered_m"],s["issues"]),([key],250,["count","no_device"]))
        for key in ("visible","reachable","sign","cabinet","alarm","instructions","pediatric","registered"):
            m=aed()
            m["devices"]["K"][key]=False
            r=screen_first_aid(m)
            self.assertEqual((r["before"]["devices"]["K"],r["before"]["uncovered_m"]),([key],30))
            self.assertEqual((r["after_if_installed"]["flags"],r["status"]),(["K"],"AED_ISSUES_REMAIN"))
        m=aid()
        m["devices"]["K"]["phones"]=False
        self.assertEqual(screen_first_aid(m)["before"]["devices"]["K"],["phones"])

    def test_faulty_candidate_is_rejected(self):
        m=aed()
        m["devices"]["X"]={k:True for k in ("always","clear_of_hazard","visible","reachable")}
        self.assertEqual(screen_first_aid(m)["proposed"],["X"])
        m["devices"]["X"]["visible"]=False
        r=screen_first_aid(m)
        self.assertEqual((r["proposed"],r["rejected"],r["status"]),([],{"X":["visible"]},"AED_ISSUES_REMAIN"))

    def test_fewest_devices(self):
        # Greedy choice of the middle point would need three devices.
        m=aid()
        m.update(nodes={k:[x,100] for k,x in (("A",50),("P",80),("M",110),("Q",140),("B",170))},
                 links=[["A","P",30],["P","M",30],["M","Q",30],["Q","B",30]],confirmed=[],credited=[],
                 eligible=["P","M","Q"],devices={k:dict(KIT) for k in "PMQ"})
        m["criteria"]["max_walk_m"]=30
        self.assertEqual(screen_first_aid(m)["proposed"],["P","Q"])
        m["max_new_devices"]=1
        r=screen_first_aid(m)
        self.assertEqual((len(r["proposed"]),r["after_if_installed"]["uncovered_m"]),(1,60))

    def test_device_on_another_floor(self):
        m=aed()
        m.update(confirmed=[],credited=[],eligible=[],elsewhere={"C":{"device":"OED-2","floor":"2","distance_m":25}})
        m["building"]["devices_elsewhere"]=1
        s=screen_first_aid(m)["before"]
        self.assertEqual((s["uncovered_m"],s["farthest"]["distance_m"],s["farthest"]["device"],s["issues"]),(0,175,"OED-2",[]))
        m["building"]["devices_elsewhere"]=0
        with self.assertRaises(ValueError):
            screen_first_aid(m)

    def test_duty_in_turkey(self):
        for b,due,needed in (
                (dict(type="workplace",persons=99),None,1),(dict(type="workplace",persons=100),2028,1),
                (dict(type="workplace",persons=200),2027,1),(dict(type="workplace",persons=500),2026,1),
                (dict(type="workplace",persons=1001),2026,2),
                (dict(type="workplace",persons=150,campus_area_m2=100001),2028,3),
                (dict(type="hotel",beds=100),None,1),(dict(type="hotel",beds=101),2027,1),
                (dict(type="hotel",beds=500),2027,1),(dict(type="hotel",beds=501),2026,2),
                (dict(type="dormitory",beds=100),2027,1),(dict(type="dormitory",beds=500),2026,1),
                (dict(type="sports",area_m2=10001,seats=0,stands=0),2026,3),
                (dict(type="sports",area_m2=4000,seats=10001,stands=4),2026,4),
                (dict(type="sports",area_m2=5001,seats=0,stands=0),2027,1),
                (dict(type="sports",area_m2=900,seats=1000,stands=1),None,1),
                (dict(type="fitness",area_m2=800),None,1),(dict(type="fitness",area_m2=801),2026,1),
                (dict(type="fitness",area_m2=2001,floors=2),2026,2),
                (dict(type="mall",sales_area_m2=5001,area_m2=20001),2026,3),
                (dict(type="mall",sales_area_m2=5000,area_m2=20001),None,1),
                (dict(type="worship",area_m2=10000),2027,1),
                (dict(type="terminal",listed=True,platforms=51,area_m2=9000),2026,2),
                (dict(type="terminal",listed=False,platforms=51,area_m2=9000),None,1),
                (dict(type="event",persons=1001),2026,2),(dict(type="petrol"),2028,1),
                (dict(type="workplace",persons=600,floors=7),2026,3),(dict(type="other",floors=4),None,2)):
            d=aed_duty(dict(dict(floors=1),**b))
            self.assertEqual((d["due"],d["needed"]),(due,needed),b)

    def test_building_count(self):
        m=aed()
        m["building"].update(persons=2500)
        r=screen_first_aid(m)
        self.assertEqual([(s["have"],s["needed"],s["issues"]) for s in (r["before"],r["after_if_installed"])],
                         [(1,3,["count"]),(2,3,["count"])])
        self.assertEqual((r["due"],r["status"]),("2026-12-31","AED_ISSUES_REMAIN"))

    def test_first_aiders(self):
        for hazard,persons,needed in (("low",20,1),("low",21,2),("hazardous",31,3),("very_hazardous",31,4)):
            m=aid()
            m["building"]=dict(hazard=hazard,persons=persons,first_aiders=needed)
            self.assertEqual((screen_first_aid(m)["before"]["needed"],screen_first_aid(m)["before"]["issues"]),(needed,[]))
            m["building"]["first_aiders"]=needed-1
            self.assertEqual(screen_first_aid(m)["before"]["issues"],["first_aiders"])

    def test_other_country(self):
        m=aed()
        m.update(country="DE",lang="en",building={"min_devices":2,"devices_elsewhere":0})
        m["criteria"].update(max_minutes=4,required=["sign"])
        m["devices"]["K"].update(registered=False)
        s=screen_first_aid(m)["before"]
        self.assertEqual((s["devices"]["K"],s["needed"],s["issues"]),([],2,["count"]))
        m["devices"]["K"]["sign"]=False
        self.assertEqual(screen_first_aid(m)["before"]["devices"]["K"],["sign"])

    def test_invalid_models(self):
        def broken(change,make=aed):
            m=copy.deepcopy(make())
            change(m)
            with self.assertRaises((ValueError,KeyError)):
                screen_first_aid(m)
        for change in (lambda m:m["criteria"].update(max_minutes=4),lambda m:m["criteria"].pop("walk_m_per_min"),
                       lambda m:m["criteria"].update(basis=" "),lambda m:m["criteria"].update(max_walk_m=300),
                       lambda m:m["criteria"].update(delay_s=180),lambda m:m["criteria"].update(required=[]),
                       lambda m:m["criteria"].update(walk_m_per_min=0),lambda m:m.update(verified_network=False),
                       lambda m:m.update(sites_screened=False),lambda m:m.update(credited=["X"]),
                       lambda m:m["devices"].pop("K"),lambda m:m["devices"]["K"].pop("ready"),
                       lambda m:m["links"].__setitem__(0,["A","K",20]),lambda m:m["building"].pop("persons"),
                       lambda m:m["building"].update(type="castle"),lambda m:m["building"].update(floors=0),
                       lambda m:m.update(elsewhere={"Z":{"device":"D","floor":"2","distance_m":5}}),
                       lambda m:m.update(max_new_devices=-1)):
            broken(change)
        broken(lambda m:m["criteria"].pop("max_walk_m"),aid)
        broken(lambda m:m["building"].update(hazard="none"),aid)

    def test_layers(self):
        for lang,summary,far in (("tr","Mevcut: OED 1/1 • 30 m yol 3 dk dışında","en uzak nokta 210 m, 3,5 dk"),
                                 ("en","Existing: AED 1/1 • 30 m of route beyond 3 min","farthest point 210 m, 3.5 min")):
            r,review,draft=run([dict(aed(),lang=lang),dict(aid(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(summary,groups["aed-gaps"])
            self.assertIn(far,groups["aed-gaps"])
            self.assertIn("aed-1-X",groups["aed-proposed"])
            self.assertIn("aid-1-X",groups["aid-proposed"])
            self.assertIn(b"aed-0-K",draft)
            for tag in (b"aed-proposed",b"aed-gaps",b"aid-gaps"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        for m in (aed(),aid()):
            r,review,draft=run([dict(m,mode="inventory",eligible=[],credited=[],verified_network=False)],base("tr"))
            self.assertEqual(r[m["kind"]]["status"],"PENDING_"+m["kind"].upper()+"_DATA")
            self.assertIn((m["kind"]+"-0-K").encode(),review)
            self.assertNotIn((m["kind"]+"-0-K").encode(),draft)

    def test_guide_examples(self):
        for name in ("first-aid.md","first-aid.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            r=run(m,base(m[0]["lang"]))[0]
            self.assertEqual((r["aed"]["proposed"],r["aid"]["proposed"]),(["X"],["Y"]))


if __name__=="__main__":
    unittest.main()

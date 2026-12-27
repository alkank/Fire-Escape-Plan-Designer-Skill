"""Synthetic cut-off points only. Values are not design values."""
import copy
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from cutoffs import screen_cutoffs

OK = dict(works=True,openable=True,clear=True,sign=True,status=True)


def cutoff():
    # 1:1000, so 1 mm is 1 m. E is the entrance. The boiler room spans x 140 to 180. No cut-off isolates the solar panels.
    return dict(kind="cutoff",country="TR",regulation="2026",lang="tr",floor="0",drawing="fixture",dimensions="synthetic",rule="fixture",
        mode="analysis",review_label=[40,170],scale_denominator=1000,verified_network=True,sites_screened=True,
        criteria={"basis":"fixture","max_walk_m":100},seismic_class="1",arrivals=["E"],
        nodes={"E":[50,100],"M":[80,100],"G":[110,100],"B":[160,100],"S":[110,70],"T":[230,100]},
        links=[["E","M",30],["M","G",30],["G","B",50],["G","S",30],["B","T",70]],
        rooms={"BR":{"outline_mm":[[140,80],[180,80],[180,120],[140,120]]}},
        supplies={"MAINS":{"type":"mains"},"GAS":{"type":"gas","seismic_shutoff":True},
                  "BGAS":{"type":"boiler_gas","room":"BR","plate_at_entrance":True},"BPOW":{"type":"boiler_power","room":"BR"},
                  "GEN":{"type":"generator"},"PV":{"type":"solar","plan_posted":True}},
        points={"M":dict(OK,isolates=["MAINS","BPOW"]),"G":dict(OK,isolates=["GAS","BGAS","GEN"]),
                "S":dict(OK,isolates=["PV"],fire_safe=True)},
        loads={"PUMP":{"type":"pump","supplies":["MAINS","GEN"]},"EL":{"type":"emergency_lighting","supplies":["MAINS"],"battery":True}},
        confirmed=["M","G"],credited=["M","G"],eligible=["S"])


class CutoffTest(unittest.TestCase):
    def test_live_supply_gets_a_point(self):
        r=screen_cutoffs(cutoff())
        self.assertEqual((r["before"]["live"],r["proposed"],r["after_if_installed"]["live"]),(["PV"],["S"],[]))
        self.assertEqual((r["before"]["points"]["M"]["walk_m"],r["after_if_installed"]["points"]["S"]["walk_m"]),(30,90))
        self.assertEqual(r["status"],"CUTOFF_SCREEN_ONLY")

    def test_unusable_point(self):
        for key in ("works","openable","clear"):
            m=cutoff()
            m["points"]["M"][key]=False
            s=screen_cutoffs(m)["before"]
            self.assertEqual((s["live"],s["points"]["M"]["faults"]),(["BPOW","MAINS","PV"],[key]))

    def test_correctable_faults(self):
        for key in ("sign","status"):
            m=cutoff()
            m["points"]["M"][key]=False
            r=screen_cutoffs(m)
            self.assertEqual((r["before"]["live"],r["before"]["points"]["M"]["faults"]),(["PV"],[key]))
            self.assertEqual((r["after_if_installed"]["flags"],r["status"]),(["M"],"CUTOFF_ISSUES_REMAIN"))

    def test_boiler_room(self):
        # A point in the room is lost for the boiler supplies only. T can only be reached through the room.
        for spot,fault in (("B","inside_room"),("T","through_room")):
            m=cutoff()
            m["points"][spot]=dict(OK,isolates=["BPOW","GEN"])
            m["points"]["M"]["isolates"]=["MAINS"]
            m["criteria"].pop("max_walk_m")
            m.update(confirmed=["M","G",spot],credited=["M","G",spot])
            s=screen_cutoffs(m)["before"]
            self.assertEqual(s["live"],["BPOW","PV"])
            self.assertEqual(s["supplies"]["BPOW"]["faults"],{spot:[fault]})
            self.assertEqual(s["supplies"]["GEN"]["points"],["G",spot] if spot>"G" else [spot,"G"])

    def test_room_on_another_floor(self):
        m=cutoff()
        m["supplies"]["BPOW"].pop("room")
        with self.assertRaises(ValueError):
            screen_cutoffs(m)
        m["points"]["M"]["outside_room"]=False
        self.assertEqual(screen_cutoffs(m)["before"]["supplies"]["BPOW"]["faults"],{"M":["inside_room"]})
        m["points"]["M"]["outside_room"]=True
        self.assertEqual(screen_cutoffs(m)["before"]["live"],["PV"])

    def test_point_on_another_floor(self):
        m=cutoff()
        m["points"]["S"].update(floor="-1",extra_m=15)
        self.assertEqual(screen_cutoffs(m)["proposed"],[])
        self.assertEqual(screen_cutoffs(m)["rejected"],{"S":["walk"]})
        m["criteria"]["max_walk_m"]=105
        self.assertEqual(screen_cutoffs(m)["after_if_installed"]["points"]["S"]["walk_m"],105)

    def test_walk_limit(self):
        m=cutoff()
        m["criteria"]["max_walk_m"]=59
        s=screen_cutoffs(m)["before"]
        self.assertEqual((s["points"]["G"]["faults"],s["live"]),(["walk"],["BGAS","GAS","GEN","PV"]))
        m["criteria"].pop("max_walk_m")
        self.assertEqual(screen_cutoffs(m)["before"]["live"],["PV"])

    def test_fire_loads_stay_on(self):
        m=cutoff()
        m["points"]["M"]["isolates"].append("GEN")
        r=screen_cutoffs(m)
        self.assertEqual((r["before"]["points"]["M"]["cuts"],r["before"]["flags"],r["status"]),(["PUMP"],["M"],"CUTOFF_ISSUES_REMAIN"))
        for change in (lambda:m["points"]["M"].update(fire_service_only=True),lambda:m["loads"]["PUMP"].update(upstream_of=["M"]),
                       lambda:m["loads"]["PUMP"].update(battery=True)):
            old=copy.deepcopy(m)
            change()
            self.assertEqual(screen_cutoffs(m)["before"]["flags"],[])
            m.update(old)
            m["loads"]["PUMP"]=old["loads"]["PUMP"]
        self.assertEqual(screen_cutoffs(cutoff())["before"]["lost_if_all"],["PUMP"])

    def test_candidate_that_cuts_the_pump_is_rejected(self):
        m=cutoff()
        m["points"]["S"]["isolates"]=["PV","MAINS","GEN"]
        r=screen_cutoffs(m)
        self.assertEqual((r["proposed"],r["rejected"]),([],{"S":["fire_loads"]}))

    def test_fewest_points(self):
        m=cutoff()
        m.update(confirmed=[],credited=[],eligible=["M","G","S","T"])
        m["points"].update(M=dict(OK,isolates=["MAINS","PV"],fire_safe=True),T=dict(OK,isolates=["MAINS"]),
                           G=dict(OK,isolates=["GAS","BGAS","GEN","BPOW"]))
        self.assertEqual(screen_cutoffs(m)["proposed"],["G","M"])
        m["max_new_points"]=1
        r=screen_cutoffs(m)
        self.assertEqual((r["proposed"],r["after_if_installed"]["live"]),(["G"],["MAINS","PV"]))

    def test_supply_rules_in_turkey(self):
        for supply,key,issue in (("GAS","seismic_shutoff","seismic"),("BGAS","plate_at_entrance","plate"),("PV","plan_posted","plan")):
            m=cutoff()
            m["supplies"][supply][key]=False
            r=screen_cutoffs(m)
            self.assertIn(issue,r["before"]["supplies"][supply]["issues"])
            self.assertEqual(r["status"],"CUTOFF_ISSUES_REMAIN")
            m["supplies"][supply].pop(key)
            with self.assertRaises(ValueError):
                screen_cutoffs(m)
        m=cutoff()
        m["supplies"]["GAS"].pop("seismic_shutoff")
        m["seismic_class"]="3"
        self.assertEqual(screen_cutoffs(m)["before"]["supplies"]["GAS"]["issues"],[])
        m=cutoff()
        m["points"]["S"]["fire_safe"]=False
        self.assertEqual(screen_cutoffs(m)["rejected"],{"S":["exposed"]})
        m=cutoff()
        m["supplies"]["TANK"]={"type":"lpg"}
        m["points"]["G"].update(isolates=["GAS","BGAS","GEN","TANK"],remote=False)
        self.assertEqual(screen_cutoffs(m)["before"]["supplies"]["TANK"]["faults"],{"G":["remote"]})

    def test_old_regulation(self):
        m=cutoff()
        m["regulation"]="2007"
        m.pop("seismic_class")
        with self.assertRaises(ValueError):
            screen_cutoffs(m)
        m["seismic_required"]=False
        m["supplies"]["GAS"].pop("seismic_shutoff")
        m["supplies"]["PV"].pop("plan_posted")
        m["points"]["S"].pop("fire_safe")
        self.assertEqual(screen_cutoffs(m)["proposed"],["S"])
        m["supplies"]["TANK"]={"type":"lpg"}
        m["points"]["G"]["isolates"].append("TANK")
        with self.assertRaises(ValueError):
            screen_cutoffs(m)

    def test_gas_company_rules(self):
        m=cutoff()
        m["criteria"].update(gas_outside=True,gas_height_cm=[180,210])
        m["points"]["G"].update(outside=True,height_cm=200)
        self.assertEqual(screen_cutoffs(m)["before"]["points"]["G"]["faults"],[])
        m["points"]["G"].update(outside=False,height_cm=150)
        s=screen_cutoffs(m)["before"]
        self.assertEqual((s["supplies"]["GAS"]["faults"],s["points"]["G"]["faults"]),({"G":["indoors"]},["height"]))
        self.assertIn("GAS",s["live"])
        self.assertNotIn("BGAS",s["live"])

    def test_other_country(self):
        m=cutoff()
        m.update(country="DE",lang="en")
        for key in ("regulation","seismic_class"):
            m.pop(key)
        for s in m["supplies"].values():
            for key in ("seismic_shutoff","plate_at_entrance","plan_posted"):
                s.pop(key,None)
        m["points"]["S"].pop("fire_safe")
        self.assertEqual(screen_cutoffs(m)["proposed"],["S"])

    def test_invalid_models(self):
        for change in (lambda m:m.update(verified_network=False),lambda m:m.update(sites_screened=False),
                       lambda m:m.update(credited=["S"]),lambda m:m.update(arrivals=[]),lambda m:m.update(arrivals=["Z"]),
                       lambda m:m["criteria"].update(basis=""),lambda m:m["criteria"].update(max_walk_m=0),
                       lambda m:m["criteria"].update(gas_height_cm=[210,180]),
                       lambda m:m["points"].pop("M"),lambda m:m["points"]["M"].pop("works"),
                       lambda m:m["points"]["M"].update(isolates=[]),lambda m:m["points"]["M"].update(isolates=["X"]),
                       lambda m:m["points"]["M"].update(floor="-1"),lambda m:m["points"]["M"].update(extra_m=5),
                       lambda m:m["supplies"]["PV"].update(type="wind"),lambda m:m.update(supplies={}),
                       lambda m:m["supplies"]["BPOW"].update(room="Z"),lambda m:m["loads"]["PUMP"].update(supplies=[]),
                       lambda m:m["loads"]["PUMP"].update(type="tv"),lambda m:m["loads"]["PUMP"].update(upstream_of=["Z"]),
                       lambda m:m.pop("loads"),lambda m:m.update(seismic_class="9"),lambda m:m.pop("seismic_class"),
                       lambda m:m["links"].__setitem__(0,["E","M",20]),lambda m:m.update(max_new_points=-1)):
            m=cutoff()
            change(m)
            with self.assertRaises((ValueError,KeyError)):
                screen_cutoffs(m)

    def test_layers(self):
        for lang,text,live in (("tr","Mevcut: 6 kaynağın 1 tanesi kesilemiyor","Güneş paneli"),
                               ("en","Existing: 1 of 6 supplies cannot be cut off","Solar panels")):
            r,review,draft=run([dict(cutoff(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(text,groups["cutoff-gaps"])
            self.assertIn(live,groups["cutoff-gaps"])
            self.assertIn("cutoff-1-S",groups["cutoff-proposed"])
            self.assertIn(b"cutoff-0-M",draft)
            for tag in (b"cutoff-proposed",b"cutoff-gaps"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        r,review,draft=run([dict(cutoff(),mode="inventory",eligible=[],credited=[],verified_network=False)],base("tr"))
        self.assertEqual(r["cutoff"]["status"],"PENDING_SITE_DATA")
        self.assertIn(b"cutoff-0-M",review)
        self.assertNotIn(b"cutoff-0-M",draft)

    def test_guide_examples(self):
        for name in ("cutoffs.md","cutoffs.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            r=run(m,base(m[0]["lang"]))[0]["cutoff"]
            self.assertEqual((r["before"]["live"],r["proposed"],r["status"]),(["PV"],["S"],"CUTOFF_SCREEN_ONLY"))


if __name__=="__main__":
    unittest.main()

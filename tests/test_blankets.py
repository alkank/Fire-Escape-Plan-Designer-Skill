"""Synthetic fire blankets only. Values are not design values."""
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from blankets import screen_blankets

SET = dict(room="K",size_cm=[120,120],max_oil_l=3,hand_height_cm=150,ready=True,clear=True,standard=True,inspected=True,visible=True,sign=True)


def kitchen():
    # 1:100, so 10 mm is 1 m. The hob H is 3 m from B. The bench W is 12 m from B along the network and 2 m from X.
    return dict(kind="blanket",country="TR",regulation="2026",lang="tr",floor="0",drawing="fixture",dimensions="synthetic",rule="fixture",
        mode="analysis",review_label=[40,190],scale_denominator=100,sites_screened=True,survey_date="2026-12-27",
        criteria={"basis":"fixture","max_walk_m":10,"min_from_source_m":1,"hand_height_cm":[140,160],"overlap_cm":15},
        rooms={"K":{"outline_mm":[[80,90],[240,90],[240,150],[80,150]]}},
        risks={"H":{"room":"K","at":"h","type":"cooking","size_cm":[30,30],"oil_l":2,"suitable":True,"extinguisher":True},
               "W":{"room":"K","at":"w","type":"bench","size_cm":[60,60],"suitable":True,"extinguisher":True}},
        nodes={"B":[100,120],"h":[130,120],"w":[220,120],"X":[220,100],"Y":[220,145]},
        links=[["B","h",3],["h","w",9],["w","X",2],["w","Y",2.5]],
        devices={"B":dict(SET,replace_by="2030-01-01"),"X":dict(SET),"Y":dict(SET)},
        confirmed=["B"],credited=["B"],eligible=["X","Y"])


class BlanketTest(unittest.TestCase):
    def test_nearest_blanket(self):
        r=screen_blankets(kitchen())
        self.assertEqual(r["before"]["risks"]["H"],{"device":"B","distance_m":3,"route":["h","B"],"reasons":[]})
        self.assertEqual((r["before"]["uncovered"],r["before"]["risks"]["W"]["reasons"]),(["W"],["walk"]))
        self.assertEqual((r["proposed"],r["after_if_installed"]["uncovered"],r["status"]),(["X"],[],"BLANKET_SCREEN_ONLY"))
        self.assertEqual(r["after_if_installed"]["risks"]["W"]["device"],"X")

    def test_unusable_blankets(self):
        for key in ("ready","clear","standard"):
            m=kitchen()
            m["devices"]["B"][key]=False
            s=screen_blankets(m)["before"]
            self.assertEqual((s["devices"]["B"],s["uncovered"],s["risks"]["H"]["reasons"]),([key],["H","W"],["no_device"]))
        m=kitchen()
        m["devices"]["B"]["replace_by"]="2026-12-26"
        self.assertEqual(screen_blankets(m)["before"]["devices"]["B"],["expired"])
        m["devices"]["B"]["replace_by"]="2026-12-27"
        self.assertEqual(screen_blankets(m)["before"]["devices"]["B"],[])
        m["devices"]["B"]["size_cm"]=[90,120]
        self.assertEqual(screen_blankets(m)["before"]["devices"]["B"],["standard"])

    def test_correctable_faults_stay_flagged(self):
        for change,fault in (({"inspected":False},"inspected"),({"visible":False,"sign":False},"visible"),({"sign":False},"sign"),
                             ({"hand_height_cm":180},"height")):
            m=kitchen()
            m["devices"]["B"].update(change)
            r=screen_blankets(m)
            self.assertIn(fault,r["before"]["devices"]["B"])
            self.assertEqual((r["before"]["uncovered"],r["status"]),(["W"],"BLANKET_ISSUES_REMAIN"))

    def test_too_close_to_source(self):
        m=kitchen()
        m["nodes"]["B"]=[121,120]
        m["links"][0][2]=0.9
        self.assertEqual(screen_blankets(m)["before"]["devices"]["B"],["near"])
        m["nodes"]["X"]=[220,115]
        m["links"][2][2]=0.5
        r=screen_blankets(m)
        self.assertEqual((r["rejected"],r["proposed"]),({"X":["near"]},["Y"]))

    def test_size_and_oil(self):
        m=kitchen()
        m["risks"]["H"]["size_cm"]=[91,30]
        self.assertEqual(screen_blankets(m)["before"]["risks"]["H"]["reasons"],["size"])
        m["devices"]["B"]["size_cm"]=[120,180]
        self.assertEqual(screen_blankets(m)["before"]["risks"]["H"]["reasons"],[])
        m["risks"]["H"]["oil_l"]=3.5
        self.assertEqual(screen_blankets(m)["before"]["risks"]["H"]["reasons"],["oil"])

    def test_burning_clothes_need_a_large_blanket(self):
        m=kitchen()
        m["risks"]={"H":{"room":"K","at":"h","type":"clothing","suitable":True,"extinguisher":True}}
        self.assertEqual(screen_blankets(m)["before"]["risks"]["H"]["reasons"],["size"])
        m["devices"]["B"]["size_cm"]=[180,120]
        self.assertEqual(screen_blankets(m)["before"]["uncovered"],[])

    def test_doorway_is_not_crossed(self):
        m=kitchen()
        m["rooms"]={"K":{"outline_mm":[[80,90],[175,90],[175,150],[80,150]]},"L":{"outline_mm":[[175,90],[240,90],[240,150],[175,150]]}}
        m["risks"]["W"]["room"]=m["devices"]["X"]["room"]=m["devices"]["Y"]["room"]="L"
        m["criteria"]["max_walk_m"]=20
        r=screen_blankets(m)
        self.assertEqual((r["before"]["risks"]["W"]["reasons"],r["proposed"]),(["no_device"],["X"]))

    def test_route_in_the_room_is_needed(self):
        m=kitchen()
        m["links"]=m["links"][1:]
        m["links"].append(["B","X",13])
        m["links"].pop(1)
        r=screen_blankets(m)
        self.assertEqual(r["before"]["risks"]["H"]["reasons"],["route"])

    def test_other_means(self):
        m=kitchen()
        m["risks"]["W"].update(suitable=False,extinguisher=False)
        r=screen_blankets(m)
        self.assertEqual((r["other_means"],r["proposed"],r["before"]["uncovered"]),(["W"],[],[]))
        self.assertEqual((r["no_extinguisher"],r["status"]),(["W"],"BLANKET_ISSUES_REMAIN"))

    def test_limit_on_new_blankets(self):
        m=kitchen()
        m["max_new_devices"]=0
        r=screen_blankets(m)
        self.assertEqual((r["proposed"],r["status"]),([],"BLANKET_ISSUES_REMAIN"))

    def test_invalid_models(self):
        for change in (lambda m:m.update(sites_screened=False),lambda m:m.update(credited=["X"]),lambda m:m.update(risks={}),
                       lambda m:m["criteria"].update(basis=" "),lambda m:m["criteria"].pop("max_walk_m"),lambda m:m["criteria"].pop("min_from_source_m"),
                       lambda m:m["criteria"].update(hand_height_cm=[160,140]),lambda m:m.update(survey_date="27.12.2026"),
                       lambda m:m["risks"]["H"].update(type="car"),lambda m:m["risks"]["H"].update(at="w9"),lambda m:m["risks"]["H"].update(room="Z"),
                       lambda m:m["risks"]["H"].pop("size_cm"),lambda m:m["risks"]["H"].pop("suitable"),lambda m:m["risks"]["H"].pop("oil_l"),
                       lambda m:m["nodes"].update(B=[70,120]),lambda m:m["devices"].pop("B"),lambda m:m["devices"]["B"].pop("replace_by"),
                       lambda m:m["devices"]["B"].update(size_cm=[120]),
                       lambda m:m["links"][0].__setitem__(2,2),lambda m:m["links"].append(["B","zz",3]),lambda m:m.update(max_new_devices=-1)):
            m=kitchen()
            change(m)
            with self.assertRaises((ValueError,KeyError)):
                screen_blankets(m)

    def test_layers(self):
        for lang,text in (("tr","Mevcut: battaniyesiz risk noktası 1/2"),("en","Existing: risk points without a blanket 1/2")):
            r,review,draft=run([dict(kitchen(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(text,groups["blanket-gaps"])
            self.assertIn("blanket-1-X",groups["blanket-proposed"])
            self.assertIn(b"blanket-0-B",draft)
            for tag in (b"blanket-proposed",b"blanket-gaps"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        r,review,draft=run([dict(kitchen(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["blanket"]["status"],"PENDING_SITE_DATA")
        self.assertIn(b"blanket-0-B",review)
        self.assertNotIn(b"blanket-0-B",draft)

    def test_guide_examples(self):
        for name in ("fire-blankets.md","fire-blankets.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            r=run(m,base(m[0]["lang"]))[0]["blanket"]
            self.assertEqual((r["before"]["uncovered"],r["proposed"],r["status"]),(["W"],["X"],"BLANKET_SCREEN_ONLY"))


if __name__=="__main__":
    unittest.main()

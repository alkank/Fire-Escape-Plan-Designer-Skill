"""Synthetic exits only. The office case uses the rooms of the ministry guide example, art. 32."""
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_travel import fixture as travel_fixture
from width import screen_width


def door(cm=100,**changes):
    return dict(dict(type="door",width_cm=cm,leaves=1,height_cm=210,opens_outward=True,panic=True),**changes)


def way(*parts,**changes):
    return dict(dict(basis="test",safe_discharge=True,clear=True,openable=True,parts=list(parts)),**changes)


def stair(cm):
    return dict(type="stair",width_cm=cm)


def fixture():
    # 1500 m2 of offices, 150 people. E1 and E2 share 180 people of stair capacity, unevenly.
    return dict(kind="width",country="TR",lang="tr",floor="L1",drawing="fixture",
        dimensions="synthetic",rule="Ek-5",mode="analysis",review_label=[45,160],
        spaces_verified=True,sites_screened=True,scope="floor",
        occupancy="office",building="new",sprinklered=False,high_rise=False,
        nodes={"E1":[40,100],"E2":[240,100],"X":[200,190]},
        spaces={"open":{"use":"office","area_m2":1500,"area_basis":"gross"}},
        confirmed=["E1","E2"],credited=["E1","E2"],eligible=["X"],
        exits={"E1":way(door(),stair(100)),"E2":way(door(),stair(60)),"X":way(door(),stair(100))})


class TestWidth(unittest.TestCase):
    def test_official_example(self):
        areas=[(35,"conference"),(30,"office"),(30,"office"),(30,"office"),(30,"office"),(35,"reception"),
               (70,"office"),(30,"office"),(55,"office"),(90,"conference"),(80,"office"),(35,"reception"),
               (35,"office"),(35,"office"),(35,"office"),(20,"office"),(40,"office"),(55,"conference"),(40,"storage_plant")]
        m=fixture()
        m["spaces"]={f"R{i}":dict(use=u,area_m2=a,area_basis="net" if u=="conference" else "gross")
                     for i,(a,u) in enumerate(areas)}
        m["exits"]={k:way(door(120),stair(130),dict(type="corridor",width_cm=230,serves_rooms=True)) for k in ("E1","E2","X")}
        r=screen_width(m)
        # The guide prints 202.64, but its own rows add up to 196.64.
        self.assertAlmostEqual(r["persons"],196.67,places=2)
        self.assertAlmostEqual(r["required_total_cm"]["stair"],163.89,places=2)
        self.assertAlmostEqual(r["required_total_cm"]["corridor"],98.33,places=2)
        self.assertEqual((r["status"],r["proposed"]),("WIDTH_SCREEN_ONLY",[]))

    def test_uneven_exits_get_a_proposal(self):
        r=screen_width(fixture())
        before=r["before"]
        self.assertEqual((r["persons"],before["required_count"]),(150,2))
        self.assertEqual(before["exits"]["E1"]["capacity"],120)
        self.assertEqual(before["exits"]["E2"]["capacity"],72)
        self.assertEqual(before["exits"]["E2"]["issues"],["half_load","stair:min_width"])
        self.assertEqual(before["exits"]["E2"]["parts"][1]["needed_cm"],100)
        # A third exit repairs the split. The narrow stair itself must still be widened.
        self.assertEqual(r["proposed"],["X"])
        self.assertEqual(r["after_if_installed"]["exits"]["E2"]["issues"],["stair:min_width"])
        self.assertEqual(r["status"],"WIDTH_SCREEN_ISSUES_REMAIN")

    def test_capacity_and_count(self):
        m=fixture()
        m["exits"]["E2"]=way(door(),stair(100))
        for area,count,issues in ((1500,2,[]),(3000,2,["capacity"]),(6000,3,["exit_count","capacity"]),(10010,4,["exit_count","capacity"])):
            m["spaces"]["open"]["area_m2"]=area
            b=screen_width(dict(m,eligible=[]))["before"]
            self.assertEqual((b["required_count"],b["issues"]),(count,issues))

    def test_shared_stair_counts_once(self):
        m=fixture()
        m["exits"]["E2"]=way(door(),stair(100))
        for k in ("E1","E2"):
            m["exits"][k]["group"]="S"
        with self.assertRaises(ValueError):
            screen_width(m)
        m["groups"]={"S":[stair(100)]}
        b=screen_width(m)["before"]
        self.assertEqual((b["count"],b["capacity"]),(1,120))
        self.assertIn("exit_count",b["issues"])

    def test_floor_class_minimums(self):
        def needed(area,high=False):
            m=dict(fixture(),high_rise=high)
            m["spaces"]["open"]["area_m2"]=area
            return screen_width(m)["minimum_cm"]["stair"]
        self.assertEqual([needed(a) for a in (490,500,5000,5010,20000,20010)],[80,100,100,150,150,200])
        self.assertEqual(needed(490,True),120)

    def test_corridor_minimum(self):
        m=fixture()
        m["exits"]["E1"]["parts"].append(dict(type="corridor",width_cm=105,serves_rooms=True))
        self.assertIn("corridor:min_width",screen_width(m)["before"]["exits"]["E1"]["issues"])
        m["exits"]["E1"]["parts"][-1]["serves_rooms"]=False
        self.assertEqual(screen_width(m)["before"]["exits"]["E1"]["issues"],[])

    def test_hospital_corridor(self):
        m=dict(fixture(),occupancy="health")
        m["exits"]["E1"]["parts"].append(dict(type="corridor",width_cm=190,serves_rooms=True))
        self.assertIn("corridor:min_width",screen_width(m)["before"]["exits"]["E1"]["issues"])
        self.assertNotIn("corridor:min_width",screen_width(dict(m,hospital=False))["before"]["exits"]["E1"]["issues"])

    def test_door_checks(self):
        for change,issue in ((dict(width_cm=75),"min_width"),(dict(width_cm=125),"leaf_width"),
                             (dict(height_cm=195),"height"),(dict(opens_outward=False),"swing"),
                             (dict(panic=False),"panic")):
            m=fixture()
            m["exits"]["E1"]["parts"][0].update(change)
            self.assertIn("door:"+issue,screen_width(m)["before"]["exits"]["E1"]["issues"])
        m=fixture()
        m["spaces"]["open"]["area_m2"]=1000
        m["exits"]["E1"]["parts"][0].update(panic=False,width_cm=90)
        e=screen_width(m)["before"]["exits"]["E1"]
        self.assertEqual(e["issues"],[])
        self.assertEqual(e["reviews"],["door:route_class"])

    def test_known_occupancy_and_exclusion(self):
        m=fixture()
        m["spaces"]["open"].update(persons=151)
        m["spaces"]["wc"]=dict(use="other",persons=8,excluded_basis="art. 31/6")
        self.assertEqual(screen_width(m)["persons"],151)
        m["spaces"]["open"]["persons"]=20
        self.assertEqual(screen_width(m)["persons"],150)
        for bad in (dict(use="conference"),dict(use="unknown"),dict(use="other",area_m2=5)):
            m["spaces"]["open"]=dict(dict(area_m2=5,area_basis="gross"),**bad)
            with self.assertRaises(ValueError):
                screen_width(m)

    def test_single_exit(self):
        m=dict(fixture(),credited=["E1"],eligible=[])
        m["spaces"]["open"]["area_m2"]=400
        self.assertEqual(screen_width(m)["before"]["issues"],["exit_count"])
        self.assertEqual(screen_width(dict(m,single_exit_basis="art. 52"))["before"]["issues"],[])
        self.assertEqual(screen_width(dict(m,scope="room"))["before"]["issues"],[])
        m["spaces"]["open"]["area_m2"]=510
        self.assertEqual(screen_width(dict(m,single_exit_basis="art. 52"))["before"]["issues"],["exit_count"])
        self.assertEqual(screen_width(dict(m,occupancy="high_hazard",scope="room",scale_denominator=100,diagonal_m=30))["before"]["required_count"],2)

    def test_existing_building(self):
        m=dict(fixture(),building="existing",single_exit_basis="test")
        m["exits"]["E2"]["parts"][0].update(width_cm=70,height_cm=190)
        r=screen_width(m)
        self.assertEqual(r["required_total_cm"]["stair"],60)
        self.assertEqual(r["before"]["exits"]["E2"]["issues"],["stair:min_width"])
        self.assertEqual(r["minimum_cm"]["stair"],70)
        m["spaces"]["open"]["area_m2"]=600
        self.assertEqual(screen_width(m)["minimum_cm"]["stair"],60)
        m["exits"]["E2"]["parts"][1]["shape"]="spiral"
        self.assertEqual(screen_width(m)["before"]["exits"]["E2"]["parts"][1]["needed_cm"],70)
        # One exit is credited up to 200 cm.
        m["exits"]["E1"]=way(door(300,leaves=2))
        self.assertEqual(screen_width(m)["before"]["exits"]["E1"]["capacity"],500)

    def test_room_separation(self):
        m=dict(fixture(),scope="room",scale_denominator=100,diagonal_m=41)
        m["exits"]["E2"]=way(door())
        self.assertEqual(screen_width(m)["before"]["issues"],["separation"])
        self.assertEqual(screen_width(dict(m,sprinklered=True))["before"]["issues"],[])
        del m["diagonal_m"]
        with self.assertRaises(ValueError):
            screen_width(m)

    def test_other_country(self):
        m=dict(fixture(),country="GB")
        m["spaces"]["open"]=dict(area_m2=1500,m2_per_person=10)
        with self.assertRaises(ValueError):
            screen_width(m)
        m["rules"]=dict(required_count=2,half_load=False,
            cm_per_person=dict(final_door=.5,door=.5,stair=.8,corridor=.5),
            minimum_cm=dict(final_door=80,door=80,stair=60,corridor=110))
        r=screen_width(m)
        self.assertEqual((r["before"]["exits"]["E2"]["capacity"],r["status"]),(75,"WIDTH_SCREEN_ONLY"))

    def test_bad_input(self):
        def change(**k):
            return dict(fixture(),**k)
        for m in (change(spaces_verified=False),change(scope="wing"),change(spaces={}),change(high_rise=None),
                  change(credited=["Z"]),change(exits=dict(fixture()["exits"],E1=way())),
                  change(exits=dict(fixture()["exits"],E1=way(door(),clear=False))),
                  change(exits=dict(fixture()["exits"],E1=way(door(leaves=3))))):
            with self.assertRaises(ValueError):
                screen_width(m)

    def test_layers(self):
        for lang,word in (("en","people"),("tr","kişi")):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            self.assertEqual(reports["width"]["proposed"],["X"])
            groups={g.getAttribute("id"):g for g in minidom.parseString(review).getElementsByTagName("g")}
            def colours(layer):
                return {t.getAttribute("data-exit"):t.getAttribute("fill")
                        for t in groups[layer].getElementsByTagName("text") if t.hasAttribute("data-exit")}
            self.assertEqual(colours("width-existing"),{"E1":"#006b47","E2":"#c00000"})
            self.assertEqual(colours("width-proposed"),{"X":"#1f5fa8"})
            self.assertIn("150 "+word,groups["width-gaps"].toxml())
            self.assertIn(b"width-0-E1",draft)
            for tag in (b"width-proposed",b"width-gaps",b"data-exit",word.encode()+b" "):
                self.assertNotIn(tag,draft)

    def test_with_travel(self):
        _,review,_=run([travel_fixture(),fixture()],base("tr"))
        self.assertIn(b"travel-gaps",review)
        self.assertIn(b"width-gaps",review)
        with self.assertRaises(ValueError):
            run([dict(travel_fixture(),credited=["E1"]),fixture()],base("tr"))

    def test_inventory(self):
        r,review,draft=run([dict(fixture(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["width"]["status"],"PENDING_WIDTH_DATA")
        self.assertIn(b"width-0-E1",review)
        self.assertNotIn(b"width-0-E1",draft)

    def test_guide_examples(self):
        from test_egress import root
        for name in ("width.md","width.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            self.assertEqual(run(m,base(m[0]["lang"]))[0]["width"]["proposed"],["X"])


if __name__=="__main__":
    unittest.main()

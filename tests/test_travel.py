"""Synthetic networks only. Expected limits quote Ek-5/B and Ek-14."""
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base, detector
from travel import screen_travel


def door(**changes):
    return dict(dict(basis="test",safe_discharge=True,clear=True,openable=True),**changes)


def fixture():
    # R - J corridor junction, E1 west exit, T dead-end tip, X candidate at the tip
    return dict(kind="travel",country="TR",lang="tr",floor="L1",drawing="fixture",
        dimensions="synthetic",rule="Ek-5/B",mode="analysis",review_label=[45,160],
        network_verified=True,sites_screened=True,scale_denominator=250,
        occupancy="office",building="new",sprinklered=False,
        nodes={"E1":[40,100],"J":[80,100],"K":[200,100],"T":[200,180],"R":[80,70],"E2":[240,100],"X":[200,190]},
        links=[["E1","J",10],["J","K",30],["K","E2",10],["K","T",20],["J","R",7.5],["T","X",2.5]],
        corridors=[["E1","J"],["J","K"],["K","E2"],["K","T"]],
        origins={"R":{"start":"far_point"},"T":{"start":"far_point"}},
        confirmed=["E1","E2"],credited=["E1","E2"],eligible=["X"],
        exits={"E1":door(),"E2":door(),"X":door()})


def bare():
    m=fixture()
    m["eligible"]=[]
    for part in (m["nodes"],m["exits"]):
        del part["X"]
    m["links"].pop()
    return m


class TestTravel(unittest.TestCase):
    def test_two_way_uses_nearest_exit(self):
        r=screen_travel(fixture())["before"]["origins"]["R"]
        self.assertEqual((r["mode"],r["exit"],r["distance_m"],r["one_way_m"],r["limit_m"]),
                         ("two_way","E1",17.5,7.5,45))
        self.assertEqual(r["path"],["R","J","E1"])
        self.assertEqual(r["issues"],[])

    def test_dead_end_and_proposal(self):
        r=screen_travel(fixture())
        self.assertEqual(r["before"]["dead_ends"],
            [dict(end="T",to="K",length_m=20.0,limit_m=15.0,exceeds=True,path=["T","K"])])
        self.assertEqual(r["before"]["origins"]["T"]["issues"],["one_way"])
        self.assertEqual(r["proposed"],["X"])
        after=r["after_if_installed"]
        self.assertFalse(after["dead_ends"] or after["gaps"] or after["flags"])

    def test_single_exit_is_one_way(self):
        m=fixture()
        m["credited"]=["E1"]
        o=screen_travel(m)["before"]["origins"]["R"]
        self.assertEqual((o["mode"],o["limit_m"],o["issues"]),("one_way",15,["travel"]))

    def test_shared_group_or_bottleneck_is_one_way(self):
        m=fixture()
        for k in ("E1","E2"):
            m["exits"][k]["group"]="stair"
        self.assertEqual(screen_travel(m)["before"]["origins"]["R"]["mode"],"one_way")
        m=fixture()
        # Both exits lie past K, so J has a single direction.
        m["links"][0]=["E1","K",40]
        m["corridors"][0]=["E1","K"]
        m["nodes"]["E1"]=[200,20]
        o=screen_travel(m)["before"]["origins"]["R"]
        self.assertEqual((o["mode"],o["one_way_m"],o["issues"]),("two_way",37.5,["travel","one_way"]))

    def test_official_limits(self):
        for occupancy,building,sprinklered,expected in (
            ("office","new",True,(30,75,20)),("high_hazard","new",False,(10,20,10)),
            ("hotel","new",True,(20,45,20)),("health","new",False,(15,30,15)),
            ("apartment","existing",True,(30,75,None))):
            m=dict(fixture(),occupancy=occupancy,building=building,sprinklered=sprinklered)
            limits=screen_travel(m)["limits"]
            self.assertEqual((limits["one_way_m"],limits["two_way_m"],limits["dead_end_m"]),expected)
        m=dict(fixture(),limits=dict(one_way_m=12))
        self.assertEqual(screen_travel(m)["limits"]["one_way_m"],12)
        with self.assertRaises(ValueError):
            screen_travel(dict(fixture(),limits=dict(two_way_m=46)))

    def test_factor(self):
        m=dict(fixture(),occupancy="industrial",distance_factor=1.5,factor_basis="test")
        limits=screen_travel(m)["limits"]
        self.assertEqual((limits["one_way_m"],limits["two_way_m"],limits["dead_end_m"]),(22.5,45,15))
        for bad in (dict(occupancy="office"),dict(distance_factor=2),dict(factor_basis="")):
            with self.assertRaises(ValueError):
                screen_travel(dict(m,**bad))

    def test_other_country_needs_limits(self):
        m=dict(fixture(),country="GB")
        with self.assertRaises(ValueError):
            screen_travel(m)
        m["limits"]=dict(one_way_m=18,two_way_m=45,dead_end_m=18)
        self.assertEqual(screen_travel(m)["limits"]["dead_end_m"],18)

    def test_room_door_start(self):
        m=dict(fixture(),occupancy="hotel")
        m["origins"]["R"]=dict(start="door",inner_m=16)
        self.assertIn("inner",screen_travel(m)["before"]["origins"]["R"]["issues"])
        m["origins"]["R"]["inner_m"]=15
        self.assertEqual(screen_travel(m)["before"]["origins"]["R"]["issues"],[])
        with self.assertRaises(ValueError):
            screen_travel(dict(m,occupancy="office"))

    def test_gap_inside_link(self):
        m=fixture()
        m["links"][1]=["J","K",100]
        r=screen_travel(m)["before"]
        gap=next(g for g in r["gaps"] if g["check"]=="travel")
        # 10 + x > 45 and 10 + 100-x > 45
        self.assertEqual((gap["link"],gap["from_m"],gap["to_m"]),(["J","K"],35,65))

    def test_unreachable(self):
        m=dict(bare(),credited=[])
        r=screen_travel(m)
        self.assertEqual(r["before"]["origins"]["R"]["issues"],["unreachable"])
        self.assertIsNone(r["before"]["origins"]["R"]["distance_m"])
        self.assertEqual(r["status"],"NETWORK_SCREEN_ISSUES_REMAIN")

    def test_smallest_set_of_exits(self):
        m=fixture()
        m["credited"]=[]
        m["confirmed"]=[]
        m["eligible"]=["E1","E2","X"]
        r=screen_travel(m)
        self.assertEqual(r["proposed"],["E1","X"])
        self.assertEqual(r["status"],"NETWORK_SCREEN_ONLY")
        self.assertEqual(screen_travel(dict(m,max_new_exits=1))["status"],"NETWORK_SCREEN_ISSUES_REMAIN")

    def test_search_areas_without_candidates(self):
        r=screen_travel(bare())
        self.assertEqual(r["proposed"],[])
        self.assertIn("T",[a["node"] for a in r["search_areas"] if a["clears_all"]])
        self.assertEqual(screen_travel(fixture())["search_areas"],[])

    def test_exit_must_be_an_end_node(self):
        m=fixture()
        m["links"].append(["R","E1",12.5])
        with self.assertRaises(ValueError):
            screen_travel(m)

    def test_unused_candidate_link_is_not_occupied(self):
        m=fixture()
        m["nodes"].update({"Y":[60,190]})
        m["links"].append(["J","Y",60])
        m["eligible"].append("Y")
        m["exits"]["Y"]=door()
        self.assertEqual(screen_travel(m)["proposed"],["X"])

    def test_bad_input(self):
        def change(**k):
            return dict(fixture(),**k)
        cases=[change(network_verified=False),change(sites_screened=False),change(occupancy="cafe"),
               change(sprinklered="no"),change(credited=["Z"]),change(corridors=[["R","T"]]),
               change(origins={"R":{"start":"far_point"}}),
               change(exits={"E1":door(clear=False),"E2":door(),"X":door()}),
               change(scale_denominator=2000)]
        for m in cases:
            with self.assertRaises(ValueError):
                screen_travel(m)

    def test_layers_and_colours(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            self.assertEqual(reports["travel"]["proposed"],["X"])
            groups={g.getAttribute("id"):g for g in minidom.parseString(review).getElementsByTagName("g")}
            def strokes(layer):
                return {p.getAttribute("data-origin"):p.getAttribute("stroke")
                        for p in groups[layer].getElementsByTagName("polyline") if p.hasAttribute("data-origin")}
            self.assertEqual(strokes("travel-existing"),{"R":"#006b47","T":"#c00000"})
            self.assertEqual(strokes("travel-proposed"),{"T":"#1f5fa8"})
            self.assertIn("dead_end",[p.getAttribute("data-check") for p in
                          groups["travel-gaps"].getElementsByTagName("polyline")])
            self.assertIn(b"travel-1-X",review)
            self.assertIn(b"travel-0-E1",draft)
            for tag in (b"polyline",b"travel-proposed",b"travel-gaps",b"#c00000"):
                self.assertNotIn(tag,draft)

    def test_inventory_and_combined(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m,detector("smoke")],base("tr"))
        self.assertEqual(r["travel"]["status"],"PENDING_NETWORK_DATA")
        self.assertIn(b"travel-0-E1",review)
        self.assertNotIn(b"travel-0-E1",draft)

    def test_skill_description_length(self):
        from test_egress import root
        text=(root/"SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.split("description: ")[1].split("\n")[0]),1024)

    def test_guide_examples(self):
        from test_egress import root
        for name in ("travel.md","travel.tr.md"):
            text=(root/"references"/name).read_text(encoding="utf-8")
            m=json.loads(text.split("```json")[1].split("```")[0])
            r=run(m,base(m[0]["lang"]))[0]["travel"]
            self.assertEqual(r["proposed"],["X"])


if __name__=="__main__":
    unittest.main()

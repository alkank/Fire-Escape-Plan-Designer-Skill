"""Hand-checked cases for the evacuation simulation."""
from copy import deepcopy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_egress import root
sys.path.insert(0,str(root/"scripts"))
from simulate import page, simulate

FLOW = 1.4/(4*.266)  # people per second and metre of effective width


def model(**extra):
    """100 people behind one 1 m door."""
    return dict(dict(kind="evacuation",lang="en",drawing="fixture",dimensions="synthetic",project="Test",
        network_verified=True,loads_verified=True,scale_denominator=100,
        floors={"L0":{"size_mm":[297,210]}},
        nodes={"A":{"floor":"L0","at":[50,100]},"E1":{"floor":"L0","at":[60,100]}},
        links={"D1":{"nodes":["A","E1"],"type":"door","width_cm":100}},
        exits=["E1"],
        spaces={"R":{"node":"A","persons":100,"inner_m":0,"start_s":[0,0]}},
        timing={"detection_s":0,"alarm_s":0,"basis":"test"},
        scenarios=[{"id":"all open"}]),**extra)


def two_exits():
    """E1 near and narrow. E2 further away. X is a candidate."""
    m = model()
    m["nodes"].update({"E2":{"floor":"L0","at":[250,100]},"X":{"floor":"L0","at":[50,80]}})
    m["links"]["C2"] = {"nodes":["A","E2"],"type":"corridor","width_cm":200,"length_m":20}
    m["exits"].append("E2")
    m["scenarios"].append({"id":"E1 lost","blocked":["E1"]})
    m["candidates"] = {"X":{"basis":"test","links":{"DX":{"nodes":["A","X"],"type":"door","width_cm":150}},"exits":["X"]}}
    return m


def first(m,stage="before",i=0):
    return simulate(m)[stage]["scenarios"][i]


class SimulateTest(unittest.TestCase):
    def test_door_flow(self):
        r = first(model())
        self.assertAlmostEqual(r["total_s"],99/(FLOW*.7),delta=.1)
        self.assertEqual((r["evacuated"],r["exits"]["E1"]["persons"]),(100,100))
        self.assertAlmostEqual(r["links"]["D1"]["longest_wait_s"],99/(FLOW*.7),delta=.1)
        self.assertEqual(r["links"]["D1"]["most_waiting"],99)

    def test_timeline_adds_detection_alarm_start_and_walk(self):
        m = model(timing={"detection_s":60,"alarm_s":30,"basis":"test"})
        m["spaces"]["R"].update(persons=1,inner_m=11.9,start_s=[20,40])
        self.assertAlmostEqual(first(m)["total_s"],60+30+40+10,delta=.1)

    def test_free_walking_speed(self):
        m = model()
        m["links"]["D1"] = {"nodes":["A","E1"],"type":"corridor","width_cm":240,"length_m":11.9}
        m["spaces"]["R"]["persons"] = 1
        self.assertAlmostEqual(first(m)["total_s"],10,delta=.1)
        m["spaces"]["R"]["speed_factor"] = .5
        self.assertAlmostEqual(first(m)["total_s"],20,delta=.1)

    def test_stair_values_follow_the_step(self):
        m = model()
        for riser,tread,k in ((191,254,1.0),(178,279,1.08),(165,305,1.16),(165,330,1.23)):
            m["links"]["D1"] = {"nodes":["A","E1"],"type":"stair","width_cm":130,"length_m":8.5,"riser_mm":riser,"tread_mm":tread}
            m["spaces"]["R"]["persons"] = 1
            self.assertAlmostEqual(first(m)["total_s"],8.5/(.85*k),delta=.1)
        m["links"]["D1"].update(riser_mm=220,tread_mm=250)
        with self.assertRaisesRegex(ValueError,"steeper"):
            simulate(m)
        m["links"]["D1"].update(k=.8,k_basis="engineer")
        self.assertAlmostEqual(first(m)["total_s"],8.5/(.85*.8),delta=.1)

    def test_crowding_slows_walking_but_not_below_half(self):
        m = model()
        m["links"]["D1"] = {"nodes":["A","E1"],"type":"corridor","width_cm":140,"length_m":20}
        total = first(m)["total_s"]
        flow = 99/FLOW
        self.assertGreater(total,flow+20/(.85*1.4))
        self.assertLessEqual(total,flow+20/.7+.1)

    def test_full_stair_holds_people_back(self):
        m = model()
        m["nodes"]["S"] = {"floor":"L0","at":[55,100]}
        m["links"] = {"C":{"nodes":["A","S"],"type":"corridor","width_cm":140,"length_m":5},
                      "D":{"nodes":["S","E1"],"type":"door","width_cm":80}}
        r = first(m)
        self.assertLessEqual(r["links"]["C"]["most_inside"],int(3.5*5))
        self.assertAlmostEqual(r["total_s"],99/(FLOW*.5),delta=12)
        self.assertEqual(r["evacuated"],100)

    def test_merging_keeps_everyone(self):
        m = model()
        m["floors"]["L1"] = {"size_mm":[297,210]}
        m["nodes"].update({"B":{"floor":"L1","at":[50,100]}})
        m["links"]["S"] = {"nodes":["B","A"],"type":"stair","width_cm":120,"length_m":10,"riser_mm":170,"tread_mm":290}
        m["spaces"]["T"] = {"node":"B","persons":80,"inner_m":5,"start_s":[0,30]}
        r = first(m)
        self.assertEqual(r["evacuated"],180)
        self.assertGreaterEqual(r["total_s"]+.1,179/(FLOW*.7))
        self.assertLess(r["floors"]["L1"],r["total_s"])

    def test_no_time_limit_means_no_verdict(self):
        r = simulate(model())
        self.assertEqual(r["before"]["issues"],0)
        self.assertIsNone(first(model())["ok"])
        self.assertEqual(r["proposed"],[])

    def test_limit_needs_basis_and_margin(self):
        for bad in ({"building":100},{"building":100,"basis":"x"},{"building":100,"margin_s":0}):
            with self.assertRaises((ValueError,KeyError)):
                simulate(model(available_s=bad))

    def test_margin_counts(self):
        need = 99/(FLOW*.7)
        limit = {"building":need+20,"margin_s":10,"basis":"test"}
        self.assertTrue(first(model(available_s=limit))["ok"])
        limit["margin_s"] = 30
        r = first(model(available_s=limit))
        self.assertEqual((r["ok"],r["issues"]),(False,["building_time"]))

    def test_floor_limit(self):
        r = first(model(available_s={"L0":50,"margin_s":0,"basis":"test"}))
        self.assertEqual(r["issues"],["floor_time:L0"])

    def test_lost_exit_sends_people_elsewhere(self):
        r = first(two_exits(),i=1)
        self.assertEqual((r["exits"]["E1"]["persons"],r["exits"]["E2"]["persons"]),(0,100))

    def test_no_route_is_reported(self):
        m = model(scenarios=[{"id":"lost","blocked":["E1"]}])
        r = first(m)
        self.assertEqual((r["trapped"],r["issues"],r["ok"],r["total_s"]),({"R":100},["no_route"],False,None))

    def test_untested_exit_loss_is_named(self):
        m = two_exits()
        self.assertEqual(simulate(m)["untested_exits"],["E2"])

    def test_candidate_closes_the_shortfall(self):
        m = two_exits()
        m["available_s"] = {"building":90,"margin_s":0,"basis":"test"}
        r = simulate(m)
        self.assertEqual((r["proposed"],r["after"]["issues"]),(["X"],0))
        self.assertGreater(r["before"]["issues"],0)
        self.assertNotIn("DX",r["before"]["scenarios"][0]["links"])

    def test_near_exits_are_shared_by_capacity(self):
        m = model()
        m["nodes"].update({"X":{"floor":"L0","at":[50,80]}})
        m["links"]["DX"] = {"nodes":["A","X"],"type":"door","width_cm":170}   # 1.4 m effective, twice D1
        m["exits"].append("X")
        r = first(m)
        self.assertAlmostEqual(r["exits"]["X"]["persons"],67,delta=1)
        m["links"]["DX"] = {"nodes":["A","X"],"type":"corridor","width_cm":200,"length_m":5}
        self.assertGreater(first(m)["exits"]["X"]["persons"],0)
        m["share_within_s"] = 0
        self.assertEqual(first(m)["exits"]["X"]["persons"],0)

    def test_sharing_never_makes_opposing_flows(self):
        m = model()
        m["nodes"].update({"B":{"floor":"L0","at":[50,80]},"E2":{"floor":"L0","at":[50,70]}})
        m["links"].update(C={"nodes":["A","B"],"type":"corridor","width_cm":200,"length_m":2},D2={"nodes":["B","E2"],"type":"door","width_cm":100})
        m["exits"].append("E2")
        m["spaces"]["Q"] = {"node":"B","persons":30,"inner_m":0,"start_s":[0,0]}
        r = first(m)
        self.assertEqual((r["exits"]["E1"]["persons"],r["exits"]["E2"]["persons"]),(100,30))

    def test_wider_door_candidate(self):
        m = model(available_s={"building":60,"margin_s":0,"basis":"test"})
        m["candidates"] = {"W":{"basis":"test","widths_cm":{"D1":200}},"V":{"basis":"test","widths_cm":{"D1":110}}}
        r = simulate(m)
        self.assertEqual((r["proposed"],r["after"]["issues"]),(["W"],0))
        self.assertAlmostEqual(r["after"]["scenarios"][0]["total_s"],99/(FLOW*1.7),delta=.1)

    def test_insufficient_candidate_is_not_called_a_fix(self):
        m = model(available_s={"building":60,"margin_s":0,"basis":"test"})
        m["candidates"] = {"V":{"basis":"test","widths_cm":{"D1":110}}}
        r = simulate(m)
        self.assertEqual(r["proposed"],["V"])
        self.assertEqual(r["after"]["issues"],1)

    def test_assigned_exits(self):
        m = two_exits()
        m["spaces"]["R"]["to"] = {"E1":40,"E2":60}
        r = first(m)
        self.assertEqual((r["exits"]["E1"]["persons"],r["exits"]["E2"]["persons"]),(40,60))
        # People assigned to a lost exit take the nearest open one.
        self.assertEqual(first(m,i=1)["exits"]["E2"]["persons"],100)
        m["spaces"]["R"]["to"] = {"E1":40}
        with self.assertRaisesRegex(ValueError,"R"):
            simulate(m)

    def test_refuge_is_not_evacuated(self):
        m = model()
        m["nodes"]["RF"] = {"floor":"L0","at":[50,50]}
        m["links"]["CR"] = {"nodes":["A","RF"],"type":"corridor","width_cm":150,"length_m":6}
        m["refuges"] = ["RF"]
        m["spaces"]["W"] = {"node":"A","persons":2,"inner_m":0,"start_s":[0,0],"to":{"RF":2},"speed_factor":.5}
        r = first(m)
        self.assertEqual((r["evacuated"],r["waiting_at_refuges"]),(100,{"RF":2}))

    def test_opposing_flows_are_refused(self):
        m = two_exits()
        m["nodes"]["B"] = {"floor":"L0","at":[150,100]}
        m["links"]["C2"] = {"nodes":["A","B"],"type":"corridor","width_cm":200,"length_m":10}
        m["links"]["C3"] = {"nodes":["B","E2"],"type":"corridor","width_cm":200,"length_m":10}
        m["spaces"]["Q"] = {"node":"B","persons":5,"inner_m":0,"start_s":[0,0],"to":{"E1":5}}
        m["spaces"]["R"]["to"] = {"E2":100}
        with self.assertRaisesRegex(ValueError,"both ways"):
            simulate(m)

    def test_input_is_checked(self):
        def broken(change):
            m = deepcopy(two_exits())
            change(m)
            with self.assertRaises((ValueError,KeyError)):
                simulate(m)
        broken(lambda m:m.update(network_verified=False))
        broken(lambda m:m.update(loads_verified=1))
        broken(lambda m:m["links"]["D1"].update(width_cm=25))
        broken(lambda m:m["links"]["C2"].update(length_m=5))
        broken(lambda m:m["links"]["C2"].pop("length_m"))
        broken(lambda m:m["links"]["C2"].update(type="lift"))
        broken(lambda m:m["spaces"]["R"].update(persons=1.5))
        broken(lambda m:m["spaces"]["R"].update(start_s=[30,10]))
        broken(lambda m:m["spaces"]["R"].update(node="nope"))
        broken(lambda m:m["spaces"]["R"].update(speed_factor=1.2))
        broken(lambda m:m["timing"].update(basis=""))
        broken(lambda m:m["scenarios"][1].update(blocked=["E9"]))
        broken(lambda m:m["scenarios"][1].update(id="all open"))
        broken(lambda m:m["candidates"]["X"].update(basis=""))
        broken(lambda m:m["spaces"]["R"].update(persons=9000))
        broken(lambda m:m.update(share_within_s=-1))
        broken(lambda m:m["spaces"]["R"].update(inner_m=float("nan")))

    def test_same_result_every_time(self):
        self.assertEqual(simulate(two_exits()),simulate(two_exits()))

    def test_page(self):
        for lang,note in (("en","Not a certificate"),("tr","uygunluk belgesi değildir")):
            m = two_exits()
            m.update(lang=lang,project="</script><b>x",available_s={"building":90,"margin_s":0,"basis":"test"})
            text = page(m,simulate(m),{})
            self.assertIn(note,text)
            self.assertNotIn("</script><b>",text)
            self.assertNotIn("http",text.replace("http://www.w3.org/2000/svg",""))
            self.assertEqual(text.count("<script"),2)
            self.assertNotIn("data-new=1",text)
            self.assertIn('"shut":[["L0",60,100]]',text)

    def test_guides(self):
        for name in ("simulation.md","simulation.tr.md"):
            m = json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            r = simulate(m)
            self.assertEqual((r["proposed"],r["after"]["issues"]),(["X"],0))
            self.assertGreater(r["before"]["issues"],0)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            m = two_exits()
            m["floors"]["L0"]["base"] = "plan.svg"
            (d/"plan.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 297 210"/>')
            (d/"m.json").write_text(json.dumps(m),encoding="utf-8")
            subprocess.run([sys.executable,str(root/"scripts/simulate.py"),str(d/"m.json"),str(d/"out")],check=True)
            self.assertIn("data:image/svg+xml;base64,",(d/"out/evacuation.html").read_text(encoding="utf-8"))
            r = json.loads((d/"out/evacuation.json").read_text(encoding="utf-8"))
            self.assertEqual(r["before"]["scenarios"][0]["evacuated"],100)
            self.assertNotIn("people",r["before"]["scenarios"][0])


if __name__ == "__main__":
    unittest.main()

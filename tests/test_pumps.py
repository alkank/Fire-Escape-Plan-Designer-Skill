"""Synthetic pump sets only."""
import json
import unittest
from test_detectors import run, base
from pumps import screen_pumps
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"pump","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"parallel_operation_verified":true,"review_node":"R",
  "demand_lpm":1000,"required_head_m":60,
  "nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "pumps":{
    "A":{"role":"duty","basis":"test","access":true,"suction":true,"power":true,
         "controls":true,"room":true,"rated_lpm":1000,"at_head_lpm":1000,
         "at_head_m":60,"rated_head_m":60,"shutoff_m":72,"head_150_m":42},
    "B":{"role":"standby","basis":"test","access":true,"suction":true,"power":true,
         "controls":true,"room":true,"rated_lpm":1000,"at_head_lpm":1000,
         "at_head_m":60,"rated_head_m":60,"shutoff_m":72,"head_150_m":42}
  }
}]""")[0]


class TestPumps(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=reports["pump"]
            self.assertEqual(r["before"]["shortfalls"],["matching_standby"])
            self.assertEqual(r["proposed"],["B"])
            self.assertFalse(r["after_if_installed"]["shortfalls"])
            self.assertIn(b"pump-0-A",draft)
            for tag in (b"pump-gaps",b"pump-proposed",b"pump-1-B"):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_multi(self):
        m=fixture()
        m["nodes"]["C"]=[120,90]
        m["pumps"]["C"]=dict(m["pumps"]["A"])
        m["confirmed"].append("C")
        m["credited"].append("C")
        m["demand_lpm"]=2000
        self.assertEqual(screen_pumps(m)["proposed"],["B"])
        m["pumps"]["B"].update(rated_lpm=999,at_head_lpm=999)
        self.assertFalse(screen_pumps(m)["proposed"])

    def test_jockey(self):
        m=fixture()
        m["pumps"]["A"]["role"]="jockey"
        r=screen_pumps(m)
        self.assertEqual(r["before"]["duty_lpm"],0)
        self.assertFalse(r["proposed"])

    def test_checks(self):
        for change in (dict(access=False),dict(power=False),dict(room=False),dict(suction=False),
                       dict(shutoff_m=85),dict(head_150_m=38),dict(at_head_lpm=1301)):
            m=fixture()
            m["pumps"]["B"].update(change)
            r=screen_pumps(m)
            self.assertFalse(r["proposed"])
            self.assertIn("B",r["issues"])
        m=fixture()
        m["pumps"]["B"]["at_head_m"]=50
        with self.assertRaises(ValueError):
            screen_pumps(m)

    def test_inventory(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertIsNone(r["pump"]["before"]["coverage"])
        self.assertNotIn(b"pump-0-A",draft)
        self.assertIn(b"pump-0-A",review)

    def test_scan(self):
        for label in ("Yangın Pompası","Jokey Pompa","FP-1","Fire Pump","YP_1"):
            self.assertTrue(PATTERNS["pump"].search(label))
        for label in ("Fire Pump Room","Yangın Pompa Odası","Sump pump","FDC"):
            self.assertFalse(PATTERNS["pump"].search(label))

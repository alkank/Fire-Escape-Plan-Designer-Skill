"""Synthetic water reserves only."""
import json
import unittest
from test_detectors import run, base
from tanks import screen_tanks
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"tank","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"network_verified":true,"review_node":"R",
  "demand":{"method":"preliminary","system":"combined","hazard":"medium",
            "flow_lpm":2000,"minutes":60,"basis":"test"},
  "nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "tanks":{
    "A":{"gross_m3":150,"fire_m3":100,"unusable_fire_m3":10,"basis":"test",
         "protected_reserve":true,"connected":true,"suction":true,"access":true,"structure":true},
    "B":{"gross_m3":35,"fire_m3":35,"unusable_fire_m3":5,"basis":"test",
         "protected_reserve":true,"connected":true,"suction":true,"access":true,"structure":true}
  }
}]""")[0]


class TestTanks(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=reports["tank"]
            self.assertEqual(r["before"]["usable_m3"],90)
            self.assertEqual(r["before"]["shortfall_m3"],30)
            self.assertEqual(r["proposed"],["B"])
            self.assertEqual(r["after_if_installed"]["shortfall_m3"],0)
            self.assertIn(b"tank-0-A",draft)
            for tag in (b"tank-gaps",b"tank-proposed",b"tank-1-B"):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_hydraulic(self):
        m=fixture()
        m["demand"].update(method="hydraulic",required_m3=90)
        self.assertFalse(screen_tanks(m)["proposed"])
        for system,minimum in (("hydrant_only",171),("special_hydrant",342)):
            m["demand"].update(system=system,required_m3=minimum-1)
            with self.assertRaises(ValueError):
                screen_tanks(m)
            m["demand"]["required_m3"]=minimum
            self.assertEqual(screen_tanks(m)["required_m3"],minimum)

    def test_limits(self):
        for hazard,minutes in (("low",30),("medium",60),("high",90)):
            m=fixture()
            m["demand"].update(hazard=hazard,minutes=minutes-1)
            with self.assertRaises(ValueError):
                screen_tanks(m)
            m["demand"]["minutes"]=minutes
            self.assertEqual(screen_tanks(m)["required_m3"],2*minutes)

    def test_site_checks(self):
        for key in ("protected_reserve","connected","suction","access","structure"):
            m=fixture()
            m["tanks"]["B"][key]=False
            self.assertFalse(screen_tanks(m)["proposed"])
        m=fixture()
        m["tanks"]["A"]["fire_m3"]=151
        with self.assertRaises(ValueError):
            screen_tanks(m)

    def test_alternatives(self):
        m=fixture()
        m["nodes"]["C"]=[130,90]
        m["eligible"].append("C")
        m["tanks"]["C"]=dict(m["tanks"]["B"])
        m["demand"]["flow_lpm"]=2500
        m["options"]=[["B"],["C"]]
        self.assertFalse(screen_tanks(m)["proposed"])
        m["options"].append(["B","C"])
        self.assertEqual(screen_tanks(m)["proposed"],["B","C"])

    def test_inventory(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertIsNone(r["tank"]["before"]["coverage"])
        self.assertNotIn(b"tank-0-A",draft)
        self.assertIn(b"tank-0-A",review)

    def test_scan(self):
        for label in ("Yangın Su Deposu","Yangın Suyu Tankı","FWT-1","Fire water tank","YSD_1"):
            self.assertTrue(PATTERNS["tank"].search(label))
        for label in ("Su Deposu","Domestic water tank","Yangın Pompası"):
            self.assertFalse(PATTERNS["tank"].search(label))

"""Synthetic site only."""
import json
import unittest
from test_detectors import run, base
from hydrants import screen_hydrants
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"hydrant","country":"TR","lang":"tr","floor":"SITE","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"risk":"high","spacing_m":100,
  "limit_m":40,"reach_basis":"test","perimeter":["A","B","C","D"],
  "nodes":{"A":[50,60],"B":[130,60],"C":[130,140],"D":[50,140]},
  "links":[["A","B",40],["B","C",40],["C","D",40],["D","A",40]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"vehicle_access":true,"connection_clear":true,"above_ground":true,"building_m":8,"basis":"test"},
    "C":{"vehicle_access":true,"connection_clear":true,"above_ground":true,"building_m":9,"basis":"test"}
  }
}]""")[0]


class TestHydrants(unittest.TestCase):
    def test_layers(self):
        for lang in ("tr","en"):
            results,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=results["hydrant"]
            self.assertEqual(r["before"]["uncovered_m"],80)
            self.assertEqual(r["before"]["spacing_issues"][0]["length_m"],160)
            self.assertEqual(r["proposed"],["C"])
            self.assertFalse(r["after_if_installed"]["spacing_issues"])
            self.assertEqual(r["after_if_installed"]["uncovered_m"],0)
            self.assertIn(b"hydrant-0-A",draft)
            for tag in (b"hydrant-proposed",b"hydrant-1-C",b"hydrant-gaps",b'data-check="spacing"'):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_independent(self):
        r=screen_hydrants(dict(fixture(),limit_m=90))
        self.assertEqual(r["before"]["uncovered_m"],0)
        self.assertEqual(r["proposed"],["C"])
        r=screen_hydrants(dict(fixture(),limit_m=30))
        self.assertFalse(r["after_if_installed"]["spacing_issues"])
        self.assertEqual(r["after_if_installed"]["uncovered_m"],40)

    def test_checks(self):
        for change in (dict(spacing_m=101),dict(risk="very_high"),dict(verified_network=False),
                       dict(reach_basis=""),dict(perimeter=["A","B","C"])):
            with self.assertRaises(ValueError):
                screen_hydrants(dict(fixture(),**change))
        for change in (dict(vehicle_access=False),dict(connection_clear=False),
                       dict(above_ground=False),dict(building_m=20)):
            m=fixture()
            m["site_checks"]["C"].update(change)
            with self.assertRaises(ValueError):
                screen_hydrants(m)

    def test_inventory(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertIsNone(r["hydrant"]["before"]["coverage"])
        self.assertNotIn(b"hydrant-0-A",draft)
        self.assertIn(b"hydrant-0-A",review)

    def test_labels(self):
        for label in ("HİDRANT-01","Fire Hydrant","HYD_1","Yangın Hidrantı"):
            self.assertTrue(PATTERNS["hydrant"].search(label))
        self.assertFalse(PATTERNS["hydrant"].search("FHC"))

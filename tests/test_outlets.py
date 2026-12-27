"""Synthetic floor network. No project defaults."""
import json
import unittest
from test_detectors import run, base
from test_fdc import fixture as inlet
from outlets import screen_outlets
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"outlet","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"applicability_verified":true,"limit_m":60,
  "nodes":{"A":[40,90],"B":[160,90],"C":[240,90]},
  "links":[["A","B",60],["B","C",40]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"accessible":true,"standpipe":"wet","protected":true,"basis":"test",
         "storz_mm":65,"compatible":true,"shared_supply":true,"direct_riser":true},
    "C":{"accessible":true,"standpipe":"dry","protected":true,"basis":"test",
         "storz_mm":50,"compatible":true,"shared_supply":false}
  }
}]""")[0]


class TestOutlets(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            m=dict(fixture(),lang=lang)
            other=dict(inlet(),floor=m["floor"],lang=lang)
            reports,review,draft=run([m,other],base(lang))
            r=reports["outlet"]
            self.assertEqual(r["before"]["uncovered_m"],40)
            self.assertEqual(r["proposed"],["C"])
            self.assertEqual(r["after_if_installed"]["uncovered_m"],0)
            for kind in (b"outlet",b"fdc"):
                self.assertIn(kind+b"-0-A",draft)
                for suffix in (b"-gaps",b"-proposed",b"-1-C"):
                    self.assertIn(kind+suffix,review)
                    self.assertNotIn(kind+suffix,draft)

    def test_middle_gap(self):
        m=fixture()
        m.update(confirmed=["A","C"],credited=["A","C"],eligible=[],links=[["A","B",75],["B","C",55]])
        self.assertEqual(screen_outlets(m)["before"]["uncovered_m"],10)

    def test_rejected_sites(self):
        for change in (dict(protected=False),dict(accessible=False),dict(standpipe="unknown"),
                       dict(storz_mm=80),dict(compatible=False),dict(shared_supply=True)):
            m=fixture()
            m["site_checks"]["C"].update(change)
            r=screen_outlets(m)
            self.assertFalse(r["proposed"])
            self.assertIn("C",r["issues"])

    def test_excluded_existing(self):
        m=fixture()
        m["site_checks"]["A"]["direct_riser"]=False
        r,review,draft=run([m],base("tr"))
        self.assertIn(b"outlet-0-A",review)
        self.assertNotIn(b"outlet-0-A",draft)
        self.assertEqual(r["outlet"]["after_if_installed"]["uncovered_m"],40)

    def test_limits_and_inventory(self):
        for change in (dict(limit_m=60.01),dict(verified_network=False),dict(applicability_verified=False)):
            with self.assertRaises(ValueError):
                screen_outlets(dict(fixture(),**change))
        r=screen_outlets(dict(fixture(),mode="inventory",eligible=[]))
        self.assertIsNone(r["before"]["coverage"])
        self.assertFalse(r["proposed"])

    def test_scan(self):
        for label in ("İtfaiye Su Alma Ağzı","ISAA-01","FHO","Standpipe hose outlet","Landing valve"):
            self.assertTrue(PATTERNS["outlet"].search(label))
        for label in ("FDC","İtfaiye Su Verme Ağzı","Fire hydrant","Yangın Dolabı"):
            self.assertFalse(PATTERNS["outlet"].search(label))

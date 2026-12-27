"""Synthetic inlet and vehicle positions, not design inputs."""
import json
import unittest
from test_detectors import run, base
from fdc import screen_fdc
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"fdc","country":"TR","lang":"tr","floor":"SITE","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"applicability_verified":true,"limit_m":18,
  "apparatus":["T"],"required":{"east":"A","west":"C"},
  "nodes":{"T":[130,100],"A":[190,100],"C":[40,100]},
  "links":[["T","A",12],["T","C",18]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"serves":"east","clear":true,"system_verified":true,"basis":"test",
         "dn_mm":100,"storz_65_count":2,"check_valve":true,"automatic_drain":true},
    "C":{"serves":"west","clear":true,"system_verified":true,"basis":"test",
         "dn_mm":100,"storz_65_count":2,"check_valve":true,"automatic_drain":true}
  }
}]""")[0]


class TestFDC(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=reports["fdc"]
            self.assertEqual(r["before"]["missing"],["west"])
            self.assertEqual(r["proposed"],["C"])
            self.assertFalse(r["after_if_installed"]["missing"])
            self.assertIn(b"fdc-0-A",draft)
            for tag in (b"fdc-gaps",b"fdc-proposed",b"fdc-1-C"):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_route(self):
        m=fixture()
        m["nodes"]["B"]=[90,110]
        m["links"][1:]=[["T","B",9],["B","C",9.01]]
        r=screen_fdc(m)
        self.assertFalse(r["proposed"])
        self.assertIn("apparatus_access",r["issues"]["C"])
        with self.assertRaises(ValueError):
            screen_fdc(dict(m,limit_m=19))

    def test_exclusions(self):
        for change in (dict(check_valve=False),dict(automatic_drain=False),dict(clear=False),
                       dict(dn_mm=90),dict(storz_65_count=1),dict(system_verified=False)):
            m=fixture()
            m["site_checks"]["A"].update(change)
            r,review,draft=run([m],base("tr"))
            self.assertIn("east",r["fdc"]["after_if_installed"]["missing"])
            self.assertNotIn(b"fdc-0-A",draft)
            self.assertIn(b"fdc-0-A",review)

    def test_inventory(self):
        m=dict(fixture(),applicability_verified=False)
        with self.assertRaises(ValueError):
            screen_fdc(m)
        r=screen_fdc(dict(m,mode="inventory",eligible=[]))
        self.assertIsNone(r["before"]["coverage"])
        self.assertFalse(r["proposed"])

    def test_scan(self):
        for label in ("FDC-01","Fire Department Connection","İtfaiye Su Verme Bağlantısı","ISVB"):
            self.assertTrue(PATTERNS["fdc"].search(label))
        for label in ("HYD","Yangın Hidrantı","İtfaiye Su Alma Ağzı"):
            self.assertFalse(PATTERNS["fdc"].search(label))

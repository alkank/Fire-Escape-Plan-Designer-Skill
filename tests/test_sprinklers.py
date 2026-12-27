"""Synthetic geometry, not project criteria."""
import json
import unittest
from test_detectors import run, base
from sprinklers import screen_sprinklers
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"sprinkler","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","scale_denominator":100,
  "nodes":{"A":[55,85]},"confirmed":["A"],"credited":["A"],"device_zone":{"A":"Z"},
  "review_label":[45,150],"ceiling_verified":true,"sites_screened":true,
  "zones":{"Z":{"box_mm":[40,70,60,30],"grid":[2,1],"unobstructed":true,
    "hazard":"fixture","model":"test","basis":"test","orientation":"pendent",
    "min_spacing_m":2,"max_spacing_m":3,"max_area_m2":9,
    "min_wall_m":0.2,"max_wall_m":1.5}}
}]""")[0]


class SprinklerTests(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            m=dict(fixture(),lang=lang)
            reports,review,draft=run([m],base(lang))
            r=reports["sprinkler"]
            self.assertEqual(r["before"]["unresolved_m2"],9)
            self.assertEqual(r["after_if_installed"]["unresolved_m2"],0)
            self.assertEqual(r["proposal_mm"],{"SPK_Z_2_1":[85,85]})
            self.assertIn(b"sprinkler-0-A",draft)
            for tag in (b"sprinkler-gaps",b"sprinkler-proposed",b"SPK_Z_2_1"):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_invalid_grid(self):
        for key,v in (("max_area_m2",8),("min_spacing_m",3.1),("max_wall_m",1.4)):
            m=fixture()
            if key=="min_spacing_m":
                m["zones"]["Z"]["max_spacing_m"]=4
            m["zones"]["Z"][key]=v
            r=screen_sprinklers(m)
            self.assertFalse(r["proposed"])
            self.assertEqual(r["after_if_installed"]["unresolved_m2"],18)

    def test_hold(self):
        m=fixture()
        m["nodes"]["A"][0]+=1
        r=screen_sprinklers(m)
        self.assertFalse(r["proposed"])
        self.assertEqual(r["zones"]["Z"]["off_grid"],["A"])
        m["sites_screened"]=False
        with self.assertRaises(ValueError):
            screen_sprinklers(m)
        m["mode"]="inventory"
        self.assertIsNone(screen_sprinklers(m)["before"]["coverage"])

    def test_unavailable(self):
        m=dict(fixture(),credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertEqual(r["sprinkler"]["after_if_installed"]["unresolved_m2"],9)
        self.assertNotIn(b"sprinkler-0-A",draft)
        self.assertIn(b"sprinkler-0-A",review)

    def test_scan(self):
        for label in ("SPK-01","Sprinkler Head","Yağmurlama Başlığı"):
            self.assertTrue(PATTERNS["sprinkler"].search(label))

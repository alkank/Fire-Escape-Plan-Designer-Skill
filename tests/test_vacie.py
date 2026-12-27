"""Synthetic routing scenarios only."""
import json
import unittest
from test_detectors import run, base
from vacie import screen_vacie
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"vacie","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"routing_verified":true,
  "nodes":{"A":[50,90],"B":[100,90],"P":[50,110],"Q":[100,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],
  "lines":{"L1":{"zone":"east","load_w":60,"point":"P"},
           "L2":{"zone":"west","load_w":50,"point":"Q"}},
  "scenarios":{"all":["east","west"],"east_only":["east"]},
  "controllers":{
    "A":{"basis":"test","access":true,"power_backup":true,"supervision":true,
         "alarm_interface":true,"automatic_message":true,"live_mic":true,
         "emergency_priority":true,"max_zones":2,"available_w":90,"outputs_w":{"1":75,"2":75}},
    "B":{"basis":"test","access":true,"power_backup":true,"supervision":true,
         "alarm_interface":true,"automatic_message":true,"live_mic":true,
         "emergency_priority":true,"max_zones":1,"available_w":60,"outputs_w":{"1":60}}
  },
  "routes":{"L1":["A","1"]},
  "options":[{"add":["B"],"compatible":true,"routes":{"L1":["A","1"],"L2":["B","1"]}}]
}]""")[0]


class TestVoiceControllers(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=reports["vacie"]
            self.assertEqual(r["before"]["missing_lines"],["L2"])
            self.assertEqual(r["proposed"],["B"])
            self.assertEqual(r["after_if_installed"]["loads_w"]["B"],{"all":50,"east_only":0})
            self.assertIn(b"vacie-0-A",draft)
            for tag in (b"vacie-gaps",b"vacie-proposed",b"vacie-1-B"):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_simultaneous(self):
        m=fixture()
        m["routes"]["L2"]=["A","2"]
        r=screen_vacie(m)
        self.assertEqual(r["before"]["faults"]["A"],["amplifier:all"])
        self.assertEqual(r["proposed"],["B"])
        m["scenarios"]={"east":["east"],"west":["west"]}
        self.assertFalse(screen_vacie(m)["proposed"])
        m["controllers"]["A"]["max_zones"]=1
        self.assertEqual(screen_vacie(m)["before"]["faults"]["A"],["zone_count"])

    def test_checks(self):
        for key in ("access","power_backup","supervision","alarm_interface",
                    "automatic_message","live_mic","emergency_priority"):
            m=fixture()
            m["controllers"]["B"][key]=False
            self.assertFalse(screen_vacie(m)["proposed"])
        m=fixture()
        m["controllers"]["B"]["outputs_w"]["1"]=49
        self.assertFalse(screen_vacie(m)["proposed"])

    def test_bad_routes(self):
        m=fixture()
        m["routes"]["L2"]=["A","1"]
        with self.assertRaises(ValueError):
            screen_vacie(m)
        with self.assertRaises(ValueError):
            screen_vacie(dict(fixture(),scenarios={"one":["east"]}))

    def test_inventory(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertIsNone(r["vacie"]["before"]["coverage"])
        self.assertNotIn(b"vacie-0-A",draft)
        self.assertIn(b"vacie-0-A",review)

    def test_scan(self):
        for label in ("Acil Anons Santrali","AAS-01","Voice alarm controller","VACIE","VACP"):
            self.assertTrue(PATTERNS["vacie"].search(label))
        for label in ("Yangın alarm paneli","Acil anons hoparlörü","FACP","VAS"):
            self.assertFalse(PATTERNS["vacie"].search(label))

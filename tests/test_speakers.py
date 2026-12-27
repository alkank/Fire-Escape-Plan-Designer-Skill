"""Synthetic acoustic scenarios. No project defaults."""
import json
import unittest
from test_detectors import run, base
from speakers import screen_speakers
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"speaker","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"routing_verified":true,"available_w":{"L":20},
  "nodes":{"A":[50,90],"B":[100,90],"P":[95,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],
  "points":{"P":{"zone":"Z","space":"other","height_m":1.5,"ambient_dba":55,
                 "margin_db":15,"min_dba":65,"min_sti":0.55}},
  "speakers":{
    "A":{"zone":"Z","line":"L","tap_w":6,"level_3m_dba":84,
         "emergency_priority":true,"compatible":true,"power_verified":true},
    "B":{"zone":"Z","line":"L","tap_w":6,"level_3m_dba":84,
         "emergency_priority":true,"compatible":true,"power_verified":true}
  },
  "baseline":{"basis":"test A","readings":{"P":{"dba":71,"sti":0.42}}},
  "options":[{"add":["B"],"basis":"test A+B","readings":{"P":{"dba":74,"sti":0.62}}}]
}]""")[0]


class TestSpeakers(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=reports["speaker"]
            self.assertEqual(r["before"]["failures"]["P"],["intelligibility"])
            self.assertEqual(r["proposed"],["B"])
            self.assertEqual(r["after_if_installed"]["loads_w"]["L"],12)
            self.assertIn(b"speaker-0-A",draft)
            for tag in (b"speaker-gaps",b"speaker-proposed",b"speaker-1-B"):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_limits(self):
        for change in (dict(space="bath"),dict(space="sleep"),dict(space="shower"),
                       dict(ambient_dba=60,margin_db=1),dict(zone="Y")):
            m=fixture()
            m["points"]["P"].update(change)
            self.assertFalse(screen_speakers(m)["proposed"])

    def test_evidence(self):
        m=fixture()
        del m["options"][0]["readings"]["P"]["sti"]
        r=screen_speakers(m)
        self.assertFalse(r["proposed"])
        self.assertIn("pending",r["trials"][0]["failures"]["P"])
        m["points"]["P"]["height_m"]=2
        with self.assertRaises(ValueError):
            screen_speakers(m)

    def test_power_and_priority(self):
        for change in (dict(tap_w=15),dict(emergency_priority=False),dict(compatible=False),
                       dict(power_verified=False),dict(level_3m_dba=121),dict(level_3m_dba=74)):
            m=fixture()
            m["speakers"]["B"].update(change)
            self.assertFalse(screen_speakers(m)["proposed"])

    def test_inventory(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertIsNone(r["speaker"]["before"]["coverage"])
        self.assertNotIn(b"speaker-0-A",draft)
        self.assertIn(b"speaker-0-A",review)

    def test_scan(self):
        for label in ("Acil Anons Hoparlörü","AAH-01","Voice alarm speaker","VA-SPK","VAS"):
            self.assertTrue(PATTERNS["speaker"].search(label))
            self.assertFalse(PATTERNS["sprinkler"].search(label))
        for label in ("Siren","SPK","Music speaker","Fire Alarm Panel"):
            self.assertFalse(PATTERNS["speaker"].search(label))

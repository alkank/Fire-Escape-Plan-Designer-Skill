"""Synthetic sites and shifts."""
import json
import unittest
from test_detectors import run, base
from panels import screen_panels
from find_call_points import PATTERNS


def fixture():
    return json.loads("""[{
  "kind":"panel","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"schedule_verified":true,"review_node":"R",
  "periods":["day","night"],"nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "panels":{
    "A":{"role":"main","room":"entry","staffed":["day"],"basis":"test",
         "accessible":true,"power":true,"compatible":true,"signals_verified":true,
         "capacity_verified":true,"circuits":[{"load":40,"limit":50}]},
    "B":{"role":"repeater","room":"security","staffed":["night"],"basis":"test",
         "accessible":true,"power":true,"compatible":true,"signals_verified":true}
  }
}]""")[0]


class TestPanels(unittest.TestCase):
    def test_layers(self):
        for lang in ("en","tr"):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            r=reports["panel"]
            self.assertEqual(r["before"]["unmonitored"],["night"])
            self.assertEqual(r["proposed"],["B"])
            self.assertEqual(r["after_if_installed"]["monitors"]["night"],["B"])
            self.assertIn(b"panel-0-A",draft)
            for tag in (b"panel-gaps",b"panel-proposed",b"panel-1-B",b'data-role="repeater"'):
                self.assertIn(tag,review)
                self.assertNotIn(tag,draft)

    def test_staffing(self):
        m=fixture()
        m["panels"]["A"]["staffed"].append("night")
        self.assertFalse(screen_panels(m)["proposed"])
        m=fixture()
        m["panels"]["B"]["room"]="entry"
        with self.assertRaises(ValueError):
            screen_panels(m)
        m["panels"]["B"]["staffed"]=["day"]
        self.assertFalse(screen_panels(m)["proposed"])

    def test_screening(self):
        for change in (dict(role="secondary"),dict(accessible=False),dict(compatible=False),
                       dict(power=False),dict(signals_verified=False),dict(staffed=[])):
            m=fixture()
            m["panels"]["B"].update(change)
            self.assertFalse(screen_panels(m)["proposed"])

    def test_overload(self):
        m=fixture()
        m["panels"]["A"]["circuits"][0]["load"]=51
        r=screen_panels(m)
        self.assertIn("circuit_overload",r["issues"]["A"])
        self.assertFalse(r["proposed"])
        self.assertEqual(r["after_if_installed"]["unmonitored"],["day","night"])

    def test_new_main(self):
        m=dict(fixture(),confirmed=[],credited=[],eligible=["A","B"],options=[["A"],["A","B"]])
        self.assertEqual(screen_panels(m)["proposed"],["A","B"])

    def test_inventory(self):
        m=dict(fixture(),mode="inventory",eligible=[],credited=[])
        r,review,draft=run([m],base("tr"))
        self.assertIsNone(r["panel"]["before"]["coverage"])
        self.assertNotIn(b"panel-0-A",draft)
        self.assertIn(b"panel-0-A",review)

    def test_scan(self):
        for label in ("Yangın Alarm Paneli","Yangın Kontrol Paneli","FACP-1","Fire Alarm Control Panel","Tekrarlayıcı Panel"):
            self.assertTrue(PATTERNS["panel"].search(label))
        for label in ("Yangın Pompası Panosu","Fire alarm button","Electrical panel"):
            self.assertFalse(PATTERNS["panel"].search(label))

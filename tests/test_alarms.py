"""Synthetic data only. No design limits are implied."""
import unittest
from test_detectors import base, run, detector
from alarms import screen_alarms
from find_call_points import PATTERNS


def fixture(kind):
    m=detector("heat")
    for k in ("zones","device_zone","ceiling_verified"):
        del m[k]
    audible=kind=="siren"
    m["level_3m_dba"]={"A":86,"C":90}
    m.update(kind=kind,points={k:dict(ambient_dba=55,margin_db=15,min_dba=65,height_m=1.5,space="other")
             if audible else dict(height_m=1.5) for k in ("P","Q","R")})
    m["nodes"].update(P=[60,110],Q=[100,110],R=[145,110])
    def check(ok):
        return dict(basis="fixture",received_dba=70 if ok else 69) if audible else dict(
            basis="fixture",inside_volume=True,clear_view=ok,ambient_ok=True)
    m["checks"]={"A":{"P":check(True),"Q":check(False)},"C":{"Q":check(True)}}
    return m


class TestAlarms(unittest.TestCase):
    def test_points(self):
        for kind in ("siren","strobe"):
            r=screen_alarms(fixture(kind))
            self.assertEqual(r["before"]["flags"],["Q","R"])
            self.assertEqual(r["before"]["pending"],["R"])
            self.assertEqual(r["proposed"],["C"])
            self.assertEqual(r["after_if_installed"]["flags"],["R"])

    def test_separate_layers(self):
        for lang in ("tr","en"):
            items=[dict(fixture(k),lang=lang) for k in ("siren","strobe")]
            items[1]["marker_mm"]={"A":[75,90],"C":[115,90]}
            _,review,draft=run(items,base(lang))
            for key in (b"siren",b"strobe"):
                self.assertIn(key+b"-0-A",draft)
                for suffix in (b"-1-C",b"-gaps",b"-proposed"):
                    self.assertIn(key+suffix,review)
                    self.assertNotIn(key+suffix,draft)

    def test_limits(self):
        m=fixture("siren")
        m["points"]["Q"]["min_dba"]=71
        self.assertFalse(screen_alarms(m)["proposed"])
        for key in ("inside_volume","ambient_ok","clear_view"):
            m=fixture("strobe")
            m["checks"]["C"]["Q"][key]=False
            self.assertFalse(screen_alarms(m)["proposed"])

    def test_inventory(self):
        for kind in ("siren","strobe"):
            m=fixture(kind)
            m["mode"]="inventory"
            with self.assertRaises(ValueError):
                screen_alarms(m)
            m.update(credited=[],eligible=[])
            r,review,draft=run([m],base("tr"))
            self.assertIsNone(r[kind]["before"]["coverage"])
            self.assertIn(b"-0-A",review)
            self.assertNotIn(b"-0-A",draft)

    def test_labels(self):
        for text in ("Flaşörlü Siren","HORN_STROBE"):
            for k in ("siren","strobe"):
                self.assertTrue(PATTERNS[k].search(text))

"""Geometric fixtures only. Test numbers are not design values."""
import unittest
from xml.dom import minidom
from test_egress import sample, run, root, model
from detectors import screen_detectors


def detector(kind):
    zone=dict(type=kind,model="fixture",basis="test",suitability="test",
              height_m=3,max_height_m=4,grid=[4,2],unobstructed=True,
              box_mm=[40,70,80,40],radius_m=3,max_area_m2=16)
    return dict(kind=kind,country="TR",lang="tr",floor="L1",drawing="fixture",
                dimensions="synthetic",rule="test",mode="coverage",scale_denominator=100,
                nodes={"A":[60,90],"C":[100,90]},device_zone={"A":"Z","C":"Z"},
                zones={"Z":zone},confirmed=["A"],credited=["A"],eligible=["C"],
                ceiling_verified=True,sites_screened=True,review_label=[45,150])


def base(lang):
    doc=minidom.parse(str(root/"assets"/("a3.tr.svg" if lang=="tr" else "a3.svg")))
    for g in doc.getElementsByTagName("g"):
        if g.getAttribute("id")=="guides":
            g.parentNode.removeChild(g)
    return doc.toxml(encoding="utf-8")


class TestDetectors(unittest.TestCase):
    def test_both_types(self):
        for kind in ("smoke","heat"):
            m=detector(kind)
            r=screen_detectors(m)
            self.assertEqual(r["before"]["unresolved_m2"],16)
            self.assertEqual(r["proposed"],["C"])
            self.assertEqual(r["after_if_installed"]["unresolved_m2"],0)
            m["zones"]["Z"]["max_area_m2"]=8
            self.assertEqual(screen_detectors(m)["after_if_installed"]["unresolved_m2"],16)

    def test_no_cross_wall(self):
        m=detector("smoke")
        m["zones"]["Z"].update(radius_m=20,max_area_m2=100)
        m["zones"]["Y"]=dict(m["zones"]["Z"],box_mm=[120,70,80,40])
        r=screen_detectors(m)
        self.assertEqual(r["after_if_installed"]["unresolved_m2"],32)
        self.assertTrue(all(v["zone"]=="Y" for v in r["before"]["unresolved"]))

    def test_input_and_height(self):
        for change in (dict(height_m=5),dict(type="heat"),dict(unobstructed=False),
                       dict(grid=[1,0]),dict(radius_m=-1),dict(basis="")):
            m=detector("smoke")
            m["zones"]["Z"].update(change)
            with self.assertRaises(ValueError):
                screen_detectors(m)

    def test_inventory_and_excluded(self):
        m=detector("heat")
        m.update(credited=[],eligible=[],device_zone={"A":"Z"})
        r=screen_detectors(m)
        self.assertEqual(r["before"]["unresolved_m2"],32)
        m.update(mode="inventory")
        self.assertIsNone(screen_detectors(m)["before"]["coverage"])
        _,review,draft=run([m],base("tr"))
        self.assertIn(b"heat-0-A",review)
        self.assertNotIn(b"heat-0-A",draft)

    def test_combined_layers(self):
        for lang in ("tr","en"):
            models=[detector("smoke"),detector("heat"),sample("exit"),sample("light"),
                    model("mcp"),model("cab"),model("ext")]
            for m in models:
                m["lang"]=lang
            _,review,draft=run(models,base(lang))
            for data,n in ((review,21),(draft,7)):
                groups=minidom.parseString(data).getElementsByTagName("g")
                layers=[g.getAttribute("id") for g in groups if g.getAttribute("inkscape:groupmode")=="layer"]
                self.assertEqual(len(set(layers)),n)
                for kind in ("heat","smoke"):
                    self.assertIn(kind+"-existing",layers)
                    self.assertEqual(kind+"-proposed" in layers,n==21)
                    self.assertEqual(kind+"-gaps" in layers,n==21)
                self.assertIn(b"ai-notice",data)

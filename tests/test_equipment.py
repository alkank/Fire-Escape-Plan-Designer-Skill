"""Run with python -B tests/test_equipment.py."""
import sys
import unittest
from pathlib import Path
from xml.dom import minidom

root = Path(__file__).resolve().parents[1] / "fep-designer"
sys.path.insert(0,str(root/"scripts"))
from equipment import analyse, evaluate, run


def model(kind):
    m = dict(kind=kind, country="TR", floor="L1", drawing="fixture", rule="test",
             dimensions="synthetic", verified_network=True, sites_screened=True,
             confirmed=["A","C"], credited=["A","C"], eligible=["B"], review_label=[45,150],
             nodes={"A":[40,90],"B":[110,90],"C":[180,90]},
             links=[["A","B",20],["B","C",20]], escape_route=["A","B","C"])
    if kind=="cab":
        m.update(limit_m=25, hose_type="semi_rigid", hose_length_m=30, spacing_m=30,
                 compartment="S1",runs=[["A","B","C"]],reels=["A","B","C"])
    elif kind=="ext":
        m.update(limit_m=25, construction_area_m2=501,hazard="medium",agent_basis="test")
    else:
        m.update(limit_m=60)
    return m


class Equipment(unittest.TestCase):
    def test_count(self):
        m=model("ext")
        for hazard,area,n in [("low",500,1),("low",501,2),("high",500,2),("medium",501,3)]:
            r=analyse(dict(m,hazard=hazard,construction_area_m2=area),evaluate)
            self.assertEqual(r["before"]["required_count"],n)
            self.assertEqual(len(r["proposed"]),max(0,n-2))
        with self.assertRaises(ValueError):
            analyse(dict(m,limit_m=26),evaluate)

    def test_access(self):
        m=model("ext")
        m.update(links=[["A","B",30],["B","C",30]], construction_area_m2=100)
        r=analyse(m,evaluate)
        self.assertEqual(r["before"]["uncovered_m"],10)
        self.assertEqual(r["after_if_installed"]["uncovered_m"],0)
        self.assertEqual(r["proposed"],["B"])

    def test_spacing_is_not_reach(self):
        m=model("cab")
        r=analyse(m,evaluate)
        self.assertEqual(r["before"]["uncovered_m"],0)
        self.assertEqual(r["before"]["spacing_excess_m"],10)
        self.assertEqual(r["proposed"],["B"])
        self.assertFalse(r["after_if_installed"]["spacing_violations"])
        m.update(spacing_m=45,extended_spacing_verified=True,sprinkler_protected=True)
        with self.assertRaises(ValueError):
            analyse(m,evaluate)
        m.update(fire_service_outlets_on_floors=True)
        self.assertFalse(analyse(m,evaluate)["proposed"])
        m.update(limit_m=16)
        self.assertEqual(analyse(m,evaluate)["before"]["uncovered_m"],8)
        for change in (dict(hose_type="flat",reels=[],hose_length_m=21),
                       dict(limit_m=31),dict(runs=[]),dict(sites_screened=False)):
            with self.assertRaises(ValueError):
                analyse(dict(m,**change),evaluate)

    def test_combined(self):
        doc=minidom.parse(str(root/"assets/a3.tr.svg"))
        for g in doc.getElementsByTagName("g"):
            if g.getAttribute("id")=="guides":
                g.parentNode.removeChild(g)
        e,c,b=[model(k) for k in ("ext","cab","mcp")]
        c["reels"]=["A","B"]
        e["marker_mm"]={k:[x,y-22] for k,(x,y) in e["nodes"].items()}
        b["marker_mm"]={k:[x,y+22] for k,(x,y) in b["nodes"].items()}
        for m in (e,c,b):
            m["lang"]="tr"
        e["credited"]=["A"]
        reports,review,draft=run([e,c,b],doc.toxml(encoding="utf-8"))
        self.assertEqual(reports["ext"]["excluded"],["C"])
        for data,expected in [(review,9),(draft,3)]:
            xml=minidom.parseString(data)
            layers=[g.getAttribute("id") for g in xml.getElementsByTagName("g")
                    if g.getAttribute("inkscape:groupmode")=="layer"]
            self.assertEqual(len(layers),expected)
            for kind in ("ext","cab","mcp"):
                self.assertIn(kind+"-existing",layers)
                for suffix in ("-proposed","-gaps"):
                    self.assertEqual(kind+suffix in layers,expected==9)
            self.assertIn(b">YD<",data)
            self.assertEqual(b"ext-0-C" in data,expected==9)


if __name__=="__main__":
    unittest.main()

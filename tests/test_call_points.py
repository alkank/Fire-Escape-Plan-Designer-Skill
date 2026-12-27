"""Run with python -B tests/test_call_points.py. No optional scanner packages needed."""
from pathlib import Path
import sys
import unittest
from xml.dom import minidom

SKILL = Path(__file__).resolve().parents[1] / "fep-designer"
sys.path.insert(0, str(SKILL / "scripts"))
from call_points import analyse, render


class CallPoints(unittest.TestCase):
    def setUp(self):
        self.model = dict(floor="test", drawing="fixture", dimensions="synthetic",
                          country="TR", rule="test", limit_m=60, verified_network=True,
                          nodes={"A":[30, 95], "B":[115, 95], "C":[200, 95]},
                          links=[["A","B",70], ["B","C",70]], confirmed=["A","C"],
                          eligible=["B"], escape_route=["A","B","C"], review_label=[12,40])

    def test_interior_gap(self):
        result = analyse(self.model)
        self.assertEqual(result["before"]["uncovered_m"], 20)
        self.assertEqual(result["proposed"], ["B"])
        self.assertFalse(result["after_if_installed"]["gaps"])
        self.model.update(links=[["A","C",140]], eligible=[], escape_route=["A","C"])
        del self.model["nodes"]["B"]
        gap, = analyse(self.model)["before"]["gaps"]
        self.assertEqual((gap["from_m"],gap["to_m"]), (60,80))

    def test_boundary(self):
        self.model.update(links=[["A","B",60], ["B","C",60]])
        self.assertFalse(analyse(self.model)["proposed"])

    def test_invalid(self):
        for change in (dict(limit_m=61), dict(verified_network=False),
                       dict(eligible=["A"]), dict(escape_route=["A","C"])):
            with self.assertRaises(ValueError):
                analyse(dict(self.model, **change))

    def test_independent_layers(self):
        for lang, name in (("en","a3.svg"), ("tr","a3.tr.svg")):
            self.model["lang"] = lang
            dom = minidom.parse(str(SKILL / "assets" / name))
            for g in dom.getElementsByTagName("g"):
                if g.getAttribute("id") == "guides":
                    g.parentNode.removeChild(g)
            for review in (True, False):
                data = render(dom.toxml(encoding="utf-8"), self.model, analyse(self.model), review)
                out = minidom.parseString(data)
                ids = {g.getAttribute("id") for g in out.getElementsByTagName("g")}
                self.assertTrue({"ai-notice","draft","mcp-existing"} <= ids)
                self.assertEqual("mcp-proposed" in ids, review)
                self.assertEqual("mcp-gaps" in ids, review)
                self.assertEqual(len(out.getElementsByTagName("svg")), 4 if review else 3)


if __name__ == "__main__":
    unittest.main()

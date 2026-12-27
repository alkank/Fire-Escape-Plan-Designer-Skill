"""Run python -B -m unittest discover -s tests"""
import unittest
from xml.dom import minidom
from test_equipment import root, model
from equipment import run
from egress import screen


def sample(kind):
    m = model(kind)
    m.update(confirmed=["A"], eligible=["C"], occupant_load=201, targets=["P","Q"],
             nodes={"A":[50,65],"C":[160,65],"P":[75,65],"Q":[130,65]})
    base = dict(minutes=120,serviceable=True)
    if kind=="exit":
        base.update(height_cm=15,mount_cm=210,mode="internal",direction_verified=True)
        m.update(routes_verified=True,devices={
            "A":dict(base,symbol="E001",direction="left",views_m={"P":30,"Q":31}),
            "C":dict(base,symbol="E002",direction="right",views_m={"Q":12})})
    else:
        base.update(automatic=True)
        m.update(mode="photometry",route_centreline=True,photometric_basis="test only",
                 devices={"A":dict(base,lux={"P":[1,.5],"Q":[.3,.1]}),
                          "C":dict(base,lux={"P":[0,0],"Q":[.7,.4]})})
    return m


class TestEgress(unittest.TestCase):
    def test_signs(self):
        m=sample("exit")
        r=screen(m)
        self.assertEqual(r["before"]["flags"],["Q"])
        self.assertEqual(r["proposed"],["C"])
        self.assertFalse(r["after_if_installed"]["flags"])
        d=m["devices"]["A"]
        d.update(mode="external",luminance_cd_m2=2,contrast=.5,views_m={"P":15,"Q":15.1})
        self.assertEqual(screen(m)["before"]["flags"],["Q"])
        d.update(mount_cm=241,height_cm=14,contrast=.4,direction_verified=False)
        self.assertEqual(set(screen(m)["site_checks"]["A"]["issues"]),
                         {"mount","height","contrast","direction"})
        self.assertFalse(screen(m)["credited"])

    def test_minutes(self):
        for kind in ("exit","light"):
            m=sample(kind)
            m["devices"]["A"]["minutes"]=60
            self.assertFalse(screen(m)["credited"])
            m["occupant_load"]=200
            self.assertEqual(screen(m)["credited"],["A"])

    def test_lux(self):
        m=sample("light")
        r=screen(m)
        self.assertEqual(r["before"]["flags"],["Q"])
        self.assertEqual(r["proposed"],["C"])
        self.assertFalse(r["after_if_installed"]["flags"])
        m["devices"]["A"]["lux"]["P"]=[41,21]
        self.assertTrue(screen(m)["after_if_installed"]["flags"])
        del m["devices"]["C"]["lux"]["P"]
        with self.assertRaises(ValueError):
            screen(m)

    def test_preliminary(self):
        m=sample("light")
        m["mode"]="preliminary"
        for k,v in m["devices"].items():
            v.pop("lux")
            v["near"]=["P" if k=="A" else "Q"]
        r=screen(m)
        self.assertEqual(r["proposed"],["C"])
        self.assertEqual(r["after_if_installed"]["photometry"],"PENDING_ALL_POINTS")
        self.assertEqual(r["after_if_installed"]["flags"],["P","Q"])

    def test_all_layers(self):
        for name in ["a3.svg","a3.tr.svg"]:
            doc=minidom.parse(str(root/"assets"/name))
            for g in doc.getElementsByTagName("g"):
                if g.getAttribute("id")=="guides":
                    g.parentNode.removeChild(g)
            models=[sample("exit"),sample("light"),model("mcp"),model("cab"),model("ext")]
            _,review,draft=run(models,doc.toxml(encoding="utf-8"))
            for data,n in [(review,15),(draft,5)]:
                layers=[g.getAttribute("id") for g in minidom.parseString(data).getElementsByTagName("g")
                        if g.getAttribute("inkscape:groupmode")=="layer"]
                self.assertEqual(len(set(layers)),n)
                for kind in ("exit","light","ext","cab","mcp"):
                    self.assertIn(kind+"-existing",layers)
                    for suffix in ("-proposed","-gaps"):
                        self.assertEqual(kind+suffix in layers,n==15)
                self.assertIn(b"ai-notice",data)
                self.assertEqual(b"PROPOSED" in data,n==15)

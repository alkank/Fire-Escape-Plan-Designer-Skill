"""Synthetic findings only."""
import copy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from test_equipment import root, model
from test_egress import sample
from test_takeoff import guide, ext
from equipment import screen_sheet
from report import ARTICLES, TEXT, collect, page


def find(result,**want):
    return [x for x in result["findings"] if all(x[k]==v for k,v in want.items())]


def examples():
    for f in sorted((root/"references").glob("*.md")):
        for block in f.read_text(encoding="utf-8").split("```json")[1:]:
            try:
                models = json.loads(block.split("```")[0])
            except ValueError:
                continue
            if isinstance(models,list) and models and all(isinstance(m,dict) and "kind" in m and "nodes" in m for m in models):
                yield f.name,models


class ReportTest(unittest.TestCase):
    def test_gap_closed_by_a_proposal_is_planned(self):
        r = collect([[guide("travel.md")]])
        x = find(r,code="one_way",subject="T")[0]
        self.assertEqual((x["state"],x["value"],x["limit"],x["unit"]),("planned",20,15,"m"))
        self.assertEqual(x["new"],screen_sheet([guide("travel.md",0)])[0][1]["proposed"])
        self.assertTrue(find(r,code="dead_end",subject="T"))
        self.assertIn("32",x["article"])

    def test_defect_left_after_the_proposal_is_open(self):
        r = collect([[guide("compartments.md")]])
        self.assertEqual(find(r,code="area")[0]["state"],"planned")
        door = find(r,code="rating",subject="D1")[0]
        self.assertEqual((door["state"],door["value"],door["limit"],door["new"]),("open",60,90,[]))

    def test_value_after_a_partial_improvement(self):
        m = ext()
        m["eligible"],m["specs"] = ["B"],{"B":"6 kg ABC"}
        x = find(collect([[m]]),code="uncovered")[0]
        self.assertEqual(x["state"],"open")
        self.assertLess(x["after"],x["value"])
        self.assertEqual(x["new"],["B"])

    def test_unverified_data_is_never_clean(self):
        m = next(x for _,s in examples() for x in s if x["kind"]=="tank")
        m = dict(m,mode="inventory",eligible=[],options=[])
        r = collect([[m]])
        self.assertEqual([x["state"] for x in r["findings"]],["unverified"])
        self.assertEqual(r["scope"]["tank"][m["floor"]]["state"],"unverified")

    def test_checks_not_run_are_listed(self):
        r = collect([[ext()]])
        self.assertIn("travel",r["missing"])
        self.assertNotIn("ext",r["missing"])

    def test_out_of_service_device_is_a_finding(self):
        m = ext()
        m["credited"] = []
        x = find(collect([[m]]),code="unavailable",subject="A")[0]
        self.assertEqual(x["state"],"open")

    def test_existing_building_advice_stays_apart(self):
        m = guide("smoke-control.md")
        m["building"] = "existing"
        r = collect([[m]])
        self.assertEqual({x["state"] for x in find(r,subject="OT") if x["code"]=="airflow"}-{"planned"},set())
        m["eligible"] = []
        x = find(collect([[m]]),subject="OT",code="airflow")[0]
        self.assertEqual(x["state"],"advice")

    def test_building_items_are_reported_once(self):
        a = guide("stairs.md")
        b = dict(copy.deepcopy(a),floor="3")
        self.assertEqual(len(find(collect([[a],[b]]),code="min_width",subject="B")),1)

    def test_floor_cannot_be_given_twice(self):
        with self.assertRaises(ValueError):
            collect([[ext()],[ext()]])

    def test_every_guide_example(self):
        """Each open point of an analysis reaches the report, with words in both languages."""
        seen = 0
        for name,models in examples():
            for lang in ("tr","en"):
                sheet = [dict(m,lang=lang) for m in models]
                r = collect([sheet])
                for x in r["findings"]+r["rejected"]:
                    self.assertTrue(x["known"],(name,x["kind"],x["code"]))
                    self.assertTrue(x["text"])
                for m,rep in screen_sheet(sheet):
                    states = {x["state"] for x in r["findings"] if x["kind"]==m["kind"]}
                    if rep["status"].endswith("ISSUES_REMAIN"):
                        self.assertIn("open",states,(name,m["kind"]))
                    before = rep["before"]
                    if any(before.get(k) for k in ("flags","uncovered_m","unresolved_m2","count_shortfall","spacing_violations","spacing_issues","missing")):
                        self.assertTrue(states&{"open","planned","advice"},(name,m["kind"]))
                    seen += 1
        self.assertGreater(seen,50)

    def test_report_guides(self):
        for name in ("report.md","report.tr.md"):
            r = collect([[guide(name)]])
            self.assertEqual([(x["code"],x["state"]) for x in r["findings"]],[("min_width","open"),("half_load","planned")])

    def test_every_drawn_code_has_words(self):
        import call_points as c
        for kind,name in dict(stairs="STAIR",compartment="FIRE",smokecontrol="SMOKE",assembly="ASSEMBLY",access="ACCESS",aed="AID",
                              cutoff="CUTOFF",gas="GAS",blanket="BLANKET",vehicle="VEHICLE").items():
            self.assertLessEqual(set(getattr(c,name+"_CHECKS")),set(TEXT[kind]))

    def test_unknown_code_stays_visible(self):
        from report import words
        self.assertEqual(words("ext","brand_new",0),("brand_new",False))

    def test_articles_follow_the_regulation(self):
        m = ext()
        self.assertIn("99",find(collect([[m]]),code="uncovered")[0]["article"])
        m.update(regulation="2026",required_count=2,count_basis="test")
        self.assertIn("101",find(collect([[m]]),code="uncovered")[0]["article"])
        for v in ARTICLES.values():
            self.assertEqual(len(v),3)

    def test_other_country_uses_the_model_rule(self):
        m = sample("exit")
        m.update(country="US",rule="Local 7.10",minutes=90)
        for d in m["devices"].values():
            d["view_limit_m"] = 30
        for x in collect([[m]])["findings"]:
            self.assertEqual(x["article"],"Local 7.10")

    def test_page(self):
        m = ext()
        m["drawing"] = "<script>alert(1)</script>"
        r = collect([[m]])
        html = page(r,"A & B <b>")
        self.assertNotIn("<script",html)
        self.assertIn("A &amp; B &lt;b&gt;",html)
        self.assertNotIn("B <b>",html)
        self.assertIn("Bu rapor yapay zeka tarafından üretilmiştir. Yetkili mühendis onayı olmadan kullanılmamalıdır.",html)
        self.assertIn("uygunluk belgesi değildir",html)
        self.assertIn('lang="tr"',html)
        self.assertIsNone(re.search(r"https?://|<img|<link",html))

    def test_no_finding_is_not_called_compliant(self):
        m = ext()
        m.update(limit_m=25,confirmed=["A","B","C"],credited=["A","B","C"],eligible=[],specs={})
        m["site_checks"].update(B={"mass_kg":6},C={"mass_kg":6})
        r = collect([[m]])
        self.assertEqual(r["scope"]["ext"]["L1"],dict(state="none",open=0,planned=0,advice=0,check=0))
        html = page(r,"X")
        self.assertIn("Eksik bulunmadı",html)
        self.assertNotIn("uygundur",html)

    def test_command(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d/"a.json").write_text(json.dumps([ext()]),encoding="utf-8")
            (d/"b.json").write_text(json.dumps([ext("L2")]),encoding="utf-8")
            subprocess.run([sys.executable,str(root/"scripts/report.py"),str(d/"a.json"),str(d/"b.json"),str(d/"out"),
                            "--project","Test","--date","2026-12-27"],check=True)
            self.assertEqual(sorted(p.name for p in (d/"out").iterdir()),["report.html","report.json"])
            self.assertIn("27.12.2026",(d/"out/report.html").read_text(encoding="utf-8"))


if __name__=="__main__":
    unittest.main()

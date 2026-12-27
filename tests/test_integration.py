"""Repository-wide consistency checks and regression cases on synthetic data."""
import json
import re
import unittest
from xml.etree import ElementTree as ET

from test_detectors import base, root, run
from test_alarms import fixture as alarms
from test_equipment import model
from test_simulate import model as building
from test_travel import fixture as travel
from test_vehicle_access import site
from alarms import screen_alarms
from call_points import EQUIPMENT_ICONS
from report import collect
from simulate import page, simulate
from takeoff import takeoff
from vehicle_access import crosses_interior, screen_vehicle_access


class IntegrationTests(unittest.TestCase):
    def test_scanner_labels(self):
        from find_call_points import PATTERNS
        self.assertEqual(set(PATTERNS),set(EQUIPMENT_ICONS))
        for kind, labels in {"gas":["GD","GV","Gaz vanası"], "compartment":["Fire door","Yangın kapısı"],
                             "blanket":["Fire blanket","Yangın battaniyesi"],"width":["TX"],"travel":["TX"]}.items():
            for label in labels:
                self.assertRegex(label,PATTERNS[kind])
        self.assertNotRegex("Fire blanket",PATTERNS["compartment"])

    def test_bilingual_templates(self):
        for icon in EQUIPMENT_ICONS.values():
            self.assertTrue((root/"assets"/icon).is_file())
        for lang in ("tr","en"):
            ids=[n.get("id") for n in ET.fromstring(base(lang)).iter() if n.get("id")]
            self.assertEqual(len(set(ids)),len(ids))
            for kind in EQUIPMENT_ICONS:
                for suffix in ("existing","proposed","gaps"):
                    self.assertIn(kind+"-"+suffix,ids)

    def test_complete_reference_models(self):
        for path in sorted((root/"references").glob("*.md")):
            for raw in re.findall(r"```json\s*(.*?)```",path.read_text(encoding="utf-8"),re.S):
                with self.subTest(file=path.name):
                    models=json.loads(raw)
                    if not isinstance(models,list) or not models or "kind" not in models[0]:
                        continue
                    # The equipment guides show only additional fields for cabinets and extinguishers.
                    if path.name in ("equipment.md","ekipman.md") and "drawing" not in models[0]:
                        continue
                    lang=models[0].get("lang","en")
                    _,review,draft=run(models,base(lang))
                    for svg in (review,draft):
                        ids=[n.get("id") for n in ET.fromstring(svg).iter() if n.get("id")]
                        self.assertEqual(len(ids),len(set(ids)))
                        self.assertIn("draft",ids)
                        self.assertIn("ai-notice",ids)
                    self.assertFalse(any(k.endswith(("-proposed","-gaps")) for k in ids))
                    self.assertIsNotNone(ET.fromstring(review).find("./*[@id='review-warning']"))
                    self.assertNotIn("review-warning",ids)
                    collect([models])
                    takeoff([models])

    def test_door_inventory_without_width_data(self):
        for kind in ("width","travel"):
            m=dict(travel(),kind=kind,mode="inventory",eligible=[])
            del m["exits"]
            self.assertEqual([x["state"] for x in takeoff([[m]])["items"]],["unverified"]*2)

    def test_missing_dead_end_limit_needs_review(self):
        m=dict(travel(),building="existing")
        rows=collect([[m]])["findings"]
        self.assertTrue(any(r["code"]=="dead_end_review" and r["state"]=="check" for r in rows))

    def test_inaccessible_call_point(self):
        m=dict(model("mcp"),site_checks={"A":{"accessible":False}},credited=["A"])
        r,review,draft=run([m],base("en"))
        self.assertEqual(r["mcp"]["before"]["uncovered_m"],40)
        self.assertEqual(r["mcp"]["proposed"],["B"])
        self.assertIn(b"mcp-0-A",review)
        self.assertNotIn(b"mcp-0-A",draft)
        self.assertNotIn(b"mcp-0-C",draft)

    def test_siren_minima(self):
        for space,ambient in (("other",60),("bath",45),("shower",45),("sleep",45)):
            m=alarms("siren")
            m["points"]["Q"].update(space=space,ambient_dba=ambient,margin_db=1)
            self.assertEqual(screen_alarms(m)["required_dba"]["Q"],75)
            self.assertFalse(screen_alarms(m)["proposed"])
        m["level_3m_dba"]["C"]=121
        with self.assertRaises(ValueError):
            screen_alarms(m)

    def test_geometry_between_samples(self):
        poly=[(61,175),(62,175),(62,185),(61,185)]
        self.assertTrue(crosses_interior((60,180),(150,180),poly))
        self.assertFalse(crosses_interior((60,175),(150,175),poly))
        self.assertTrue(crosses_interior((61,175),(62,185),poly))
        m=site()
        m["buildings"]["small"]=dict(study=False,outline_mm=list(map(list,poly)))
        with self.assertRaisesRegex(ValueError,"Road crosses"):
            screen_vehicle_access(m)

    def test_zero_length_barrier(self):
        m=site()
        m["barriers"]={"W":dict(line_mm=[[85,90],[85,90]],weak=False)}
        with self.assertRaisesRegex(ValueError,"barrier"):
            screen_vehicle_access(m)

    def test_refuge_prevents_all_clear(self):
        m=building(available_s={"building":500,"margin_s":1,"basis":"test"})
        m["nodes"]["RF"]={"floor":"L0","at":[50,50]}
        m["links"]["CR"]={"nodes":["A","RF"],"type":"corridor","width_cm":150,"length_m":6}
        m["refuges"]=["RF"]
        m["spaces"]["W"]={"node":"A","persons":2,"inner_m":0,"start_s":[0,0],"to":{"RF":2}}
        r=simulate(m)
        scenario=r["before"]["scenarios"][0]
        self.assertIsNone(scenario["total_s"])
        self.assertIsNone(scenario["floors"]["L0"])
        self.assertEqual(len(scenario["exit_times_s"]),100)
        self.assertIn("rescue_pending",scenario["issues"])
        self.assertFalse(scenario["ok"])
        self.assertIn("Rescue pending",page(m,r,{}))


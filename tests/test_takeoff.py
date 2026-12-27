"""Synthetic quantities only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from xml.dom import minidom
from test_equipment import root, model
from test_detectors import detector
from test_egress import sample
from test_vehicle_access import site
from takeoff import takeoff, workbook


def guide(name,n=0):
    return json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])[n]


def ext(floor="L1",**more):
    m = model("ext")
    m.update(lang="tr",floor=floor,limit_m=5,confirmed=["A"],credited=["A"],eligible=["B","C"],
             site_checks={"A":{"mass_kg":6}},specs={"B":"6 kg ABC","C":"6 kg ABC"},**more)
    return m


def rows(result,kind):
    return [r for r in result["summary"] if r["kind"]==kind]


class TakeoffTest(unittest.TestCase):
    def test_counts_by_state(self):
        r = takeoff([[ext()]])
        new = [x for x in r["items"] if x["state"]=="new"]
        self.assertEqual([x["id"] for x in new],["B","C"])
        total = rows(r,"ext")
        self.assertEqual([(x["spec"],x["good"],x["fix"],x["new"]) for x in total],[("6 kg",1,0,0),("6 kg ABC",0,0,2)])
        self.assertEqual(total[1]["unit"],"adet")

    def test_out_of_service_device_is_not_good(self):
        m = ext()
        m["credited"] = []
        a = next(x for x in takeoff([[m]])["items"] if x["id"]=="A")
        self.assertEqual(a["state"],"fix")

    def test_failed_site_check_is_not_good(self):
        m = ext()
        m["site_checks"]["A"]["height_cm"] = 120
        self.assertEqual(next(x for x in takeoff([[m]])["items"] if x["id"]=="A")["state"],"fix")

    def test_same_id_on_two_floors_counts_twice(self):
        r = takeoff([[ext()],[ext("L2")]])
        self.assertEqual([x["new"] for x in rows(r,"ext")],[0,4])
        self.assertEqual({x["floor"] for x in r["items"]},{"L1","L2"})

    def test_floor_cannot_be_counted_twice(self):
        with self.assertRaises(ValueError):
            takeoff([[ext()],[ext()]])

    def test_building_item_counts_once(self):
        a,b = guide("tanks.md"),guide("tanks.md")
        b["floor"] = "another"
        r = takeoff([[a],[b]])
        self.assertEqual([x["id"] for x in r["items"]],["A","B"])
        b["credited"] = []
        with self.assertRaises(ValueError):
            takeoff([[a],[b]])

    def test_exit_in_two_analyses_counts_once(self):
        a,b = guide("travel.md"),guide("width.md")
        b.update(floor=a["floor"],drawing=a["drawing"])
        r = takeoff([[a,b]])
        self.assertEqual([(x["id"],x["state"]) for x in r["items"]],[("E1","good"),("E2","fix"),("X","new")])

    def test_missing_spec_is_reported(self):
        m = ext()
        m.pop("specs")
        r = takeoff([[m]])
        self.assertEqual([x["ids"] for x in r["open"] if x["issue"]=="spec"],[["B","C"]])
        self.assertFalse(any(x["issue"]=="spec" for x in takeoff([[ext()]])["open"]))

    def test_unknown_spec_id(self):
        m = ext()
        m["specs"]["Q"] = "6 kg"
        with self.assertRaises(ValueError):
            takeoff([[m]])

    def test_unclosed_analysis_is_reported(self):
        m = ext()
        m["eligible"] = ["B"]
        m["specs"].pop("C")
        r = takeoff([[m]])
        self.assertEqual([x["issue"] for x in r["open"]],["remains"])

    def test_inventory_is_unverified(self):
        r = takeoff([[dict(site(),mode="inventory",eligible=[],credited=[])]])
        self.assertEqual([(x["id"],x["state"]) for x in r["items"]],[("D","unverified")])
        self.assertEqual([x["issue"] for x in r["open"]],["unverified"])

    def test_detector_model_is_the_spec(self):
        r = takeoff([[detector("smoke")]])
        self.assertEqual([(x["spec"],x["good"],x["new"]) for x in r["summary"]],[("fixture",1,1)])

    def test_sprinkler_proposals_have_a_spec(self):
        r = takeoff([[guide("sprinklers.md")]])
        self.assertEqual([(x["good"],x["new"]) for x in r["summary"]],[(1,1)])

    def test_roads_are_measured(self):
        r = takeoff([[site()]])
        roads = {x["id"]:x for x in r["items"] if x["kind"]=="road"}
        # R2 is 110 mm at 1:500, so 55 m by 4 m.
        self.assertEqual((roads["R2"]["quantity"],roads["R2"]["unit"],roads["R2"]["state"],roads["R1"]["state"]),(220,"m²","new","good"))
        self.assertEqual([x["id"] for x in r["items"] if x["kind"]=="turning" and x["state"]=="new"],["X"])

    def test_unused_road_is_not_counted(self):
        m = site()
        m["eligible"] = []
        r = takeoff([[m]])
        self.assertEqual([x["id"] for x in r["items"] if x["kind"] in ("road","turning")],["R1","D"])

    def test_new_fire_wall_and_its_door(self):
        r = takeoff([[guide("compartments.md")]])
        wall = next(x for x in r["items"] if x["kind"]=="wall" and x["state"]=="new")
        self.assertEqual((wall["quantity"],wall["unit"]),(60,"m"))
        doors = [(x["id"],x["state"]) for x in r["items"] if x["kind"]=="compartment"]
        self.assertEqual(doors,[("D1","fix"),("X","new")])

    def test_narrow_door_on_an_accessible_route(self):
        r = takeoff([[guide("access.md")]])
        self.assertEqual([(x["id"],x["state"]) for x in r["items"] if x["kind"]=="element"],[("D1","fix")])

    def test_types_stay_apart(self):
        r = takeoff([[guide("gas-detection.md")]])
        self.assertEqual({x["item"]:(x["good"],x["new"]) for x in r["summary"]},{"Gas detector":(1,1),"Gas shut-off valve":(1,0)})

    def test_extras_need_a_basis(self):
        extra = dict(floor="L1",item="Kablo",spec="2x1,5",unit="m",quantity=120,basis="elektrik projesi E-04")
        r = takeoff([[ext()]],[extra])
        self.assertEqual([(x["item"],x["new"],x["unit"]) for x in rows(r,"extra")],[("Kablo",120,"m")])
        for change in (dict(basis=""),dict(quantity=0),dict(quantity="12"),dict(unit="")):
            with self.assertRaises(ValueError):
                takeoff([[ext()]],[dict(extra,**change)])

    def test_mixed_projects(self):
        for change in (dict(lang="en"),dict(country="DE",required_count=1)):
            with self.assertRaises(ValueError):
                takeoff([[ext()],[ext("L2",**change)] if "lang" not in change else [dict(ext("L2"),**change)]])

    def test_every_guide_example(self):
        seen = set()
        for path in sorted((root/"references").glob("*.md")):
            for block in path.read_text(encoding="utf-8").split("```json")[1:]:
                try:
                    found = json.loads(block.split("```")[0])
                except ValueError:
                    continue
                for m in found if isinstance(found,list) else []:
                    if isinstance(m,dict) and "kind" in m and "floor" in m:
                        r = takeoff([[m]])
                        self.assertTrue(r["items"],path.name)
                        seen.add(m["kind"])
        for m in (sample("exit"),sample("light"),dict(model("cab"),lang="tr"),model("mcp"),detector("heat")):
            self.assertTrue(takeoff([[m]])["items"])
            seen.add(m["kind"])
        self.assertGreaterEqual(len(seen),27)

    def test_workbook(self):
        m = ext()
        m["specs"]["B"] = "=1+1 <&>"
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"t.xlsx"
            workbook(takeoff([[m]]),path)
            with zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                pages = [z.read(f"xl/worksheets/sheet{n}.xml").decode() for n in (1,2,3)]
        for p in pages:
            minidom.parseString(p)
        self.assertIn("=1+1 &lt;&amp;&gt;",pages[0])
        self.assertNotIn("<f>=",pages[0])
        self.assertIn("Yetkili mühendis onayı",pages[0])

    def test_command(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d/"a.json").write_text(json.dumps([ext()]),encoding="utf-8")
            (d/"b.json").write_text(json.dumps([ext("L2")]),encoding="utf-8")
            subprocess.run([sys.executable,str(root/"scripts/takeoff.py"),str(d/"a.json"),str(d/"b.json"),str(d/"out")],check=True)
            self.assertEqual(sorted(p.name for p in (d/"out").iterdir()),["takeoff.json","takeoff.xlsx"])

    def test_guide_examples(self):
        for name in ("takeoff.md","takeoff.tr.md"):
            t = (root/"references"/name).read_text(encoding="utf-8").split("```json")
            r = takeoff([json.loads(t[1].split("```")[0])],json.loads(t[2].split("```")[0]))
            self.assertEqual([(x["kind"],x["good"],x["fix"],x["new"]) for x in r["summary"]],[("ext",1,0,0),("ext",0,0,2),("extra",0,0,120)])
            self.assertEqual(r["open"],[])


if __name__=="__main__":
    unittest.main()

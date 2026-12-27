"""Synthetic assembly areas only. Distances and areas are not design values."""
import copy
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_egress import root
from assembly import screen_assembly


def box(x,y,w,h):
    return [[x,y],[x+w,y],[x+w,y+h],[x,y+h]]


def area(outline,usable=300,**changes):
    return dict(dict(outline_mm=outline,usable_m2=usable,available=True,street_link=True,step_free=True,sign=True,
                     lit=True,headcount=True),**changes)


def fixture():
    # A 12 m high building at 1:500. T1 holds 300 of the 350 people assigned to it.
    return dict(kind="assembly",country="TR",lang="tr",floor="SITE",drawing="fixture",dimensions="synthetic",
        rule="18493 m.10, 12",mode="analysis",review_label=[250,180],scale_denominator=500,network_verified=True,
        sites_screened=True,criteria={"m2_per_person":1,"height_factor":1.5,"basis":"fixture"},
        nodes={"E1":[160,100],"E2":[60,100],"N1":[50,150],"N2":[170,150],"T1":[200,95],"X":[70,170]},
        links=[["E1","T1",20],["E2","N1",26],["N1","N2",60],["N2","T1",32],["N1","X",15]],
        confirmed=["T1"],credited=["T1"],eligible=["X"],
        buildings={"B1":{"outline_mm":box(60,70,100,60),"height_m":12}},hazards={},
        exits={"E1":200,"E2":150},assigned={"E1":"T1","E2":"T1"},
        areas={"T1":area(box(200,80,40,30)),"X":area(box(60,170,40,30))})


def good():
    m=fixture()
    m["exits"]["E1"]=150
    m.update(eligible=[])
    return m


def before(m):
    return screen_assembly(m)["before"]


class AssemblyTest(unittest.TestCase):
    def test_sound_area(self):
        r=screen_assembly(good())
        s=r["before"]
        self.assertEqual((s["areas"]["T1"]["capacity"],s["areas"]["T1"]["persons"],s["areas"]["T1"]["issues"]),(300,300,[]))
        self.assertEqual([s["exits"][k]["distance_m"] for k in ("E1","E2")],[20,118])
        self.assertEqual((s["flags"],r["proposed"],s["reviews"]),([],[],["single_area"]))

    def test_smallest_group_moves_to_the_new_area(self):
        r=screen_assembly(fixture())
        self.assertEqual(r["before"]["areas"]["T1"]["issues"],["capacity"])
        self.assertEqual((r["proposed"],r["assigned"]),(["X"],{"E1":"T1","E2":"X"}))
        after=r["after_if_installed"]
        self.assertEqual((after["areas"]["T1"]["persons"],after["areas"]["X"]["persons"],after["flags"]),(200,150,[]))
        self.assertEqual(after["exits"]["E2"]["distance_m"],41)

    def test_moving_people_between_existing_areas_needs_no_new_one(self):
        m=fixture()
        m.update(confirmed=["T1","X"],credited=["T1","X"],eligible=[])
        r=screen_assembly(m)
        self.assertEqual((r["proposed"],r["assigned"]["E2"]),([],"X"))
        self.assertEqual(r["after_if_installed"]["flags"],[])

    def test_building_distance(self):
        m=good()
        m["buildings"]["B1"]["height_m"]=14
        s=before(m)
        self.assertEqual(s["areas"]["T1"]["issues"],["building"])
        self.assertEqual(s["areas"]["T1"]["close"],[dict(to="B1",distance_m=20,needed_m=21)])
        self.assertEqual(s["exits"]["E1"]["issues"],["area"])
        m["criteria"]={"m2_per_person":1,"distance_m":20,"basis":"fixture"}
        self.assertEqual(before(m)["areas"]["T1"]["issues"],[])
        # The larger of the two values governs.
        m["criteria"]["height_factor"]=1.5
        self.assertEqual(before(m)["areas"]["T1"]["issues"],["building"])

    def test_neighbouring_building_counts(self):
        m=good()
        m["buildings"]["B2"]={"outline_mm":box(250,80,20,20),"height_m":4}
        self.assertEqual(before(m)["areas"]["T1"]["close"],[dict(to="B2",distance_m=5,needed_m=6)])

    def test_hazards(self):
        for shape,clearance,bad in (({"at_mm":[260,95]},10,False),({"at_mm":[260,95]},10.5,True),
                                    ({"line_mm":[[190,115],[250,115]]},2.5,False),({"line_mm":[[190,115],[250,115]]},3,True),
                                    ({"line_mm":[[190,100],[250,100]]},0,True),({"outline_mm":box(210,85,5,5)},0,True),
                                    ({"outline_mm":box(195,75,60,40)},0,True),({"outline_mm":box(200,80,40,30)},0,True),
                                    ({"outline_mm":box(240,80,10,30)},0,False)):
            m=good()
            m["hazards"]["H"]=dict(type="fire_lane",clearance_m=clearance,**shape)
            self.assertEqual("hazard" in before(m)["areas"]["T1"]["issues"],bad,(shape,clearance))

    def test_route_avoids_hazards(self):
        m=good()
        m["hazards"]["GAS"]=dict(type="gas",at_mm=[110,152],clearance_m=5)
        s=before(m)
        self.assertEqual((s["exits"]["E2"]["issues"],s["exits"]["E2"]["distance_m"]),(["unreachable"],None))
        self.assertEqual(s["exits"]["E1"]["issues"],[])
        # A longer way round is used when there is one.
        m["nodes"].update(N3=[50,180],N4=[170,180])
        m["links"]+=[["N1","N3",15],["N3","N4",60],["N4","N2",15]]
        self.assertEqual(before(m)["exits"]["E2"]["distance_m"],148)

    def test_crossing_a_vehicle_route_is_for_review(self):
        for kind in ("fire_lane","traffic"):
            m=good()
            m["hazards"]["Y"]=dict(type=kind,line_mm=[[180,60],[180,140]],clearance_m=2)
            s=before(m)
            self.assertEqual((s["exits"]["E1"]["issues"],s["exits"]["E1"]["crosses"]),([],["Y"]))
            self.assertIn("crosses:E1:Y",s["reviews"])

    def test_walk_limit(self):
        m=good()
        m["criteria"]["max_walk_m"]=100
        self.assertEqual(before(m)["exits"]["E2"]["issues"],["walk"])
        m=fixture()
        m["exits"]["E1"]=150
        m["criteria"]["max_walk_m"]=100
        self.assertEqual(screen_assembly(m)["assigned"],{"E1":"T1","E2":"X"})

    def test_area_conditions(self):
        for field,name in (("available","unavailable"),("street_link","enclosed"),("step_free","access"),
                           ("sign","sign"),("lit","lighting"),("headcount","headcount")):
            m=good()
            m["areas"]["T1"][field]=False
            s=before(m)
            self.assertEqual(s["areas"]["T1"]["issues"],[name])
            # Unsafe areas lose their people. Correctable faults do not.
            self.assertEqual(s["exits"]["E1"]["issues"],["area"] if field in ("available","street_link") else [])
            self.assertEqual(s["flags"],["T1","E1","E2"] if field in ("available","street_link") else ["T1"])

    def test_unsafe_area_is_replaced(self):
        m=fixture()
        m["exits"]={"E1":150,"E2":150}
        m["areas"]["T1"]["street_link"]=False
        r=screen_assembly(m)
        self.assertEqual((r["proposed"],set(r["assigned"].values())),(["X"],{"X"}))
        # An area without people needs no correction, only removal from the plan.
        self.assertEqual((r["status"],r["after_if_installed"]["flags"]),("SITE_SCREEN_ONLY",[]))
        self.assertIn("unused:T1",r["after_if_installed"]["reviews"])
        self.assertIn("T1 artık kullanılmıyor",run([m],base("tr"))[1].decode())

    def test_faulty_candidate_is_rejected(self):
        m=fixture()
        m["areas"]["X"]["lit"]=False
        r=screen_assembly(m)
        self.assertEqual((r["proposed"],r["rejected"]),([],{"X":["lighting"]}))
        self.assertEqual(r["status"],"SITE_ISSUES_REMAIN")

    def test_missing_assignment(self):
        m=fixture()
        m["exits"]["E1"]=150
        m["assigned"].pop("E2")
        r=screen_assembly(m)
        self.assertEqual((r["before"]["exits"]["E2"]["issues"],r["before"]["areas"]["T1"]["persons"]),(["unassigned"],150))
        self.assertEqual((r["proposed"],r["assigned"]["E2"]),([],"T1"))

    def test_unusable_confirmed_area(self):
        m=good()
        m["credited"]=[]
        s=before(m)
        self.assertEqual((s["exits"]["E1"]["issues"],s["issues"]),(["area"],["no_area"]))

    def test_partial_improvement_is_kept(self):
        m=fixture()
        m["exits"]={"E1":400,"E2":150}
        r=screen_assembly(m)
        self.assertEqual((r["proposed"],r["assigned"]["E2"],r["status"]),(["X"],"X","SITE_ISSUES_REMAIN"))
        self.assertEqual(r["after_if_installed"]["areas"]["T1"]["issues"],["capacity"])

    def test_capacity_is_rounded_down(self):
        m=good()
        m["criteria"]["m2_per_person"]=0.46
        self.assertEqual(before(m)["areas"]["T1"]["capacity"],652)

    def test_other_country_and_regulation(self):
        m=dict(good(),country="US",rule="IFC 1028.5")
        m["criteria"]={"m2_per_person":0.46,"distance_m":15.24,"basis":"IFC 1028.5"}
        self.assertEqual(before(m)["flags"],[])
        with self.assertRaises(ValueError):
            screen_assembly(dict(m,regulation="2026"))
        self.assertEqual(run([dict(good(),regulation="2026")],base("tr"))[0]["assembly"]["regulation"],"2026")

    def test_invalid_models(self):
        def link(m):
            m["links"][0][2]=10
        for f in (link,lambda m:m.update(network_verified=False),lambda m:m.update(sites_screened=False),
                  lambda m:m["criteria"].pop("basis"),lambda m:m["criteria"].pop("m2_per_person"),
                  lambda m:m["criteria"].pop("height_factor"),lambda m:m["criteria"].update(m2_per_person=0),
                  lambda m:m["areas"]["T1"].update(usable_m2=400),lambda m:m["areas"]["T1"].pop("usable_m2"),
                  lambda m:m["areas"]["T1"].pop("sign"),lambda m:m["areas"].pop("X"),
                  lambda m:m["nodes"].update(T1=[190,95]),lambda m:m["exits"].update(E1=0),lambda m:m["exits"].update(E1=1.5),
                  lambda m:m["exits"].update(Q=5),lambda m:m.update(exits={}),lambda m:m["assigned"].update(E1="X"),
                  lambda m:m["assigned"].update(Q="T1"),lambda m:m.update(buildings={}),
                  lambda m:m["buildings"]["B1"].pop("height_m"),lambda m:m["links"].append(["E1","E2",60]),
                  lambda m:m["hazards"].update(H={"type":"lava","at_mm":[1,1],"clearance_m":1}),
                  lambda m:m["hazards"].update(H={"type":"gas","clearance_m":1}),
                  lambda m:m["hazards"].update(H={"type":"gas","at_mm":[1,1]}),
                  lambda m:m.update(credited=["Q"]),lambda m:m.update(regulation="2015"),
                  lambda m:m["areas"]["T1"].update(outline_mm=[[200,80],[240,110],[240,80],[200,110]])):
            m=copy.deepcopy(fixture())
            f(m)
            with self.assertRaises(ValueError):
                screen_assembly(m)

    def test_layers(self):
        for lang,full,route,summary in (("tr","T1 350 &gt; 300 kişi","E2 → X 41 m","Mevcut: 350 kişi"),
                                        ("en","T1 350 &gt; 300 people","E2 → X 41 m","Existing: 350 people")):
            r,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            groups={g.getAttribute("id"):g.toxml() for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(full,groups["assembly-existing"])
            self.assertIn("#c00000",groups["assembly-existing"])
            self.assertIn(route,groups["assembly-proposed"])
            self.assertIn('data-area="X"',groups["assembly-proposed"])
            self.assertIn(summary,groups["assembly-gaps"])
            self.assertIn(b"assembly-0-T1",draft)
            for tag in (b"assembly-proposed",b"assembly-gaps",b"data-area=",b"data-exit"):
                self.assertNotIn(tag,draft)

    def test_inventory(self):
        r,review,draft=run([dict(fixture(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["assembly"]["status"],"PENDING_SITE_DATA")
        self.assertIn(b"assembly-0-T1",review)
        self.assertNotIn(b"assembly-0-T1",draft)

    def test_guide_examples(self):
        for name in ("assembly.md","assembly.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            self.assertEqual(run(m,base(m[0]["lang"]))[0]["assembly"]["proposed"],["X"])


if __name__=="__main__":
    unittest.main()

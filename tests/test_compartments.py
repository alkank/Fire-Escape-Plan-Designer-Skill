"""Synthetic compartments only. Ratings and areas are not design values."""
import copy
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from compartments import screen_compartments


def door(barrier,rating=90,**changes):
    return dict(dict(barrier=barrier,type="door",rating_min=rating,self_closing=True,smoke_tight=True,held_open="no"),**changes)


def fixture():
    # One 6000 m2 hotel compartment, limit 4000 m2, with a stair door of 60 minutes that needs 90.
    return dict(kind="compartment",country="TR",lang="tr",floor="L1",drawing="fixture",dimensions="synthetic",
        rule="Ek-3, Ek-4",mode="analysis",review_label=[45,205],scale_denominator=500,
        barriers_verified=True,sites_screened=True,building="new",sprinklered=False,
        building_height_m=20,structure_height_m=24,storey="upper",over_basement=False,
        nodes={"D1":[240,80],"X":[140,130]},confirmed=["D1"],credited=["D1"],eligible=["X"],
        compartments={
            "K1":{"use":"hotel","outline_mm":[[40,70],[240,70],[240,190],[40,190]],"slab_min":[90,90]},
            "S1":{"use":"hotel","role":"stair","outline_mm":[[240,70],[260,70],[260,90],[240,90]],"floors_served":5,"serves_basement":False}},
        barriers={
            "W1":{"between":["K1","S1"],"line_mm":[[240,70],[240,90]],"rating_min":120,"continuous":True},
            "O1":{"between":["K1","outside"],"line_mm":[[240,90],[240,190],[40,190],[40,70],[240,70]]},
            "O2":{"between":["S1","outside"],"line_mm":[[240,70],[260,70],[260,90],[240,90]]}},
        openings={"D1":door("W1",60)},
        dividers={"X":{"splits":"K1","line_mm":[[140,70],[140,190]],"rating_min":60,"continuous":True,
            "door":{"type":"door","rating_min":60,"self_closing":True,"smoke_tight":True,"held_open":"no"}}})


def good():
    m=fixture()
    m["openings"]["D1"]["rating_min"]=90
    m["scale_denominator"]=200
    return m


def two(use="office"):
    """Two spaces beside each other with one fire door between them. 1920 m2 each at 1:400."""
    m=good()
    m.update(nodes={"D1":[140,100]},eligible=[],dividers={},scale_denominator=400,floor_level_m=5)
    m["compartments"]={k:{"use":use,"outline_mm":[[x,70],[x+100,70],[x+100,190],[x,190]],"slab_min":[90,90]} for k,x in (("A",40),("B",140))}
    m["barriers"]={"W1":{"between":["A","B"],"line_mm":[[140,70],[140,190]],"rating_min":60,"continuous":True},
        "O1":{"between":["A","outside"],"line_mm":[[140,190],[40,190],[40,70],[140,70]]},
        "O2":{"between":["B","outside"],"line_mm":[[140,70],[240,70],[240,190],[140,190]]}}
    m["openings"]={"D1":door("W1",30)}
    return m


def before(m):
    return screen_compartments(m)["before"]


class TestCompartments(unittest.TestCase):
    def test_area_split_and_stair_door(self):
        r=screen_compartments(fixture())
        b,a=r["before"],r["after_if_installed"]
        self.assertEqual((b["parts"]["K1"]["area_m2"],b["parts"]["K1"]["limit_m2"],b["parts"]["K1"]["issues"]),(6000,4000,["area"]))
        self.assertEqual((b["openings"]["D1"]["needed_min"],b["openings"]["D1"]["issues"]),(90,["rating"]))
        self.assertEqual(b["flags"],["D1"])
        self.assertEqual(r["proposed"],["X"])
        self.assertEqual({k:v["area_m2"] for k,v in a["parts"].items()},{"K1.1":3000,"K1.2":3000,"S1":100})
        # The divider cannot repair the stair door.
        self.assertEqual(r["status"],"COMPARTMENT_SCREEN_ISSUES_REMAIN")

    def test_clean(self):
        r=screen_compartments(good())
        self.assertEqual((r["status"],r["proposed"]),("COMPARTMENT_SCREEN_ONLY",[]))

    def test_area_limits(self):
        for use,limit,double in (("hotel",4000,8000),("health",1500,3000),("office",8000,16000),("education",6000,None),
                                 ("retail",2000,None),("dining",4000,None),("assembly",6000,None),("apartment",None,None),("parking",None,None)):
            m=dict(two(use),sleeping_floor=False)
            self.assertEqual(before(m)["parts"]["A"]["limit_m2"],limit)
            self.assertEqual(before(dict(m,fire_control_basis="test"))["parts"]["A"]["limit_m2"],double)
        for use,low,high in (("industrial",15000,6000),("storage",5000,1000)):
            m=dict(two(use),single_storey=False)
            for c in m["compartments"].values():
                c["hazard"]="ordinary_1_2"
            self.assertEqual(before(m)["parts"]["A"]["limit_m2"],low)
            self.assertIsNone(before(dict(m,single_storey=True))["parts"]["A"]["limit_m2"])
            for c in m["compartments"].values():
                c["hazard"]="ordinary_3_up"
            self.assertEqual(before(dict(m,single_storey=True))["parts"]["A"]["limit_m2"],high)

    def test_open_floors_count(self):
        m=two()
        m["compartments"]["A"]["other_floors_m2"]=6081
        self.assertEqual(before(m)["parts"]["A"]["issues"],["area"])
        m["compartments"]["A"]["other_floors_m2"]=6080
        self.assertEqual(before(m)["parts"]["A"]["issues"],[])

    def test_failed_wall_joins_areas(self):
        m=two("retail")
        self.assertEqual(before(m)["parts"]["A"]["issues"],[])
        for change in (lambda: m["openings"]["D1"].update(held_open="blocked"),
                       lambda: (m["openings"].update(D1=door("W1",30)),m["barriers"]["W1"].update(continuous=False))):
            change()
            b=before(m)
            self.assertEqual((b["parts"]["A"]["effective_m2"],b["parts"]["A"]["issues"]),(3840,["area_open"]))

    def test_wall_ratings(self):
        def need(m):
            return before(m)["barriers"]["W1"]["needed_min"]
        m=two()
        self.assertEqual(need(m),60)
        self.assertEqual([need(dict(m,building_height_m=h)) for h in (4.9,21.5,21.6,30.5)],[60,60,90,90])
        self.assertEqual(need(dict(m,building_height_m=21.6,sprinklered=True)),60)
        tall=dict(m,building_height_m=31,structure_height_m=40,floor_level_m=10)
        self.assertEqual((need(tall),before(tall)["issues"]),(120,["sprinklers"]))
        tall["sprinklered"]=True
        self.assertEqual((need(tall),before(tall)["issues"]),(120,[]))
        tall["barriers"]["W1"]["loadbearing"]=False
        self.assertEqual(need(tall),90)
        base_floor=dict(m,storey="basement",top_basement=False)
        self.assertEqual([need(dict(base_floor,basement_depth_m=d)) for d in (10,10.1)],[60,90])
        m["barriers"]["W1"]["needed_min"]=180
        self.assertEqual(before(m)["barriers"]["W1"]["issues"],["rating"])

    def test_special_rooms(self):
        for role,wall,leaf in (("boiler",120,90),("kitchen",120,60),("transformer",120,60),("generator",120,60),("fuel",120,60),
                               ("lift",60,30),("shaft",120,60),("electrical",60,30)):
            m=two()
            m["compartments"]["B"].update(role=role,slab_min=[120,120])
            b=before(m)
            self.assertEqual((b["barriers"]["W1"]["needed_min"],b["openings"]["D1"]["needed_min"]),(wall,leaf),role)
            self.assertIsNone(b["parts"]["B"]["limit_m2"])
        m["compartments"]["B"].update(role="shaft")
        self.assertEqual(before(dict(m,building_height_m=22,floor_level_m=5))["openings"]["D1"]["needed_min"],90)
        m["compartments"]["B"].update(role="boiler",slab_min=[90,120])
        self.assertEqual(before(m)["compartments"]["B"]["issues"],["slab"])

    def test_stair_door(self):
        m=good()
        m["openings"]["D1"]["rating_min"]=60
        self.assertEqual(before(m)["openings"]["D1"]["needed_min"],90)
        m["compartments"]["S1"]["floors_served"]=3
        d=before(m)["openings"]["D1"]
        self.assertEqual((d["needed_min"],d["issues"],d["reviews"]),(60,[],["door_rating"]))
        m["compartments"]["S1"]["serves_basement"]=True
        self.assertEqual(before(m)["openings"]["D1"]["needed_min"],90)

    def test_door_quality(self):
        for change,issue in ((dict(self_closing=False),"self_closing"),(dict(smoke_tight=False),"smoke"),(dict(held_open="blocked"),"held_open")):
            m=two()
            m["openings"]["D1"].update(change)
            self.assertEqual(before(m)["openings"]["D1"]["issues"],[issue])
        m=two()
        m["openings"]["D1"]["held_open"]="alarm"
        self.assertEqual(before(m)["openings"]["D1"]["issues"],[])

    def test_other_openings(self):
        m=two()
        for kind,rating,need,found in (("glazing",30,30,[]),("glazing",29,30,["rating"]),("penetration",59,60,["seal"]),("penetration",60,60,[]),
                                       ("duct",0,60,["damper"]),("duct",60,60,[])):
            m["openings"]["D1"]=dict(barrier="W1",type=kind,rating_min=rating)
            d=before(m)["openings"]["D1"]
            self.assertEqual((d["needed_min"],d["issues"]),(need,found))
        m["openings"]["D1"].update(rating_min=0,no_damper_basis="art. 88/2")
        self.assertEqual(before(m)["openings"]["D1"]["reviews"],["no_damper"])
        m["compartments"]["B"].update(role="lift")
        m["openings"]["D1"]=dict(barrier="W1",type="lift_door",rating_min=30)
        self.assertEqual(before(m)["openings"]["D1"]["issues"],[])
        self.assertEqual(before(dict(m,structure_height_m=51.6))["openings"]["D1"]["needed_min"],60)

    def test_unverified_opening_is_a_gap(self):
        m=dict(two("retail"),credited=[])
        b=before(m)
        self.assertEqual((b["openings"]["D1"]["issues"],b["parts"]["A"]["issues"]),(["not_verified"],["area_open"]))

    def test_internal_walls(self):
        m=two("hotel")
        m["barriers"]["B1"]=dict(between=["A","A"],function="bedroom_corridor",line_mm=[[60,100],[120,100]],rating_min=60,continuous=True)
        m["barriers"]["B2"]=dict(between=["A","A"],function="smoke_stop",line_mm=[[60,120],[60,140]],rating_min=60,continuous=True)
        m["nodes"].update(D2=[80,100],D3=[60,130])
        m["openings"].update(D2=door("B1",30,smoke_tight=False),D3=door("B2",30))
        m.update(confirmed=["D1","D2","D3"],credited=["D1","D2","D3"])
        b=before(m)
        self.assertEqual((b["openings"]["D2"]["issues"],b["openings"]["D3"]["issues"]),([],["rating"]))
        m["barriers"]["B1"]["between"]=["A","B"]
        with self.assertRaises(ValueError):
            before(m)

    def test_party_wall(self):
        m=two()
        m["barriers"]["O2"]=dict(between=["B","outside"],line_mm=[[140,70],[240,70]])
        m["barriers"]["O3"]=dict(between=["B","outside"],line_mm=[[240,190],[140,190]])
        self.assertEqual(before(m)["compartments"]["B"]["open_mm"],120)
        self.assertEqual(before(m)["compartments"]["B"]["issues"],["open_boundary"])
        m["barriers"]["P"]=dict(between=["B","neighbour"],line_mm=[[240,70],[240,190]],rating_min=60,continuous=True)
        b=before(m)
        self.assertEqual((b["compartments"]["B"]["issues"],b["barriers"]["P"]["needed_min"],b["barriers"]["P"]["issues"]),([],90,["rating"]))

    def test_slabs(self):
        m=two()
        m["compartments"]["A"]["slab_min"]=[60,None]
        self.assertEqual(before(m)["compartments"]["A"]["issues"],[])
        self.assertEqual(before(dict(m,over_basement=True))["compartments"]["A"]["issues"],["slab"])
        low=dict(m,storey="basement",basement_depth_m=5,top_basement=True)
        low["compartments"]["A"]["slab_min"]=[60,60]
        self.assertEqual(before(low)["compartments"]["A"]["issues"],["slab"])
        self.assertEqual(before(dict(low,top_basement=False))["compartments"]["A"]["issues"],[])

    def test_three_floor_limit(self):
        m=dict(two(),building_height_m=25,sprinklered=True,floor_level_m=22)
        m["compartments"]["A"]["floors"]=4
        self.assertEqual(before(m)["compartments"]["A"]["issues"],["floors"])
        self.assertEqual(before(dict(m,floor_level_m=21.5))["compartments"]["A"]["issues"],[])
        del m["floor_level_m"]
        with self.assertRaises(ValueError):
            before(m)

    def test_hospital_floor(self):
        m=dict(fixture(),sleeping_floor=True,scale_denominator=150)
        for c in m["compartments"].values():
            c["use"]="health"
        r=screen_compartments(m)
        self.assertEqual((r["before"]["issues"],r["proposed"],r["after_if_installed"]["issues"]),(["health_split"],["X"],[]))
        self.assertEqual(before(dict(m,refuge_basis="test"))["issues"],[])

    def test_two_dividers(self):
        m=fixture()
        m.update(scale_denominator=700,eligible=["X","Y","Z"])
        m["nodes"].update(Y=[90,130],Z=[190,100])
        x=m["dividers"]["X"]
        # Y stops on X, so it only fits after X has been placed.
        m["dividers"].update(Y=dict(x,line_mm=[[40,130],[140,130]]),Z=dict(x,line_mm=[[140,100],[240,100]]))
        r=screen_compartments(m)
        self.assertEqual(r["proposed"],["X","Y","Z"])
        self.assertEqual(sum(v["area_m2"] for k,v in r["after_if_installed"]["parts"].items() if k!="S1"),11760)

    def test_defective_divider_is_rejected(self):
        m=fixture()
        m["dividers"]["X"]["rating_min"]=30
        r=screen_compartments(m)
        self.assertEqual((r["proposed"],r["rejected"]),([],{"X":["rating"]}))
        m["dividers"]["X"].update(rating_min=60)
        m["dividers"]["X"]["door"]["smoke_tight"]=False
        self.assertEqual(screen_compartments(m)["rejected"],{"X":["door:smoke"]})

    def test_existing_building_is_advisory(self):
        r=screen_compartments(dict(fixture(),building="existing",eligible=[]))
        self.assertEqual((r["status"],r["advisory"]),("COMPARTMENT_SCREEN_ADVISORY",True))
        self.assertEqual(r["before"]["openings"]["D1"]["issues"],[])
        m=dict(fixture(),building="existing")
        m["openings"]["D1"]["rating_min"]=59
        d=screen_compartments(m)
        self.assertEqual((d["before"]["openings"]["D1"]["binding"],d["status"]),(["rating"],"COMPARTMENT_SCREEN_ISSUES_REMAIN"))

    def test_other_country(self):
        m=dict(two(),country="GB")
        with self.assertRaises(ValueError):
            before(m)
        m["rules"]=dict(wall_min=60,door_min=60,slab_min=60,max_area_m2=1900)
        b=before(m)
        self.assertEqual((b["parts"]["A"]["issues"],b["openings"]["D1"]["issues"]),(["area"],["rating"]))
        m["rules"]["max_area_m2"]=None
        self.assertEqual(before(m)["parts"]["A"]["issues"],["area"][:0])

    def test_bad_input(self):
        def changed(f):
            m=copy.deepcopy(fixture())
            f(m)
            return m
        for f in (lambda m:m.update(barriers_verified=False),lambda m:m["compartments"]["K1"].update(use="castle"),
                  lambda m:m["compartments"]["K1"].update(role="attic"),lambda m:m["compartments"]["K1"].pop("slab_min"),
                  lambda m:m["compartments"]["K1"].update(outline_mm=[[40,70],[240,190],[240,70],[40,190]]),
                  lambda m:m["compartments"].update(K2=dict(m["compartments"]["K1"])),
                  lambda m:m["barriers"]["W1"].update(line_mm=[[200,70],[200,90]]),lambda m:m["barriers"]["W1"].update(between=["K1","Z"]),
                  lambda m:m["nodes"].update(D1=[230,80]),lambda m:m["openings"]["D1"].update(barrier="O9"),
                  lambda m:m["openings"]["D1"].update(type="flap"),lambda m:m["openings"].clear(),
                  lambda m:m["dividers"]["X"].update(line_mm=[[140,70],[140,180]]),lambda m:m["nodes"].update(X=[150,130]),
                  lambda m:m.update(credited=["Q"]),lambda m:m.update(storey="attic")):
            with self.assertRaises(ValueError):
                screen_compartments(changed(f))

    def test_layers(self):
        for lang,text in (("en","60 &lt; 90 min"),("tr","60 &lt; 90 dk")):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            self.assertEqual(reports["compartment"]["proposed"],["X"])
            groups={g.getAttribute("id"):g for g in minidom.parseString(review).getElementsByTagName("g")}
            self.assertIn(text,groups["compartment-existing"].toxml())
            self.assertIn('data-wall="X"',groups["compartment-proposed"].toxml())
            self.assertIn("6000 &gt; 4000 m²",groups["compartment-existing"].toxml())
            self.assertIn(b"compartment-0-D1",draft)
            for tag in (b"compartment-proposed",b"compartment-gaps",b"data-wall"):
                self.assertNotIn(tag,draft)

    def test_labels_avoid_walls_and_icons(self):
        r=screen_compartments(fixture())
        x,y=r["before"]["parts"]["K1"]["centre_mm"]
        self.assertTrue(40<x<240 and 70<y<190 and abs(x-140)>20)
        for part in ("K1.1","K1.2"):
            a,b=r["after_if_installed"]["parts"][part]["centre_mm"]
            self.assertTrue(abs(a-x)>40 or abs(b-y)>8)
        # An outline whose average point lies outside it still gets a label inside.
        m=fixture()
        m["compartments"]={"L":{"use":"office","outline_mm":[[40,70],[240,70],[240,90],[60,90],[60,190],[40,190]],"slab_min":[90,90]}}
        m.update(confirmed=[],credited=[],eligible=[],openings={},dividers={},
            barriers={"O":{"between":["L","outside"],"line_mm":[[40,70],[240,70],[240,90],[60,90],[60,190],[40,190],[40,70]]}})
        x,y=screen_compartments(m)["before"]["parts"]["L"]["centre_mm"]
        self.assertTrue(40<x<240 and 70<y<90 or 40<x<60 and 70<y<190)

    def test_wall_and_special_room_labels(self):
        m=two()
        m["compartments"]["B"].update(role="boiler",slab_min=[90,120])
        m["nodes"]["D1"]=[140,102]
        texts=minidom.parseString(run([m],base("tr"))[1]).getElementsByTagName("text")
        found={t.firstChild.data:t for t in texts if t.firstChild}
        self.assertIn("B döşeme dayanımı",found)
        wall=found["W1 60 < 120 dk"]
        self.assertGreater(abs(float(wall.getAttribute("y"))-102),25)

    def test_open_boundary_is_drawn(self):
        m=two()
        m["barriers"]["O2"]["line_mm"]=[[140,70],[240,70],[240,190]]
        self.assertIn(b"data-open",run([m],base("tr"))[1])

    def test_inventory(self):
        r,review,draft=run([dict(fixture(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["compartment"]["status"],"PENDING_COMPARTMENT_DATA")
        self.assertIn(b"compartment-0-D1",review)
        self.assertNotIn(b"compartment-0-D1",draft)

    def test_guide_examples(self):
        from test_egress import root
        for name in ("compartments.md","compartments.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            self.assertEqual(run(m,base(m[0]["lang"]))[0]["compartment"]["proposed"],["X"])


if __name__=="__main__":
    unittest.main()

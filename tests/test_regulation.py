"""The 2026 Turkish fire regulation beside the 2007 one. Synthetic data only."""
import unittest
import test_compartments as tc
import test_stairs as ts
import test_width as tw
from test_detectors import base
from test_equipment import model
from test_hydrants import fixture as hydrant_fixture
from test_pumps import fixture as pump_fixture
from test_smoke_control import fixture as smoke_fixture
from test_tanks import fixture as tank_fixture
from test_travel import fixture as travel_fixture
from compartments import screen_compartments
from equipment import analyse, evaluate, run
from hydrants import screen_hydrants
from pumps import screen_pumps
from stairs import screen_stairs
from tanks import required_volume
from travel import screen_travel
from width import occupant_load, screen_width


def late(m,**changes):
    return dict(m,regulation="2026",**changes)


def door(cm=100,**changes):
    return tw.door(cm,**dict(dict(protected=False),**changes))


def corridor(cm,**changes):
    return dict(dict(type="corridor",width_cm=cm,serves_rooms=True,height_cm=230),**changes)


def width(*parts,**changes):
    m = late(tw.fixture(),**changes)
    m["spaces"] = {"open":{"use":"office","area_m2":1500,"area_basis":"net"}}
    m["exits"] = {k:tw.way(*parts) for k in ("E1","E2","X")}
    return m


def found(m):
    return screen_width(m)["before"]["exits"]["E1"]["issues"]


def stairs(**changes):
    m = late(ts.good(),**changes)
    for s in m["stairs"].values():
        s["lobby"] = False
    return m


def stair_issues(edit=None,k="A",**changes):
    m = stairs(**changes)
    m["stairs"][k].update(edit or {})
    return screen_stairs(m)["before"]["stairs"][k]["issues"]


class TestChoice(unittest.TestCase):
    def test_missing_value_means_2007(self):
        for m in (travel_fixture(),tw.fixture(),ts.fixture(),tc.fixture(),hydrant_fixture(),tank_fixture(),pump_fixture()):
            kind = m["kind"]
            result = run([m],base("tr"))[0][kind]
            self.assertEqual(result["regulation"],"2007",kind)
            self.assertEqual(result,run([dict(m,regulation="2007")],base("tr"))[0][kind],kind)

    def test_report_names_2026(self):
        self.assertEqual(run([late(travel_fixture())],base("tr"))[0]["travel"]["regulation"],"2026")

    def test_bad_values(self):
        for value in ("2025",2026,None):
            with self.assertRaises(ValueError):
                run([dict(travel_fixture(),regulation=value)],base("tr"))
        with self.assertRaises(ValueError):
            screen_travel(late(travel_fixture(),building="existing"))
        with self.assertRaises(ValueError):
            run([dict(model("ext"),country="DE",required_count=2,regulation="2026")],base("en"))

    def test_one_regulation_per_sheet(self):
        with self.assertRaises(ValueError):
            run([late(travel_fixture()),tw.fixture()],base("tr"))
        smoke = late(smoke_fixture())
        with self.assertRaises(ValueError):
            run([smoke,dict(tc.fixture(),floor=smoke["floor"])],base("tr"))


class TestTravel2026(unittest.TestCase):
    def test_same_distances(self):
        self.assertEqual(screen_travel(late(travel_fixture()))["limits"],screen_travel(travel_fixture())["limits"])

    def test_industrial_increase(self):
        m = late(travel_fixture(),occupancy="industrial",distance_factor=1.5,factor_basis="test")
        self.assertEqual(screen_travel(m)["limits"]["two_way_m"],45)


class TestWidth2026(unittest.TestCase):
    def test_load_factors(self):
        for use,factor in dict(terminal=1.5,reading=10,hotel_bedroom=15,pharmacy_theatre=7.5,laboratory=20,
                               dwelling=15,archive_ticket=10,recreation=1.5,tribune=1.5,office=10,ward=20).items():
            m = late(tw.fixture(),spaces={"R":dict(use=use,area_m2=60,area_basis="net")})
            self.assertAlmostEqual(float(occupant_load(m)[0]),60/factor,msg=use)
        for use in ("fitness_reading","lab_pharmacy"):
            with self.assertRaises(ValueError):
                occupant_load(late(tw.fixture(),spaces={"R":dict(use=use,area_m2=60,area_basis="net")}))
        with self.assertRaises(ValueError):
            occupant_load(late(tw.fixture(),spaces={"R":dict(use="office",area_m2=60,area_basis="gross")}))

    def test_door_size(self):
        self.assertEqual(found(width(door(90,height_cm=210))),[])
        self.assertEqual(found(width(door(89,height_cm=209))),["door:min_width","door:height"])

    def test_double_door_needs_one_full_leaf(self):
        self.assertEqual(found(width(door(140,leaves=2,leaf_cm=90))),[])
        self.assertEqual(found(width(door(140,leaves=2,leaf_cm=70))),["door:leaf_width"])
        with self.assertRaises(ValueError):
            found(width(door(140,leaves=2)))

    def test_panic_hardware_ignores_head_count(self):
        few = dict(spaces={"R":{"use":"office","area_m2":200,"area_basis":"net"}})
        def check(part):
            m = width(part)
            m.update(few)
            return found(m)
        self.assertEqual(check(door(panic=False)),[])
        self.assertEqual(check(door(panic=False,protected=True)),["door:panic"])
        self.assertEqual(check(door(panic=False,type="final_door")),["final_door:panic"])
        with self.assertRaises(ValueError):
            check(tw.door())

    def test_corridors(self):
        self.assertEqual(found(width(corridor(120))),[])
        self.assertEqual(found(width(corridor(119))),["corridor:min_width"])
        self.assertEqual(found(width(corridor(149),occupancy="education")),["corridor:min_width"])
        self.assertEqual(found(width(corridor(120,serves_rooms=False),occupancy="education")),[])
        self.assertIn("corridor:min_width",found(width(corridor(199),occupancy="health")))
        self.assertEqual(found(width(corridor(120,height_cm=219))),["corridor:height"])

    def test_stairs_have_no_load_steps(self):
        self.assertEqual(screen_width(width(tw.stair(100)))["minimum_cm"]["stair"],100)
        big = width(tw.stair(100))
        big["spaces"]["open"]["area_m2"] = 25000
        self.assertEqual(screen_width(big)["minimum_cm"]["stair"],100)
        self.assertEqual(screen_width(width(tw.stair(100),high_rise=True))["minimum_cm"]["stair"],120)

    def test_health_stairs_carry_half(self):
        r = screen_width(width(tw.stair(100),occupancy="health"))["before"]["exits"]["E1"]
        self.assertEqual(r["capacity"],30)


class TestStairs2026(unittest.TestCase):
    def test_good(self):
        self.assertEqual(screen_stairs(stairs())["status"],"STAIR_SCREEN_ONLY")

    def test_pressurisation_from_21_50(self):
        tall = dict(building_height_m=24,structure_height_m=27)
        self.assertNotIn("pressurisation",stair_issues(dict(height_m=21.5),**tall))
        self.assertIn("pressurisation",stair_issues(dict(height_m=21.6),**tall))
        self.assertNotIn("pressurisation",stair_issues(dict(height_m=21.6),occupancy="apartment",**tall))
        self.assertIn("pressurisation",stair_issues(dict(height_m=30.6),occupancy="apartment",**tall))

    def test_lobby(self):
        tall = dict(building_height_m=32,structure_height_m=35)
        up = dict(height_m=31,ventilation="pressurised")
        self.assertIn("lobby",stair_issues(up,**tall))
        self.assertNotIn("lobby",stair_issues(dict(up,lobby=True),**tall))
        self.assertNotIn("lobby",stair_issues(dict(up,height_m=30.5),**tall))

    def test_dwelling_lobbies(self):
        def check(height,**lobby):
            m = stairs(occupancy="apartment",building_height_m=height-3,structure_height_m=height)
            for k,v in lobby.items():
                m["stairs"][k]["lobby"] = v
            r = screen_stairs(m)["before"]
            return r["issues"],["lobby" in r["stairs"][k]["issues"] for k in "AB"]
        self.assertEqual(check(29),([],[False,False]))
        self.assertEqual(check(31),(["one_lobby"],[False,False]))
        self.assertEqual(check(31,A=True),([],[False,False]))
        self.assertEqual(check(51.5,A=True),([],[False,True]))

    def test_missing_lobby_is_drawn(self):
        m = stairs(occupancy="apartment",building_height_m=28,structure_height_m=31)
        for lang,text in (("tr","En az bir merdivende yangın güvenlik holü yok"),("en","No stair has a fire safety lobby")):
            self.assertIn(text,run([dict(m,lang=lang)],base(lang))[1].decode())

    def test_doors(self):
        low = dict(door_min=60)
        m = stairs()
        m["stairs"]["A"].update(low)
        r = screen_stairs(m)["before"]["stairs"]["A"]
        self.assertEqual((r["issues"],r["reviews"]),([],["door_rating"]))
        self.assertIn("enclosure",stair_issues(low,building_height_m=15.6,structure_height_m=18))

    def test_basement_alone_does_not_need_90(self):
        m = stairs()
        m["floors"] = [{"id":"1","persons":60},{"id":"0"},{"id":"B1","persons":40}]
        m["floor"] = "1"
        for s in m["stairs"].values():
            s.update(serves=["1","B1"],door_min=60,basement_separated=True,basement_lobby=False)
        self.assertEqual(screen_stairs(m)["before"]["stairs"]["A"]["issues"],[])
        m.pop("regulation")
        self.assertIn("enclosure",screen_stairs(m)["before"]["stairs"]["A"]["issues"])

    def test_winder_uses_shaft_height(self):
        turn = dict(type="winder",narrow_tread_mm=125)
        m = stairs(building_height_m=16,structure_height_m=19)
        for f in m["floors"][:3]:
            f["persons"] = 60
        m["stairs"]["A"].update(turn,height_m=15.5)
        self.assertNotIn("type",screen_stairs(m)["before"]["stairs"]["A"]["issues"])
        m["stairs"]["A"]["height_m"] = 15.6
        self.assertIn("type",screen_stairs(m)["before"]["stairs"]["A"]["issues"])

    def test_spiral(self):
        m = stairs()
        for f in m["floors"][:3]:
            f["persons"] = 20
        m["stairs"]["A"].update(type="spiral",height_m=9,headroom_cm=250)
        self.assertEqual(screen_stairs(m)["before"]["stairs"]["A"]["issues"],[])
        m["occupancy"] = "education"
        with self.assertRaises(ValueError):
            screen_stairs(m)
        m["young_pupils"] = True
        self.assertIn("type",screen_stairs(m)["before"]["stairs"]["A"]["issues"])

    def test_ramp(self):
        ramp = dict(type="ramp",slope_percent=8,landing_cm=150,landing_width_cm=120)
        self.assertEqual(stair_issues(ramp),[])
        self.assertEqual(stair_issues(dict(ramp,slope_percent=8.1)),["slope"])
        self.assertEqual(stair_issues(dict(ramp,landing_cm=149)),["landing"])
        self.assertEqual(stair_issues(dict(ramp,landing_width_cm=119)),["landing"])

    def test_external_uses_stair_height(self):
        out = dict(place="external",opening_m=3)
        tall = dict(building_height_m=24,structure_height_m=27)
        self.assertNotIn("external_height",stair_issues(dict(out,height_m=21.5),**tall))
        self.assertIn("external_height",stair_issues(dict(out,height_m=21.6),**tall))

    def test_protected_corridors_replace_direct_exits(self):
        m = stairs()
        for k in "AB":
            m["stairs"][k]["discharge"] = dict(type="protected",door_width_cm=100)
        self.assertEqual(screen_stairs(m)["before"]["issues"],[])
        m["stairs"]["B"]["discharge"] = dict(type="lobby",door_width_cm=100,distance_m=5,visible=True)
        self.assertEqual(screen_stairs(m)["before"]["issues"],["direct_half"])
        m["regulation"] = "2007"
        with self.assertRaises(ValueError):
            screen_stairs(m)

    def test_narrow_final_door(self):
        self.assertEqual(stair_issues(dict(discharge=dict(type="direct",door_width_cm=89))),["discharge_door"])

    def test_single_stair_limits(self):
        def one(use,height,persons):
            m = stairs(occupancy=use,building_height_m=height-1,structure_height_m=height)
            for f in m["floors"][:3]:
                f.update(persons=persons,single_exit_basis="test")
            return screen_stairs(m)["before"]["floors"][0]["required_count"]
        self.assertEqual([one("office",21,49),one("apartment",21,49),one("hotel",12,49)],[1,1,1])
        for case in (("office",21.5,49),("office",21,50),("apartment",21.5,49),("hotel",12.5,49)):
            with self.assertRaises(ValueError):
                one(*case)


class TestCompartments2026(unittest.TestCase):
    def openings(self,m):
        return screen_compartments(m)["before"]["openings"]["D1"]

    def shaft(self,role,height,kind,rating=0,**changes):
        m = late(tc.good(),structure_height_m=height,building_height_m=min(height,20))
        m["compartments"]["S1"] = dict({k:v for k,v in m["compartments"]["S1"].items() if k=="outline_mm"},
                                       use="hotel",role=role,**changes)
        m["openings"]["D1"] = dict(barrier="W1",type=kind,rating_min=rating,smoke_tight=True)
        r = screen_compartments(m)["before"]
        return r["barriers"]["W1"]["needed_min"],r["openings"]["D1"]["needed_min"]

    def test_door_and_glazing(self):
        m = late(tc.two())
        m["barriers"]["W1"]["rating_min"] = 60
        self.assertEqual(self.openings(m)["needed_min"],60)
        m["barriers"]["W1"].update(needed_min=120,rating_min=120)
        self.assertEqual(self.openings(m)["needed_min"],90)
        m["openings"]["D1"] = dict(barrier="W1",type="glazing",rating_min=90)
        self.assertEqual(self.openings(m)["needed_min"],120)

    def test_shafts_follow_structure_height(self):
        self.assertEqual([self.shaft("shaft",h,"hatch") for h in (12.5,12.6,21.4,21.5)],
                         [(30,30),(60,60),(60,60),(120,90)])

    def test_lift_doors(self):
        lift = dict(serves_basement=False)
        self.assertEqual([self.shaft("lift",h,"lift_door",**lift)[1] for h in (12.5,12.6,21.5)],[0,30,60])
        self.assertEqual(self.shaft("lift",20,"lift_door",serves_basement=True,basement_lobby=False),(120,90))
        self.assertEqual(self.shaft("lift",20,"lift_door",serves_basement=True,basement_lobby=True),(60,30))

    def test_stair_door(self):
        def need(height,floors,basement):
            m = late(tc.good(),building_height_m=height,structure_height_m=height+3)
            m["compartments"]["S1"].update(floors_served=floors,serves_basement=basement)
            return self.openings(m)["needed_min"]
        self.assertEqual([need(15.5,4,True),need(15.5,5,False),need(15.5,5,True),need(15.6,3,False)],[60,60,90,90])

    def test_outpatient(self):
        m = tc.two("outpatient")
        with self.assertRaises(ValueError):
            screen_compartments(m)
        r = screen_compartments(late(m))["before"]
        self.assertEqual(r["parts"]["A"]["limit_m2"],2000)


class TestEquipment2026(unittest.TestCase):
    def test_extinguisher_count_comes_from_the_standard(self):
        m = late(model("ext"),limit_m=30)
        with self.assertRaises(ValueError):
            analyse(m,evaluate)
        m.update(required_count=3,count_basis="TS ISO/TS 11602-1 design")
        self.assertEqual(analyse(m,evaluate)["before"]["required_count"],3)

    def test_hydrant_spacing_and_offset(self):
        m = late(hydrant_fixture(),risk="medium",spacing_m=100)
        m["site_checks"]["A"]["building_m"] = 3
        self.assertEqual(screen_hydrants(m)["offset_review"],[])
        for risk,spacing in (("medium",125),("high",51),("very_high",50)):
            with self.assertRaises(ValueError):
                screen_hydrants(late(hydrant_fixture(),risk=risk,spacing_m=spacing))

    def test_hydrant_reserve_follows_hazard(self):
        def volume(m3,**changes):
            demand = dict(dict(method="hydraulic",system="hydrant_only",basis="test",required_m3=m3),**changes)
            return required_volume(late(tank_fixture(),demand=demand))
        self.assertEqual([volume(v,hazard=h) for v,h in ((57,"low"),(114,"medium"),(171,"high"))],[57,114,171])
        self.assertEqual(volume(342,system="special_hydrant"),342)
        for v,h in ((56,"low"),(113,"medium"),(170,"high"),(200,None)):
            with self.assertRaises(ValueError):
                volume(v,hazard=h)

    def test_pump_flow_up_to_150_percent(self):
        def issues(flow,**changes):
            m = dict(pump_fixture(),**changes)
            m["pumps"]["A"]["at_head_lpm"] = flow
            return screen_pumps(m)["issues"]
        self.assertEqual(issues(1500,regulation="2026"),{})
        self.assertEqual(issues(1501,regulation="2026"),{"A":["curve"]})
        self.assertEqual(issues(1400),{"A":["curve"]})


if __name__=="__main__":
    unittest.main()

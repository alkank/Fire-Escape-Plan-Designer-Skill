"""Synthetic stairs only. Loads and sizes are not design values."""
import json
import unittest
from xml.dom import minidom
from test_detectors import run, base
from test_width import fixture as width_fixture
from stairs import screen_stairs


def stair(cm=120,serves=("3","2","1"),**changes):
    return dict(dict(type="straight",place="internal",basis="test",clear=True,serves=list(serves),width_cm=cm,
        height_m=10,riser_mm=170,tread_mm=280,headroom_cm=220,landing_cm=200,steps_min=8,steps_max=12,
        landing_rise_cm=200,wall_min=120,door_min=90,smoke_tight=True,ventilation="natural",
        discharge=dict(type="direct",door_width_cm=100)),**changes)


def fixture():
    # The crowded third floor governs every lower flight. B is too narrow for its half.
    return dict(kind="stairs",country="TR",lang="tr",floor="2",drawing="fixture",
        dimensions="synthetic",rule="Ek-5",mode="analysis",review_label=[45,150],
        floors_verified=True,sites_screened=True,occupancy="office",building="new",sprinklered=False,
        building_height_m=12,structure_height_m=15,
        floors=[{"id":"3","persons":240},{"id":"2","persons":80},{"id":"1","persons":100},{"id":"0"}],
        discharge_floor="0",nodes={"A":[40,100],"B":[240,100],"C":[200,190]},
        confirmed=["A","B"],credited=["A","B"],eligible=["C"],
        stairs={"A":stair(),"B":stair(80),"C":stair()})


def good():
    m=fixture()
    m["stairs"]["B"]=stair()
    return m


def issues(m,k="A"):
    return screen_stairs(m)["before"]["stairs"][k]["issues"]


class TestStairs(unittest.TestCase):
    def test_most_crowded_floor_governs_below(self):
        rows={f["id"]:f for f in screen_stairs(fixture())["before"]["floors"]}
        self.assertEqual([rows[k]["governing"] for k in "321"],[240,240,240])
        self.assertEqual([rows[k]["persons"] for k in "321"],[240,80,100])
        m=fixture()
        m["floors"][0]["persons"],m["floors"][2]["persons"]=80,240
        rows={f["id"]:f for f in screen_stairs(m)["before"]["floors"]}
        self.assertEqual([rows[k]["governing"] for k in "321"],[80,80,240])

    def test_narrow_stair_and_proposal(self):
        r=screen_stairs(fixture())
        b=r["before"]
        self.assertEqual([f["capacity"] for f in b["floors"]],[240,240,240])
        self.assertEqual(b["stairs"]["B"]["issues"],["min_width","half_load"])
        self.assertEqual((b["stairs"]["B"]["width_cm"],b["stairs"]["B"]["needed_cm"]),(80,100))
        self.assertEqual(r["proposed"],["C"])
        self.assertEqual(r["after_if_installed"]["stairs"]["B"]["issues"],["min_width"])
        self.assertEqual(r["status"],"STAIR_SCREEN_ISSUES_REMAIN")

    def test_good_stairs(self):
        r=screen_stairs(good())
        self.assertEqual((r["status"],r["proposed"]),("STAIR_SCREEN_ONLY",[]))

    def test_capacity(self):
        m=dict(good(),eligible=[])
        m["floors"][0]["persons"]=300
        b=screen_stairs(m)["before"]
        self.assertEqual(b["floors"][0]["issues"],["capacity"])
        self.assertEqual(b["stairs"]["A"]["needed_cm"],125)

    def test_count(self):
        m=dict(good(),eligible=[])
        for persons,count in ((40,2),(501,3),(1001,4)):
            m["floors"][0]["persons"]=persons
            self.assertEqual(screen_stairs(m)["before"]["floors"][0]["required_count"],count)
        m=dict(good(),credited=["A"],eligible=[])
        for f in m["floors"][:3]:
            f["persons"]=40
        self.assertEqual(screen_stairs(m)["before"]["floors"][0]["issues"],["stair_count"])
        for f in m["floors"][:3]:
            f["single_exit_basis"]="art. 52"
        self.assertEqual(screen_stairs(m)["before"]["floors"][0]["issues"],[])

    def test_flight_narrows_towards_exit(self):
        m=good()
        m["stairs"]["A"]["width_cm"]={"3":120,"2":120,"1":100}
        b=screen_stairs(m)["before"]
        self.assertEqual(b["stairs"]["A"]["issues"],["narrows"])
        self.assertEqual(b["floors"][0]["capacity"],264)
        m["stairs"]["A"]["width_cm"]={"3":120,"2":120,"1":140}
        self.assertEqual(issues(m),[])

    def test_broken_stair_gets_no_credit(self):
        m=good()
        m["stairs"]["A"]["serves"]=["3","2"]
        b=screen_stairs(m)["before"]
        self.assertEqual(b["stairs"]["A"]["issues"],["continuity"])
        self.assertEqual((b["floors"][0]["count"],b["floors"][0]["capacity"]),(1,144))

    def test_basement_is_separate_side(self):
        m=good()
        m["floors"].append({"id":"-1","persons":60})
        for k in "AB":
            m["stairs"][k].update(serves=["3","2","1","-1"],basement_separated=True,basement_lobby=True)
        b=screen_stairs(m)["before"]
        self.assertEqual({f["id"]:f["governing"] for f in b["floors"]},{"3":240,"2":240,"1":240,"-1":60})
        self.assertEqual(b["stairs"]["A"]["reviews"],["converging"])
        # The discharge floor is one of the floors served, so this stair serves five.
        m["stairs"]["A"].update(basement_separated=False,basement_lobby=False)
        self.assertEqual(issues(m),["basement_separation","basement_lobby"])
        del m["floors"][0]
        for k in "ABC":
            m["stairs"][k]["serves"]=[f for f in m["stairs"][k]["serves"] if f!="3"]
        self.assertEqual(issues(m),["basement_separation"])

    def test_geometry(self):
        for change,issue in ((dict(riser_mm=176),"riser"),(dict(tread_mm=249),"tread"),
                             (dict(headroom_cm=209),"headroom"),(dict(landing_cm=119),"landing"),
                             (dict(steps_max=18),"steps"),(dict(steps_min=3),"steps"),(dict(landing_rise_cm=301),"landing_rise"),
                             (dict(wall_min=60),"enclosure"),(dict(smoke_tight=False),"enclosure"),
                             (dict(ventilation="none"),"ventilation"),(dict(height_m=31),"pressurisation")):
            m=good()
            m["stairs"]["A"].update(change)
            self.assertEqual(issues(m),[issue])

    def test_existing_geometry(self):
        m=dict(good(),building="existing")
        m["stairs"]["A"].update(riser_mm=180,tread_mm=200,steps_max=25,wall_min=0,ventilation="none")
        r=screen_stairs(m)["before"]["stairs"]["A"]
        self.assertEqual((r["issues"],r["reviews"]),([],["enclosure"]))
        m["stairs"]["A"].update(riser_mm=181,tread_mm=199)
        self.assertEqual(issues(m),["riser","tread"])

    def test_door_rating(self):
        m=good()
        m["stairs"]["A"]["door_min"]=60
        self.assertEqual(issues(m),["enclosure"])
        # Article 47/3 accepts 60 minutes below four floors, article 38/3 says 90.
        del m["floors"][0]
        for k in "ABC":
            m["stairs"][k]["serves"]=["2","1"]
        a=screen_stairs(m)["before"]["stairs"]["A"]
        self.assertEqual((a["issues"],a["reviews"]),([],["door_rating"]))
        m["stairs"]["A"]["door_min"]=59
        self.assertEqual(issues(m),["enclosure"])
        m=dict(good(),building="existing")
        m["stairs"]["A"]["door_min"]=60
        self.assertEqual(issues(m),[])
        self.assertEqual(issues(dict(m,structure_height_m=30.5)),["door_rating"])

    def test_winder(self):
        m=good()
        m["stairs"]["A"].update(type="winder",narrow_tread_mm=125)
        self.assertEqual(issues(m),["type"])
        for f in m["floors"][:3]:
            f["persons"]=90
        self.assertEqual(issues(m),[])
        m["stairs"]["A"]["narrow_tread_mm"]=124
        self.assertEqual(issues(m),["narrow_tread"])
        self.assertEqual(issues(dict(m,building_height_m=15.6)),["type","narrow_tread"])

    def test_spiral(self):
        m=good()
        for f in m["floors"][:3]:
            f["persons"]=25
        m["stairs"]["A"].update(type="spiral",width_cm=100,height_m=9.5,headroom_cm=250,noncombustible=True)
        self.assertEqual(issues(m),[])
        for change,issue in ((dict(width_cm=95),"min_width"),(dict(height_m=9.6),"type"),
                             (dict(headroom_cm=249),"headroom"),(dict(noncombustible=False),"type")):
            changed=json.loads(json.dumps(m))
            changed["stairs"]["A"].update(change)
            self.assertEqual(issues(changed),[issue])
        m["floors"][0]["persons"]=26
        self.assertEqual(issues(m),["type"])
        m["building"]="existing"
        self.assertEqual(issues(m),[])
        self.assertIn("type",issues(dict(m,occupancy="health")))
        m["floors"][0]["persons"]=51
        self.assertIn("type",issues(dict(m,entertainment=True)))

    def test_external(self):
        m=good()
        m["stairs"]["A"].update(place="external",opening_m=3,wall_min=0,ventilation="none")
        self.assertEqual(issues(m),[])
        self.assertEqual(issues(dict(m,building_height_m=21.6)),["external_height"])
        m["stairs"]["A"]["opening_m"]=1.8
        self.assertEqual(issues(m),["opening"])
        self.assertEqual(issues(dict(m,building="existing")),[])

    def test_ramp(self):
        m=good()
        m["stairs"]["A"]=dict(type="ramp",place="internal",basis="test",clear=True,serves=["3","2","1"],width_cm=120,
            height_m=10,slope_percent=10,landing_cm=100,wall_min=120,door_min=90,smoke_tight=True,ventilation="natural",
            discharge=dict(type="direct",door_width_cm=150))
        b=screen_stairs(m)["before"]
        self.assertEqual((b["stairs"]["A"]["capacity"],b["stairs"]["A"]["issues"]),(240,[]))
        m["stairs"]["A"]["slope_percent"]=11
        self.assertEqual(issues(m),["slope"])

    def test_discharge(self):
        m=good()
        lobby=dict(type="lobby",door_width_cm=100,distance_m=12,visible=True)
        m["stairs"]["A"]["discharge"]=lobby
        self.assertEqual(issues(m),["discharge_distance"])
        self.assertEqual(issues(dict(m,sprinklered=True)),[])
        self.assertEqual(screen_stairs(m)["before"]["issues"],[])
        m["stairs"]["B"]["discharge"]=dict(lobby,distance_m=9,visible=False)
        b=screen_stairs(m)["before"]
        self.assertEqual((b["issues"],b["stairs"]["B"]["issues"]),(["direct_half"],["discharge_view"]))
        m=good()
        m["stairs"]["A"]["discharge"]["door_width_cm"]=59
        self.assertEqual(issues(m),["discharge_door"])

    def test_elsewhere(self):
        m=good()
        m["floor"]="3"
        m.update(confirmed=["A"],credited=["A"],elsewhere=["B"],eligible=[])
        m["stairs"]["B"]["serves"]=["2","1"]
        del m["nodes"]["B"]
        b=screen_stairs(m)["before"]
        self.assertEqual([f["count"] for f in b["floors"]],[1,2,2])
        self.assertNotIn("B",b["flags"])
        with self.assertRaises(ValueError):
            screen_stairs(dict(m,credited=["A","B"],confirmed=["A","B"],elsewhere=[]))

    def test_defective_candidate_is_rejected(self):
        m=fixture()
        m["stairs"]["C"]["riser_mm"]=190
        r=screen_stairs(m)
        self.assertEqual((r["proposed"],r["rejected"]),([],{"C":["riser"]}))

    def test_other_country(self):
        m=dict(good(),country="GB")
        with self.assertRaises(ValueError):
            screen_stairs(m)
        m["rules"]=dict(required_count=2,half_load=False,cm_per_person=dict(final_door=.5,door=.5,stair=.8,corridor=.5),
            minimum_cm=dict(final_door=80,door=80,stair=100,corridor=110))
        r=screen_stairs(m)
        self.assertEqual((r["before"]["stairs"]["A"]["capacity"],r["status"]),(150,"STAIR_SCREEN_ONLY"))
        self.assertEqual(r["before"]["stairs"]["A"]["reviews"],["geometry"])

    def test_bad_input(self):
        def change(**k):
            return dict(good(),**k)
        def one(**k):
            return change(stairs=dict(good()["stairs"],A=stair(**k)))
        lost=good()
        del lost["stairs"]["A"]["riser_mm"]
        twice=good()
        twice["floors"][1]["id"]="3"
        for m in (change(floors_verified=False),change(floor="9"),change(discharge_floor="9"),change(floors=[{"id":"0"}]),
                  change(credited=["Z"]),change(occupancy="castle"),one(clear=False),one(type="ladder"),
                  one(serves=["3","x"]),one(serves=["3","0"]),one(width_cm={"3":120}),one(ventilation="?"),lost,twice):
            with self.assertRaises(ValueError):
                screen_stairs(m)

    def test_same_load_as_width_model(self):
        w=width_fixture()
        w["floor"]="2"
        m=good()
        m["floors"][1]["persons"]=150
        run([w,m],base("tr"))
        m["floors"][1]["persons"]=149
        with self.assertRaises(ValueError):
            run([w,m],base("tr"))

    def test_layers(self):
        for lang,word in (("en","people"),("tr","kişi")):
            reports,review,draft=run([dict(fixture(),lang=lang)],base(lang))
            self.assertEqual(reports["stairs"]["proposed"],["C"])
            groups={g.getAttribute("id"):g for g in minidom.parseString(review).getElementsByTagName("g")}
            def colours(layer):
                return {t.getAttribute("data-stair"):t.getAttribute("fill")
                        for t in groups[layer].getElementsByTagName("text") if t.hasAttribute("data-stair")}
            self.assertEqual(colours("stairs-existing"),{"A":"#006b47","B":"#c00000"})
            self.assertEqual(colours("stairs-proposed"),{"C":"#1f5fa8"})
            self.assertIn("240 "+word,groups["stairs-gaps"].toxml())
            self.assertIn(b"stairs-0-A",draft)
            for tag in (b"stairs-proposed",b"stairs-gaps",b"data-stair"):
                self.assertNotIn(tag,draft)

    def test_failing_floors_are_listed(self):
        m=dict(good(),eligible=[])
        m["floors"][0]["persons"]=300
        text=run([m],base("tr"))[1].decode()
        for floor in "321":
            self.assertIn(f"Kat {floor}:",text)

    def test_defect_elsewhere_is_named(self):
        m=good()
        m.update(confirmed=["A"],credited=["A"],elsewhere=["B"],eligible=[])
        m["stairs"]["B"]["riser_mm"]=190
        self.assertIn("Pafta dışında eksik: B",run([m],base("tr"))[1].decode())
        self.assertIn("esas yük 240 kişi",run([m],base("tr"))[1].decode())

    def test_inventory(self):
        r,review,draft=run([dict(fixture(),mode="inventory",eligible=[],credited=[])],base("tr"))
        self.assertEqual(r["stairs"]["status"],"PENDING_STAIR_DATA")
        self.assertIn(b"stairs-0-A",review)
        self.assertNotIn(b"stairs-0-A",draft)

    def test_guide_examples(self):
        from test_egress import root
        for name in ("stairs.md","stairs.tr.md"):
            m=json.loads((root/"references"/name).read_text(encoding="utf-8").split("```json")[1].split("```")[0])
            self.assertEqual(run(m,base(m[0]["lang"]))[0]["stairs"]["proposed"],["C"])


if __name__=="__main__":
    unittest.main()

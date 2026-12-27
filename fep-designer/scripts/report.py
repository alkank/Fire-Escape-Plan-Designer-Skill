"""List the shortfalls found by the floor analyses in one printable report. Not a certificate."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import call_points as words_of
from call_points import num, require
from equipment import screen_sheet
from takeoff import SITE

# Every analysis: Turkish and English name.
KINDS = {
    "travel":("Kaçış mesafesi","Travel distance"),"width":("Çıkış sayısı ve genişliği","Exit count and width"),"stairs":("Kaçış merdivenleri","Escape stairs"),
    "compartment":("Kompartımanlar","Compartments"),"smokecontrol":("Duman kontrolü","Smoke control"),"access":("Engelli erişimi","Accessible escape"),
    "assembly":("Toplanma alanları","Assembly areas"),"exit":("Çıkış levhaları","Exit signs"),"light":("Acil aydınlatma","Emergency lighting"),
    "ext":("Söndürücüler","Extinguishers"),"cab":("Yangın dolapları","Hose cabinets"),"blanket":("Yangın battaniyeleri","Fire blankets"),
    "mcp":("İhbar butonları","Manual call points"),"smoke":("Duman dedektörleri","Smoke detectors"),"heat":("Isı dedektörleri","Heat detectors"),
    "siren":("Alarm sirenleri","Alarm sounders"),"strobe":("Alarm flaşörleri","Alarm strobes"),"panel":("Alarm panelleri","Alarm panels"),
    "speaker":("Acil anons hoparlörleri","Voice alarm loudspeakers"),"vacie":("Acil anons santrali","Voice alarm controller"),
    "gas":("Gaz algılama","Gas detection"),"cutoff":("Kesme noktaları","Cut-off points"),"sprinkler":("Yağmurlama","Sprinklers"),"tank":("Yangın suyu deposu","Fire water tank"),
    "pump":("Yangın pompaları","Fire pumps"),"outlet":("İtfaiye su alma ağızları","Fire service outlets"),"fdc":("İtfaiye su verme bağlantısı","Fire department connection"),
    "hydrant":("Hidrantlar","Hydrants"),"vehicle":("İtfaiye aracı erişimi","Fire vehicle access"),"aed":("AED (OED)","AED"),"aid":("İlk yardım","First aid")}

# Articles to open for each analysis: 2007 new building, 2007 existing building, 2026.
ALARM = ("81","81, 161","82")
ARTICLES = {
    "travel":("31, 32, Ek-5/B","147, Ek-14","31, 32, Ek-6"),"width":("33, 39, 47","148, 150, 157","33, 39, 47"),
    "stairs":("33, 38, 41–46, 89","148, 151–158","33, 34, 38, 41–47, 90"),"compartment":("24, 25, 47, Ek-3, Ek-4",)*3,
    "smokecontrol":("59, 60, 62, 63, 85–89","155, 160, 163","59, 60, 62, 63, 87–90"),"access":("34, 44, 47, 63","34, 44, 47, 63","34, 35, 44, 47, 63, 74, 76"),
    "exit":("73","73","74"),"light":("72","72","73"),"ext":("99","99","101"),"cab":("94","94, 164","96"),"outlet":("94","94, 164","96"),
    "blanket":("57","57","57"),"mcp":("75","75, 161","76"),"smoke":("75, Ek-7","75, 161, Ek-7","76, Ek-8"),"heat":("75, Ek-7","75, 161, Ek-7","76, Ek-8"),
    "siren":ALARM,"strobe":ALARM,"speaker":ALARM,"vacie":ALARM,"panel":("76–80","76–80, 161","78–81"),
    "gas":("55, 57, 109–112",)*2+("55, 57, 111–114",),"cutoff":("55, 111, 112",)*2+("55, 60, 67, 68, 113, 114",),
    "sprinkler":("96","96, 165","98"),"tank":("92, Ek-8","92, Ek-8","94, Ek-9"),"pump":("93","93","95"),"fdc":("97","97, 166","99"),
    "hydrant":("95","95","97"),"vehicle":("22","22","22")}
EXACT = {  # Narrower articles for single checks
    ("travel","dead_end"):("Ek-5/B","Ek-14","Ek-6"),("width","exit_count"):("39","150","39"),("width","separation"):("39","150","39"),
    ("width","min_width"):("33, 47","148, 157","33, 47"),("width","capacity"):("33","148, 150","33"),("width","half_load"):("33","148","33"),
    ("width","swing"):("47","157","47"),("width","panic"):("47","157","47"),("width","leaf_width"):("47","157","47"),
    ("stairs","riser"):("41","152","41"),("stairs","tread"):("41","152","41"),("stairs","headroom"):("41, 43","152","41, 43"),
    ("stairs","half_load"):("33","148","33"),("stairs","direct_half"):("41","151","41"),("stairs","enclosure"):("38, 47","157","38, 47"),
    ("stairs","pressurisation"):("89","155","90"),("stairs","external_height"):("42","153","42"),("stairs","opening"):("42","153","42"),
    ("compartment","area"):("24, Ek-4",)*3,("compartment","area_open"):("24, Ek-4",)*3,("compartment","rating"):("24, 47, Ek-3",)*3}
OTHER = {  # Rules outside the fire regulation
    "assembly":("İşyerlerinde Acil Durumlar Hakkında Yönetmelik m. 10, 12","Workplace emergency regulation art. 10, 12"),
    "aed":("OED Yönetmeliği Ek-1","AED regulation Annex 1"),
    "aid":("İşyeri Bina ve Eklentileri Yönetmeliği Ek-1; İlkyardım Yönetmeliği m. 19","Workplace buildings regulation Annex 1; First aid regulation art. 19")}

COMMON = {
    "unavailable":("Kullanım dışı veya doğrulanmamış","Out of service or not verified"),"evidence":("Kanıt belgesi yok","No supporting record"),
    "uncovered":("En uzak nokta sınırı aşıyor","Farthest point beyond the limit"),"local_spec_verified":("Yerel şartname doğrulanmadı","Local specification not verified"),
    "unverified":("Veri doğrulanmadığı için analiz yapılmadı","Not analysed because the data is not verified")}
NEAR = {"building":("Binaya yakın","Too close to the building"),"hazard":("Tehlikeye yakın","Too close to a hazard")}
SOUND = {"not_heard":("Alarm duyulmuyor","Alarm not heard"),"not_seen":("Flaşör görülmüyor","Strobe not seen"),"pending":("Ölçüm yapılmadı","Not measured yet")}
AREA = {"not_fully_assigned":("Algılanmayan alan","Area without detection"),"missing":("Korunmayan alan","Area without protection")}
OWN = {
    "travel":{"travel":("Kaçış mesafesi uzun","Travel distance too long"),"one_way":("Tek yönlü mesafe uzun","One-way distance too long"),"inner":("Oda veya daire içi mesafe uzun","Distance inside the room or unit too long"),
        "unreachable":("Çıkışa yol yok","No route to an exit"),"dead_end_review":("Çıkmaz koridor sınırını doğrulayın","Verify dead-end limit"),"dead_end":("Çıkmaz koridor uzun","Dead end too long"),"part":("Koridorun bir bölümü sınır dışında","Part of the corridor beyond the limit")},
    "width":{"exit_count":("Çıkış sayısı yetersiz","Too few exits"),"capacity":("Çıkış kapasitesi yetersiz","Exit capacity too low"),"separation":("Çıkışlar birbirine yakın","Exits too close together"),
        "half_load":("Yükün yarısını karşılamıyor","Carries less than half the load"),"min_width":("Temiz genişlik yetersiz","Clear width too small"),"leaf_width":("Kanat genişliği uygun değil","Door leaf width not allowed"),
        "height":("Yükseklik yetersiz","Height too low"),"swing":("Kaçış yönüne açılmıyor","Does not open in the escape direction"),"panic":("Panik kolu yok","No panic hardware"),"shape":("Merdiven tipi uygun değil","Stair type not allowed"),
        "route_class":("Kapının kaçış yolundaki sınıfı","Class of the door on the route"),"handrail_division":("Geniş merdivende korkuluk bölmesi","Dividing handrails on a wide stair")},
    "stairs":{"stair_count":("Merdiven sayısı yetersiz","Too few stairs"),"capacity":("Merdiven kapasitesi yetersiz","Stair capacity too low"),"min_width":("Kol genişliği yetersiz","Flight too narrow"),
        "direct_half":("Merdivenlerin yarısı doğrudan dışarı açılmıyor","Fewer than half of the stairs lead directly outside"),"one_lobby":("En az bir merdivende güvenlik holü gerekli","At least one stair needs a lobby"),
        "converging":("Üst kat ve bodrum aynı çıkışta birleşiyor","Upper floors and basement meet at one exit"),"geometry":("Merdiven ölçüleri yerel kurala göre kontrol edilmeli","Check stair dimensions against local rules")},
    "compartment":{"area":("Kompartıman alanı büyük","Compartment too large"),"rating":("Yangın dayanımı yetersiz","Fire resistance too low"),"no_damper":("Kanalda yangın damperi yok","No fire damper in the duct"),
        "door_rating":("Kapı dayanımı için iki madde farklı","Two articles differ on the door rating")},
    "smokecontrol":{"airflow":("Hava debisi yetersiz","Airflow too low"),"vent_area":("Havalandırma açıklığı küçük","Vent area too small"),"closed_pa":("Kapılar kapalıyken basınç düşük","Pressure too low with doors closed"),
        "open_pa":("Kapı açıkken basınç düşük","Pressure too low with a door open"),"door_force":("Kapı açma kuvveti yüksek","Door force too high"),"velocity":("Kapıda hava hızı düşük","Air speed in the doorway too low"),
        "design_size":("Boyutu mühendis hesaplamalı","Size to be calculated by an engineer"),"no_test":("Test kaydı yok","No test record"),"smoke_stops":("Duman kesici bölmeler","Smoke stops"),"dust":("Tozlu depoda ek debi","Extra airflow for dust")},
    "assembly":{**NEAR,"capacity":("Alan kişi sayısına küçük","Area too small for the people"),"walk":("Alan çıkışa uzak","Area too far from the exit"),"single_area":("Tek toplanma alanı var","Only one assembly area"),
        "crosses":("Güzergâh araç yolunu geçiyor","Route crosses a vehicle road"),"unused":("Kusurlu alan kullanılmıyor, levhası kaldırılmalı","Faulty area not in use, remove its sign")},
    "access":{"width":("Temiz genişlik yetersiz","Clear width too small"),"threshold":("Eşik yüksek","Threshold too high"),"slope":("Rampa dik","Ramp too steep"),"steps":("Güzergâhta basamak var","Steps on the route"),
        "single_exit":("Tek engelsiz çıkış var","Only one step-free exit"),"single_refuge":("Tek bekleme noktası var","Only one refuge")},
    "exit":{"no_sign":("Görünen uygun levha yok","No suitable sign in view"),"duration":("Çalışma süresi kısa","Backup time too short"),"direction":("Yön doğrulanmadı","Direction not verified"),"height":("Levha küçük","Sign too small"),
        "mount":("Montaj yüksekliği uygun değil","Wrong mounting height"),"luminance_cd_m2":("Parlaklık düşük","Luminance too low"),"contrast":("Kontrast düşük","Contrast too low"),"operation":("Çalışmıyor","Not working")},
    "light":{"initial_lux":("Aydınlık düzeyi düşük","Light level too low"),"end_lux":("Süre sonunda aydınlık düzeyi düşük","Light level too low at the end of the period"),"initial_uniformity":("Aydınlık dağılımı dengesiz","Uneven light"),
        "end_uniformity":("Süre sonunda aydınlık dağılımı dengesiz","Uneven light at the end of the period"),"duration":("Çalışma süresi kısa","Backup time too short"),"automatic":("Kendiliğinden devreye girmiyor","Does not start automatically"),
        "operation":("Çalışmıyor","Not working"),"no_light":("Armatür atanmamış","No luminaire assigned"),"photometry":("Fotometrik hesap yapılmadı","No photometric calculation yet")},
    "ext":{"few":("Söndürücü sayısı yetersiz","Too few extinguishers"),"mount_height":("Montaj yüksekliği 90 cm üstünde","Mounted above 90 cm")},
    "cab":{"spacing":("Dolap aralığı fazla","Cabinets too far apart"),"no_device":("Kullanılabilir dolap yok","No usable cabinet")},
    "mcp":{"visible":("Görünmüyor","Not visible"),"accessible":("Ulaşılamıyor","Not accessible"),"height":("Yüksekliği 110–130 cm dışında","Height outside 110 to 130 cm"),
        "unchecked":("Görünürlük, erişim veya yükseklik ölçülmedi","Visibility, access or height not surveyed"),"off_route":("Kaçış yolu üzerinde değil","Not on the escape route")},
    "smoke":AREA,"heat":AREA,"siren":SOUND,"strobe":SOUND,
    "panel":{"unmonitored":("Panel bu saatlerde izlenmiyor","Panel not watched in this period"),"accessible":("Ulaşılamıyor","Not accessible"),"power":("Yedek besleme uygun değil","Power supply not suitable"),"compatible":("Uyumlu değil","Not compatible"),
        "signals_verified":("Sinyaller doğrulanmadı","Signals not verified"),"capacity":("Panel kapasitesi doğrulanmadı","Panel capacity not verified"),"circuit_overload":("Çevrimde fazla cihaz var","Too many devices on a circuit"),"unstaffed":("Başında kimse yok","Never staffed")},
    "speaker":{"zone":("Bölgede hoparlör yok","No loudspeaker for the zone"),"pending":("Ölçüm yapılmadı","Not measured yet"),"level":("Ses düzeyi düşük","Sound level too low"),"intelligibility":("Anons anlaşılmıyor","Speech not intelligible"),
        "overload":("Hat aşırı yüklü","Line overloaded"),"emergency_priority":("Acil anons önceliği yok","No emergency priority"),"compatible":("Uyumlu değil","Not compatible"),"power_verified":("Gücü doğrulanmadı","Power not verified"),"device_level":("Ses düzeyi 75–120 dBA dışında","Level outside 75 to 120 dBA")},
    "vacie":{"missing_line":("Hat santrale bağlı değil","Line not connected to a controller"),"output":("Çıkış aşırı yüklü","Output overloaded"),"zone_count":("Bölge sayısı fazla","Too many zones"),"amplifier":("Amplifikatör gücü yetersiz","Amplifier power too low"),
        "access":("Ulaşılamıyor","Not accessible"),"power_backup":("Yedek besleme yok","No backup power"),"supervision":("Hat denetimi yok","Lines not supervised"),"alarm_interface":("Alarm paneline bağlı değil","Not linked to the alarm panel"),
        "automatic_message":("Otomatik mesaj yok","No automatic message"),"live_mic":("Canlı mikrofon yok","No live microphone"),"emergency_priority":("Acil anons önceliği yok","No emergency priority")},
    "cutoff":{"live":("Enerji veya gaz kesilemiyor","Supply cannot be cut"),"fire_loads":("Kesilince acil yükler de duruyor","Cutting it also stops emergency loads"),"lost_if_all":("Bütün kesiciler kapatılınca duruyor","Stops when all points are cut")},
    "gas":{"not_required":("Kural zorunlu kılmıyor, tavsiye","Not mandatory, recommended")},
    "sprinkler":{**AREA,"spacing":("Başlık aralığı sınır dışında","Head spacing outside the limits"),"wall_distance":("Duvara uzaklık sınır dışında","Distance to the wall outside the limits"),"area":("Başlık başına alan büyük","Area per head too large"),"off_grid":("Başlık düzenin dışında","Head outside the layout")},
    "tank":{"volume":("Yangın suyu hacmi yetersiz","Fire water volume too small"),"protected_reserve":("Yangın rezervi korunmuyor","Fire reserve not protected"),"connected":("Sisteme bağlı değil","Not connected"),"suction":("Emiş uygun değil","Suction not suitable"),
        "access":("Ulaşılamıyor","Not accessible"),"structure":("Taşıyıcı yapı doğrulanmadı","Structure not verified"),"no_usable_volume":("Kullanılabilir su yok","No usable water")},
    "pump":{"duty_flow":("Asıl pompa debisi yetersiz","Duty flow too low"),"matching_standby":("Eş yedek pompa yok","No matching standby pump"),"standby_capacity":("Yedek pompa kapasitesi yetersiz","Standby capacity too low"),"access":("Ulaşılamıyor","Not accessible"),
        "suction":("Emiş uygun değil","Suction not suitable"),"power":("Enerji beslemesi uygun değil","Power supply not suitable"),"controls":("Kumanda uygun değil","Controls not suitable"),"room":("Pompa odası uygun değil","Pump room not suitable"),"curve":("Pompa eğrisi uygun değil","Pump curve not suitable")},
    "outlet":{"access":("Ulaşılamıyor","Not accessible"),"standpipe":("Kolon tipi belli değil","Standpipe type unknown"),"protected_location":("Korunumlu yerde değil","Not in a protected place"),"coupling":("Bağlantı ağzı uygun değil","Wrong coupling"),
        "supply_unknown":("Besleme düzeni belli değil","Supply arrangement unknown"),"direct_riser":("Doğrudan kolona bağlı değil","Not directly on the riser")},
    "fdc":{"missing_inlet":("Kullanılabilir bağlantı yok","No usable connection"),"apparatus_access":("İtfaiye aracına uzak","Too far from the fire vehicle"),"clear":("Önü kapalı","Blocked"),"system_verified":("Beslediği sistem doğrulanmadı","System not verified"),
        "dn_mm":("Boru çapı küçük","Pipe too small"),"storz_65_count":("İki adet 65 mm ağız yok","Two 65 mm couplings missing"),"check_valve":("Çekvalf yok","No check valve"),"automatic_drain":("Otomatik boşaltma yok","No automatic drain")},
    "hydrant":{"spacing":("Hidrant aralığı fazla","Hydrants too far apart"),"offset":("Binaya uzaklığı sınır dışında","Distance to the building outside the limits")},
    "blanket":{"no_extinguisher":("Risk için söndürücü yok","No extinguisher for this risk"),"other_means":("Battaniye uygun değil, başka önlem gerekli","Blanket not suitable, use other means")},
    "vehicle":{"sprinklers":("Yağmurlamaya bağlı uzun erişim sınırı","Longer reach that depends on sprinklers"),"hydrants":("Hidrant koşullu istisna","Exception that depends on hydrants")},
    "aed":{},"aid":{}}
DRAWN = dict(stairs="STAIR",compartment="FIRE",smokecontrol="SMOKE",assembly="ASSEMBLY",access="ACCESS",aed="AID",aid="AID",cutoff="CUTOFF",gas="GAS",blanket="BLANKET",vehicle="VEHICLE")
TEXT = {k:{**COMMON,**(getattr(words_of,DRAWN[k]+"_CHECKS") if k in DRAWN else {}),**OWN[k]} for k in KINDS}

# Where the measured value and the limit stand next to a code.
MEASURES = {
    ("travel","travel"):("distance_m","limit_m","m"),("travel","one_way"):("one_way_m","one_way_limit_m","m"),("travel","dead_end"):("length_m","limit_m","m"),
    ("width","exit_count"):("count","required_count",""),("width","capacity"):("capacity","persons","people"),("width","separation"):("separation_m","required_separation_m","m"),
    ("stairs","stair_count"):("count","required_count",""),("stairs","capacity"):("capacity","governing","people"),("stairs","min_width"):("width_cm","needed_cm","cm"),
    ("compartment","area"):("area_m2","limit_m2","m²"),("compartment","area_open"):("effective_m2","limit_m2","m²"),("compartment","rating"):("rating_min","needed_min","min"),
    ("smokecontrol","airflow"):("airflow_m3h","needed_m3h","m³/h"),("smokecontrol","vent_area"):("vent_m2","needed_vent_m2","m²"),
    ("assembly","capacity"):("persons","capacity","people"),("gas","count"):("detectors","needed",""),
    ("aed","count"):("have","needed",""),("aid","first_aiders"):("have","needed","")}
WEAK = {"closed_pa":("closed_pa","Pa"),"open_pa":("open_pa","Pa"),"door_force_n":("door_force","N"),"velocity_ms":("velocity","m/s")}
LISTED = {"devices","roads","barriers","positions","failures","faults","issues"}
PARTS = {"final_door":("dış kapı","final door"),"door":("kapı","door"),"stair":("merdiven","stair"),"corridor":("koridor","corridor")}
STATES = ("open","planned","advice","check","unverified")


def words(kind,code,side):
    """Text of a code, and whether the code is known. Unknown codes are shown as they are."""
    pair = TEXT[kind].get(code)
    if not pair:
        return code,False
    return pair[side][0].replace("i","İ" if side==0 else "I").upper()+pair[side][1:],True


def points(m,r,stage,side):
    """Every shortfall of one stage as {(code, subject): data}."""
    s,kind,found = r[stage],m["kind"],{}

    def add(code,who="",got=None,limit=None,unit="",soft=False,review=False):
        old = found.get((code,who))
        if not old or got is not None and (old["value"] is None or abs(got-(limit or 0))>abs(old["value"]-(old["limit"] or 0))):
            found[code,who] = dict(value=got,limit=limit,unit=unit,soft=soft,review=review)

    def split(code,who,**more):
        """Codes such as crosses:E1:H carry their own subject."""
        name,_,rest = code.partition(":")
        add(name," • ".join(v for v in (who,rest.replace(":"," • ")) if v),**more)

    def codes(items,who,node=None):
        for code in items:
            got = limit = None
            unit,soft = "",r.get("advisory") is True
            if node is not None:
                bind = node.get("binding")
                soft = code not in bind if isinstance(bind,list) else soft if bind is None else not bind
                if kind=="width" and ":" in code:
                    part,code = code.split(":")
                    sizes = [p for p in node["parts"] if p["type"]==part]
                    worst = max(sizes,key=lambda p:p["needed_cm"]-p["width_cm"])
                    data = (worst["width_cm"],worst["needed_cm"],"cm") if code=="min_width" else ()
                    add(code,who+" • "+PARTS[part][side],*data)
                    continue
                if code in NEAR and "close" in node:
                    for c in node["close"]:
                        if (c["to"] in m.get("buildings",{}))==(code=="building"):
                            add(code,who+" • "+c["to"],c["distance_m"],c["needed_m"],"m")
                    continue
                if (kind,code) in MEASURES:
                    a,b,unit = MEASURES[kind,code]
                    got,limit = node.get(a),node.get(b)
                    got = len(got) if isinstance(got,list) else got
                for key,value,most in node.get("weak",[]):
                    if WEAK[key][0]==code:
                        got,limit,unit = value,most,WEAK[key][1]
                for f in node.get("failed",[]):
                    if f["check"]==code:
                        got,limit = f["value"],f["limit"]
                        unit = "" if got is None else dict(width="cm",threshold="mm",slope="%")[code]
                if (kind,code)==("width","half_load"):
                    got,limit,unit = node["capacity"],s["persons"]/2,"people"
                if (kind,code)==("gas","coverage"):
                    for leak in node["undetected"]:
                        add(code,who+" • "+leak)
                    continue
                if code=="inner":
                    got,limit,unit = float(num(m["origins"][who]["inner_m"])),r["limits"]["inner_m"],"m"
                if (kind,code)==("assembly","walk"):
                    got,limit,unit = node["distance_m"],float(num(m["criteria"]["max_walk_m"])),"m"
                if code=="reach" and node.get("farthest"):
                    got,limit,unit = node["farthest"]["distance_m"],node["limit_m"],"m"
                if kind=="speaker":
                    seen = s["assessment"]["readings"].get(who,{})
                    got,limit,unit = {"level":(seen.get("dba"),r["required_dba"][who],"dBA"),"intelligibility":(seen.get("sti"),m["points"][who]["min_sti"],"STI")}.get(code,(None,None,""))
                if code in ("initial_lux","end_lux"):
                    i = int(code=="end_lux")
                    got,limit,unit = s["sampled_lux"][who][i],s["limits"][i],"lx"
            split(code,who,got=got,limit=limit,unit=unit,soft=soft)

    def walk(node,who):
        name = node.get("compartment",who)
        for k,v in node.items():
            if k in ("assessment","basis"):
                continue
            if k in ("issues","faults","reasons") and isinstance(v,list):
                codes(v,name,node)
            elif k in ("reviews","advice") and isinstance(v,list):
                for code in v:
                    if kind=="width":
                        part,code = code.split(":")
                        add(code,name+" • "+PARTS[part][side],review=True)
                    else:
                        split(code,name,review=True)
            elif k in LISTED and isinstance(v,dict) and all(isinstance(x,list) for x in v.values()):
                for ident,items in v.items():
                    codes(items,ident,{} if kind in ("light","speaker") else None)
            elif isinstance(v,dict):
                for ident,child in v.items():
                    if isinstance(child,dict):
                        walk(child,ident)
            elif isinstance(v,list):
                for child in v:
                    if isinstance(child,dict) and ("id" in child or "end" in child):
                        walk(child,child.get("id") or child["end"])

    walk(s,"")
    confirmed = r["confirmed"]
    if kind not in ("speaker","vacie") or stage=="before":
        for source in (r.get("issues"),{k:v["issues"] for k,v in r.get("site_checks",{}).items() if "issues" in v}):
            for k,items in (source or {}).items():
                if k in confirmed and kind!="vacie":
                    codes(items,k)
    elif kind=="speaker":
        for k,items in r["issues"].items():
            if k in confirmed:
                codes(items,k)
    if s.get("uncovered_m"):
        far = [g["worst_m"] for g in s["gaps"] if g.get("worst_m") is not None]
        if kind!="vehicle":
            add("uncovered","",max(far,default=None),float(num(r["limit_m"] if "limit_m" in r else r["reach_m"])),"m")
    if s.get("count_shortfall"):
        add("few","",s["required_count"]-s["count_shortfall"],s["required_count"])
    for v in s.get("spacing_violations",[]):
        add("spacing","–".join(v["cabinets"]),v["distance_m"],float(num(m["spacing_m"])),"m")
    if s.get("no_credited_cabinet"):
        add("no_device")
    for v in s.get("spacing_issues",[]):
        add("spacing",v["path"][0]+"–"+v["path"][-1],v["length_m"],r["spacing_m"],"m")
    if kind=="travel":
        for d in s["dead_ends"]:
            if d["exceeds"] is None:
                add("dead_end_review",d["end"],d["length_m"],None,"m",review=True)
            elif d["exceeds"]:
                add("dead_end",d["end"],d["length_m"],d["limit_m"],"m")
        named = {who for _,who in found}
        for g in s["gaps"]:
            if not named&set(g["link"]):
                add("part","–".join(g["link"]),round(g["to_m"]-g["from_m"],2),0,"m")
    if kind in ("siren","strobe"):
        for k in s["flags"]:
            if k in s["pending"]:
                add("pending",k)
            elif kind=="strobe":
                add("not_seen",k)
            else:
                add("not_heard",k,None,r["required_dba"][k],"dBA")
    if kind in ("smoke","heat"):
        for z,d in r["zones"].items():
            left = d["before_unresolved_m2" if stage=="before" else "after_unresolved_m2"]
            if left:
                add("not_fully_assigned",z,left,0,"m²")
    if kind=="sprinkler":
        size = {}
        for c in s["unresolved"]:
            for code in c["reason"].split(","):
                size[code,c["zone"]] = size.get((code,c["zone"]),0)+r["zones"][c["zone"]]["cell_area_m2"]
        for (code,z),area in size.items():
            add(code,z,round(area,2),0,"m²")
    for k in s.get("uncovered_approaches",[]):
        add("no_sign",k)
    if "unassigned_locations" in s:
        for k in s["unassigned_locations"]:
            add("no_light",k)
        add("photometry",review=True)
    for k in s.get("overloaded",[]):
        add("overload",k,s["loads_w"][k],float(num(r["available_w"][k])),"W")
    for k in s.get("missing_lines",[]):
        add("missing_line",k)
    for k in s.get("unmonitored",[]):
        add("unmonitored",k)
    for code in s.get("shortfalls",[]):
        add(code,"",*((s["duty_lpm"],r["demand_lpm"],"l/min") if code=="duty_flow" else ()))
    if s.get("shortfall_m3"):
        add("volume","",s["usable_m3"],r["required_m3"],"m³")
    if kind=="fdc":
        for k in s["missing"]:
            add("missing_inlet",k)
    if kind=="cutoff":
        for k,d in s["points"].items():
            for load in d["cuts"]:
                add("fire_loads",k+" • "+load)
        for k in s["lost_if_all"]:
            add("lost_if_all",k,review=True)
    for k in r.get("no_extinguisher",[]):
        add("no_extinguisher",k)
    for code,ids in (("other_means",r.get("other_means",[])),("offset",r.get("offset_review",[])),("off_route",r.get("off_route_check",[])),
                     ("not_required",r["advice"] if kind=="gas" else [])):
        for k in ids:
            add(code,k,review=True)
    for k,bad in r.get("bends",{}).items():
        codes(bad,k)
    if kind=="vehicle":
        for code in r["reviews"]:
            split(code,"",review=True)
    for k in confirmed:
        c = r.get("site_checks",{}).get(k,{})
        if kind=="ext" and c.get("tr_approx_height_review"):
            add("mount_height",k,review=True)
        if kind=="mcp":
            seen = dict(visible=c.get("visible"),accessible=c.get("accessible"),height=c.get("tr_height_in_range"))
            for code,ok in seen.items():
                if ok is False:
                    add(code,k)
            if None in seen.values() and (m["country"]=="TR" or None in list(seen.values())[:2]):
                add("unchecked",k,review=True)
    named = {part for _,who in found for part in who.split(" • ")}
    for k in set(confirmed)-set(r.get("credited",confirmed)):
        if k not in named:
            add("unavailable",k)
    return found


def collect(sheets):
    """Take one list of models per sheet. Return findings, rejected candidates, scope and sources."""
    require(isinstance(sheets,list) and sheets,"Give at least one sheet")
    require(all(isinstance(sheet,list) and sheet for sheet in sheets),"Empty sheet")
    first = sheets[0][0]
    side = 0 if first.get("lang")=="tr" else 1
    rows,rejected,scope,sources,done = {},[],{},[],set()
    for sheet in sheets:
        for m,r in screen_sheet(sheet):
            kind,floor = m["kind"],m["floor"]
            require(m["country"]==first["country"] and m.get("lang")==first.get("lang"),"Use one country and language")
            require((kind,floor) not in done,f"Floor reported twice: {floor}, {kind}")
            done.add((kind,floor))
            late = r.get("regulation")=="2026"

            def article(code):
                if m["country"]!="TR":
                    return m["rule"]
                if kind in OTHER:
                    return OTHER[kind][side]
                text = EXACT.get((kind,code),ARTICLES[kind])[2 if late else 1 if m.get("building")=="existing" else 0]
                year,lead = "2026 " if late else "2007 ","" if text.startswith("Ek") else "art. " if side else "m. "
                return year+lead+(text.replace("Ek-","Annex ") if side else text)

            def row(code,who,state,data,new=(),after=None):
                text,known = words(kind,code,side)
                return dict(kind=kind,floor=floor,code=code,subject=who,text=text,known=known,value=data.get("value"),limit=data.get("limit"),unit=data.get("unit",""),
                            after=after,state=state,new=list(new),existing=any(v in r["confirmed"] for v in who.split(" • ")),article=article(code))

            here = []
            if r["status"].startswith("PENDING"):
                here.append(row("unverified",", ".join(r["confirmed"]),"unverified",{}))
            else:
                old,later = points(m,r,"before",side),points(m,r,"after_if_installed",side)
                new = r["proposed"]+r.get("new_roads",[])+r.get("new_turnings",[])
                if kind=="assembly":
                    new = new+[f"{k} → {v}" for k,v in r["assigned"].items() if v and m["assigned"].get(k)!=v]
                for key,d in {**later,**old}.items():
                    now = later.get(key)
                    if d["review"]:
                        here.append(row(*key,"check",d))
                    elif now is None:
                        here.append(row(*key,"planned",d,new))
                    else:
                        change = now["value"]!=d["value"]
                        here.append(row(*key,"advice" if now["soft"] else "open",d,new if change else (),now["value"] if change else None))
                out = {k:v for k,v in (r["rejected"] if isinstance(r.get("rejected"),dict) else {}).items()}
                for source in (r.get("issues"),{k:v["issues"] for k,v in r.get("site_checks",{}).items() if "issues" in v}):
                    out.update({k:v for k,v in (source or {}).items() if v and k in m.get("eligible",[])})
                for k,items in out.items():
                    for code in items:
                        name,_,rest = code.partition(":")
                        if kind=="compartment" and name=="door":
                            name,rest = rest,PARTS["door"][side]
                        rejected.append(row(name," • ".join(v for v in (k,rest) if v),"rejected",{}))
            count = {s:sum(x["state"]==s for x in here) for s in STATES}
            scope.setdefault(kind,{})[floor] = dict(state="unverified" if count.pop("unverified") else "found" if any(count.values()) else "none",**count)
            sources.append(dict(kind=kind,floor=floor,drawing=m["drawing"],dimensions=m["dimensions"],rule=m["rule"],regulation=r.get("regulation")))
            for x in here:
                key = kind,None if kind in SITE else floor,x["code"],x["subject"]
                if key not in rows or STATES.index(x["state"])<STATES.index(rows[key]["state"]):
                    rows[key] = x
    order = list(KINDS)
    findings = sorted(rows.values(),key=lambda x:(STATES.index(x["state"]),order.index(x["kind"])))
    for i,x in enumerate(findings,1):
        x["no"] = i
    return dict(lang="tr" if side==0 else "en",country=first["country"],floors=list(dict.fromkeys(x["floor"] for x in sources)),findings=findings,
                rejected=rejected,scope=scope,missing=[k for k in order if k not in scope],sources=sources)


STYLE = """@page{size:A4 landscape;margin:12mm}*{box-sizing:border-box}
body{font:10pt/1.4 Arial,"Liberation Sans",sans-serif;color:#1b1b1b;max-width:273mm;margin:0 auto;padding:6mm}
h1{font-size:19pt;margin:0}h2{font-size:13pt;margin:8mm 0 2mm;break-after:avoid}p{margin:1mm 0 2mm}
.note{border:1.5pt solid #c00000;color:#c00000;font-weight:bold;padding:2mm 3mm;margin:4mm 0}
.sum{display:flex;flex-wrap:wrap;gap:3mm;margin:4mm 0}.sum div{border:1px solid #bbb;border-top:3pt solid;padding:2mm 4mm;min-width:38mm}.sum b{display:block;font-size:19pt;line-height:1.1}
.open{border-top-color:#c00000!important;color:#c00000}.planned{border-top-color:#0055aa!important;color:#0055aa}.advice{border-top-color:#a34700!important;color:#a34700}.check,.unverified{border-top-color:#555!important;color:#444}
.table{overflow-x:auto;padding-right:1px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #bbb;padding:1.2mm 1.8mm;text-align:left;vertical-align:top;overflow-wrap:break-word}
th{background:#e8eeeb}thead{display:table-header-group}tr{break-inside:avoid}.n{white-space:nowrap}.sign td{height:16mm}
@media print{body{padding:0;max-width:none}.table{overflow:visible}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}"""


def page(result,project,day=""):
    """Return the report as one HTML document without scripts or outside files."""
    tr = result["lang"]=="tr"
    say = lambda a,b: a if tr else b
    units = {"people":"kişi","min":"dk","l/min":"l/dk"} if tr else {}
    name = lambda k: KINDS[k][0 if tr else 1]
    left = {s:[x for x in result["findings"] if x["state"]==s] for s in STATES}

    def size(v,unit):
        if v is None:
            return "—"
        text = f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v,float) else str(v)
        return ((text.replace(".",",") if tr else text)+" "+units.get(unit,unit)).strip()

    def table(head,lines,kind=""):
        body = "".join("<tr>"+"".join(f"<td>{escape(str(c))}</td>" for c in line)+"</tr>" for line in lines)
        return f'<div class="table"><table class="{kind}"><thead><tr>'+"".join(f"<th>{escape(h)}</th>" for h in head)+f"</tr></thead><tbody>{body}</tbody></table></div>"

    def action(x):
        if x["state"]=="planned":
            return say("Öneri: ","Proposal: ")+", ".join(x["new"])
        if x["new"]:
            return say("Öneri yetmiyor: ","Proposal is not enough: ")+", ".join(x["new"])
        return say("Mevcut ögeyi düzeltin","Correct the existing item") if x["existing"] else say("Yeni çözüm gerekli","Needs a new solution")

    def listing(state,title,text,full=True):
        if not left[state]:
            return ""
        head = [say("No","No"),say("Kat","Floor"),say("Konu","Check"),say("Yer","Item"),say("Bulgu","Finding")]
        head += [say("Mevcut","Found"),say("Sınır / gerekli","Limit / needed"),say("Yapılacak","Action")] if full else []
        head += [say("Dayanak","Rule")]+([say("Sorumlu / tarih","Person / date")] if full else [])
        lines = []
        for x in left[state]:
            line = [x["no"],x["floor"],name(x["kind"]),x["subject"] or say("Genel","General"),x["text"]]
            if full:
                got = size(x["value"],x["unit"])
                if x["after"] is not None:
                    got += say(" (önerilerle "," (with proposals ")+size(x["after"],x["unit"])+")"
                line += [got,size(x["limit"],x["unit"]),action(x)]
            lines.append(line+[x["article"]]+([""] if full else []))
        return f'<h2 class="{state}">{escape(title)} ({len(lines)})</h2><p>{escape(text)}</p>'+table(head,lines)

    titles = dict(open=say("Açık eksikler","Open shortfalls"),planned=say("Öneriyle kapanan eksikler","Closed by proposals"),advice=say("Tavsiyeler","Advice"),
                  check=say("Elle kontrol","Manual checks"),unverified=say("Doğrulanmamış veri","Unverified data"))
    texts = dict(open=say("Önerilen ögeler uygulansa da açık kalır.","These remain even when the proposed items are installed."),
                 planned=say("Bugün eksiktir. Yalnızca önerilen ögelerin tamamı uygulanırsa kapanır.","These are shortfalls today. They close only when every proposed item is installed."),
                 advice=say("Mevcut bina için kural bunları zorunlu kılmıyor. Kararı mühendis verir.","The rules do not require these in an existing building. The engineer decides."),
                 check=say("Program bunlara karar veremez.","The program cannot decide these."),
                 unverified=say("Bu veriler doğrulanana kadar sonuç yoktur.","There is no result until the data is verified."))

    def cell(kind,floor):
        d = result["scope"][kind].get(floor)
        if not d:
            return "—"
        if d["state"]=="unverified":
            return say("Doğrulanmadı","Unverified")
        if d["state"]=="none":
            return say("Eksik bulunmadı","No shortfall found")
        parts = [(d["open"],say("açık","open")),(d["planned"],say("öneriyle kapanır","closed by proposal")),(d["advice"],say("tavsiye","advice")),(d["check"],say("elle kontrol","manual"))]
        return ", ".join(f"{n} {t}" for n,t in parts if n)

    html = [f'<h1>{escape(say("Uygunluk ve eksiklik raporu","Compliance and deficiency report"))}</h1><p>{escape(" • ".join(v for v in (project,", ".join(result["floors"]),day) if v))}</p>',
            f'<p class="note">{escape(say("Bu rapor yapay zeka tarafından üretilmiştir. Yetkili mühendis onayı olmadan kullanılmamalıdır. Ön kontroldür, uygunluk belgesi değildir.","This report was generated by AI. It should not be used without approval from an authorized engineer. It is a pre-check, not a certificate of compliance."))}</p>',
            '<div class="sum">'+"".join(f'<div class="{s}"><b>{len(left[s])}</b>{escape(titles[s])}</div>' for s in STATES)+"</div>"]
    html += [listing(s,titles[s],texts[s],s in ("open","planned","advice")) for s in STATES]
    html.append(f'<h2>{escape(say("Kapsam","Scope"))}</h2><p>{escape(say("“Eksik bulunmadı” yalnızca girilen verilerle yapılan kontroller için geçerlidir.","“No shortfall found” applies only to the checks made with the data entered."))}</p>')
    html.append(table([say("Analiz","Check")]+result["floors"],[[name(k)]+[cell(k,f) for f in result["floors"]] for k in KINDS if k in result["scope"]]))
    if result["missing"]:
        html.append(f'<p><b>{escape(say("Yapılmayan analizler","Checks not made"))}:</b> {escape(", ".join(name(k) for k in result["missing"]))}. {escape(say("Bu konularda sonuç yoktur.","There is no result for these."))}</p>')
    if result["rejected"]:
        html.append(f'<h2>{escape(say("Elenen adaylar","Rejected candidates"))}</h2>'+table([say("Kat","Floor"),say("Konu","Check"),say("Aday","Candidate"),say("Neden","Reason")],
                    [[x["floor"],name(x["kind"]),x["subject"],x["text"]] for x in result["rejected"]]))
    html.append(f'<h2>{escape(say("Kaynaklar","Sources"))}</h2>'+table([say("Kat","Floor"),say("Analiz","Check"),say("Çizim","Drawing"),say("Ölçü kaynağı","Source of dimensions"),say("Modelde yazılı kural","Rule in the model"),say("Yönetmelik","Regulation")],
                [[x["floor"],name(x["kind"]),x["drawing"],x["dimensions"],x["rule"],x["regulation"] or "—"] for x in result["sources"]]))
    html.append(f'<h2>{escape(say("Mühendis incelemesi","Engineer review"))}</h2>'+table([say("Ad soyad","Name"),say("Unvan / sicil no","Title / registration no"),say("Karar ve notlar","Decision and notes"),say("Tarih","Date"),say("İmza","Signature")],[[""]*5],"sign"))
    return (f'<!DOCTYPE html>\n<html lang="{result["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(project)}</title><style>{STYLE}</style></head><body>'+"".join(html)+"</body></html>\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("models",type=Path,nargs="+",help="one JSON file per sheet")
    p.add_argument("out",type=Path)
    p.add_argument("--project",default="",help="project name for the heading")
    p.add_argument("--date",type=date.fromisoformat,default=date.today(),help="report date, YYYY-MM-DD")
    args = p.parse_args()
    result = collect([json.loads(f.read_text(encoding="utf-8-sig")) for f in args.models])
    day = args.date.strftime("%d.%m.%Y") if result["lang"]=="tr" else args.date.isoformat()
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"report.json").write_text(json.dumps(dict(project=args.project,date=args.date.isoformat(),**result),ensure_ascii=False,indent=2),encoding="utf-8")
    (args.out/"report.html").write_text(page(result,args.project or ("Uygunluk ve eksiklik raporu" if result["lang"]=="tr" else "Compliance and deficiency report"),day),encoding="utf-8")


if __name__=="__main__":
    main()

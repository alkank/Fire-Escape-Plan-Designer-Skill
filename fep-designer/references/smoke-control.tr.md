# Duman tahliyesi ve basınçlandırma

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. Bu analiz tek katı kapsar. Duman tahliyesinin veya basınçlandırmanın nerede gerektiğini, hava debisinin yetip yetmediğini, fan ve açıklıkların aşağıdaki koşulları sağlayıp sağlamadığını denetler. Fan, kanal veya taze hava girişi tasarımı yapmaz.

1. Türkiye için regulation alanına 2007 veya 2026 yaz. Seçim için aşağıdaki bölüme bak.
2. Denetlenecek her mekânı spaces içinde type, outline_mm ve height_m ile çiz. Aynı kullanım birkaç kata yayılıyorsa total_area_m2 ver, çünkü sınırlar toplam alana uygulanır. Debi bu kattaki alana göre hesaplanır.
3. Merdivenleri ve asansör kuyularını shafts içine type ve paftadaki at_mm konumuyla gir.
4. Her fanı ve açıklığı systems içinde tanımla, kurulu olanları confirmed listesine, konumlarını nodes içine yaz. Yalnızca bilgisi doğrulanmış olanları credited listesine ekle. Diğerleri hesaba katılmaz.
5. İncelenmiş yeni sistemleri planlanan bilgileriyle eligible listesine ekle. Kendisi kusurlu olan rejected içinde listelenir.
6. Hepsini kontrol edince systems_verified ve sites_screened alanlarını etkinleştir. Planlanan fanda tasarım, kurulu fanda ölçüm değerini kullan. tested alanını yalnızca kabul testi veya periyodik test raporu varsa etkinleştir.

## Mekânlar ve kuyular

| spaces içindeki type | Ek alanlar |
|---|---|
| parking (kapalı otopark) | Araçlar asansörle alınıyorsa car_lift |
| boiler (kazan dairesi), basement_storage (bodrum deposu) | Un, tahıl, nişasta veya şeker varsa dust |
| shelter (sığınak), atrium, corridor (hol ve koridor), other (diğer) | Yok |
| hotel_corridor (otel iç koridoru) | Duman kontrolü yoksa ve duman kesicilerle bölünmüşse smoke_stops_basis |
| kitchen (mutfak), generator (jeneratör) | Ticari pişirme alanları, jeneratör veya dizel pompa için mekanik havalandırma gereken odalar |

Doğalgaz, LPG veya tehlikeli madde varsa gas için true yaz. needed_m3h ve needed_vent_m2 daha yüksek bir tasarım değeri ekler.

| shafts içindeki type | Ek alanlar |
|---|---|
| stair (merdiven) | height_m, hizmet edilen bodrum sayısı basements ve area_m2. Bodrum bölümü zeminde 120 dakika dayanıklı, duman sızdırmaz duvarla ayrılmış ve ayrı çıkışı varsa onu katma |
| lift (asansör) | area_m2, 2026 kuralları için bağladığı kat sayısı floors |
| fire_lift (acil durum asansörü) | Yok |

Yapı yüksekliği 30,50 ile 51,50 m arasındaki mevcut konutta only_stair da gerekir. true, korunmuş iç ana merdivenin tek kaçış merdiveni olduğunu belirtir.

## Sistemler

| type | Alanlar |
|---|---|
| exhaust (tahliye fanı) | serves içinde mekân ve m³/sa, independent (bağımsız), outside (dışarı atıyor), generator (jeneratörden beslenir), cable_min, activation, monitored (panelden izlenir), tested. Gaz varsa ex_proof. Mutfak ve jeneratörde outlet_gap_m. Mutfakta damper ve combustible_gap_cm |
| vent (doğal açıklık) | serves içinde mekân veya kuyu ve m² olarak net açıklık, outside, opening |
| pressure (basınçlandırma fanı) | serves içinde kuyu listesi, closed_pa, open_pa, door_force_n, velocity_ms, relief, manual_switch, intake_outside, intake_gap_m, intake_detector, injection_points, injection_span_m, injection_floors, generator, cable_min, activation, monitored, tested. Hol de basınçlandırılıyorsa lobby_pa |

- activation için automatic (yangın alarmıyla), remote (uzaktan elle) veya none yaz.
- opening için open (sürekli açık), automatic, manual, both (ikisi birden) veya fixed (açılmaz) yaz.
- Kusurlu sistem mekânı için sayılır, ama kusur giderilene kadar eksik olarak kalır. Yeni sistem onu gidermez.
- Program en iyi sonucu veren en az sayıda yeni sistemi önerir. Üst sınır max_new_systems değeridir, varsayılanı 3'tür.
- reviews içindeki design_size, yönetmelikte ölçü olmadığını ve hesabı mühendisin yapması gerektiğini belirtir.

## Türkiye değerleri

[2007 yönetmeliği](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) 1 Ocak 2028'e kadar yürürlüktedir. O tarihte yerini [2026 yönetmeliği](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) alır. İkisi de Aralık 2026'da kontrol edildi. O tarihten önce yapılan ruhsat başvuruları talep edilirse 2007 kurallarıyla sonuçlandırılır (2026, geçici m.4). Bu analizde mevcut binalara 2007 kuralları uygulanır (2026, m.141). Seçimi idareyle doğrula.

| Kural | 2007 | 2026 |
|---|---|---|
| Kapalı otoparkta mekanik tahliye | Toplam 2000 m² üzeri, saatte 10 hava değişimi (m.60, 88) | 1000 m² üzeri, her m² için 300 L/dak (m.60) |
| Kazan dairesinde mekanik tahliye | 2000 m² üzeri, saatte 10 hava değişimi (m.88) | Alan kuralı yok |
| Bodrum deposunda mekanik tahliye | Toplam 2000 m² üzeri, saatte 10 hava değişimi (m.88) | 2000 m² üzeri, her m² için 300 L/dak, tozlu maddede 500 (m.89) |
| Araç asansörlü otopark | Doğal veya mekanik (m.60) | Mekanik (m.60) |
| 100 m² üzeri sığınak, atrium | Doğal veya mekanik (m.59, 24) | Aynı |
| Hol ve koridorlar | Yapı yüksekliği 51,50 m üzeri (m.87) | Kaçış yolunda aynı (m.88) |
| Otel iç koridoru | Doğal, mekanik veya duman kesici (m.50) | Aynı |
| Merdiven basınçlandırma | Kova 30,50 m üzeri. Konutta yapı yüksekliği 51,50 m üzeri. 4'ten çok bodrum (m.89) | Merdiven evi 21,50 m, konutta 30,50 m üzeri. 4'ten çok bodrum (m.90) |
| Diğer kaçış merdivenleri | Açılabilir pencere veya sürekli açık tepe penceresi (m.89) | Merdiven alanının 0,025 katı, otomatik ve elle açılan açıklık (m.90) |
| Asansör kuyusu | Kuyu alanının 0,025 katı, en az 0,1 m² açıklık veya basınçlandırma (m.62) | 4 veya daha çok katı bağlıyorsa aynı |
| Acil durum asansörü kuyusu | Basınçlandırılır (m.63, 89) | Basınçlandırılır (m.63, 90) |
| Basınç | Kapılar kapalı 50 Pa, açık 15 Pa, kapı kuvveti en çok 110 N, açık kapıda 1 m/s (m.89) | EN 12101 serisi. Raporu standard_basis alanına yaz |
| Hava üfleme | 25 m'yi aşan merdivende birden çok nokta. İki nokta arası en az merdiven yüksekliğinin yarısı. Yapı yüksekliği 51,50 m üzerinde en çok 3 katta bir | 21,50 m'den itibaren aynı |
| Hava emişi | Dışarıdan, egzozlara 5 m uzak, dumanda fanı durduran dedektörlü | Aynı |
| Fan beslemesi | Jeneratör ve 60 dakika dayanıklı kablo (m.85) | 60 dakika dayanıklı kablo (m.84) |
| Mutfak egzozu | Bağımsız, çıkış hava girişine 5 m, yanıcıya 50 cm uzak, yangın dampersiz (m.88) | Aynı (m.89) |

- Mevcut binada merdiven 51,50 m'yi aşıyorsa veya 4'ten çok bodruma hizmet ediyorsa (m.155, 163), konutta ayrıca madde 158'e göre basınçlandırma gerekir. 30,50 m'yi aşan merdiven havalandırılır. Asansör kuyusunda açıklık kuralı aynıdır (m.160). Diğer mekânlardaki ve acil durum asansöründeki eksikler tavsiyedir, turuncu çizilir. Fan beslemesi ve izleme burada inceleme konusu olarak listelenir.
- Başka ülkelerde regulation yazma. Mekânlarda required için none, any veya mechanical, kuyularda none, vent veya pressure gir ve needed_m3h ya da needed_vent_m2 ekle. Basınçlandırma için rules içinde closed_pa, open_pa, door_force_n ve velocity_ms gerekir.
- Aynı merdiven kimliği merdiven modelinde de varsa basınçlandırma iki modelde aynı olmalıdır.
- Taze hava girişini, fanın sıcaklık sınıfını, kanal malzemesini ve güzergâhını, duman perdesi ve haznelerini, atriumdaki duman hareketini, toz ve gaz havalandırmasını, 30,50–51,50 m arası yeni konutta güvenlik holü ile basınçlandırma seçimini (2007, m.48) elle kontrol et. Kompartıman geçişlerini ve damperleri [kompartıman kılavuzuyla](compartments.tr.md) denetle.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| smokecontrol-existing | Mevcut ve gereken debisiyle mekânlar, kare işaretli kuyular, fanlar ve açıklıklar. Yeterliyse yeşil, değilse nedeniyle birlikte kırmızı |
| smokecontrol-proposed | Önerilen fan ve açıklıklar, yeni toplamlar, mavi |
| smokecontrol-gaps | Özet ve düzeltilecek sistemlerde halka |

Mekân yazısını taşımak için modelin ana düzeyinde label_mm kullan. existing-draft.svg yalnızca kabul edilen sistemleri içerir. Bilgiler doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı ayrıca gerekir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. Otoparkın bu kattaki gereği 64800 m³/sa, F1 fanının debisi 40000'dir. X fanı 32000 ekler. P1 basınçlandırma fanının yine de 40 Pa'dan 50 Pa'ya çıkarılması gerekir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"smokecontrol",
  "country":"TR",
  "lang":"tr",
  "floor":"B1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"m.60, 88, 89",
  "mode":"analysis",
  "review_label":[45,205],
  "scale_denominator":300,
  "regulation":"2007",
  "systems_verified":true,
  "sites_screened":true,
  "building":"new",
  "dwelling":false,
  "structure_height_m":40,
  "nodes":{"F1":[60,90],"P1":[250,80],"X":[200,150]},
  "confirmed":["F1","P1"],
  "credited":["F1","P1"],
  "eligible":["X"],
  "spaces":{
    "OT":{"type":"parking","outline_mm":[[40,70],[240,70],[240,190],[40,190]],"height_m":3,"total_area_m2":2400}},
  "shafts":{
    "M1":{"type":"stair","at_mm":[295,80],"height_m":36,"basements":0,"area_m2":18}},
  "systems":{
    "F1":{"type":"exhaust","serves":{"OT":40000},"independent":true,"outside":true,"generator":true,"cable_min":60,"activation":"automatic","monitored":true,"tested":true},
    "P1":{"type":"pressure","serves":["M1"],"closed_pa":40,"open_pa":15,"door_force_n":110,"velocity_ms":1,"relief":true,"intake_outside":true,"intake_gap_m":5,"intake_detector":true,"manual_switch":true,"injection_points":2,"injection_span_m":20,"generator":true,"cable_min":60,"activation":"automatic","monitored":true,"tested":true},
    "X":{"type":"exhaust","serves":{"OT":32000},"independent":true,"outside":true,"generator":true,"cable_min":60,"activation":"automatic","monitored":true,"tested":true}}
}]
```

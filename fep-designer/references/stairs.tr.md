# Kaçış merdiveni kapasitesi

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. Bu analiz binanın bütün merdivenlerini hesaplar ve sonucu tek kat paftasında gösterir. Merdiven sayısını, kapasiteyi, sürekliliği, basamak ve sahanlık ölçülerini ve dışarı çıkışı denetler. Önce her katın yükünü [genişlik kılavuzuyla](width.tr.md) hesapla.

1. Bütün katları floors içinde yukarıdan aşağıya sırala, bodrumlar en sonda olsun. Binadan çıkılan discharge_floor dışındaki her kata persons yaz. Bütün yükleri kontrol edince floors_verified alanını etkinleştir.
2. Çizilen paftanın katını floor alanına yaz. Bu kata ulaşan merdivenleri confirmed, credited ve eligible listelerine, konumlarını nodes içine gir. Bu kata ulaşmayan kullanılabilir merdivenleri elsewhere listesine yaz. Hesaba katılırlar ama çizilmezler.
3. Her merdiveni stairs içinde saha ölçüleriyle tanımla. serves merdiveni kullanan katlardır, çıkış katı yazılmaz. width_cm en dar temiz genişliktir. Kat kat değişiyorsa her kat için o kattan çıkışa doğru giden kolun genişliğini ver.
4. type alanına straight (düz kollu), winder (dengelenmiş), spiral (dairesel) veya ramp (rampa) yaz. place alanına internal (iç) veya external (dış) yaz. clear alanını yalnızca merdiven boş ve kullanılabilir durumdaysa etkinleştir.
5. İncelenmiş yeni merdivenleri planlanan bilgileriyle eligible listesine ekle. Kendisi kusurlu olan aday rejected içinde listelenir ve önerilmez.

## Merdiven bilgileri

| Alan | Anlamı |
|---|---|
| height_m | Merdiven kovasının yüksekliği. Bodrum bölümü zeminde 120 dakika dayanıklı, duman sızdırmaz duvarla ayrılmış ve ayrı çıkışı varsa onu katma |
| riser_mm, tread_mm, headroom_cm | En büyük basamak yüksekliği, en küçük basamak genişliği, en küçük baş kurtarma yüksekliği. Dairesel merdivende basamağı merkezden 50 cm uzakta ölç |
| narrow_tread_mm | Yalnızca dengelenmiş merdivende. Basamağın dar ucundaki genişlik |
| landing_cm, landing_rise_cm | En küçük sahanlık ölçüsü, sahanlıklar arasındaki en büyük kot farkı |
| steps_min, steps_max | Sahanlıklar arasındaki en az ve en çok basamak sayısı |
| slope_percent | Yalnızca rampada. Basamak bilgilerinin yerine geçer |
| noncombustible | Yalnızca dairesel merdivende. Yanmaz malzeme |
| wall_min, door_min, smoke_tight, ventilation | Yalnızca iç merdivende. Yangın dayanımı dakika olarak yazılır. ventilation için none, natural, mechanical veya pressurised yaz |
| opening_m | Yalnızca dış merdivende. Daha az korunumlu en yakın kapı veya pencereye uzaklık |
| basement_separated, basement_lobby | Hem üst katlara hem bodruma hizmet eden merdivenlerde |
| discharge | type için direct (doğrudan dışarı) veya lobby (hol üzerinden) yaz, door_width_cm ekle. lobby için distance_m ve visible da gerekir |

## Kontroller

- Katların yükü birbirine eklenmez. En kalabalık kat, kendisiyle çıkış arasındaki bütün kolların gereğini belirler. Üst katlar ve bodrumlar ayrı hesaplanır.
- Merdivenin bir kattaki kapasitesi, o kattan çıkışa kadarki en dar koldan hesaplanır.
- Çıkışa varmadan kat atlayan merdiven hesaba katılmaz.
- Yeni binada iki merdiven gerekiyorsa her biri yükün en az yarısını karşılamalıdır (m.33/4).
- Yeni merdiven, mevcut merdivenin kusurunu gidermez. needed_cm, worst_floor katındaki hedef genişliği verir.
- Program en iyi sonucu veren en az sayıda aday merdiveni önerir. Üst sınır max_new_stairs değeridir, varsayılanı 3'tür.
- reviews alanı hata değil, mühendisin karar vereceği konudur. converging üst katlardan ve bodrumdan gelenlerin aynı çıkışta buluştuğunu, enclosure korunumun ayrıca değerlendirilmesi gerektiğini belirtir. door_rating, madde 38 ile 47'nin farklı süre verdiği 60 dakikalık kapıyı işaretler. Hizmet edilen kat sayısına çıkış katı da katılır. geometry yalnızca kapasite, sayı ve en az genişliğin denetlendiğini gösterir.

## Türkiye değerleri

[Yangın yönetmeliğinden](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) alındı ve Aralık 2026'da konsolide metinle karşılaştırıldı. Kullanmadan önce güncel metni ve proje tarihini doğrula. Genişlikler, birimden geçen kişi sayısı ve çıkış sayısı [genişlik kılavuzundaki](width.tr.md) gibidir.

| Kural | building new | building existing |
|---|---|---|
| Basamak yüksekliği ve genişliği | 175 ve 250 mm (m.41) | 180 ve 200 mm (m.152) |
| Baş kurtarma | 210 cm, dairesel 250 (m.41, 43) | 210 cm (m.152) |
| Sahanlık | En az merdiven genişliği kadar. Arada 4–17 basamak ve en çok 300 cm (m.41) | En az merdiven genişliği kadar (m.152) |
| Dengelenmiş merdiven | Bina yüksekliği 15,50 m'yi veya bir kat 100 kişiyi aşarsa olmaz. Dar uç 125 mm, konutta 100 (m.41) | Sağlık yapıları ve ilköğretimde olmaz (m.148) |
| Dairesel merdiven | Yanmaz, 100 cm, kat başına en çok 25 kişi, en çok 9,50 m (m.43) | Yanmaz, en çok 100 kişi ve 30,50 m, konutta 51,50. Sağlık yapıları, ilköğretim ve 50 kişiyi aşan eğlence yerlerinde olmaz (m.154) |
| Dış merdiven | En çok 21,50 m, 3 m içinde açıklık yok (m.42) | En çok 30,50 m, konutta 51,50. 1,8 m içinde açıklık yok (m.153) |
| Rampa | En çok %10 (m.44) | Aynı değer kullanılır |
| Korunum | 120 dakika duvar, 90 dakika duman sızdırmaz kapı (m.38). Bodruma inmeyen ve 4 kattan az kata hizmet eden merdivende 60 dakikalık kapı kabul edilir (m.47/3), ama inceleme konusu olarak listelenir | Kapı 60 dakika, yapı yüksekliği 30,50 m ve üzerinde 90 (m.157). Korunum eksikliği inceleme konusu olarak listelenir |
| Havalandırma | Korunumlu merdiven havalandırılır veya basınçlandırılır (m.45) | 30,50 m'nin üzerinde (m.155) |
| Basınçlandırma | Kova 30,50 m'yi, konutta yapı yüksekliği 51,50 m'yi aşarsa veya 4'ten çok bodrum varsa (m.89) | 51,50 m'nin üzerinde veya 4'ten çok bodrumda (m.155) |
| Bodrum | Zeminde ayrılır. 4'ten çok kata hizmette güvenlik holü (m.46) | Zeminde ayrılır (m.156) |
| Dışarı çıkış | Merdivenlerin sayı ve kapasitece yarısı doğrudan dışarı. Diğerleri en çok 10 m, yağmurlamada 15 m ve çıkış görünür (m.41) | Madde 151'i sahada kontrol et |

- Kattaki single_exit_basis alanını yalnızca istisnanın bütün koşullarını doğruladıktan sonra doldur.
- Yeni binada korunumsuz iç merdivene izin veren bir istisna varsa dayanağını enclosure_basis alanına yaz.
- Mevcut anaokulu ve ilköğretim okulunda young_pupils, mevcut eğlence yerinde entertainment için true yaz.
- Başka ülkelerde rules alanını genişlik kılavuzundaki gibi doldur. Bu tablodaki ölçü kontrolleri uygulanmaz, yerel kuralları ayrıca kontrol et.
- Merdivenler arası uzaklığı, yan yana merdivenleri, madde 34'teki güvenlik hollerini, sahanlığı daraltan kapıları, merdivene açılan şaftları ve zemine inmeyen dış merdivenleri elle kontrol et.

### 2026 yönetmeliği

[Yeni metne](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) tabi yeni projede regulation için 2026 yaz. Seçim için [ekipman kılavuzuna](ekipman.md) bak. Listede olmayan kurallarda yukarıdaki yeni bina değeri geçerlidir.

| Kural | 2026 |
|---|---|
| Dengelenmiş merdiven | Bina yüksekliğine değil merdiven kovasına bakılır, en çok 15,50 m (m.41/5) |
| Dairesel merdiven | Aynı sınırlar. Yataklı sağlık yapısında, okul öncesinde ve ilköğretimde olmaz (m.43) |
| Dış merdiven | Merdivenin kendi yüksekliği en çok 21,50 m (m.42/3) |
| Rampa | En çok %8. Sahanlık en az rampa genişliğinde ve 150 cm uzunluğunda (m.44) |
| Merdiven kapısı | Bina yüksekliği 15,50 m'yi aşarsa veya merdiven bodruma ve 4'ten çok kata hizmet ederse 90 dakika. Diğerlerinde 60 kabul edilir (m.47/3), madde 38 90 istediği için inceleme konusu olarak listelenir |
| Basınçlandırma | Kova 21,50 m'yi, konutta 30,50 m'yi aşarsa veya 4'ten çok bodrum varsa (m.90) |
| Yangın güvenlik holü | Kova 30,50 m'yi aşarsa (m.34/3). Konutta yapı yüksekliği 30,50 m'den itibaren en az bir merdivende, 51,50 m'den itibaren hepsinde (m.48/4) |
| Dışarı çıkış | Merdivenlerin yarısı doğrudan dışarı. Sağlanamıyorsa diğer bütün merdivenlerde korunumlu koridor gerekir (m.41/3) |
| Dış kapı | 90 cm (m.47/1) |
| Tek merdiven | Yapı yüksekliği 21,50 m'den az konut (m.48/4). 12,50 m'den alçak ve 12'den az yatak odalı otel (m.50/1). 21,50 m'den alçak ve katta 50'den az kişili dükkân, büro, ayakta tedavi merkezi, sanayi ve depo (m.52) |

- İç merdivenlerde lobby gerekir, her katta güvenlik holünden giriliyorsa true yaz. noncombustible kullanılmaz. Rampada landing_width_cm gerekir, landing_cm sahanlığın uzunluğudur.
- discharge için protected türü de kullanılabilir. Merdivenle aynı korunuma sahip koridor veya hol demektir, yalnızca door_width_cm ister.
- Dairesel merdivenli eğitim yapısında young_pupils gerekir.
- Tablodaki yükseklik ve kişi sınırının üzerinde single_exit_basis reddedilir. Diğer koşulları elle kontrol et. Yapı yüksekliği 21,50–30,50 m arasındaki konutta iki merdivenden biri korunumsuz olabilir. Onun için enclosure_basis yaz.
- Holün 3–6 m² alanını ve 1,8 m derinliğini, en çok 4 katta bir geri giriş kapısını (m.47/4), makas merdiveni (m.41/12), aynı koridordaki iki merdivenin aralığını (m.39/5) elle kontrol et. Bekleme noktalarını [engelli erişimi kılavuzuyla](access.tr.md) denetle.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| stairs-existing | Mevcut merdivenler ve bu kattaki kapasiteleri. Yeterliyse yeşil, değilse nedeniyle birlikte kırmızı |
| stairs-proposed | Önerilen merdivenler, mavi |
| stairs-gaps | Bu katın ve yetersiz kalan her katın yükü, kapasitesi ve merdiven sayısı. Düzeltilecek merdivenlerde kırmızı halka |

existing-draft.svg yalnızca kabul edilen merdivenleri içerir. Genişlik modeli aynı katı kapsıyorsa hesapladığı yük buradaki persons değeriyle aynı olmalıdır. Özetler üst üste binmesin diye her modele ayrı review_label ver. Bilgiler doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı ayrıca gerekir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. Üçüncü katta 240 kişi vardır ve alttaki iki katın gereğini de bu kat belirler. B 80 cm genişliğindedir, 100 cm'ye çıkarılmalıdır. C yük dağılımını düzeltir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"stairs",
  "country":"TR",
  "lang":"tr",
  "floor":"2",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5",
  "mode":"analysis",
  "review_label":[45,150],
  "floors_verified":true,
  "sites_screened":true,
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "building_height_m":12,
  "structure_height_m":15,
  "floors":[{"id":"3","persons":240},{"id":"2","persons":80},{"id":"1","persons":100},{"id":"0"}],
  "discharge_floor":"0",
  "nodes":{"A":[40,100],"B":[240,100],"C":[200,190]},
  "confirmed":["A","B"],
  "credited":["A","B"],
  "eligible":["C"],
  "stairs":{
    "A":{"type":"straight","place":"internal","basis":"test","clear":true,"serves":["3","2","1"],"width_cm":120,"height_m":10,"riser_mm":170,"tread_mm":280,"headroom_cm":220,"landing_cm":200,"steps_min":8,"steps_max":12,"landing_rise_cm":200,"wall_min":120,"door_min":90,"smoke_tight":true,"ventilation":"natural","discharge":{"type":"direct","door_width_cm":100}},
    "B":{"type":"straight","place":"internal","basis":"test","clear":true,"serves":["3","2","1"],"width_cm":80,"height_m":10,"riser_mm":170,"tread_mm":280,"headroom_cm":220,"landing_cm":200,"steps_min":8,"steps_max":12,"landing_rise_cm":200,"wall_min":120,"door_min":90,"smoke_tight":true,"ventilation":"natural","discharge":{"type":"direct","door_width_cm":100}},
    "C":{"type":"straight","place":"internal","basis":"test","clear":true,"serves":["3","2","1"],"width_cm":120,"height_m":10,"riser_mm":170,"tread_mm":280,"headroom_cm":220,"landing_cm":200,"steps_min":8,"steps_max":12,"landing_rise_cm":200,"wall_min":120,"door_min":90,"smoke_tight":true,"ventilation":"natural","discharge":{"type":"direct","door_width_cm":100}}}
}]
```

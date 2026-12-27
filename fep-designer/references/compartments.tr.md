# Yangın kompartımanları ve yangın kapıları

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. Bu analiz tek katı kapsar. Kompartıman alanlarını, her kompartımanın tamamen çevrili olup olmadığını, duvar ve döşeme dayanımlarını, yangın kapılarını ve diğer açıklıkları denetler.

1. Her kompartımanı compartments içinde pafta milimetresiyle outline_mm çokgeni olarak çiz. Program alanı scale_denominator ile hesaplar. Komşu sınırlar aynı duvar çizgisini paylaşmalı ve üst üste binmemelidir. Merdiven, şaft ve teknik odaları role vererek ayrı kompartıman olarak ekle.
2. Çevreleyen her duvarı barriers içine ayırdığı iki taraf, çizgisi, rating_min ve continuous ile gir. Dış duvar için outside, başka binayla ortak duvar için neighbour yaz. Dış duvarda yalnızca between ve line_mm gerekir. continuous alanını yalnızca dayanım döşemeden döşemeye ve bütün birleşimlerde sürüyorsa etkinleştir.
3. Dayanımlı duvarlardaki her açıklığı openings ve confirmed içine, konumunu duvar çizgisi üzerinde nodes içine yaz. Kapı, cam, şaft kapağı, boru geçişi ve kanalları dahil et. Yalnızca belgesi veya etiketi doğrulanmış olanları credited listesine ekle. Diğerleri duvarda boşluk sayılır.
4. Her mekânın altındaki ve üstündeki döşeme dayanımını slab_min içinde ver. Zemine oturan döşeme, çatı veya açık bağlantı için null yaz. Kompartıman başka katlara açıksa other_floors_m2 ve floors ekle.
5. İncelenmiş yeni duvarları dividers içinde tanımla ve eligible listesine ekle. Her biri tek kapılı düz bir duvardır. Duvardan duvara uzanmalıdır, başka bir yeni duvarda da bitebilir. Kendisi kusurlu olan rejected içinde listelenir.
6. Bunların hepsini sahada kontrol edince barriers_verified ve sites_screened alanlarını etkinleştir.

## Kompartıman ve duvar bilgileri

| Alan | Değerler |
|---|---|
| use | Aşağıdaki tablolardan bir anahtar. Özel odalarda da gerekir |
| role | space (varsayılan mekân), stair (merdiven), lobby (güvenlik holü), shaft (şaft), lift (asansör), fire_lift (acil durum asansörü), boiler (kazan dairesi), kitchen (mutfak), transformer (trafo), generator (jeneratör), fuel (yakıt deposu), electrical (elektrik odası) |
| floors_served, serves_basement | Yalnızca merdiven ve hollerde. Çıkış katını da say |
| function | Yalnızca kompartıman içindeki duvarlarda. smoke_stop (duman kesici) veya bedroom_corridor (yatak odası koridoru). between içine aynı kompartımanı iki kez yaz |
| loadbearing | false, 30,50 m üzerinde 120 yerine 90 dakikaya izin verir |
| needed_min | Başka bir kuraldan gelen daha yüksek gerek |

| Açıklık türü | barrier ve rating_min dışındaki alanlar |
|---|---|
| door (kapı) | self_closing, smoke_tight, held_open için no, alarm (yangın alarmıyla kapanan) veya blocked (açık bırakılmış) |
| hatch (kapak) | smoke_tight |
| glazing (cam), lift_door (asansör kapısı), penetration (geçiş) | Yok |
| duct (kanal) | rating_min damperin dayanımıdır, damper yoksa 0. Mutfak egzozu gibi damper konulamayan yerde no_damper_basis yaz |

## Kontroller

- Sınırı aşan alan area olarak bildirilir. Duvar, kapı veya geçiş yetersizse iki taraftaki mekânlar tek alan sayılır. area_open bu birleşik alanın sınırı aştığını gösterir.
- Duvarı olmayan sınır parçası open_boundary olarak bildirilir ve kalın kesikli çizgiyle çizilir.
- Program en iyi sonucu veren en az sayıda yeni duvarı önerir. Üst sınır max_new_walls değeridir, varsayılanı 3'tür. Yeni duvar mevcut duvarın veya kapının kusurunu gidermez.
- Önerilen her duvarı mesafe ve genişlik modelleriyle yeniden kontrol et. Güzergâhı uzatabilir veya çıkmaz koridor oluşturabilir.

## Türkiye değerleri

[Yangın yönetmeliğinden](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) alındı ve Aralık 2026'da konsolide metinle karşılaştırıldı. Kullanmadan önce güncel metni ve proje tarihini doğrula.

Duvar ve döşeme dayanımı, dakika, Ek-3/C. Tanım gereği kompartımanın her yanı en az 60 dakika dayanmalıdır.

| use | Yağmurlama | 10 m'den derin bodrum | Diğer bodrum | 5 m'den alçak | 21,50 m'ye kadar | 30,50 m'ye kadar | Üzeri |
|---|---|---|---|---|---|---|---|
| `hotel`, `dormitory`, `dining`, `assembly` | yok | 90 | 60 | 60 | 60 | 90 | izin yok |
| `hotel`, `dormitory`, `dining`, `assembly` | var | 60 | 60 | 30 | 60 | 60 | 120 |
| `health`, `education` | yok | 90 | 60 | 60 | 60 | 90 | izin yok |
| `health`, `education` | var | 90 | 60 | 30 | 60 | 90 | 120 |
| `office` | yok | 90 | 60 | 30 | 60 | 90 | izin yok |
| `office` | var | 60 | 60 | 30 | 30 | 60 | 120 |
| `retail` | yok | 90 | 60 | 60 | 60 | 90 | izin yok |
| `retail` | var | 60 | 60 | 30 | 30 | 60 | 120 |
| `industrial`, `storage` | yok | 120 | 90 | 60 | 90 | 120 | izin yok |
| `industrial`, `storage` | var | 90 | 60 | 30 | 60 | 90 | 120 |
| `apartment`, `parking` | hepsi | 90 | 60 | 30 | 60 | 90 | 120 |

En büyük kompartıman alanı, m², Ek-4

| use | Sınır | fire_control_basis ile |
|---|---|---|
| `hotel` | 4000 | 8000 |
| `dormitory` | 4000 | 8000 |
| `health` | 1500 | 3000 |
| `education` | 6000 | sınırsız |
| `office` | 8000 | 16000 |
| `retail` | 2000 | sınırsız |
| `dining` | 4000 | sınırsız |
| `assembly` | 6000 | sınırsız |
| `apartment` | sınırsız | sınırsız |
| `parking` | sınırsız | sınırsız |
| `industrial`, hazard `ordinary_1_2` | 15000 (tek katlıda sınırsız) | sınırsız |
| `industrial`, hazard `ordinary_3_up` | 6000 | sınırsız |
| `storage`, hazard `ordinary_1_2` | 5000 (tek katlıda sınırsız) | sınırsız |
| `storage`, hazard `ordinary_3_up` | 1000 | sınırsız |

- fire_control_basis otomatik algılama, yağmurlama ve duman tahliyesi gibi uygun sistemleri açıklar. Yalnızca kurulu ve çalışır durumdaysa yaz.
- Sebze, meyve ve balık halleri, et borsaları ve metal yedek parça yerleri ticaret sınırının dışındadır. İdareye sor.

| Konu | Gerek |
|---|---|
| Kazan dairesi, mutfak, trafo, jeneratör, yakıt deposu | 120 dakika (m.54–57, 65, 66). Kazan dairesi kapısı 90 |
| Merdiven, güvenlik holü, tesisat şaftı, acil durum asansörü | 120 dakika. Merdiven, hol ve acil durum asansörü arasında 60 (Ek-3/B) |
| Diğer asansör kuyuları | 60 dakika (m.62) |
| Başka binayla ortak duvar | 90 dakika (m.25) |
| Dayanımlı duvardaki kapı veya cam | Duvarın gereken süresinin yarısı. Kapı kendiliğinden kapanır ve duman sızdırmaz (m.25) |
| Merdiven ve güvenlik holü kapısı | 90 dakika, bodruma inmeyen ve 4 kattan az kata hizmet edende 60 (m.47/3). Madde 38/3 90 istediğinden 60 dakikalık kapı door_rating olarak listelenir |
| Yüksek binada şaft kapısı veya kapağı | 90 dakika, duman sızdırmaz (m.25) |
| Asansör kat kapısı | 30 dakika, yapı yüksekliği 51,50 m üzerinde 60 (Ek-3/B) |
| Boru geçişi, kanal damperi | Duvarın tam süresi. Program her kompartıman duvarında damper arar, madde 87 ise 120 dakikalık duvarları ve ortak hava santralini sayar |
| Duman kesici | Duvar ve kapı 60 dakika (m.50) |
| Otelde yatak odası koridoru | Duvar 60 dakika, kendiliğinden kapanan kapı 30 (m.50) |
| Bodrum ile zemin arasındaki döşeme | 90 dakika. top_basement veya over_basement yaz |
| 21,50 m, konutta 30,50 m üzerindeki katlar | Bir kompartımanda en çok 3 kat (m.24). floor_level_m gir |
| Hastane ve bakımevinde 300 m²'yi aşan yatılan kat | En az 2 kompartıman veya korunumlu yatay tahliye alanı (m.49). sleeping_floor yaz. Tahliye alanı varsa refuge_basis ile açıkla |

- Yönetmelikte mevcut binalar için kompartıman hükmü yoktur, açık konularda ruhsat idaresinin görüşü esas alınır (m.144). building existing ise eksikler tavsiyedir ve turuncu çizilir. Yalnızca merdiven kapısının dayanımı ve duman sızdırmazlığı bağlayıcıdır (m.157). Bina madde 138'de sayılan bir kullanıma dönüştürüldüyse new yaz.
- Başka ülkelerde rules içine wall_min, door_min, slab_min ve max_area_m2 gir, sınır yoksa null yaz. Özel odalara ayrıca needed_min ver.
- İki katın pencereleri arasındaki 100 cm dayanımlı bölümü, giydirme cephe birleşimlerini, atriumları, taşıyıcı sistem dayanımını, çatıları, duman kesici aralıklarını, koridor havalandırmasını, hastane kompartımanlarının büyüklük dengesini, patlayıcı ve LPG odalarını ve kapıların takım olarak belgelenmesini elle kontrol et.

### 2026 yönetmeliği

[Yeni metne](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) tabi yeni projede regulation için 2026 yaz. Seçim için [ekipman kılavuzuna](ekipman.md) bak. Ek-3/C süreleri ve Ek-4 alanları yukarıdakiyle aynıdır. Yalnızca ayakta tedavi merkezi için `outpatient` eklendi. Süreleri `health` ile aynı, alanı 2000 m², fire_control_basis ile 4000 m²'dir. Müze ve eğlence yerlerinde `dining` alan sınırı olan 4000 m² geçerlidir. Listede olmayan kurallar değişmez.

| Konu | 2026 |
|---|---|
| Kapı veya kapak | 90 ve 120 dakikalık duvarda 30 dakika daha az, diğerlerinde duvarın tam süresi (Ek-3 notu) |
| Cam | Duvarın tam süresi. Yönetmelik indirim belirtmez |
| Başka binayla ortak duvardaki açıklık | Duvarın tam süresi (m.25/2) |
| Merdiven ve güvenlik holü kapısı | Bina yüksekliği 15,50 m'yi aşarsa veya merdiven bodruma ve 4'ten çok kata hizmet ederse 90 dakika. Diğerlerinde 60 (m.47/3), madde 34 ve 38 90 istediği için door_rating olarak listelenir |
| Tesisat şaftı duvarı ve kapağı | Yapı yüksekliği 12,50 m'ye kadar 30 ve 30 dakika, 21,50 m'den az ise 60 ve 60, 21,50 m'den itibaren 120 ve 90 (Ek-3/B) |
| Asansör kat kapısı | Yapı yüksekliği 12,50 m'ye kadar yok, 21,50 m'den az ise 30, 21,50 m'den itibaren 60 (Ek-3/B) |
| Bodrumda holü veya korunumlu koridoru olmayan, bodruma inen asansör | Kuyu 120, kapılar 90 (m.62/5) |

- Her asansörde serves_basement, değeri true ise basement_lobby yaz.
- Genel sığınakları (4000 m²), açık otoparkları (15 dakika, 30,50 m üzerinde 60), tabloda 30 dakika görünen yerlerde binaları ayıran 60 dakikalık duvarları ve atriumları (m.24/4) elle kontrol et. Otopark, ana elektrik odası, trafo ve jeneratör odaları ayrı kompartıman olmalıdır (m.24/2).

## Çizim katmanları

| Katman | İçerik |
|---|---|
| compartment-existing | Duvarlar, alanlar ve açıklıklar. Yeterliyse yeşil, değilse nedeniyle birlikte kırmızı, dış duvarlar gri |
| compartment-proposed | Önerilen duvar ve kapılar, gereken süreleri ve yeni alanlar, mavi |
| compartment-gaps | Özet, açık sınırlar ve düzeltilecek açıklıklarda halka |

Alan yazısını taşımak için label_mm kullan. existing-draft.svg yalnızca kabul edilen açıklıkları içerir, duvar ve süre göstermez. Bilgiler doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı ayrıca gerekir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. K1 6000 m², otel sınırı 4000 m²'dir. X duvarı onu 3000 m²'lik iki parçaya böler. D1 merdiven kapısının yine de 90 dakikalık kapıyla değiştirilmesi gerekir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"compartment",
  "country":"TR",
  "lang":"tr",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-3, Ek-4",
  "mode":"analysis",
  "review_label":[45,205],
  "scale_denominator":500,
  "barriers_verified":true,
  "sites_screened":true,
  "building":"new",
  "sprinklered":false,
  "building_height_m":20,
  "structure_height_m":24,
  "storey":"upper",
  "over_basement":false,
  "nodes":{"D1":[240,80],"X":[140,130]},
  "confirmed":["D1"],
  "credited":["D1"],
  "eligible":["X"],
  "compartments":{
    "K1":{"use":"hotel","outline_mm":[[40,70],[240,70],[240,190],[40,190]],"slab_min":[90,90]},
    "S1":{"use":"hotel","role":"stair","outline_mm":[[240,70],[260,70],[260,90],[240,90]],"floors_served":5,"serves_basement":false}},
  "barriers":{
    "W1":{"between":["K1","S1"],"line_mm":[[240,70],[240,90]],"rating_min":120,"continuous":true},
    "O1":{"between":["K1","outside"],"line_mm":[[240,90],[240,190],[40,190],[40,70],[240,70]]},
    "O2":{"between":["S1","outside"],"line_mm":[[240,70],[260,70],[260,90],[240,90]]}},
  "openings":{"D1":{"barrier":"W1","type":"door","rating_min":60,"self_closing":true,"smoke_tight":true,"held_open":"no"}},
  "dividers":{
    "X":{"splits":"K1","line_mm":[[140,70],[140,190]],"rating_min":60,"continuous":true,"door":{"type":"door","rating_min":60,"self_closing":true,"smoke_tight":true,"held_open":"no"}}}
}]
```

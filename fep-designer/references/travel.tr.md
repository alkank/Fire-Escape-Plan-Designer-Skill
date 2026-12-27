# Kaçış mesafesi ve çıkmaz koridor analizi

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. Her modelde tek kat incele. Bu analiz yalnızca mesafe ve yönü denetler. Çıkış sayısı, genişlik, kapasite, merdiven ve kompartımanları ayrıca kontrol et.

1. Yürüme ağını ölçülü plan üzerinde çıkar. Her dönüş, kapı, kavşak ve kola ayrı düğüm ver. Bağlantıları insanların gerçekten yürüyebildiği yol boyunca metre olarak ölç. Sabit eşyaların çevresinden dolaş. Duvardan, kilitli kapıdan veya başkalarının kullandığı odadan geçme. scale_denominator değerini gir. Program çizimdeki uzaklıktan kısa bağlantıları reddeder. network_verified alanını ancak ağın eksiksizliğini kontrol ettikten sonra etkinleştir.
2. Belgelenmiş veya sahada doğrulanmış çıkışları confirmed listesine yaz. credited listesine yalnızca korunumlu merdivene, yatay tahliye alanına veya güvenli açık alana ulaşan, önü açık ve açılabilir çıkışları al. Her çıkışa kapı konumunda ayrı bir uç düğüm ver. Sıradan kapıyı veya asansörü çıkış sayma. Madde 31/7 kapsamında kabul edilen korunumsuz merdiven veya rampada bağlantıya korunmuş noktaya ya da dışarıya kadar kalan yolu ekle.
3. Aynı merdivene, hole veya dış kapıya bağlanan çıkışlara exits içinde aynı group değerini ver. Bunlar tek yön sayılır.
4. Her mekânın en uzak noktasını origins alanına ekle. Türkiye için nokta duvarlardan 40 cm önde alınır. Ağın bütün uçları listede bulunmalıdır. start door ve oda içi uzaklığı inner_m yalnızca mesafenin kapıdan ölçüldüğü durumlarda kullanılır. Türkiye için bunlar apartman daireleri (m.48), otel odaları (m.50) ve mevcut binalarda bölünmüş katlardır (m.147/3).
5. Bütün koridor bağlantılarını corridors listesine yaz. Çıkmaz koridor, kapalı uçtan iki yöne kaçılabilen ilk noktaya veya tek çıkışa kadar ölçülür.
6. Cephe, merdiven, taşıyıcı sistem, tahliye ve çıkışlar arası uzaklığı inceledikten sonra uygulanabilir yeni çıkış konumlarını eligible listesine ekle. Aday yoksa search_areas ek çıkışın işe yarayacağı ağ noktalarını listeler. Bunlar arama ipucudur, çıkış önerisi değildir.

## Sonuç nasıl bulunur

- Tek yönlü kaçış mesafesi bir çıkışta veya iki bağımsız yönün başladığı ilk noktada biter (m.4). Aynı noktada yeniden birleşen veya aynı çıkış grubuna giden iki yön bağımsız sayılmaz.
- İki yön varsa en yakın çıkış iki yön sınırıyla, baştaki tek yönlü bölüm tek yön sınırıyla karşılaştırılır. Tek yön varsa yolun tamamına tek yön sınırı uygulanır.
- Çıkmaz koridorun ayrı bir sınırı vardır.
- Program bütün aşımları gideren en az sayıda aday çıkışı arar. Üst sınır max_new_exits değeridir, varsayılanı 3'tür. Tam çözüm yoksa en iyi iyileşmeyi korur ve NETWORK_SCREEN_ISSUES_REMAIN bildirir.

## Türkiye sınırları

[Ek-5/B](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) değerleri, metre olarak, yağmurlama yok / var. Değerler Aralık 2026'da konsolide metinle karşılaştırıldı. Kullanmadan önce güncel metni ve proje tarihini doğrula.

| occupancy | Kullanım | Tek yön | İki yön | Çıkmaz koridor |
|---|---|---|---|---|
| `high_hazard` | Yüksek tehlikeli yerler | 10 / 20 | 20 / 35 | 10 / 20 |
| `industrial` | Endüstri amaçlı yapılar | 15 / 25 | 30 / 60 | 15 / 20 |
| `dormitory` | Yurtlar, yatakhaneler | 15 / 30 | 45 / 75 | 15 / 20 |
| `retail` | Mağaza, dükkân, market | 15 / 25 | 45 / 60 | 15 / 20 |
| `office` | Büro binaları | 15 / 30 | 45 / 75 | 15 / 20 |
| `parking_storage` | Otopark ve depolar | 15 / 25 | 45 / 60 | 15 / 20 |
| `education` | Okul ve eğitim yapıları | 15 / 30 | 45 / 75 | 15 / 20 |
| `assembly` | Toplanma amaçlı binalar | 15 / 25 | 45 / 60 | 15 / 20 |
| `health` | Hastane, huzurevi | 15 / 25 | 30 / 45 | 15 / 20 |
| `hotel` | Otel, pansiyon | 15 / 20 | 30 / 45 | 15 / 20 |
| `apartment` | Apartmanlar | 15 / 30 | 30 / 75 | 15 / 20 |

- building alanına new veya existing yaz. Mevcut binalarda Ek-14 kullanılır. Uzaklıklar aynıdır, ancak çıkmaz koridor sınırı yoktur. İncelemeyi yapan mühendis bir sınır belirlerse limits.dead_end_m alanına gir.
- distance_factor için factor_basis zorunludur. Kolay alevlenici malzeme üretmeyen yeni endüstriyel yapılarda en çok 1,5, aynı koşuldaki mevcut endüstriyel tesislerde en çok 2, madde 147/4 koşullarını sağlayan diğer mevcut binalarda en çok 1,5 kabul edilir. Çıkmaz koridor sınırı artmaz.
- Apartman, otel ve mevcut binalarda daire veya oda içindeki yol ayrıca denetlenir. Sınırlar sırasıyla 20 / 30 m, 15 / 20 m ve 15 m'dir. Yağmurlamasız yeni otelde 15 m'yi aşan oda iki kapı gerektirir. Bu durumu elle incele.
- Açık otoparklarda ve dış kaçış geçitlerinde yağmurlamalı uzaklıklar esas alınır. Karışık kullanımda en sıkı kullanımı seç veya bölümleri ayrı modelle (m.31/5).
- Kuş uçuşu yöntemi (m.32/5), zemin kat dükkân istisnası (m.32/8), küçük konutlar (m.48/1) ve mevcut binalardaki iki merdiven kuralı (m.147/5) otomatik uygulanmaz. Bunlara dayanılıyorsa mühendis incelemesi için kaydet.
- limits bu değerleri yalnızca sıkılaştırabilir. Başka ülkelerde doğrulanmış one_way_m, two_way_m ve dead_end_m değerlerini gir. Kapıdan ölçümde inner_m de gerekir. Dayanağı rule alanına yaz.

### 2026 yönetmeliği

[Yeni metne](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) tabi projede regulation için 2026 yaz. Seçim için [ekipman kılavuzuna](ekipman.md) bak. Ek-6 tablodaki bütün uzaklıkları korur. Farklar şunlardır:

- Ayakta tedavi merkezleri retail satırını kullanır.
- Kuş uçuşu yöntemi kaldırıldı. Yürüme yolunu duvarlardan 40 cm önden ölç (m.32).
- Kolay alevlenici malzeme üretmeyen ve depolamayan endüstriyel yapılarda distance_factor en çok 1,5 olabilir (Ek-6, not 2).
- Otomatik uygulanmayanlar: zemin kat ile bitişik katındaki 50 kişiden az ve dış kapıya 25 m'den yakın dükkân, büro ve ayakta tedavi merkezinde tek çıkış (m.32/4). Bodrum dahil 4 katı geçmeyen konutlarda ve tek bağımsız bölümlü binalarda uzaklık sınırı aranmaz (m.48/1).

## Çizim katmanları

| Katman | İçerik |
|---|---|
| travel-existing | Mevcut çıkışlar ve güzergâhlar. Sınır içinde yeşil, aşımda kırmızı |
| travel-proposed | Önerilen çıkışlar ve yalnızca değişen güzergâhlar. Mavi kesikli, aşım sürüyorsa kırmızı |
| travel-gaps | Sınırı aşan yol bölümleri, çıkmaz koridorlar ve inceleme noktaları, kırmızı |

existing-draft.svg yalnızca kabul edilen çıkışları içerir, güzergâh analizi içermez. coverage.json her başlangıç için mesafe, sınır, yön durumu, yol ve sorunları listeler. Ağ doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı ayrıca gerekir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. T, 15 m sınırına karşılık 20 m uzunluğunda bir çıkmaz koridorun ucundadır. X çıkışı aşımı giderir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"travel",
  "country":"TR",
  "lang":"tr",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5/B",
  "mode":"analysis",
  "review_label":[45,160],
  "network_verified":true,
  "sites_screened":true,
  "scale_denominator":250,
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "nodes":{"E1":[40,100],
    "J":[80,100],
    "K":[200,100],
    "T":[200,180],
    "R":[80,70],
    "E2":[240,100],
    "X":[200,190]},
  "links":[["E1","J",10],["J","K",30],["K","E2",10],["K","T",20],["J","R",7.5],["T","X",2.5]],
  "corridors":[["E1","J"],["J","K"],["K","E2"],["K","T"]],
  "origins":{"R":{"start":"far_point"},
    "T":{"start":"far_point"}},
  "confirmed":["E1","E2"],
  "credited":["E1","E2"],
  "eligible":["X"],
  "exits":{"E1":{"basis":"test","safe_discharge":true,"clear":true,"openable":true},
    "E2":{"basis":"test","safe_discharge":true,"clear":true,"openable":true},
    "X":{"basis":"test","safe_discharge":true,"clear":true,"openable":true}}
}]
```

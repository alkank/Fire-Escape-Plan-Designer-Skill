# Gaz algılama ve otomatik gaz kesme

Önce ölçek kontrolünü tamamla. [Ekipman kılavuzuna](ekipman.md) göre milimetre ölçülü, temiz bir SVG altlık hazırla. Her modelde tek katı incele. Bu analiz her olası kaçak noktasının yakınında uygun bir gaz dedektörü olup olmadığını ve dedektörlerin mahalle gelen gazı kesen bir vanayı kapatıp kapatmadığını kontrol eder. Elle kullanılan vana ve şalterler için [kesme noktaları kılavuzunu](cutoffs.tr.md) kullan.

Gaz kokusu veya alarm varsa çalışmayı bırak. Şalterlere dokunma, dışarı çık ve dışarıdan 187'yi ara. Bu modeli doldurmak için asla gaz verme veya alarmı tetikleme. Test sonuçlarını yetkili servisten al.

1. Gaz bulunan her mahalli rooms içinde çiz.
2. Brülör, vana, sayaç, flanş ve hortum bağlantılarını leaks içine yaz. Her mahalde en az bir nokta olmalı.
3. Dedektörleri ve otomatik vanaları devices içinde tanımla. Belgeli olanları confirmed, yalnızca testi geçerli olanları credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle.
4. Dedektör ile vanayı, vanadaki detectors veya dedektördeki valves alanıyla bağla. Bağlantıyı kumanda şemasından al.
5. Ölçütleri dayanağıyla gir.

## Türkiye'deki kurallar

| Yer | Kural |
|---|---|
| Kazan dairesi | Kullanılan gaza uygun dedektör ([2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) ve [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) m.55) |
| Doğalgazlı kazan dairesi | Girişte 1 emniyet solenoid vanası. En az 2 patlama korumalı dedektör vanaya kumanda eder (2007 m.112, 2026 m.114). 2.000 kW ve üzerinde entegre gaz alarm cihazı (2026). 2007 metni büyük tüketimli der |
| LPG'li kazan dairesi | Bina girişinde otomatik vana. Bodrumda yapılamaz (m.55) |
| Mutfak | Alışveriş merkezi, yüksek yapı, yemek fabrikası ve 50'den fazla kişiye hizmet veren mutfakta algılama, kesme ve uyarı (2026 m.57). 2007 sınırı aynı anda 100 kişidir. Konutlar hariçtir |
| LPG'li mutfak | Bodrumdaysa dedektör ve vana (m.57). Sanayi tipi büyük mutfakta sesli gaz uyarı cihazı (2007 m.109, 2026 m.111) |
| LPG ikmal istasyonu | Dispenserde ve tank sahasında yerden en fazla 20 cm yüksekte patlama korumalı dedektör. Alarm, söndürme ve aydınlatma dışındaki elektriği keser (2007 m.110, 2026 m.112). Vana otomatik ve uzaktan kapanır (2007 m.111, 2026 m.113) |

- Yönetmelikler dedektör mesafesi, bina içi yükseklik ve alarm eşiği vermez. Bunları dedektörün kılavuzundan ve gaz şirketinin şartnamesinden al.
- Doğalgaz yükselir, LPG çöker. Bir [gaz şirketi](https://selcukgaz.com.tr/Dosya/8b876192-d6a5-476a-a5fb-54165fe90e45.pdf) dedektörü kazan dairesinin üst menfezinden yukarıda, sireni dairenin dışında, vanayı da gazı daireye girmeden kesecek yerde ister. Gazlı jeneratör dairelerinde de dedektör ister.
- Mesafe örneği olarak [New York](https://www.nyc.gov/site/buildings/property-or-business-owner/natural-gas-detector-faqs.page) konutlardaki doğalgaz alarmını tavana en fazla 12 inç (30 cm), cihaza 3–10 fit (0,9–3 m) uzaklıkta ister. Bir [üretici](https://www.internationalgasdetectors.com/wp-content/uploads/2016/04/SITING-GAS-DETECTORS-BS023.pdf) 5 m yarıçap kullanır. Bunlar Türkiye kuralı değildir.
- Elektrik kesilince kapanma (fail_closed) ve elle yeniden kurma (reset) programın kendi güvenlik kontrolleridir.
- Jeneratör odası ve diğer yerler için gaz şirketine sor ve required alanını doldur. Zorunluluk bulunmayan mahal advice içinde yazılır.

Türkiye dışında her mahal için required, valve ve min_detectors gir.

## Ölçütler

| Alan | Anlamı |
|---|---|
| max_distance_m, min_distance_m | Kaçak noktasına en uzun ve isteğe bağlı en kısa yatay mesafe |
| ceiling_gap_cm | Doğalgaz. Dedektörün tavandan en fazla uzaklığı |
| floor_gap_cm | LPG. Yerden en fazla yükseklik. Program Türkiye'deki istasyonlarda 20 cm kullanır |
| max_alarm_lel | İsteğe bağlı. Alt patlama sınırının yüzdesi olarak en yüksek alarm eşiği. Girersen her dedektöre alarm_lel yaz |
| basis | Değerlerin kaynağı ve belirleyen kişi |

## Mahaller

| Alan | Anlamı |
|---|---|
| type | boiler (kazan dairesi), kitchen (mutfak), generator (jeneratör), dispenser, tank veya other |
| gas | natural (doğalgaz) veya lpg |
| ceiling_cm, vent_top_cm | Doğalgazda tavan yüksekliği ve isteğe bağlı üst menfezin üst kotu |
| heat_kw, integrated | Kazan gücü ve entegre alarm cihazı |
| dwelling, listed, persons_served | Konut mutfağı, alışveriş merkezi, yüksek yapı veya yemek fabrikası mutfağı, hizmet verilen kişi |
| industrial | Sanayi tipi büyük LPG mutfağı |
| basement | LPG'li mahaller için bodrum |
| ventilated, alarm | Çalışan havalandırma ve insanların zamanında duyduğu alarm |
| power_cut | İstasyonlar. Alarm elektriği tablodaki gibi keser |

## Cihazlar

| Alan | Anlamı |
|---|---|
| gas, height_cm | Dedektörün kalibre edildiği gaz ve yerden yüksekliği |
| works | Testi ve kalibrasyonu geçerli dedektör ya da son testte kapanmış vana |
| ex | Patlayıcı ortam belgeli. Program bunu Türkiye'de her kazan dairesi ve istasyonda ister. LPG'li kazan dairesi kuralında bu şart yazmaz |
| rooms | Vananın gazını kestiği mahaller |
| outside | Vana bu mahallerin dışında |
| fail_closed, reset | Elektrik kesilince kapanıyor ve yalnızca elle yeniden açılıyor |
| entrance, remote | Tablodaki LPG'li kazan dairesi ve istasyon kuralları |

## Sonuçlar

- undetected, erişiminde uygun dedektör olmayan kaçak noktalarıdır. Aradaki duvar dedektörü engeller. Kırmızı çizilir.
- count, coverage ve valve eksik dedektörü, eksik erişimi ve eksik otomatik kesmeyi gösterir. Bir dedektör kullanılabilir bir vanaya kumanda etmiyorsa da valve yazılır.
- Program bu açıkları kapatan en az sayıda incelenmiş dedektör ve vanayı ekler. max_new_devices varsayılan olarak 4'tür. rejected uygun olmayan adayların nedenini verir.

Mesafe basit bir ön kontroldür. Hava akımını, kirişleri ve tavan ceplerini, patlama bölgelerini, karbonmonoksit alarmlarını, menfez alanlarını, kablo ve beslemeyi, yangın alarmı bağlantısını elle kontrol et.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| gas-existing | Mahaller, dedektörler ve erişimleri, vanalar, kumanda bağlantıları ve kusurlar |
| gas-proposed | Yeni dedektör ve vanalar |
| gas-gaps | Algılanmayan kaçak noktaları ve toplamlar |

Yazıyı mahal, cihaz veya kaçak noktası adıyla ya da kaçak noktası adına -after ekleyerek label_mm içinde taşı. existing-draft.svg yalnızca credited cihazları içerir. Veri doğrulanmadıysa mode inventory ve eligible [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili gaz, elektrik ve yangın mühendislerinin onayı yine gerekir.

[Dedektör](../assets/GD.svg) ve [vana](../assets/GV.svg) simgeleri bu proje için çizildi ve yalnızca inceleme içindir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca deneme içindir. D, L2 noktasına yetişmez ve kazan dairesinde iki dedektör gerekir, bu yüzden X önerilir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"gas",
  "country":"TR",
  "regulation":"2026",
  "lang":"tr",
  "floor":"0",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.55, 57, 114",
  "mode":"analysis",
  "review_label":[40,200],
  "scale_denominator":100,
  "sites_screened":true,
  "criteria":{"basis":"test","max_distance_m":4,"ceiling_gap_cm":30},
  "rooms":{"BR":{"type":"boiler","gas":"natural","outline_mm":[[140,85],[260,85],[260,155],[140,155]],"ceiling_cm":300,"vent_top_cm":270,"heat_kw":500,"ventilated":true,"alarm":true}},
  "leaks":{"L1":{"room":"BR","at_mm":[160,130]},"L2":{"room":"BR","at_mm":[235,130]}},
  "nodes":{"D":[175,115],"X":[220,115],"V":[85,115]},
  "devices":{"D":{"type":"detector","room":"BR","gas":"natural","height_cm":290,"works":true,"ex":true},"X":{"type":"detector","room":"BR","gas":"natural","height_cm":290,"works":true,"ex":true},"V":{"type":"valve","rooms":["BR"],"detectors":["D","X"],"works":true,"fail_closed":true,"outside":true,"reset":true}},
  "confirmed":["D","V"],
  "credited":["D","V"],
  "eligible":["X"],
  "label_mm":{"L2-after":[246,124]}
}]
```

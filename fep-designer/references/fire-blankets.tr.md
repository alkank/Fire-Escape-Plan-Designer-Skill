# Yangın battaniyeleri

Önce ölçek kontrolünü tamamla. [Ekipman kılavuzuna](ekipman.md) göre milimetre ölçülü, temiz bir SVG altlık hazırla. Her modelde tek katı incele. Bu analiz her küçük yangın riski için aynı odada uygun bir battaniye olup olmadığını ve battaniyelerin durumunu kontrol eder.

Battaniye yeni başlamış küçük yangın içindir. Söndürme tüpünün, davlumbaz söndürme sisteminin veya tahliyenin yerini tutmaz. Denemek için asla ateş yakma.

1. Odaları çiz. Ocak, tezgâh, çöp kovası gibi her riski risks içine yaz. Her risk at alanıyla bir düğüme bağlanır.
2. Odadaki yürüme yollarını eşyaların çevresinden ölç. Program odadan çıkan yolları saymaz, böylece kimse kapıdan geçmek zorunda kalmaz.
3. Battaniyeleri devices içinde tanımla. Belgeli olanları confirmed, yalnızca kontrol edilmiş ve kullanılabilir olanları credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle.
4. Ölçütleri dayanağıyla gir.

## Kurallar ve öneriler

- **Türkiye:** [2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) ve [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) yangın yönetmeliklerinde yangın battaniyesi zorunluluğu bulunmadı. İhtiyacı risk değerlendirmesi, sigorta veya itfaiye belirler. Söndürme tüpleri ve 57. maddedeki davlumbaz sistemi, gerektiği yerlerde zorunlu kalır.
- **Ürün:** [EN 1869:2019](https://standards.iteh.ai/catalog/standards/cen/61e68f57-60c6-47cd-abb5-8c7506e8fcfd/en-1869-2019) tek kişinin kullandığı, tek kullanımlık ve kenarları 1,0–1,8 m olan battaniyeleri kapsar.
- **Konum:** İngiltere'deki bir [uygulama kılavuzu](https://www.fia.uk.com/static/uploaded/fb0ed8b9-57bd-4914-994eb1f1f11ec417.pdf) aynı odayı, riske en fazla 10 m mesafeyi, yolda kapı olmamasını ve tutma yerlerinin yaklaşık 1,5 m yükseklikte olmasını önerir. Battaniyeyi ısıtıcı cihazların yakınına, dolaba veya kapı arkasına koyma. Bunlar Türkiye kuralı değildir.
- **Boyut:** Aynı kılavuz ve [Finlandiya kurtarma hizmetleri](https://pelastustoimi.fi/en/home-everyday-life/emergencies/fire-blanket) tutuşan giysi için 120 × 180 cm önerir. Program clothing türünde bu boyutu kullanır.
- **Kızartma yağı:** Kaynaklar fritözler konusunda ayrışır. Battaniyenin kılavuzundaki yağ sınırını kullan. Daha fazla yağ için suitable alanını false yap ve F sınıfı söndürücü veya davlumbaz sistemi planla.
- **Bakım:** İngiliz kılavuzu aylık gözle kontrol ve yıllık bakım önerir. Üretici tarih vermiyorsa 7 yıldan sonra değişimin değerlendirilmesini ister.

Isı kaynağına en kısa mesafe ve taşma payı bu kaynaklarda yoktur. Battaniyenin kılavuzundan veya risk değerlendirmesinden al.

## Ölçütler

| Alan | Anlamı |
|---|---|
| max_walk_m | Riskten battaniyeye en uzun yürüme |
| min_from_source_m | Battaniye ile risk arasındaki en kısa düz mesafe |
| hand_height_cm | Tutma yerinin en düşük ve en yüksek kotu |
| overlap_cm | Yanan nesnenin her yanında kalan battaniye payı |
| basis | Değerlerin kaynağı ve belirleyen kişi |

## Riskler

| Alan | Anlamı |
|---|---|
| type | cooking (ocak), bench (tezgâh), bin (çöp kovası), electrical (elektrikli cihaz) veya clothing (giysi tutuşması) |
| size_cm | Örtülecek nesnenin boyutu. clothing için gerekmez |
| oil_l | cooking için litre olarak yağ miktarı |
| suitable | Yetkin kişi bu yangın için battaniyeyi uygun buluyor. Gaz kaçağı, büyük yağ kazanı, batarya yangını ve çok miktarda yanıcı sıvı için false yaz |
| extinguisher | Uygun bir söndürücü de el altında |

## Battaniyeler

| Alan | Anlamı |
|---|---|
| size_cm, max_oil_l | Etiketteki veya kılavuzdaki boyut ve yağ sınırı. Yağ için değilse 0 yaz |
| ready | Kullanılmamış, hasarsız ve kutusunda |
| standard | EN 1869 işaretli |
| replace_by | Mevcut battaniyenin değişim tarihi. survey_date ile karşılaştırılır |
| clear | Risk noktasındaki yangın battaniyeye giden yolu kesmiyor |
| inspected, visible, sign | Kontrolü zamanında yapılmış, kolay görülüyor ve işaretli |
| hand_height_cm | Tutma yerlerinin yüksekliği |

## Sonuçlar

- uncovered, uygun battaniyesi olmayan riskleri verir. reasons nedeni yazar: walk (mesafe), size (boyut), oil (yağ), route (yol) veya no_device (kullanılabilir battaniye yok).
- Kullanılmış, hasarlı, işaretsiz, tarihi geçmiş veya yanlış yere konmuş battaniye sayılmaz. Diğer kusurlar düzeltilmek üzere işaretlenir.
- Program riskleri karşılayan en az sayıda incelenmiş battaniyeyi ekler. Birden çok seçenek varsa yürümesi en kısa olanı alır. max_new_devices varsayılan olarak 4'tür. rejected uygun olmayan adayların nedenini verir.
- other_means battaniyenin uygun olmadığı riskleri, no_extinguisher söndürücüsü olmayan noktaları listeler.

Kişilerin eğitimli olup olmadığını, battaniyeyi tek başına kullanıp kullanamayacağını ve tek bir yangının hem battaniyeyi hem çıkışı kapatıp kapatmadığını elle kontrol et.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| blanket-existing | Odalar, riskler, battaniyeler ve aralarındaki yürüme yolu |
| blanket-proposed | Yeni battaniyeler ve yolları |
| blanket-gaps | Battaniyesiz riskler ve toplamlar |

Yazıyı risk veya battaniye adıyla ya da risk adına -after ekleyerek label_mm içinde taşı. existing-draft.svg yalnızca credited battaniyeleri içerir. Veri doğrulanmadıysa mode inventory ve eligible [] kullan. review.svg dosyasını asılacak plana ekleme.

[Simge](../assets/BL.svg) bu proje için çizildi ve yalnızca inceleme içindir. Asılacak planda ve duvarda resmî [ISO 7010 F016](https://commons.wikimedia.org/wiki/File:ISO_7010_F016.svg) işaretini kullan.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca deneme içindir. W, B'ye 11,5 m uzakta olduğu için X önerilir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"blanket",
  "country":"TR",
  "regulation":"2026",
  "lang":"tr",
  "floor":"0",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"FIA 2019",
  "mode":"analysis",
  "review_label":[40,200],
  "scale_denominator":100,
  "sites_screened":true,
  "survey_date":"2026-12-27",
  "criteria":{"basis":"test","max_walk_m":10,"min_from_source_m":1,"hand_height_cm":[140,160],"overlap_cm":15},
  "rooms":{"K":{"outline_mm":[[80,85],[240,85],[240,155],[80,155]]}},
  "risks":{"H":{"room":"K","at":"h","type":"cooking","size_cm":[30,30],"oil_l":2,"suitable":true,"extinguisher":true},"W":{"room":"K","at":"w","type":"bench","size_cm":[60,60],"suitable":true,"extinguisher":true}},
  "nodes":{"B":[100,125],"h":[130,125],"w":[215,125],"X":[215,100]},
  "links":[["B","h",3],["h","w",8.5],["w","X",2.5]],
  "devices":{"B":{"room":"K","size_cm":[120,120],"max_oil_l":3,"hand_height_cm":150,"ready":true,"clear":true,"standard":true,"inspected":true,"visible":true,"sign":true,"replace_by":"2030-01-01"},"X":{"room":"K","size_cm":[120,120],"max_oil_l":3,"hand_height_cm":150,"ready":true,"clear":true,"standard":true,"inspected":true,"visible":true,"sign":true}},
  "confirmed":["B"],
  "credited":["B"],
  "eligible":["X"],
  "label_mm":{"W-after":[190,115]}
}]
```

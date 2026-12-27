# İtfaiye araç erişimi

Önce ölçek kontrolünü tamamla. [Ekipman kılavuzuna](ekipman.md) göre milimetre ölçülü, temiz bir SVG vaziyet planı hazırla. Binayı, komşu binaları, bahçe duvarlarını ve caddeden gelen bütün yolları göster. Bu analiz itfaiye aracının içeri girip dönebildiğini ve cephenin her noktasına yeterince yakın durabildiğini kontrol eder.

Sonuç bir ön kontroldür. Araçlarını yerel itfaiye bilir. Yolları, manevra alanlarını ve merdivenli araç konumlarını onlara onaylat.

1. Araçların caddeden ayrıldığı noktaları entries içine yaz.
2. Yolları düğümler arasında düz parçalar olarak çiz. Her dönemece, kavşağa ve çıkmaz sonuna düğüm koy.
3. Aracın durabileceği yerleri positions içinde tanımla. Belgeli olanları confirmed, yalnızca kullanılabilir olanları credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle. Yeni yol ve manevra alanlarına proposed true yaz.
4. Bahçe duvarlarını ve çitleri barriers içinde çiz. Kapı olan yerde boşluk bırak.
5. Genişlik ve yüksekliği sahada ölç. Taşıma gücünü projeden al. Tahmin etme.

## Türkiye'deki kurallar

İki yönetmeliğin 22. maddesi. Mevcut caddeleri açık tutmak yetkili idarelerin görevidir.

| Konu | [2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) | [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) |
|---|---|---|
| Aracın son konumundan cephenin herhangi bir noktasına | 45 m | 45 m, sprinkler varsa en çok 2 katı |
| Sağlanamazsa | Seçenek yok | Hidrant sistemi (hydrants true) |
| Yol genişliği | 4 m | 4 m |
| Çıkmaz yol | 8 m genişlik | 20 m'den kısa ve manevra alanı yok: 6 m genişlik. 20 m ve üzeri: sonda manevra alanı |
| Manevra alanı | Ölçü yok | Daire: 30 m çap, 8 m yol. Y: 20 m uzun, 6 m geniş kollar. T: 20 m uzun, 6 m geniş kollar, kalan yol 8 m |
| Dönemeç | İç yarıçap 11 m, dış 15 m | Aynı |
| Eğim ve düşey kurp | En çok % 6, yarıçap en az 100 m | Aynı |
| Serbest yükseklik | 4 m | 4,5 m |
| Taşıma gücü | 15 ton, arka dingil 10 ton | Aynı |
| Araç yanaşamıyorsa zayıf duvar | En az 8 m uzun, kırmızı çapraz işaretli, önünde park yok | Aynı |

- Ana girişte ve çevresinde levhalı park yasağı gerekir. Program bunu her konumda no_parking ile kontrol eder.
- Yönetmelik yatay uzaklık der. Program binaların ve kapalı duvarların çevresinden ölçer, çünkü hortum içlerinden geçemez. Bu daha sıkı yorumdur.
- Merdivenli aracın erişim aralığı yönetmelikte yoktur. Yerel itfaiyeye sor.
- Karşılaştırma için: İngiltere'deki [Approved Document B](https://assets.publishing.service.gov.uk/media/6aa3bb7492e72b8ac437f145/AD_B2_2026.pdf) 20 m'den uzun çıkmazda dönüş yeri ve merdivenli araç için 3,7 m yol ister. Bunlar Türkiye kuralı değildir.

criteria bu değerleri dayanağıyla yalnızca sıkılaştırabilir. Türkiye dışında reach_m, width_m, height_m, load_t, axle_t, grade_pct, inner_m, outer_m ve dead_end_m değerlerini ve her manevra alanı için adequate bilgisini gir.

## Alanlar

| Alan | Anlamı |
|---|---|
| buildings | study incelenen binayı gösterir. sprinklered ve hydrants belge ister. ladder true merdivenli araç konumu arar |
| roads | nodes, width_m (genişlik), height_m (yükseklik), load_t ve axle_t (toplam ve dingil yükü), grade_pct (eğim) ve clear. İsteğe bağlı curve_m (düşey kurp), gate_opens, passage (bina altından geçiş) |
| clear | Hiçbir zaman park etmiş araç, direk veya malzeme yok |
| gate_opens | İtfaiye kapıyı hemen açabiliyor |
| bends | Yolun 15°'den fazla döndüğü her düğümde inner_m ve outer_m |
| turnings | shape circle, Y veya T ile diameter_m (çap), arm_m (kol boyu), arm_width_m (kol genişliği) ve road_m (yol genişliği) |
| positions | load_t, clear ve no_parking. Merdivenli araca uygun konumda ladder |
| barriers | line_mm ve weak. Zayıf duvarda ayrıca marked ve clear |
| criteria | basis (dayanak), ladder_min_m ve ladder_max_m (cepheye düz mesafe) ve daha sıkı sınırlar |

## Sonuçlar

- uncovered_m ulaşılamayan cephe uzunluğudur ve yaklaşık her 2 m'de bir kontrol edilir. farthest en uzun hortum yolunu gösterir.
- Kusurlu yol hesapta kapalı sayılır, arkasındaki her yer erişimini kaybeder. Önce yolu düzelt.
- dead_ends her çıkmazı geri gitme uzunluğuyla listeler. Halka yol çıkmaz sayılmaz.
- Program cepheyi erişim içine alan en az sayıda incelenmiş konumu, en kısa yeni yolla ekler. new_roads ve new_turnings bunların ihtiyacını yazar. rejected uygun olmayan adayların nedenini verir.
- reviews kullanılan istisnaları listeler: sprinkler veya hidrant.

Elle kontrol et: gerçek araçların dönüş izi, yolun altındaki rögar ve otoparklar, havai hatlar ve ağaçlar, iç avlular, kar, cepheden düşen parçalar, hidrant ve itfaiye bağlantılarına mesafe ([hidrantlar](hidrantlar.md), [bağlantılar](fdc.tr.md)). [Toplanma alanı modelinde](assembly.tr.md) insanları araç yollarından uzak tut.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| vehicle-existing | Binalar, gerçek genişliğinde yollar, duvarlar, girişler ve konumlar |
| vehicle-proposed | Yeni yollar, manevra alanları ve konumlar |
| vehicle-gaps | Ulaşılamayan cephe, en uzun hortum yolu, çıkmazlar ve toplamlar |

Yazıyı adıyla, bina adına -after ekleyerek ya da düğüm adının önüne turning- veya end- koyarak label_mm içinde taşı. existing-draft.svg yalnızca credited konumları içerir. Veri doğrulanmadıysa mode inventory ve eligible [] kullan. review.svg dosyasını asılacak plana ekleme.

[Simge](../assets/FV.svg) bu proje için çizildi ve yalnızca inceleme içindir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca deneme içindir. D binanın uzak tarafına yetişmez, bu yüzden X iki yol ve bir manevra alanıyla önerilir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"vehicle",
  "country":"TR",
  "regulation":"2026",
  "lang":"tr",
  "floor":"site",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.22",
  "mode":"analysis",
  "review_label":[40,232],
  "scale_denominator":500,
  "sites_screened":true,
  "buildings":{"A":{"outline_mm":[[160,95],[240,95],[240,135],[160,135]],"study":true,"sprinklered":false,"hydrants":false}},
  "nodes":{"E":[60,155],"D":[150,155],"F":[270,155],"X":[270,110]},
  "entries":["E"],
  "roads":{"R1":{"width_m":4,"height_m":4.5,"load_t":15,"axle_t":10,"grade_pct":3,"clear":true,"nodes":["E","D"]},"R2":{"width_m":4,"height_m":4.5,"load_t":15,"axle_t":10,"grade_pct":3,"clear":true,"nodes":["D","F"],"proposed":true},"R3":{"width_m":4,"height_m":4.5,"load_t":15,"axle_t":10,"grade_pct":3,"clear":true,"nodes":["F","X"],"proposed":true}},
  "bends":{"F":{"inner_m":11,"outer_m":15}},
  "turnings":{"D":{"shape":"T","arm_m":20,"arm_width_m":6,"road_m":8},"X":{"shape":"T","arm_m":20,"arm_width_m":6,"road_m":8,"proposed":true}},
  "positions":{"D":{"load_t":15,"clear":true,"no_parking":true},"X":{"load_t":15,"clear":true,"no_parking":true}},
  "confirmed":["D"],
  "credited":["D"],
  "eligible":["X"],
  "label_mm":{"R3":[290,134]}
}]
```

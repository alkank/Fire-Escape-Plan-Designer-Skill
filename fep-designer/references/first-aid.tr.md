# İlk yardım noktaları ve AED (OED)

Önce ölçek kontrolünü tamamla. [Ekipman kılavuzuna](ekipman.md) göre milimetre ölçülü, temiz bir SVG altlık hazırla. Her modelde tek katı incele. Otomatik eksternal defibrilatörler (OED) için kind aed, ilk yardım dolapları ve odaları için kind aid kullan. İkisi aynı planda olabilir.

1. Yürüyüş ağını links içinde ölçülmüş metrelerle çiz. Her odanın en uzak köşesine bir nokta koy. Kapılar olağan durumdayken yolu yürüdükten sonra verified_network alanını true yap.
2. Belgeli cihazları confirmed, yalnızca sahada kontrol edilenleri credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle.
3. Her cihazı devices içinde true veya false ile tanımla.
4. Ölçütleri dayanağıyla, bina bilgilerini de building içine gir.
5. Başka kattaki kullanılabilir cihazı elsewhere içine, ona gidilen merdiven noktasında yaz. distance_m merdiven dâhil kalan yoldur. Merdivende daha yavaş yürünüyorsa ölçülen süreyi yürüme hızıyla çarpıp yaz.

## Türkiye'de OED kuralları

[OED yönetmeliği](https://www.resmigazete.gov.tr/eskiler/2025/12/20251209-9.htm) 1 Ocak 2026'da yürürlüğe girdi. [EK-1](https://www.resmigazete.gov.tr/eskiler/2025/12/20251209-9-1.pdf) OED'nin nerede ve hangi tarihe kadar zorunlu olduğunu gösterir. Sayılar Bakanlığın Nisan 2026 tarihli [OED Rehberi](https://dosyamerkez.saglik.gov.tr/Eklenti/54687/0/oed-rehberipdf.pdf) içindedir.

| type | Hangi yılın sonuna kadar zorunlu | Sayı |
|---|---|---|
| workplace: iş yeri (persons, aynı anda bulunan kişi) | 500 ve üzeri 2026, 200 ve üzeri 2027, 100 ve üzeri 2028 | 500 ve üzerinde her 1.000 kişiye bir, altında bir. Ya da kampüste her 50.000 m²'ye bir |
| hotel: konaklama tesisi (beds) | 500 yatak üzeri 2026, 100 yatak üzeri 2027 | 2026 grubunda her 500 yatağa bir, 2027 grubunda bir |
| dormitory: yükseköğrenim yurdu (beds) | 500 ve üzeri 2026, 100 ve üzeri 2027 | Konaklama tesisi gibi |
| sports: spor tesisi, stadyum (area_m2, seats, stands) | 10.000 m² veya koltuk üstü 2026. 5.000 m² veya 1.000 koltuk üstü 2027 | 2026 grubunda her 5.000 m²'ye, her 10.000 koltuğa ve geçişi olmayan her tribüne bir. 2027 grubunda bir |
| fitness: spor salonu (area_m2) | 800 m² üzeri 2026 | Bir. Çok katlı ve 2.000 m² üzerindeyse iki |
| mall: alışveriş merkezi (sales_area_m2, area_m2) | 5.000 m² üzeri satış alanı 2026 | Her 10.000 m²'ye bir |
| worship: ibadethane (area_m2) | 10.000 m² ve üzeri 2027 | Her 10.000 m²'ye bir |
| terminal: şehirler arası otobüs terminali (platforms, area_m2, listed) | listed true ise 2026: il merkezinde veya nüfusu 100.000 ve üzeri ilçede | Her 50 perona veya 20.000 m²'ye bir |
| event: etkinlik alanı (persons) | 1.000 kişi ve üzeri 2026 | Her 1.000 kişiye bir |
| olympic: TOHM ve SEM | 2027 | Bir |
| petrol: benzin istasyonu | 2028 | Bir |
| other: diğer | Listede yok | Aşağıya bak |

- OED'ye erişim en fazla 3 dakikadır ve çok katlı binalarda her 3 katta en az bir cihaz bulunur (rehber 4.1). Program ikisini de her bina türüne uygular. Listede olmayan binada sonuç öneridir ve due boş kalır.
- Rehber iki kural verdiğinde program büyük sayıyı alır. Alan kuralını eklemek için iş yerinde campus_area_m2 yaz. Üniversitelerde öğrencileri de say.
- Havaalanı, gar ve istasyon, kent meydanı, gemi, tren ve uçaklar kapsam dışıdır. Bunlar için rehberi oku.
- Rehber yürüme hızı vermez. Hızı sahada ölçüp walk_m_per_min alanına yaz. delay_s, kapı veya asansörde kaybedilen süreyi düşer.
- 3 dakika cihaza varış süresidir. [Amerikan Kalp Derneği](https://cpr.heart.org/en/-/media/CPR-Files/Training-Programs/AED-Implementation/2023-updates/KJ1683-AED-Guide.pdf?sc_lang=en) gidiş ve dönüşü birlikte 3–5 dakika sayar. Bu daha sıkı kontrol için round_trip alanını true yap.

## Türkiye'de ilk yardım kuralları

- [İşyeri bina ve eklentileri yönetmeliği](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=18592&MevzuatTur=7&MevzuatTertip=5) (Ek-1, 58–60) çalışma şartlarının gerektirdiği her yerde kolay erişilen ve işaretli ilk yardım ekipmanı, görünür yerde acil servis adresi ve telefonu ister. İş yerinin büyüklüğüne, işe ve kaza riskine göre bir veya daha fazla ilk yardım odası gerekir. Mesafe vermez. max_walk_m veya süreyi risk değerlendirmenden gir.
- [İlkyardım Yönetmeliği](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=20992&MevzuatTur=7&MevzuatTertip=5) (m.19) az tehlikeli iş yerinde 20, tehlikelide 15, çok tehlikelide 10 çalışana bir belgeli ilk yardımcı ister. Program yukarı yuvarlar. first_aiders alanına yalnızca geçerli belgeleri yaz ve her vardiyayı elle kontrol et.

Türkiye dışında kendi değerlerini gir. OED sayısı için min_devices, kontrol edilecek özellikler için required kullan.

## Ölçütler

| Alan | Anlamı |
|---|---|
| max_minutes, walk_m_per_min | En uzun süre ve ölçülmüş yürüme hızı. Türkiye'de OED için en fazla 3 dakika |
| delay_s, round_trip | İsteğe bağlı kayıp süre ve dönüş yolunun da sayılması |
| max_walk_m | Süre yerine en uzun yol. Türkiye'de OED için kullanılmaz |
| required | Türkiye dışında kontrol edilecek düzeltilebilir özellikler |
| basis | Değerlerin kaynağı ve belirleyen kişi |

## Cihazlar

| Alan | Anlamı |
|---|---|
| ready | Durum ışığı, batarya ve pedler uygun ya da ilk yardım dolabı tam ve tarihi geçmemiş |
| openable | Anahtar aramadan hemen açılıyor |
| always | Binada insan olan her saatte ulaşılıyor |
| clear_of_hazard | Yalnızca OED. Yanıcı gaz, patlama riski veya oksijen verilen alanda değil |
| visible, reachable | Görüş alanında ve herkesin ulaşacağı yükseklikte |
| sign | Cihazda işaret, yolda yönlendirme işareti var |
| cabinet, alarm, instructions | Yalnızca OED. Koruyucu dolap, açılınca alarm, resimli talimat |
| pediatric | Yalnızca OED. Çocuk pedi veya çocuk modu |
| registered | Yalnızca OED. Satın alındıktan sonra 30 gün içinde OED-Net kaydı yapılmış |
| phones | Yalnızca ilk yardım. Acil telefonlar asılı |

İlk dört alandan birini sağlamayan cihaz erişim sağlamaz. Diğer kusurlar gösterilir ve sahada giderilir.

## Sonuçlar

- gaps sınırı aşan yol parçalarıdır, kırmızı çizilir. farthest en uzak noktayı ve ona en yakın cihazı gösterir.
- Program açığı kapatan en az sayıda incelenmiş konumu ekler. max_new_devices varsayılan olarak 3'tür. Görünmeyen, ulaşılamayan, tehlikeli alandaki veya her saatte açık olmayan adaylar rejected içinde yazılır.
- Yeni cihaz eksiksiz kabul edilir. Montajdan sonra bütün alanlarını kontrol et.
- count binanın tamamında OED sayısının az olduğunu gösterir. Eksik cihazların yeri başka katlar olabileceği için program bunları yerleştirmez.
- due zorunlu OED için son gündür.

İlk yardım dolabının içeriğini, sedyeleri ve odaları, eğitimi, bakım kayıtlarını, sorumlu ve yedek sorumluyu, cihazların katlara dağılımını elle kontrol et.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| aed-existing, aid-existing | Belgeli cihazlar ve kusurları |
| aed-proposed, aid-proposed | Yeni konumlar |
| aed-gaps, aid-gaps | Sınırı aşan yollar, en uzak nokta, toplamlar ve OED son tarihi |

Yazıyı cihaz adı, farthest veya farthest-after ile label_mm içinde taşı. İki modele farklı review_label konumu ver. existing-draft.svg yalnızca credited cihazları içerir. Veri doğrulanmadıysa mode inventory ve eligible [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı yine gerekir.

[OED](../assets/AED.svg) ve [ilk yardım](../assets/AID.svg) simgeleri bu proje için çizildi ve yalnızca inceleme içindir. Asılacak planda ve sahada ISO 7010 E010 ve E003 işaretlerini kullan.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca deneme içindir. K noktasındaki OED 3 dakikada 180 m'ye yetişir, B 210 m uzakta olduğu için X önerilir. J noktasındaki dolap 150 m'ye yetişir, bu yüzden Y önerilir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"aed",
  "country":"TR",
  "lang":"tr",
  "floor":"1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2025 m.6, 2026 guide 3.1, 4.1",
  "mode":"analysis",
  "scale_denominator":1000,
  "verified_network":true,
  "sites_screened":true,
  "review_label":[60,180],
  "criteria":{"max_minutes":3,"walk_m_per_min":60,"basis":"test"},
  "nodes":{"A":[50,100],"K":[90,100],"J":[120,100],"C":[200,100],"X":[250,100],"Y":[270,100],"B":[300,100]},
  "links":[["A","K",40],["K","J",30],["J","C",80],["C","X",50],["X","Y",20],["Y","B",30]],
  "confirmed":["K"],
  "credited":["K"],
  "eligible":["X"],
  "devices":{"K":{"ready":true,"openable":true,"always":true,"clear_of_hazard":true,"visible":true,"reachable":true,"sign":true,"cabinet":true,"alarm":true,"instructions":true,"pediatric":true,"registered":true},"X":{"ready":true,"openable":true,"always":true,"clear_of_hazard":true,"visible":true,"reachable":true,"sign":true,"cabinet":true,"alarm":true,"instructions":true,"pediatric":true,"registered":true}},
  "building":{"type":"workplace","persons":600,"floors":1,"devices_elsewhere":0}
},
{
  "kind":"aid",
  "country":"TR",
  "lang":"tr",
  "floor":"1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"28710 Annex 1 58-60, 29429 m.19",
  "mode":"analysis",
  "scale_denominator":1000,
  "verified_network":true,
  "sites_screened":true,
  "review_label":[60,210],
  "criteria":{"max_walk_m":150,"basis":"test"},
  "nodes":{"A":[50,100],"K":[90,100],"J":[120,100],"C":[200,100],"X":[250,100],"Y":[270,100],"B":[300,100]},
  "links":[["A","K",40],["K","J",30],["J","C",80],["C","X",50],["X","Y",20],["Y","B",30]],
  "confirmed":["J"],
  "credited":["J"],
  "eligible":["Y"],
  "devices":{"J":{"ready":true,"openable":true,"always":true,"visible":true,"reachable":true,"sign":true,"phones":true},"Y":{"ready":true,"openable":true,"always":true,"visible":true,"reachable":true,"sign":true,"phones":true}},
  "building":{"hazard":"hazardous","persons":31,"first_aiders":3},
  "label_mm":{"farthest":[300,122],"farthest-after":[195,117]}
}]
```

# Çıkış sayısı ve genişlikleri

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. scope alanına katın tamamı için floor, bölünmemiş tek mekân için room yaz. Bu analiz kullanıcı yükünü, çıkış sayısını, temiz genişlikleri ve temel kapı koşullarını denetler. Katlar arası merdiven kapasitesini, yangın dayanımını ve [kaçış mesafesini](travel.tr.md) ayrıca kontrol et.

1. Kullanılan her mekânı kullanımı ve ölçülmüş alanıyla spaces içine yaz. area_basis alanına tablodaki gibi net veya gross (brüt) gir. Kişi sayısı biliniyorsa persons ekle. Büyük olan değer kullanılır. Daire gibi tabloda bulunmayan kullanımlarda use için other yaz ve belgelenmiş kişi sayısını ver. Tuvalet, depo ve benzeri ortak mekânları yalnızca excluded_basis ile hariç tut (m.31/6). Eksik mekân kalmadığını doğrulayınca spaces_verified alanını etkinleştir.
2. Sahada doğrulanmış çıkışları confirmed, yalnızca kullanılabilir olanları credited listesine yaz. Koşullar ve kimlikler mesafe analiziyle aynıdır. İki model birlikte çalışırken credited listeleri aynı olmalıdır.
3. Çıkış yolunun tamamını sırasıyla parts içinde, ölçülmüş temiz genişliklerle tanımla. Türler final_door (dış kapı), door, stair ve corridor'dur. Tek kanatlı kapıyı anma ölçüsüyle değil, kasa ile 90 derece açık kanat arasında ölç. Merdivende küpeşte çıkıntısının 80 mm'ye kadar olan bölümü genişliğe dahildir. Çıkışın kapasitesini en dar parça belirler.
4. Kapılar için leaves (kanat sayısı), height_cm, opens_outward ve panic gerekir. Merdivenden dışarı açılan kapıya stair_discharge ekle. Koridorlarda serves_rooms gerekir. Mevcut binada dairesel merdiveni shape alanında spiral olarak belirt.
5. Aynı merdivene veya geçide giden çıkışlara aynı group değerini ver. Ortak parçayı groups içinde tanımla. Bunlar tek çıkış sayılır.
6. İncelenmiş yeni çıkışları planlanan genişlikleriyle eligible listesine ekle.

## Kontroller

- Kapasite bağımsız çıkışların toplamıdır ve yükün tamamını karşılamalıdır. Küsuratlı kişi değerleri korunur. Program genişliği tam 50 cm birimlerine yuvarlamaz.
- Yeni binada iki çıkış gerekiyorsa iki çıkışın her biri yükün en az yarısını karşılamalıdır (m.33/4).
- En az genişliğin altındaki mevcut çıkış genişletilmelidir. Yeni çıkış bu eksiği gidermez. needed_cm her parça için hedef genişliği verir.
- Program en iyi sonucu veren en az sayıda aday çıkışı önerir. Üst sınır max_new_exits değeridir, varsayılanı 3'tür.
- capacity_without_largest en büyük çıkış kapandığında kalan kapasitedir. Yalnızca bilgi içindir.
- reviews alanı hata değil, mühendisin karar vereceği konudur.

## Türkiye değerleri

[Yangın yönetmeliğinden](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) alındı ve Aralık 2026'da konsolide metinle karşılaştırıldı. Kullanmadan önce güncel metni ve proje tarihini doğrula.

| Kural | building new | building existing |
|---|---|---|
| Toplam genişlik | Yük ÷ birimden geçen kişi × 50 cm (m.32–33) | Yük × 0,4 cm, çıkış başına en çok 200 cm (m.148, 150) |
| Çıkış sayısı | Katta 2. 50 kişinin, yüksek tehlikede 25 kişinin üzerinde 2, 500 üzerinde 3, 1000 üzerinde 4 (m.39) | 60 kişinin, yüksek tehlikede 25 kişinin üzerinde 2, 600 üzerinde 3, 1000 üzerinde 4 (m.150) |
| Merdiven ve koridor | 80 cm. 50 kişiden itibaren 100, 500 üzerinde 150, 2000 üzerinde 200. Yüksek binada 120 (m.33) | Merdiven 60 cm, 60 kişi üzerinde 70, dairesel ise 10 cm fazlası. Sağlık yapıları ve ilköğretimde 100, yalnızca düz kollu (m.148) |
| Mekânlara hizmet veren koridor | 110 cm. Hastanede 200 (m.33, 49) | Belirtilmemiş |
| Kapı | 80 × 200 cm, tek kanat en çok 120 (m.47) | 70 × 190 cm (m.157) |
| Açılış yönü ve panik kolu | 50 kişi üzerinde kaçış yönüne. 100 kişi üzerinde ve merdivenden dışarı açılan kapıda panik kolu (m.47) | Aynı (m.157) |
| Tek mekânda çıkış aralığı | Köşegenin 1/2'si, yağmurlamada 1/3'ü (m.39/3) | 1/3'ü, yağmurlamada 1/4'ü (m.150) |

50 cm birim genişlikten geçen kişi sayısı, Ek-5/B

| occupancy | Dış kapı | Diğer kapılar | Merdiven | Koridor |
|---|---|---|---|---|
| `high_hazard`, `dormitory`, `hotel`, `apartment` | 50 | 40 | 30 | 50 |
| `industrial`, `retail`, `office`, `parking_storage`, `education`, `assembly` | 100 | 80 | 60 | 100 |
| `health` | 30 | 30 | 30 | 30 |

Kullanıcı yükü, Ek-5/A

| use | Mekân | m²/kişi | Alan |
|---|---|---|---|
| `conference` | Konferans, lokanta, sinema, bekleme salonu | 1,5 | net |
| `dance_seated` | Bar, gece kulübü, oturulan | 1 | net |
| `dance_standing` | Bar, gece kulübü, ayakta | 0,5 | net |
| `exhibition` | Sergi alanı, stüdyo | 1,5 | net |
| `terminal` | Terminal bekleme salonu | 3 | net |
| `classroom` | Derslik, seminer ve bilgisayar odası | 1,5 | brüt |
| `reception` | Resepsiyon, bekleme alanı, atrium zemini | 3 | brüt |
| `sports_hall` | Çok amaçlı spor tesisi | 3 | brüt |
| `shop` | Mağaza, dükkân, süpermarket | 5 | brüt |
| `gallery_workshop` | Sanat galerisi, müze, atölye | 5 | brüt |
| `fitness_reading` | Fitnes, okuma salonu | 5 | brüt |
| `office` | Ofis, halk kütüphanesi | 10 | brüt |
| `student_bedroom` | Öğrenci yatak odası | 10 | brüt |
| `production` | Üretim, paketleme | 10 | brüt |
| `ward` | Hastane yatak ve hemşire odası | 20 | brüt |
| `kitchen_laundry` | Mutfak, çamaşırhane | 10 | brüt |
| `hotel_bedroom` | Otel yatak odası | 20 | brüt |
| `lab_pharmacy` | Hastane laboratuvarı, eczane | 20 | brüt |
| `clinic_student_lab` | Muayenehane, öğrenci laboratuvarı | 5 | brüt |
| `storage_plant` | Depo, ambar, makine dairesi | 30 | brüt |
| `parking` | Otopark | 30 | brüt |

- Karışık kullanımda en sıkı occupancy değerini seç (m.31/5).
- Kişi sayısı az olsa da katta iki çıkış aranır. single_exit_basis alanını yalnızca istisnanın bütün koşullarını doğruladıktan sonra doldur. Örnekler m.48, 50 ve 52, mevcut binalarda m.158 ve 159'dur. Apartmanlar dışında kişi eşiğini kaldırmaz.
- Bina yüksekliği 21,50 m'yi veya yapı yüksekliği 30,50 m'yi aşıyorsa high_rise için true yaz. Hastane olmayan bakımevinde hospital için false, mevcut anaokulu ve ilköğretim okulunda young_pupils için true yaz.
- Madde 33'teki 100, 150 ve 200 cm basamakları kapılara da uygulanacak şekilde yorumlanabilir. Madde 47'yi sağlayıp bu basamağın altında kalan kapılar mühendis kararı için reviews içinde route_class olarak listelenir.
- İki çıkış gereken mekânda scale_denominator ve diagonal_m de gerekir. Çıkışlar arası uzaklık çizimdeki konumlardan düz çizgi olarak hesaplanır.
- Başka ülkelerde rules içine required_count, half_load ve dört parça türü için cm_per_person ile minimum_cm değerlerini gir. Her mekâna m2_per_person veya persons yaz. Dayanağı rule alanında belirt.

### 2026 yönetmeliği

[Yeni metne](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) tabi yeni projede regulation için 2026 yaz. Seçim için [ekipman kılavuzuna](ekipman.md) bak.

| Kural | 2026 |
|---|---|
| Kapı | 90 × 210 cm. Tek kanat en çok 120. Çift kanatlıda geniş kanat 90–120 cm olmalıdır (m.33, 47). leaf_cm alanına yaz |
| Koridor | Genişlik 120, yükseklik 220 cm. Dersliklere 150, hastalara hizmet edende 200 (m.33) |
| Merdiven | 100 cm, yüksek binada 120. Kişi sayısına göre basamak yok (m.33) |
| Panik kolu | Son çıkışta ve merdiven, korunumlu koridor veya güvenlik holü kapılarının hepsinde, kişi sayısına bakılmaz (m.47/5) |
| Açılış yönü | 50 kişi üzerinde kaçış yönüne (m.47/2) |
| Çıkış sayısı, yarı yük, çıkış aralığı | 2007 ile aynı değerler (m.33, 39) |
| 50 cm'den geçen kişi | 2007 ile aynı, yalnızca `health` merdiveninde 15 (Ek-6) |

- final_door dışındaki kapılarda protected gerekir. true, kapının merdivene, güvenlik holüne veya korunumlu koridora ait olduğunu belirtir. stair_discharge kullanılmaz.
- Koridorlarda height_cm gerekir. serves_rooms eğitimde derslikleri, sağlıkta hasta odalarını anlatır. hospital kullanılmaz.
- Döner ve kayar kapılar çıkış sayılmaz (m.47/1). 200 cm'den geniş merdiven korkulukla 100–160 cm'lik parçalara ayrılır (m.33/5). Konutun içindeki merdiven 90 cm olmalıdır.
- Ayakta tedavi merkezinde occupancy için retail yaz.

Kullanıcı yükünde her mekân için net alan kullanılır (Ek-5). area_basis alanına net yaz. Yukarıdaki tablo şöyle değişir:

| use | Mekân | m²/kişi |
|---|---|---|
| `terminal` | Terminal bekleme salonu | 1,5 |
| `recreation` | Dinlenme, oyun ve etkinlik odası | 1,5 |
| `tribune` | Tribün oturma alanı, orkestra çukuru | 1,5 |
| `fitness` | Fitnes, kapalı havuz, spa. fitness_reading yerine geçer | 5 |
| `reading` | Kütüphane, okuma salonu | 10 |
| `archive_ticket` | Arşiv, bilet gişesi | 10 |
| `hotel_bedroom` | Otel yatak odası | 15 |
| `dwelling` | Konut | 15 |
| `pharmacy_theatre` | Eczane, ameliyathane. lab_pharmacy yerine geçer | 7,5 |
| `laboratory` | Laboratuvar | 20 |

## Çizim katmanları

| Katman | İçerik |
|---|---|
| width-existing | Mevcut çıkışlar ve kapasiteleri. Yeterliyse yeşil, değilse eksik parçayla birlikte kırmızı |
| width-proposed | Önerilen çıkışlar, mavi |
| width-gaps | Yük, kapasite ve çıkış sayısı. Düzeltilecek çıkışlarda kırmızı halka |

existing-draft.svg yalnızca kabul edilen çıkışları içerir. Mesafe ve genişlik modellerinin önerileri birbirinden bağımsızdır. Önermeden önce birleşik çıkış kümesini bir deneme kopyasında credited listesine ekle ve iki modeli yeniden çalıştır. Genişlikler doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı ayrıca gerekir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. 150 kişi 100 cm ve 60 cm genişliğinde iki merdiven kullanır. X yük dağılımını düzeltir. 60 cm merdivenin yine de 100 cm'ye genişletilmesi gerekir.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"width",
  "country":"TR",
  "lang":"tr",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5",
  "mode":"analysis",
  "review_label":[45,160],
  "spaces_verified":true,
  "sites_screened":true,
  "scope":"floor",
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "high_rise":false,
  "nodes":{"E1":[40,100],"E2":[240,100],"X":[200,190]},
  "spaces":{"open":{"use":"office","area_m2":1500,"area_basis":"gross"}},
  "confirmed":["E1","E2"],
  "credited":["E1","E2"],
  "eligible":["X"],
  "exits":{"E1":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]},
    "E2":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":60}]},
    "X":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]}}
}]
```

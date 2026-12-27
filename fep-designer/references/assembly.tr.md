# Toplanma alanları

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. Binaları, komşu yapıları, yolları ve tehlikeleri gösteren vaziyet planını kullan. Bu analiz, çıkışlardan ayrılan herkesin yeterli büyüklükte ve güvenli bir alana ulaşıp ulaşmadığını denetler. Patlama, yıkılma veya gaz yayılımı hesabı yapmaz.

1. Arsadaki ve komşu parsellerdeki bütün binaları outline_mm ve height_m ile buildings içine çiz.
2. Sahadaki tehlikeleri hazards içine yaz. Konumu outline_mm, line_mm veya at_mm alanlarından biriyle, uzaklığı risk değerlendirmesinden alarak clearance_m ile ver.
3. Her çıkıştan ayrılacak kişi sayısını exits içine gir. Ziyaretçi, müşteri ve alt işveren çalışanlarını da say. Toplam, tek katın değil bütün yerleşkenin yükü olmalıdır. Dağılımı [genişlik](width.tr.md) ve [merdiven](stairs.tr.md) sonuçlarından al.
4. Dış yürüme ağını ölçülmüş metre değerleriyle links içinde kur. Her çıkışı binasının dış çizgisine yerleştir. Program binadan geçen veya çizimden kısa bağlantıları reddeder. network_verified alanını yolları ve kişi sayılarını kontrol ettikten sonra etkinleştir.
5. Belgelenmiş alanları confirmed, yalnızca kullanılabilir olanları credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle. Her birini areas içinde tanımla ve düğümünü sınırın içine, levhanın durduğu ya da konacağı yere koy.
6. Acil durum planının her çıkış için gösterdiği alanı assigned içine yaz. Alanı belli olmayan çıkışı yazma.
7. Ölçütleri dayanağıyla birlikte criteria içine gir.

## Ölçütler

| Alan | Anlamı |
|---|---|
| m2_per_person | Ayakta bekleyen kişi başına alan |
| distance_m | Bütün binalara sabit uzaklık |
| height_factor | Her binanın yüksekliğinin katı olarak uzaklık. İkisi birden verilirse büyük olan geçerlidir |
| max_walk_m | İsteğe bağlı. Çıkıştan alana en uzun yürüyüş |
| basis | Değerlerin kaynağı ve kimin belirlediği |

**Türkiye mevzuatı sayı vermez.** [İşyerlerinde Acil Durumlar Hakkında Yönetmelik](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=18493&MevzuatTur=7&MevzuatTertip=5) toplanma yerini, çalışanların acil durumdan etkilenmeyeceği mesafede veya korunakta belirlenmiş güvenli yer olarak tanımlar (m.4). [Bakanlık rehberi](https://www.csgb.gov.tr/Media/vnfptwuo/acil-durum-plani-hazirlama-rehberi_mdb.pdf), bölüm 3.4.1, görünür bir levha ve izdihama yol açmayacak büyüklük ister. İki yangın yönetmeliğinde de uzaklık veya kişi başına alan yoktur. Bina yüksekliğinin 1,5 katı yaygın bir öneridir, yasal sınır değildir. Değerleri risk değerlendirmesine göre işveren veya mühendis belirlemelidir.

Başka ülkeden bir örnek olarak [International Fire Code 1028.5](https://codes.iccsafe.org/s/PHXFC2024V1.0/chapter-10-means-of-egress/PHXFC2024V1.0-Pt03-Ch10-Sec1028.5), çıkışın kamuya açık yola bağlanamadığı durumda kişi başına 0,46 m² ve binaya 15,24 m uzaklık ister. Yalnızca geçerli olduğu yerde kullan.

## Alan bilgileri

| Alan | Anlamı |
|---|---|
| outline_mm, usable_m2 | Sınır ve insanların durabileceği bölüm. Park eden araçları, bitkileri ve eğimli yerleri düş |
| available | Her zaman açık. Kilitlenmiyor, üzerine araç veya malzeme konmuyor |
| street_link | Binaya geri dönmeden sokağa bağlanıyor. Kapalı avlular uygun değildir |
| step_free | Tekerlekli sandalyeyle ulaşılabiliyor |
| sign | Çıkıştan gelenler E007 levhasını görüyor |
| lit | Karanlıkta aydınlatılıyor |
| headcount | Sayım görevlisi belirlenmiş. Kişinin adını değil görevini kaydet |

Tehlike türleri fire_lane (itfaiye yolu), traffic (araç yolu), gas (gaz), fuel (yakıt), chemical (kimyasal), transformer (trafo), power_line (elektrik hattı), facade (cepheden düşen parça) ve other (diğer) değerleridir. Alan bunların hepsinden uzak durmalıdır. Güzergâh itfaiye yolunu ve araç yolunu geçebilir, bu durum inceleme konusu olarak listelenir. Diğer tehlikeler güzergâhı kapatır.

## Kontroller

- Binaya veya tehlikeye çok yakın, her zaman açık olmayan ya da sokağa bağlanmayan alan kullanılamaz. Oraya atanan kişilere başka alan gerekir.
- Eksik levha, aydınlatma, basamaksız erişim ve sayım görevlisi sahada giderilmelidir. Yeni alan bu eksikleri gidermez.
- Aynı çıkıştan ayrılanlar birlikte kalır, böylece sayım kolaylaşır. Büyük grubu bölmek için ayrı çıkışlar ve kişi sayıları gir.
- Program önce kişileri mevcut alanlar arasında yeniden dağıtır, sonra en az sayıda incelenmiş alan ekler. En az kişinin yerini değiştirir, ardından kısa yürüyüşü seçer. max_new_areas varsayılanı 3'tür. Yeni dağılımı assigned alanından oku.
- Kusurlu adaylar rejected içinde listelenir. search_complete false ise daha iyi bir dağılım bulunabilir.
- Kusurlu ama kimsenin atanmadığı alan reviews içinde unused olarak listelenir. Planlardan çıkar ve levhasını kaldır.
- reviews içindeki single_area, rüzgâr, duman veya gaz nedeniyle tek alanın kullanılamaz hale gelebileceğini hatırlatır. İkinci bir alan düşün.

Türkiye'de tahliye planı toplanma yerlerini göstermeli (m.12), sahadaki herkes bu yerler hakkında bilgilendirilmeli (m.5) ve tahliyeden sonra sayım yapılmalıdır (m.10). Yaşlı, engelli ve gebe çalışanlarla kreşteki çocuklara refakat edilir (m.10/4). 2007 yangın yönetmeliği dışarıdaki bekleme yerine güvenlik bölgesi der. 2026 metni bu yerin cadde veya sokakla bağlantılı olmasını ister (m.4). Rüzgâr yönünü, yol boyunca düşebilecek camları, itfaiye araçlarının erişimini, dışarıdaki sokağın kapasitesini ve başkasına ait arazinin kullanım iznini elle kontrol et. Belediye ve AFAD afet toplanma alanlarının amacı farklıdır.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| assembly-existing | Binalar, tehlikeler, atanan kişi ve kapasiteleriyle alanlar, uzunluklarıyla güzergâhlar. Yeterliyse yeşil, değilse nedeniyle birlikte kırmızı |
| assembly-proposed | Yeni alanlar ve değişen güzergâhlar, mavi kesikli |
| assembly-gaps | Özet ve düzeltilecek alan ile çıkışlarda halka |

Çıkış, alan veya tehlike yazısını taşımak için modelin ana düzeyinde label_mm kullan. existing-draft.svg yalnızca kabul edilen alanları içerir. Bilgiler doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili mühendis onayı ayrıca gerekir. Vaziyet planında ve bütün kat planlarında aynı alan kodunu kullan.

[Simge](../assets/E007.svg) kaynağı [ISO 7010 E007](https://commons.wikimedia.org/wiki/File:ISO_7010_E007.svg) · MaxxL ve diğerleri, Wikimedia Commons. Kamu malı olarak işaretlenmiştir.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. T1 300 kişiliktir ama 350 kişi atanmıştır. X alanı E2 çıkışındaki 150 kişiyi alır.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"assembly",
  "country":"TR",
  "lang":"tr",
  "floor":"SITE",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"18493 m.10, 12",
  "mode":"analysis",
  "review_label":[250,180],
  "scale_denominator":500,
  "network_verified":true,
  "sites_screened":true,
  "criteria":{"m2_per_person":1,"height_factor":1.5,"basis":"test"},
  "nodes":{"E1":[160,100],"E2":[60,100],"N1":[50,150],"N2":[170,150],"T1":[200,95],"X":[70,170]},
  "links":[["E1","T1",20],["E2","N1",26],["N1","N2",60],["N2","T1",32],["N1","X",15]],
  "confirmed":["T1"],
  "credited":["T1"],
  "eligible":["X"],
  "buildings":{
    "B1":{"outline_mm":[[60,70],[160,70],[160,130],[60,130]],"height_m":12}},
  "hazards":{},
  "exits":{"E1":200,"E2":150},
  "assigned":{"E1":"T1","E2":"T1"},
  "areas":{
    "T1":{"outline_mm":[[200,80],[240,80],[240,110],[200,110]],"usable_m2":300,"available":true,"street_link":true,"step_free":true,"sign":true,"lit":true,"headcount":true},
    "X":{"outline_mm":[[60,170],[100,170],[100,200],[60,200]],"usable_m2":300,"available":true,"street_link":true,"step_free":true,"sign":true,"lit":true,"headcount":true}}
}]
```

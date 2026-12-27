# Engelli erişimi ve tahliye bekleme noktaları

Önce ölçü kontrolünü tamamla. Milimetre birimli temiz SVG altlığını [ekipman akışına](ekipman.md) göre hazırla. Her modelde tek kat incele. Bu analiz, merdiven kullanamayan herkesin basamaksız bir çıkışa veya boş yeri olan bir tahliye bekleme noktasına ulaşıp ulaşmadığını denetler.

1. Yardıma ihtiyaç duyan kişi sayısını oda veya çalışma yerine göre origins içine gir. Beklenen yerlerde ziyaretçileri, yaşlıları, gebeleri ve geçici sakatlıkları da say. Yalnızca sayı yaz. Modele veya plana ad ya da sağlık bilgisi ekleme.
2. Yürüme ağını ölçülmüş metre değerleriyle links içinde kur. network_verified alanını yolu yürüyüp basamakları kontrol ettikten sonra etkinleştir.
3. Bu yollardaki her kapıyı, rampayı, dar geçidi ve basamağı elements içine yaz. Her bağlantıda tek öğe kullan, gerekirse bağlantıyı böl.
4. exit_floor alanını belirle. Çıkış katında, dışarıdaki güvenli yere basamaksız ulaşan çıkışları exits içine yaz. Eğimli arazide veya başka bir korunumlu kompartımana geçişte diğer katlarda da böyle çıkış olabilir.
5. Belgelenmiş bekleme noktalarını confirmed, yalnızca kullanılabilir olanları credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle. Her birini refuges içinde tanımla.
6. Ölçütleri dayanağıyla birlikte criteria içine gir.

## Türkiye değerleri

| Konu | 2007 | 2026 |
|---|---|---|
| Kapı temiz genişliği | 80 cm (m.47) | 90 cm (m.47) |
| Kapı eşiği | Olamaz (m.47) | Olamaz (m.47) |
| Kaçış rampası eğimi | %10 (m.44) | %8 (m.44) |
| Bekleme yeri | Ölçü verilmez | 90 × 140 cm (m.35) |
| Bekleme noktasının yeri | Yangın güvenlik holü, engellilerin ve yaralıların bekletilmesi için kullanılabilir (m.34) | Çıkış katı dışındaki katlarda yangın güvenlik holü, kaçış merdiveni, korunumlu hol veya koridor. Kaçış yolunu daraltamaz (m.35) |
| Hol alanı | 3–6 m², acil durum asansörü önünde 6–10 m² (m.34) | Bekleme noktası varsa üst sınır 2 m² artar (m.34) |
| İşaret | Hüküm yok | 120–160 cm yükseklikte Braille yazılı levha ve zeminde noktalı çerçeve içinde beyaz tekerlekli sandalye simgesi (m.74/9) |
| Yardım çağrısı | Hüküm yok | 80–120 cm yükseklikte buton veya sesli iletişim cihazı. 120–160 cm yükseklikte Braille talimat (m.76/9) |
| Acil durum asansörü | Yapı yüksekliği 51,50 m üzeri (m.63) | Konutta 51,50 m, diğer yapılarda 30,50 m üzeri (m.63) |

Kaynaklar [2007](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf) ve [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) yönetmelikleridir. Program bu değerleri yeni binalarda uygular ve daha gevşek değeri reddeder. Mevcut binada door_width_cm, ramp_percent ve threshold_mm için belgelediğin değerleri gir. 2007 seçiliyse space_cm de gir. Bu durumda eksik levha ve çağrı cihazı advice içinde görünür. Zorunlu saymak için required listesine yaz.

2026 metni yer sayısı veya en uzun yürüyüş mesafesi vermez. Analiz, origins içindeki her kişi için bir yer ve yeni binanın çıkış katı dışındaki her katında en az bir kullanılabilir bekleme noktası arar.

[Bakanlığın erişilebilirlik kılavuzu](https://www.aile.gov.tr/media/193494/erisilebilirlik_kilavuzu_binalar_24.pdf) erişilebilir güzergâhta 90 cm, rampada 100 cm, bina koridorunda 120 cm temiz genişlik ister. Rampa eğimi yükseklikle azalır, 15 cm'ye kadar %8, 100 cm üzerinde %5'tir. Bu değerler yangın yönetmeliğinden sıkıdır. Bölüm 9.2'ye göre basamak erişilebilir çıkış yolunun parçası olamaz, bekleme noktası ile ana giriş arasında da görsel ve işitsel iki yönlü iletişim gerekir.

Türkiye dışında bütün değerleri gir. Örneğin [International Building Code](https://www.access-board.gov/ada/ada-ibc-comparison/chapter-2/) her 200 kişi için 76 × 122 cm'lik bir yer ister. Böyle bir kural için persons_per_space 200 ve floor_persons yaz.

## Ölçütler

| Alan | Anlamı |
|---|---|
| route_width_cm | Geçişlerin temiz genişliği |
| ramp_width_cm | Rampaların temiz genişliği. Yazılmazsa route_width_cm kullanılır |
| door_width_cm, threshold_mm, ramp_percent | Tablodan daha sıkı değerler veya diğer durumların değerleri |
| space_cm | Tekerlekli sandalye yerinin iki kenarı |
| required | sign, floor_mark, call ve call_text değerlerinden zorunlu olanlar |
| max_walk_m | İsteğe bağlı. En uzun basamaksız yürüyüş |
| persons_per_space | İsteğe bağlı. Kat yüküne göre yer kuralı |
| basis | Değerlerin kaynağı ve kimin belirlediği |

## Öğeler ve bekleme noktaları

Öğe türleri door (kapı: width_cm, threshold_mm), ramp (rampa: width_cm, slope_percent), passage (geçiş: width_cm) ve steps (basamak) değerleridir. Uygun olmayan öğe, bağlantısını merdiven kullanamayanlara kapatır.

| Bekleme noktası alanı | Anlamı |
|---|---|
| place | lobby (yangın güvenlik holü), lift_lobby (acil durum asansörü holü), stair (kaçış merdiveni), corridor (korunumlu hol veya koridor) veya other (diğer) |
| spaces, space_cm, area_m2 | Yer sayısı, yer ölçüsü ve bulunduğu mekânın net alanı |
| protected | Yangın ve duman korunumu [merdiven](stairs.tr.md) ve [kompartıman](compartments.tr.md) kılavuzlarıyla doğrulandı |
| clear_of_route | Bekleme yeri kaçış genişliğini daraltmıyor |
| sign_cm, call_cm, call_text_cm | Döşemeden montaj yüksekliği. Yoksa null |
| floor_mark | Zemin işareti |
| method | emergency_lift (acil durum asansörü), evacuation_chair (tahliye sandalyesi), carried (taşıma) veya none (yok) |
| team | Her vardiya için eğitimli yardımcılar görevlendirildi |

Normal asansör tahliye yöntemi değildir. Bekleme noktası yalnızca yardım gelene kadar beklenen yerdir. [İşyerlerinde Acil Durumlar Hakkında Yönetmelik](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=18493&MevzuatTur=7&MevzuatTertip=5) yaşlı, engelli ve gebe çalışanlara refakat edilmesini ister (m.10/4).

## Sonuçlar

- origins her kişinin nereye gideceğini gösterir. unreachable engelsiz yol olmadığını, full yerin yetmediğini, walk yolun max_walk_m değerinden uzun olduğunu belirtir.
- Uygun olmayan yer, eksik yangın korunumu, daralan kaçış yolu veya küçük yer ölçüsü bekleme noktasını kullanılamaz yapar. Diğer kusurlar sahada giderilmelidir, yeni nokta bunları çözmez.
- Yerler önce en çok kişiye yer verecek, sonra en az yürütecek biçimde paylaştırılır. Program en az sayıda incelenmiş nokta ekler. max_new_refuges varsayılanı 3'tür. Kusurlu adaylar rejected içinde listelenir.
- repairs, hiçbir noktaya ulaşılamadığında düzeltilmesi gereken en az sayıda kapı, rampa veya basamağı verir. Düzeltmeyi tasarımcı çözmelidir.
- Kimsenin geçmek zorunda olmadığı engel kırmızı görünür ama katı uygunsuz yapmaz.
- reviews içindeki single_refuge veya single_exit, tek bir yangının tek yeri kapatabileceğini hatırlatır. Başka yönde ikinci bir yer düşün.

Kapı önündeki manevra alanını, kapı açma kuvvetini, küpeşteleri, ışıklı uyarıyı, görme ve işitme engellilerin ihtiyaçlarını, rampa sahanlıklarını, holün 1,8 m ve 2 m boyutlarını, hastanelerdeki acil durum asansörünü (2026, m.63) ve yardımın geliş süresini elle kontrol et. Tatbikatı ilgili kişilerle birlikte yap.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| access-existing | Engelsiz güzergâhlar, ölçülen ve gereken değerleriyle engeller, dolu ve toplam yerleriyle bekleme noktaları |
| access-proposed | Yeni bekleme noktaları ve değişen güzergâhlar, mavi kesikli |
| access-gaps | Özet, düzeltmeler ve düzeltilecek yerlerde halka |

Yazıyı taşımak için modelin ana düzeyinde label_mm kullan. existing-draft.svg yalnızca kabul edilen bekleme noktalarını içerir. Bilgiler doğrulanmadıysa mode için inventory, eligible için [] kullan. review.svg dosyasını asılacak plana ekleme. Bu dosya yardıma ihtiyaç duyan kişilerin yerini gösterir. Yetkili mühendis onayı ayrıca gerekir.

[REF simgesi](../assets/REF.svg) bu proje için çizilmiştir ve yalnızca inceleme içindir. Asılacak planda ve sahada ISO 7010 E024 geçici bekleme noktası levhasını kullan.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. R1 noktasında 3 kişi için 2 yer vardır. X, B noktasındaki 2 kişiyi alır. Dar D1 kapısı kırmızı görünür.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"access",
  "country":"TR",
  "lang":"tr",
  "regulation":"2026",
  "floor":"2",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.35, 44, 47, 74, 76",
  "mode":"analysis",
  "review_label":[250,180],
  "scale_denominator":200,
  "network_verified":true,
  "sites_screened":true,
  "building":"new",
  "dwelling":false,
  "structure_height_m":12,
  "emergency_lift":false,
  "exit_floor":false,
  "criteria":{"route_width_cm":90,"basis":"test"},
  "nodes":{"A":[60,100],"B":[200,100],"C1":[90,100],"C2":[130,100],"C3":[170,100],"R1":[90,70],"X":[170,70],"R2":[130,140]},
  "links":[["A","C1",6],["C1","C2",8],["C2","C3",8],["C3","B",6],["C1","R1",6],["C3","X",6],["C2","R2",8]],
  "elements":{
    "D1":{"link":["C2","R2"],"type":"door","width_cm":80,"threshold_mm":0}},
  "origins":{"A":1,"B":2},
  "exits":[],
  "confirmed":["R1"],
  "credited":["R1"],
  "eligible":["X"],
  "refuges":{
    "R1":{"place":"lobby","spaces":2,"space_cm":[90,140],"area_m2":6,"protected":true,"clear_of_route":true,"sign_cm":140,"floor_mark":true,"call_cm":100,"call_text_cm":140,"method":"evacuation_chair","team":true},
    "X":{"place":"lobby","spaces":2,"space_cm":[90,140],"area_m2":6,"protected":true,"clear_of_route":true,"sign_cm":140,"floor_mark":true,"call_cm":100,"call_text_cm":140,"method":"evacuation_chair","team":true}}
}]
```

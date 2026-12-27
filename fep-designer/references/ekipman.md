# Yangın söndürme tüpleri ve yangın dolapları

## Kaynağı doğrula

Önce [ölçülü plan kontrolünü](workflow.tr.md) ve [tarama ile geometri kurallarını](butonlar.md) uygula. Beceri dizininden yerel çalış. [Tarayıcıyı](../scripts/find_call_points.py) her katta --kind ext, cab ve gerekirse mcp için ayrı çalıştır. Lejanttaki özel simgeyi sıkı kırpıp --template ile verebilirsin. DXF'te özel blok adları için --block kullan. DWG için ölçülü PDF veya DXF iste. İsteğe bağlı bağımlılıklar yoksa elle incele ve kısıtı bildir.

Tarayıcı her çalıştırmada `--kind` için şu değerlerden birini de kabul eder — `travel`, `width`, `stairs`, `compartment`, `smokecontrol`, `assembly`, `access`, `aed`, `aid`, `cutoff`, `gas`, `blanket`, `vehicle`. GD ve GV simgelerini lejanttan doğrula. Ortak TX işareti yalnızca olası çıkışı gösterir. Kaçış mesafesini ve net genişliği ayrıca doğrula.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1 --kind ext
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.png --kind cab
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind cab --block YD_01
python scripts/equipment.py models.json base.svg results
```

Eşleşmeler adaydır. Lejantı ve tekrarları ele. Cihaz kodu, konumu, türü, envanteri, bakım durumu, engeller ve erişimi doğrula. Aynı dolaptaki tüp ve hortum makarasını ayrı doğrula. F001 tüp, F002 yalnız hortum makarası içindir. Dolap adından makara varlığı çıkarma. Diğer dolaplar, saha işareti doğrulanana kadar geçici YD metni alır. Belirsiz bir cihazı otomatik olarak öneri sayma.

## Uygulanacak kuralları belirle

Güncel mevzuatı, ülkeyi, bina kullanımını, mevcut bina hükümlerini, istisnaları ve özel riskleri kontrol et. ISO 7010 simgeyi tanımlar. Yerleşim kurallarını ayrıca doğrula. Gerekli bilgi eksikse sayısal öneri verme.

- Türkiye [madde 99](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=52). Tüpe fiilî yürüyüş mesafesini en fazla 25 m olarak denetle. Ayrıca yapı inşaat alanı üzerinden düşük tehlikede 500 m², orta ve yüksekte 250 m² başına bir uygun cihaz hesabını yukarı yuvarlayarak incele. Hesap kapsamını belgele. Bölüm bazında yuvarlanmış sayıları doğrudan toplayarak bina için yasal asgari sayı çıkarma. Yangın sınıfı, söndürücü madde, 6 kg kuru kimyevi tozlu veya eşdeğer gazlı cihaz koşulu, özel mahaller ve ilave tekerlekli cihaz gereğini ayrıca doğrula. Uygun olmayan cihazları hesaba katma. Geçiş ve dolap yakınlığı, dengeli dağılım, görünürlük, işaretleme, kapı arkası, girinti, ısı kaynağı ve erişim engellerini kontrol et. 4 kg üzeri ve 12 kg altındaki cihazlarda yaklaşık 90 cm üzerindeki montajı incelemeye al.
- Türkiye [madde 94](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=49) ve [mevcut binalar için madde 164](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=80). Zorunluluğu yükseklik, kullanım, alan, otopark ve kazan kapasitesine göre belirle. Her katı ve yangın duvarlarıyla ayrılmış her bölümü ayrıca incele. Görülebilir, tesisata uygun koridor çıkışı ve merdiven sahanlığı yakınlarına öncelik ver. Dolaplar arasında genel sınır 30 m'dir. 45 m'ye kadar istisnayı yalnızca yağmurlama koruması ve katlara itfaiye su alma ağızları sağlandığında, uygulanabilirliği belgelendikten sonra kullan. Bu aralığı hortum erişimi sayma. Köşe ve engellerden geçen gerçek serim yolunu ölç. Eğitimli personel, TS EN 671 tipi, su beslemesi, bağlantı, basınç, debi, lans ve bakımı ayrıca doğrula. Araç hidrolik proje hesabı yapmaz.

### Türkiye yangın yönetmeliği

[2026 yönetmeliği](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) 1 Ocak 2028'de 2007 yönetmeliğinin yerini alır. Türkiye modellerinin hepsinde regulation alanına 2007 veya 2026 yaz. Alan boşsa 2007 değerleri uygulanır, hangisinin kullanıldığı coverage.json içinde görünür. Alan yalnızca duman kontrolü modelinde zorunludur. Aynı paftadaki bütün modeller aynı yönetmeliği kullanmalıdır. Kılavuzlardaki madde numaraları, 2026 yazmıyorsa 2007 metnine aittir.

- 1 Ocak 2028'e kadar 2007 yönetmeliği yürürlüktedir. O tarihten önceki ruhsat başvuruları talep edilirse 2007 kurallarıyla sonuçlandırılır (2026, geçici m.4). Seçimi idareye doğrulat.
- Mevcut binalarda 2007 kuralları sürer. Yapı sahibi isterse yeni kurallara uyabilir (2026, m.141). Bu durumda building için new, regulation için 2026 yaz. Tehlikeli madde bulunan yapılarda eksiklik tespitinde veya esaslı tadilatta 2026 kuralları uygulanır.
- Yapı yüksekliği 30,50 m'yi aşan mevcut konutlarda yeni metin algılama sistemi ve söndürücü ister. Elektrikli araç şarjı ve güneş panelleri için mevcut binalara özel kurallar vardır (m.141). Bunları elle kontrol et.

2026 yönetmeliğinde ekipman:

| Konu | 2026 |
|---|---|
| Söndürme tüpü | Sayı ve yerleşim TS ISO/TS 11602-1'e göre belirlenir (m.101). 25 m ile 500 ve 250 m² kuralları kalktı. required_count ile count_basis alanlarını ve projedeki limit_m değerini gir. Tehlike ve alan kullanılmaz. Otopark, depo ve tesisat dairesinde ayrıca tekerlekli cihaz gerekir |
| Yangın dolabı | Aralık ve hortum boyu 2007 ile aynı (m.96). Yüksek yapıda, inşaat alanı 1000 m²'yi aşan konut dışı binada, bir katı 1000 m²'yi aşan konutta, 300 m²'yi aşan kapalı veya katlı açık otoparkta ve 100 m²'yi aşan kazan dairesinde zorunlu |
| İtfaiye su alma ağzı | Her noktadan en çok 60 m (m.96). Yüksek yapıda, bir katı 1000 m²'yi aşan binada ve 300 m²'yi aşan kapalı veya katlı açık otoparkta zorunlu |
| İtfaiye su verme bağlantısı | Ölçüler ve 18 m aynı (m.99). Sulu söndürme sistemi olan veya cephesi 75 m'yi aşan binada zorunlu |
| Hidrant | Yüksek tehlikede 50 m, ortada 100, düşükte 150. Binaya uzaklık 3–15 m (m.97) |
| Su deposu | 30, 60 veya 90 dakika. Yalnız hidrantta tehlikeye göre 57, 114 veya 171 m³, orman kenarında 342 m³ (m.94) |
| Pompa | Anma debisinin %150'sine kadar kullanılabilir (m.95) |
| Yağmurlama | Zorunlu yerler m.98'de. Düşük tehlike ve Orta Tehlike-1'de standart başlık en çok 21 m² korur |
| İhbar butonu | 60 m ve 110–130 cm aynı. Bir katı 400 m²'yi veya yapı yüksekliği 12,50 m'yi aşan binada zorunlu (m.76) |
| Algılama | Zorunlu yerler Ek-8'de (m.76) |
| Uyarı ve acil anons | Ses düzeyleri aynı. 100'den çok odalı otelde, 5000 m²'yi veya 1000 kişiyi aşan umumi ve endüstriyel binada ve yapı yüksekliği 51,50 m'yi aşan her binada acil anons (m.82) |
| Acil aydınlatma ve yönlendirme | Süre, boyut ve yükseklik aynı (m.73, 74). Konut dışında levhalar şebeke varken de yanar. Merdivende her sahanlığa en az 30 × 30 cm kat numarası levhası gerekir |

## models.json dosyasını oluştur

[Analiz aracı](../scripts/equipment.py) Python 3 ile çalışır. Aynı pafta, kat ve ülkede her tür için bir tam model içeren liste hazırla. Farklı yangın bölümlerini, tehlike sınıflarını veya hortum tiplerini ayrı çalıştır. Her çalışmada yeni klasör aç, sonuçları cihaz kimliğine göre uzlaştır. İsteğe bağlı mcp modeline buton kılavuzundaki alanlarla birlikte kind ekle. Önceki teknik paftayı altlık olarak kullanma.

Her nesneye buton kılavuzundaki kind, country, lang, floor, drawing, dimensions, rule, limit_m, nodes, links, confirmed, eligible, review_label ve verified_network alanlarını gir. Türkçe için lang değeri tr olmalı. Tüp yürüyüş ve hortum serim ağlarını ayrı ölç. Oda içleri ve en uzak noktaları dahil et. Cihaz ve adayları gerçek bağlantı noktalarında tanımla. Montaj yeri ve cihaz uygunluğunu teyit ettikten sonra sites_screened değerini true yap. confirmed kurulu olduğu doğrulanan cihazlar, credited bunların kullanılabilir ve uygun olanları, eligible yeni montaj için uygun adaylardır. Çakışan simgeyi marker_mm alanında {"A":[45,80]} gibi bir koordinatla bağlantı çizgisi kullanarak taşı. Ölçülen konumu değiştirme.

Aşağıda yalnız ek alanlar gösterilmiştir. Tek başına proje girdisi değildir.

```json
[
  {
    "kind":"ext", "limit_m":25, "hazard":"medium", "construction_area_m2":501,
    "agent_basis":"...", "site_checks":{"A":{"mass_kg":6,"height_cm":85}}
  },
  {
    "kind":"cab", "limit_m":22, "hose_length_m":25, "hose_type":"semi_rigid",
    "spacing_m":30, "compartment":"S1", "reels":["A","B","C"],
    "runs":[["A","B","C"]]
  }
]
```

- ext için hazard değeri low, medium veya high olur. Türkiye dışında doğrulanmış asgari tam sayıyı required_count olarak gir. Türkiye'de regulation 2026 ise required_count ve count_basis yaz. agent_basis alanında yangın sınıfını ve madde seçiminin dayanağını açıkla.
- cab için limit_m doğrulanmış kullanılabilir serim mesafesidir ve gerçek hose_length_m değerini aşamaz. Grup başına doğrulanmış ihtiyatlı bir erişim değeri kullan. Türkiye için semi_rigid tipinde 30 m, flat tipinde 20 m azami hortum boyu denetlenir. Varsayımsal su atış menzili ekleme. reels yalnız makarası doğrulanan veya projede makara öngörülen yerleri içersin. runs her komşu dolap çiftini içeren sıralı ve bağlantılı düğüm zincirleridir. Dalları ve alternatif hatları dahil et. Ölçüm yöntemini kaydet. Türkiye'deki istisna için sprinkler_protected, fire_service_outlets_on_floors ve extended_spacing_verified birlikte true olmalıdır. Diğer ülkelerde yerel sınırları doğrula.
- coverage.json içinde before ve after_if_installed durumlarını karşılaştır. Algoritma önce kapsanmayan yol uzunluğunu, sonra adet eksiğini veya dolap aralığı aşımını azaltır. Bağlantıların iç noktalarını da sınar. Tek dolapta çiftler arası mesafe hesaplanamaz. O dolabın erişimini ve bölüm kapsamını ayrıca denetle. Kalan açıkları, eksik adedi ve aralık ihlallerini bildir. Öneri yöntemi en az cihazı veya mevzuata uygunluğu garanti etmez.
- review.svg içinde ext-existing, ext-proposed, ext-gaps, cab-existing, cab-proposed ve cab-gaps birbirinden bağımsızdır. Mor ilk erişim açığı, turuncu kalan açıktır. Adet ve aralık bulguları JSON'dadır. Ayrı lejantları ve cihaz kimliklerini ekle. existing-draft.svg önerileri, açıkları ve hesaba katılmayan cihazları içermez. Kullanılamayan cihazları teknik envanterde tut. Katmanları, çakışmaları, saha simgelerini ve baskı boyutunu kontrol et. Teknik öneri paftasını asma. Montaj doğrulaması, yetkili son kontrol ve mühendis onayı gerekir.

Simge kaynakları [F001](https://commons.wikimedia.org/wiki/File:ISO_7010_F001.svg) · [F002](https://commons.wikimedia.org/wiki/File:ISO_7010_F002.svg) · Wikimedia Commons, MaxxL et al. Dosya sayfalarında kamu malı olarak belirtilmiştir. F001'e ölçekleme için viewBox eklendi.

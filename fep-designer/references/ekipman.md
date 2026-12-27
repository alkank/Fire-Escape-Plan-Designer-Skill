# Yangın söndürme tüpleri ve yangın dolapları

## Kaynağı doğrula

Önce [ölçülü plan kontrolünü](workflow.tr.md) ve [tarama ile geometri kurallarını](butonlar.md) uygula. Beceri dizininden yerel çalış. [Tarayıcıyı](../scripts/find_call_points.py) her katta --kind ext, cab ve gerekirse mcp için ayrı çalıştır. Lejanttaki özel simgeyi sıkı kırpıp --template ile verebilirsin. DXF'te özel blok adları için --block kullan. DWG için ölçülü PDF veya DXF iste. İsteğe bağlı bağımlılıklar yoksa elle incele ve kısıtı bildir.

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

- ext için hazard değeri low, medium veya high olur. Türkiye dışında doğrulanmış asgari tam sayıyı required_count olarak gir. agent_basis alanında yangın sınıfını ve madde seçiminin dayanağını açıkla.
- cab için limit_m doğrulanmış kullanılabilir serim mesafesidir ve gerçek hose_length_m değerini aşamaz. Grup başına doğrulanmış ihtiyatlı bir erişim değeri kullan. Türkiye için semi_rigid tipinde 30 m, flat tipinde 20 m azami hortum boyu denetlenir. Varsayımsal su atış menzili ekleme. reels yalnız makarası doğrulanan veya projede makara öngörülen yerleri içersin. runs her komşu dolap çiftini içeren sıralı ve bağlantılı düğüm zincirleridir. Dalları ve alternatif hatları dahil et. Ölçüm yöntemini kaydet. Türkiye'deki istisna için sprinkler_protected, fire_service_outlets_on_floors ve extended_spacing_verified birlikte true olmalıdır. Diğer ülkelerde yerel sınırları doğrula.
- coverage.json içinde before ve after_if_installed durumlarını karşılaştır. Algoritma önce kapsanmayan yol uzunluğunu, sonra adet eksiğini veya dolap aralığı aşımını azaltır. Bağlantıların iç noktalarını da sınar. Tek dolapta çiftler arası mesafe hesaplanamaz. O dolabın erişimini ve bölüm kapsamını ayrıca denetle. Kalan açıkları, eksik adedi ve aralık ihlallerini bildir. Öneri yöntemi en az cihazı veya mevzuata uygunluğu garanti etmez.
- review.svg içinde ext-existing, ext-proposed, ext-gaps, cab-existing, cab-proposed ve cab-gaps birbirinden bağımsızdır. Mor ilk erişim açığı, turuncu kalan açıktır. Adet ve aralık bulguları JSON'dadır. Ayrı lejantları ve cihaz kimliklerini ekle. existing-draft.svg önerileri, açıkları ve hesaba katılmayan cihazları içermez. Kullanılamayan cihazları teknik envanterde tut. Katmanları, çakışmaları, saha simgelerini ve baskı boyutunu kontrol et. Teknik öneri paftasını asma. Montaj doğrulaması, yetkili son kontrol ve mühendis onayı gerekir.

Simge kaynakları [F001](https://commons.wikimedia.org/wiki/File:ISO_7010_F001.svg) · [F002](https://commons.wikimedia.org/wiki/File:ISO_7010_F002.svg) · Wikimedia Commons, MaxxL et al. Dosya sayfalarında kamu malı olarak belirtilmiştir. F001'e ölçekleme için viewBox eklendi.

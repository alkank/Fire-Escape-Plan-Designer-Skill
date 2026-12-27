# Manuel yangın ihbar butonları

Tüm kurulu butonları confirmed, kullanılabilirliği doğrulananları credited listesine yaz. credited verilmezse yazılım kurulu cihazları kullanılabilir varsayar. Erişilemediği belirtilen veya kaçış yolu dışında kalan butonlar yalnızca inceleme envanterinde tutulur.

## 1. Uygulanacak kurallar

Önce [ölçülü plan kontrolünü](workflow.tr.md) tamamla. Ülkeyi, kullanım türünü, yüksek bina sınıfını, mevcut bina durumunu, kat sayı ve alanlarını belirle. Yürürlükteki resmî metni, özel hükümleri ve proje şartlarını doğrula. ISO 23601 pano tasarımını, F005 manuel yangın ihbar butonunun gösterimini ilgilendirir. Yerleşim mesafesini bunlardan türetme.

Türkiye’de [BYKHY madde 75/2](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=39) ve mevcut bina hükümlerini incele. Konutlar dahil yüksek binalarda, konut dışı dört kattan fazla binalarda ve konut dışı iki ila dört katlı, kat alanı 400 m² üzerindeki binalarda zorunluluk koşullarını kontrol et. Buradan tek başına muafiyet çıkarma. Kaçış yolu üzerinde görünürlük, kolay erişim ve yerden 110–130 cm montaj yüksekliğini denetle. Kattaki her noktadan aynı kattaki butona yatay erişim için en fazla 60 m sınırını kontrol et. Engelli veya yaşlı kullanıcılar için daha kısa mesafe gerekebilir. Seçilen sınırı ve gerekçeyi kaydet. Diğer ülkelerde doğrulanan yerel değeri kullan. Sınır bilinmiyorsa sayısal öneriyi beklet. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.

## 2. Otomatik tarama

Beceri dizininden çalıştır. Bağımlılıklar kuruluysa doğrudan Python kullanabilirsin. Analiz aracı yalnızca Python 3 gerektirir. Sonuçlar için yeni klasör seç.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.png --template crop.png
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --block FA_MCP
python scripts/call_points.py floor.json base.svg results
```

[Tarayıcı](../scripts/find_call_points.py) doğrulanmamış JSON adayları verir. PDF'de her sayfayı ayrı tara. Koordinatlar sol üstten piksel, varsayılan çözünürlük 150 dpi'dır. DXF sonuçları model uzayı koordinatlarıdır. Doğrudan blok ve metin taramasına ek olarak iç içe blokları, gizli katmanları ve paftaları incele. DWG için ölçülü DXF veya PDF aktarımı kullan. PNG, JPEG ve PDF'de hazır F005'i veya lejanttan sıkı kırpılmış gerçek simgeyi eşleştir. --low ve --high ile piksel genişliği aralığını, --score ile benzerlik eşiğini ayarla. Dönük, örtüşen, siyah beyaz veya kaçırılan simgeleri elle incele. Sıfır eşleşme cihaz yokluğunu kanıtlamaz.

Lejant, açıklama, tekrarlı tespit, dedektör, acil durdurma ve söndürücü işaretlerini ayır. Her aday için sayfa, konum, cihaz kodu ve kanıt kaydet. Güncel saha envanteriyle doğrulananları confirmed listesine al. Belirsizleri panoya taşıma, ayrı bildir. Kırpma, ölçek ve dönüşü plana uygulandığı şekilde koordinatlara uygula. Piksel değerlerini doğrudan SVG'ye yazma.

## 3. Tek katlı analiz girdisi

[Analiz aracının](../scripts/call_points.py) JSON girdisini her kat için ölçülü kaynaktan oluştur. Aşağıdaki değerler yalnızca veri yapısını gösterir. Tümünü projeye göre değiştir.

```json
{
  "country":"TR","lang":"tr","floor":"L1","drawing":"A paftası, rev 3",
  "dimensions":"A-B ve B-C çizimde ölçüldü, metre",
  "rule":"BYKHY 75(2), uygulanabilirliği doğrula","limit_m":60,
  "verified_network":true,"review_label":[15,40],
  "nodes":{"A":[30,95],"B":[115,95],"C":[200,95]},
  "links":[["A","B",70],["B","C",70]],
  "confirmed":["A","C"],"eligible":["B"],"escape_route":["A","B","C"],
  "site_checks":{"A":{"height_cm":120,"visible":true,"accessible":true}}
}
```

- Kendi ürettiğin güvenilir, temiz SVG altlığında guides yerine gerçek çizimi yerleştir. Taslak ve yapay zekâ notlarını koru. viewBox başlangıcı 0 0 ve birim mm olsun. Eski buton çizimlerini hariç tut. review_label için boş yer ayır.
- nodes benzersiz kimlikleri paftada mm olarak x,y ile eşler. Yolu dönüş, kapı, kavşak, buton ve olası montaj noktalarında böl. links çift yönlü düz yürüyüş parçalarıdır. Yatay uzunlukları metre olarak gir. Duvar, kilitli kapı, kat veya tek yön kısıtı üzerinden bağlantı kurma. Odaların en uzak noktalarını, çıkmazları ve tüm dalları dahil et. Kopuk veya erişilemeyen bölümleri ayrıca bildir. Ancak geometri, kapsam, ölçü ve birimleri doğruladıktan sonra verified_network değerini true yap. Ağ tek başına bütün alanın kapsandığını kanıtlamaz.
- Ajan belgeli kaçış yollarında kavşak ve çıkış yaklaşımları dahil olası montaj noktalarını belirler. Montaj yüzeyini, görüşü, erişimi ve yerel kısıtları kontrol ettikten sonra uygun adayları eligible ve escape_route içine al. Belirsiz konumları ele. confirmed doğrulanmış mevcut cihazlardır. Kullanım dışı veya erişilemeyenleri hesaba katma, ayrıca kaydet. site_checks içine ölçülen yükseklik, görünürlük ve erişim bilgilerini gir. Eksikler beklemede kalır. Rota dışında kalanları ve olumsuz sonuçları raporla. Gerekiyorsa erişilebilir yolları ayrı analiz et.

## 4. Çıktılar

- coverage.json mevcut ve varsayımsal durumu karşılaştırır. Çok kaynaklı Dijkstra her parçanın iki ucundan yürüyüş mesafesiyle iç noktaları da inceler. Açık aralıklar ilk düğümden itibaren metredir. null bağlantı yokluğudur. Kapsanmayan uzunluk kat alanını göstermez. Her adımda en fazla ek yol uzunluğunu kapsayan aday seçilir. En az sayıda cihaz garantisi yoktur. Kalan boşlukları ve gerekirse ek aday ihtiyacını bildir.
- review.svg dosyasında mcp-existing mevcut, mcp-proposed kesikli çerçeveli ve etiketli öneri, mcp-gaps ise kapsama boşluklarıdır. Mor ilk durumu, turuncu kalan açığı gösterir. Bu teknik paftayı asma. existing-draft.svg öneri ve analiz katmanlarını içermez. Mevcut cihazlar için F005'i lejanta ekle. Teknik pafta açıklamalarını ayrı yerleştir. İki görünümü de açarak çakışma, baskı boyutu ve yönü denetle. Gerektiğinde bağlantı çizgisiyle simgeyi taşı. Düzenlenebilir katmanları koru ve istenirse ayrı PDF'ler üret.
- Önerilen cihazı montajı ve saha doğrulaması belgelenene kadar mevcut sayma. Yetkili son kontrol ve mühendis onayı gerekir. Dayanak, varsayım ve eksikleri raporla.

[Simge](../assets/F005.svg) kaynağı [ISO 7010 F005.svg](https://commons.wikimedia.org/wiki/File:ISO_7010_F005.svg) · MaxxL, Maxi123ID, Clemenspool · Wikimedia Commons. Kamu malı olarak işaretlenmiştir. Sahadaki işareti, baskı rengini ve ilgili standart baskısını ayrıca doğrula.

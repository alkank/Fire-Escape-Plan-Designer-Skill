# Yangın alarm sirenleri ve flaşörleri

Ölçülü plan, milimetre birimli temiz SVG ve çıktı hazırlığı için [ekipman akışını](ekipman.md) izle. Türkiye için [Madde 81](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5), ilgili standartlar, erişilebilirlik, kullanım ve yatak alanları, uyarı bölgeleri ve istisnaları incele. Onaylı ölçütleri rule alanına yaz. FS ve VAD proje simgeleridir. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.

1. siren ve strobe taramalarını ayrı çalıştır. DWG'yi önce ölçülü DXF veya PDF'ye dönüştür. Farklı görsel simgeler için --template ile kırpılmış lejant örneği ver. Eşleşmeleri lejant, cihaz listesi ve sahayla doğrula. Lejantı, tekrarlı yazıları ve ilgisiz ikaz lambalarını ele. Birleşik cihazı her iki modele aynı kimlik ve koordinatla ekle. Çakışan simgeleri marker_mm ile kaydır. Metrajda birleşik cihazı bir kez say.
2. Kurulu cihazları confirmed, çalışır durumda olduğu doğrulananları credited listesine al. Veri eksikse mode için inventory, eligible için [] kullan. points, checks ve sites_screened alanlarını çıkar. Bu durumda kapsama hesaplanmaz.
3. Açık kalan kullanım alanlarına yakın uygun montaj yüzeylerinde adaylar üret. Yükseklik, yön, engeller, erişim, bölgesel tetikleme, eşzamanlı çalışma, elektrik yükü, yedek besleme ve uyumluluğu doğruladıktan sonra eligible listesini oluştur ve sites_screened alanını etkinleştir. Uzak odalar ve kapalı kapı koşulları dahil kritik kontrol noktalarını pafta milimetresiyle tanımla. Farklı senaryoları ayrı çalıştır.
4. Sirenlerde kayıpları içeren ölçülmüş veya doğrulanmış tahmini dinleyici seviyesini gir. Kaynağı, tonu, ölçüm yüksekliğini ve koşulları basis alanında belirt. Her cihaz tek başına min_dba ile ambient_dba + margin_db değerlerinden büyük olanına ulaşmalıdır. Katalogdaki çıkış seviyesini dinleme noktası değeri olarak kullanma. Toplam ses düzeyini, üst sınırları ve devreye alma ölçümlerini ayrıca doğrula. Türkiye için her noktada height_m değerini 1,5 m olarak doğrula. space alanında sleep, bath, shower veya other kullan. Ortamın en az 15 dBA üzerini ve uyuma, banyo ve duş alanlarında en az 75 dBA düzeyini kontrol et. Kullanılabilir ve aday her sirenin 3 m ses düzeyini level_3m_dba alanına gir (75–120 dBA). Veri eksikse envanter modunu kullan.
5. Flaşörlerde height_m yüksekliğindeki noktayı [ürün kapsama hacmi](https://www.eaton.com/gb/en-gb/products/safety-security-emergency-communications/alarms-and-signaling-devices/en-54-23-specifying-tool.html), montaj sınıfı, yön, görüş engelleri ve ortam ışığı açısından kontrol et. Modeli, ayarları ve dayanağı basis alanına yaz. Üç koşulun da sağlanması gerekir. Senkronizasyonu ayrıca kontrol et. Ses düzeyinden veya mesafeden görsel kapsama çıkarma.
6. Verisi bilinmeyen cihaz ve nokta çiftlerini boş bırak. Yazılım önce doğrulanmış cihazları değerlendirir. Ardından en çok açık noktayı karşılayan adayı seçerek ilerler. coverage.json içinde before ve after_if_installed aşamalarında flags açık noktaları, pending ise etkin cihazlar için kanıt eksiği olan açık noktaları gösterir. Sonuç yalnızca incelenen noktalar için geçerlidir. Birleşik önerileri uzlaştırıp tüm tasarımı yetkili mühendise kontrol ettir. review.svg ile existing-draft.svg dosyalarını ayrı tut. Kullanıcı planına yalnızca kapsam gerektiriyorsa doğrulanmış cihazları ekle.

## Yazılım testi

Aşağıdaki değerleri tasarım ölçütü olarak kullanma. Diziyi models.json olarak kaydet. Skill klasöründen yeni bir sonuç diziniyle çalıştır. C sireni ve D flaşörü ayrı öneri katmanlarına eklenir. Mevcut birleşik cihaz A her iki envanterde görünür.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind siren --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind strobe --block VAD_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"siren","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","sites_screened":true,
  "nodes":{"A":[60,90],"C":[100,90],"P":[95,110]},"review_label":[45,150],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "level_3m_dba":{"A":86,"C":90},
  "points":{"P":{"height_m":1.5,"space":"other","ambient_dba":55,"margin_db":15,"min_dba":65}},
  "checks":{"A":{"P":{"received_dba":69,"basis":"test"}},
            "C":{"P":{"received_dba":70,"basis":"test"}}}
},{
  "kind":"strobe","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","sites_screened":true,
  "nodes":{"A":[60,90],"D":[140,90],"Q":[140,110]},"review_label":[45,150],
  "marker_mm":{"A":[75,90]},"confirmed":["A"],"credited":["A"],"eligible":["D"],
  "points":{"Q":{"height_m":1.5}},
  "checks":{"A":{"Q":{"inside_volume":true,"clear_view":false,"ambient_ok":true,"basis":"test"}},
            "D":{"Q":{"inside_volume":true,"clear_view":true,"ambient_ok":true,"basis":"test"}}}
}]
```

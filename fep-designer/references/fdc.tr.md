# İtfaiye su verme bağlantıları

Ölçülü vaziyet planı ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. FDC, itfaiyenin söndürme sistemine dışarıdan su basmasını sağlayan bağlantının proje simgesidir.

1. Ölçüleri ve ölçeği doğrula. DWG'yi önce ölçülü DXF veya PDF'ye dönüştür. Blokları, yazıları ve görüntüleri tara. Özel simgeler için --template kullan. Her adayı lejant, tesisat şeması ve saha envanteriyle karşılaştır. Lejant örneklerini, tekrarları, hidrantları ve su alma ağızlarını ele. Kurulu cihazları confirmed, kullanılabilirliği doğrulananları credited listesine al.
2. Türkiye için [Madde 97 ve 166](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5&mevzuatTur=21) kapsamını rule alanına kaydet. Madde 97 yüksek binaları, oturma alanı 1.000 m²'yi geçen veya cephe genişliği 75 m'yi aşan binaları ele alır. Mevcut binalarda karar vermeden önce Madde 166'nın özel koşullarını incele. Kapsam ve onaylı proje gereksinimleri doğrulandığında applicability_verified alanını etkinleştir. Yazılım bu kararı girdi olarak alır. Veri eksikse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.
3. required içinde bağımsız olarak doğrulanmış her bağlantı ihtiyacı için ayrı kayıt oluştur. Anahtarı inceleme noktasına bağla. Her cihazın karşıladığı ihtiyacı serves ile belirt. Aynı sistem için birden çok bağlantı gerekiyorsa ayrı anahtarlar kullan. Beslenen hattı, montajı, kullanım açıklığını, görünürlüğü, araç konumunu ve saha uygunluğunu doğrula. Kanıtı basis alanına yaz. Yakınlıktan tesisat bağlantısı çıkarma.
4. Bu kontrollerden sonra erişilebilir cephelerde eligible adayları oluştur. Onaylı araç çalışma konumlarını apparatus alanına yaz. Araçtan bağlantılara ölçülmüş çift yönlü links güzergâhlarını metre olarak gir. Dönüşlerde böl, engelleri dolaş, geçilemeyen kesimleri çıkar. Doğrulamadan sonra verified_network ve sites_screened alanlarını etkinleştir. Geçerli sınırı limit_m alanına yaz. Türkiye için en fazla 18 m erişim, en az 100 mm nominal çap, iki adet 65 mm Storz rakor, çek valf ve çek valf ile bağlantı arasında otomatik boşaltma düzenini kontrol et. Diğer ülkelerde yerel koşulları kaydet ve local_spec_verified alanını doğrula.
5. coverage modunda erişim doğrulanmış en kısa yoldan hesaplanır. Karşılanmayan her ihtiyaç için kontrolleri geçen en yakın aday önerilir. coverage.json içinde distance_m, issues, excluded ve before/after_if_installed aşamalarındaki missing listelerini incele. Halkalar karşılanmayan ihtiyaçları ve yeni öneri sonrasında bile incelenmesi gereken mevcut bağlantıları gösterir. review.svg içinde fdc-existing, fdc-proposed ve fdc-gaps katmanlarını denetle. existing-draft.svg yalnızca kontrolleri geçen kullanılabilir cihazları içerir. Envanter modunda verilen credited listesi esas alınır.
6. Lejantı, yazıları ve simge çakışmalarını kontrol et. Hidrolik hesabı, uyumluluğu, montajı ve saha deneylerini ayrıca doğrula. Kullanımdan önce yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni sonuç dizini kullan. İki bağımsız bağlantı ihtiyacı yalnızca bu test için varsayılmıştır. A doğu hattını besler. Batı hattı için T konumundan 18 m uzaklıktaki C önerilir.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py site.pdf --kind fdc --page 1
uv run --with ezdxf python scripts/find_call_points.py site.dxf --kind fdc --block FDC_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"fdc","country":"TR","lang":"tr","floor":"SITE","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"applicability_verified":true,"limit_m":18,
  "apparatus":["T"],"required":{"east":"A","west":"C"},
  "nodes":{"T":[130,100],"A":[190,100],"C":[40,100]},
  "links":[["T","A",12],["T","C",18]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"serves":"east","clear":true,"system_verified":true,"basis":"test",
         "dn_mm":100,"storz_65_count":2,"check_valve":true,"automatic_drain":true},
    "C":{"serves":"west","clear":true,"system_verified":true,"basis":"test",
         "dn_mm":100,"storz_65_count":2,"check_valve":true,"automatic_drain":true}
  }
}]
```

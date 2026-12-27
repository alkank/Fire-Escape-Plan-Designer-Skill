# Dış yangın hidrantları

Ölçülü vaziyet planı ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. HYD proje simgesidir. Asılacak planda mevcut cihazları yalnızca onaylı kapsam gerektiriyorsa göster.

1. Ölçeği, binaları, kapıları, engelleri, itfaiye yollarını ve su alma noktalarını doğrula. DWG'yi önce ölçülü DXF veya PDF'ye dönüştür. Özel simgeler için --template ile kırpılmış lejant örneği ver. Her eşleşmeyi lejant, altyapı projesi ve saha kayıtlarıyla karşılaştır. Lejantları, notları, yangın dolaplarını, su verme bağlantılarını ve tekrarları ele. Kurulu hidrantları confirmed, kullanılabilirliği doğrulananları credited listesine al.
2. Türkiye için [Madde 95](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5&mevzuatTur=21#page=17) kapsamında uygulanabilirliği ve risk sınıfını doğrula. Yazılım aralık kontrolünde çok riskli (very_high) 50 m, riskli (high) 100 m, orta riskli (medium) 125 m ve az riskli (low) 150 m değerlerini üst sınır olarak kullanır. Daha sıkı proje koşullarını kaydet. Normal şartlardaki ortalama 5–15 m bina mesafesini incele. Ölçüyü building_m, önerilerdeki istisnanın gerekçesini offset_basis alanına yaz. Yerüstü tipini, itfaiye aracının yaklaşımını ve bağlantı açıklığını doğrula. Diğer ülkelerde yerel proje koşullarını kullan. regulation 2026 ise sınırlar yüksek (high) 50 m, orta (medium) 100 m, düşük (low) 150 m'dir, very_high sınıfı yoktur ve bina mesafesi 3–15 m'dir (2026, m.97).
3. Uzun aralıklar ve erişim açıkları yakınında aday noktalar oluştur. Araç manevrasını, darbe korumasını, bağlantı açıklığını, borulama olanağını, bakım erişimini ve adayların birlikte uygulanabilirliğini kontrol et. Ardından eligible, site_checks ve sites_screened alanlarını doldur. Veri yetersizse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. Kullanılamayan hidrantları sadece inceleme envanterinde tut.
4. coverage modunda her seferinde doğrulanmış tek bir kapalı bina çevresi kullan. Tüm hidrant ve aday noktalarını içeren sıralı perimeter listesinde ilk noktayı tekrarlama. Kapanış dahil çift yönlü links uzunluklarını metre olarak gir. Dönüşlerde ve yol ayrımlarında hatları böl. Geçilemeyen engellerin üzerinden bağlantı kurma. Projenin bu çevre ölçüm yöntemini kabul ettiğini doğrula. Diğer hortum yollarını ek bağlantı olarak tanımla. Güzergâhları doğruladıktan sonra verified_network alanını etkinleştir. Çevre açıksa veya eksikse envanterle yetinip ayrı inceleme iste.
5. Kullanılabilir hortum uzunluğunu bağımsız veriden limit_m alanına, dayanağını reach_basis alanına yaz. Yazılım önce çevredeki aralık aşımını, ardından erişilemeyen yol uzunluğunu azaltan adayları seçer. Açıklar kalabilir. coverage.json içinde before ve after_if_installed sonuçlarını karşılaştır. hydrant-gaps katmanındaki geniş bantlar aralık aşımlarını, kesikli çizgiler erişilemeyen yolları gösterir. Mor ilk durumu, turuncu kalan sorunları belirtir. excluded ve offset_review listelerini ayrıca incele.
6. review.svg içinde hydrant-existing ve hydrant-proposed katmanlarını denetle. existing-draft.svg yalnızca kullanılabilirliği doğrulanan cihazları içerir. Açık kalmaması sadece modellenen yollar için geçerlidir. Gerekli debi, basınç, eşzamanlı talep, su kaynağı, borulama, kesme vanaları ve saha deneylerini ayrıca doğrula. Yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni sonuç dizini kullan. Örnek değerler tasarım varsayımı değildir. A mevcut kalır ve C önerilir. 160 m çevre iki adet 80 m aralığa bölünür.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py site.pdf --kind hydrant --page 1
uv run --with ezdxf python scripts/find_call_points.py site.dxf --kind hydrant --block HYD_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"hydrant","country":"TR","lang":"tr","floor":"SITE","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"risk":"high","spacing_m":100,
  "limit_m":40,"reach_basis":"test","perimeter":["A","B","C","D"],
  "nodes":{"A":[50,60],"B":[130,60],"C":[130,140],"D":[50,140]},
  "links":[["A","B",40],["B","C",40],["C","D",40],["D","A",40]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"vehicle_access":true,"connection_clear":true,"above_ground":true,"building_m":8,"basis":"test"},
    "C":{"vehicle_access":true,"connection_clear":true,"above_ground":true,"building_m":9,"basis":"test"}
  }
}]
```

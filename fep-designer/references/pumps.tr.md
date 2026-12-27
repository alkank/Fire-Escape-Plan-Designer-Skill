# Yangın pompası grupları

Ölçülü plan ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. FP proje simgesidir. Her çalıştırmada tek bağımsız pompa grubu ve talep senaryosu incele. Farklı şebekeleri ve basınç bölgelerini ayrı tut.

1. Ölçeği doğrula. Gerekiyorsa DWG'yi ölçülü DXF veya PDF'ye dönüştür. Blok, yazı ve simgeleri tara. Özel simgeler için --template ile kırpılmış lejant örneği kullan. Tesisat şeması, etiket, cihaz listesi ve sahayla karşılaştır. Oda adlarını, panoları, tekrarları ve kullanım suyu pompalarını ele. Kurulu cihazları confirmed, kullanılabilirliği doğrulananları credited listesine yaz. Ana (duty), yedek (standby) ve jokey (jockey) görevlerini lejantta belirt. Jokey pompasını söndürme debisine katma.
2. Onaylı talep, pompa eğrisi veya saha kanıtı eksikse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. Bu durumda kapasite ve öneri üretilmez. Talebi yalnızca çizimden türetme.
3. coverage modunda demand_lpm ve required_head_m değerlerini hidrolik projeden al. Çalışma noktasını ve eğri kaynağını basis alanında belgele. Her pompanın aynı basma yüksekliğinde (m) kullanılabilir debisini L/dak cinsinden gir. Sistem eğrisi ve emiş koşullarına göre tekli ve paralel çalışmayı doğruladıktan sonra parallel_operation_verified alanını etkinleştir. Farklı koşullardaki etiket debilerini toplama.
4. Türkiye için [Madde 93'ü](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) incele. Yazılım kapalı vana basma yüksekliğinin anma değerinin en fazla %140'ı, %150 debideki yüksekliğin en az %65'i ve gerekli basınçta hesaba katılan debinin anma debisinin en fazla %130'u olmasını kontrol eder. Tek ana pompa için anma debisi ve yüksekliği aynı, çalışma debisi yeterli yedek arar. Birden çok ana pompa için hem anma hem çalışma debileri üzerinden en az yarı kapasite yedek arar. Bu ihtiyatlı ön kontroller mühendis değerlendirmesi gerektirir. Diğer ülkelerde minimum_standby_lpm değerini gir ve yerel koşulları ayrıca doğrula. regulation 2026 ise hesaba katılan debi anma debisinin %150'sine kadar çıkabilir (2026, m.95).
5. Ölçülü pompa odası ve boru yerleşiminden eligible adayları oluştur. Bakım ve söküm alanı, emiş, enerji güvenilirliği ve bağımsızlığı, yardımcı vanalar, ayrı panolar ve basınç anahtarlarını incele. Havalandırma, drenaj, acil aydınlatma ve tahrik tipine göre sıcaklık koşullarını doğrula. access, suction, power, controls, room ve sites_screened alanlarını kanıta göre doldur. Her seçenekte cihazların birlikte uygulanabilirliğini denetle.
6. Birlikte kullanılabilecek ek pompa gruplarını tercih sırasıyla options içine aday kimlik listeleri olarak yaz. Mevcut kapasite veya yedek yetersizse yazılım tüm kontrolleri geçen ilk grubu seçer. Ayrı seçenekleri birleştirmez. Her çalışma ve arıza senaryosunu tekrar kontrol et. Açık kalan ihtiyacı review_node konumunda göster. coverage.json içinde excluded, issues, before ve after_if_installed alanlarını incele.
7. review.svg içinde pump-existing, pump-proposed ve pump-gaps katmanlarını kontrol et. Halkalar hesaba alınmayan cihazları ve kalan kapasite sorunlarını gösterir. coverage modunda existing-draft.svg yalnızca kontrolleri geçen kullanılabilir cihazları içerir. Yazıları ve çakışmaları denetle. Hidrolik hesap, birleşik performans, su kaynağı ve saha deneylerini ayrıca doğrula. Yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni sonuç klasörü kullan. Değerler yalnızca test içindir. A mevcut kalır ve B yedek olarak önerilir.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py plant.pdf --kind pump --page 1
uv run --with ezdxf python scripts/find_call_points.py plant.dxf --kind pump --block FP_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"pump","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"parallel_operation_verified":true,"review_node":"R",
  "demand_lpm":1000,"required_head_m":60,
  "nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "pumps":{
    "A":{"role":"duty","basis":"test","access":true,"suction":true,"power":true,
         "controls":true,"room":true,"rated_lpm":1000,"at_head_lpm":1000,
         "at_head_m":60,"rated_head_m":60,"shutoff_m":72,"head_150_m":42},
    "B":{"role":"standby","basis":"test","access":true,"suction":true,"power":true,
         "controls":true,"room":true,"rated_lpm":1000,"at_head_lpm":1000,
         "at_head_m":60,"rated_head_m":60,"shutoff_m":72,"head_150_m":42}
  }
}]
```

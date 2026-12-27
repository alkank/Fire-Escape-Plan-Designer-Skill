# Yangın su depoları

Ölçülü çizim ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. FWT proje simgesidir. Her çalıştırmada tek bir doğrulanmış besleme şebekesi ve talep senaryosu incele. Farklı şebekelerin hacimlerini toplama. Ortak depoyu iki kez sayma.

1. Ölçüleri doğrula. Gerekiyorsa DWG'yi ölçülü DXF veya PDF'ye dönüştür. Her paftayı tara. Özel simgeler için --template ile kırpılmış lejant örneği ver. Eşleşmeleri depo listesi, kesitler, tesisat şeması ve saha kayıtlarıyla doğrula. Tekrarlı etiketleri, lejantı ve yalnızca kullanım suyu sağlayan depoları ele. Kurulu depoları confirmed, kullanılabilirliği doğrulananları credited listesine ekle.
2. Talep, depo seviyeleri veya bağlantılar belirsizse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. Plan alanından veya pompa etiketinden depo hacmi türetme.
3. coverage modunda talep dayanağını demand.basis alanında belgele. Hidrolik hesap varsa method için hydraulic ve onaylı required_m3 değerini kullan. Türkiye için [Madde 91–92 ve Ek 8](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) kapsamında kaynak güvenilirliğini, şebeke yeterliliğini ve istisnaları denetle. Birleşik sistem (combined) veya yalnız dolap (cabinet_only) ön hesabında preliminary yöntemine doğrulanmış eşzamanlı debi (flow_lpm) ve süreyi (minutes) gir. Yazılım debi ile süreyi çarpıp 1.000'e böler. Düşük, orta ve yüksek tehlike için sırasıyla en az 30, 60 ve 90 dakikayı kontrol eder. Birleşik debileri ve yalnız dolap kullanılan yapılardaki istisnaları ayrıca doğrula.
4. Türkiye'de yalnız çevre hidrantı (hydrant_only), özel dış hidrant (special_hydrant) ve diğer sistemlerde (other) hidrolik sonucu kullan. İlk iki durumda sırasıyla 171 m³ (1.900 L/dak ve 90 dakika) ve 342 m³ (Madde 7/12 kapsamında 5.700 L/dak ve 60 dakika) hacim alt sınırları kontrol edilir. Debi ve süreyi ayrı ayrı doğrula. Diğer ülkelerde yerel koşulları ve teknik dayanağı kaydet. regulation 2026 ise hydrant_only için hazard da gerekir, alt sınır low için 57, medium için 114, high için 171 m³ olur (2026, m.94).
5. Her fiziksel depoyu bir kez kaydet. gross_m3 toplam hacim, fire_m3 kayıplar düşülmeden önce yangına ayrılan rezerv, unusable_fire_m3 ise yalnızca bu rezervin çekilemeyen kısmıdır. Son iki değerin farkını hesaba kat. Gerçek su seviyelerini, emiş sınırlarını, başka kullanımlardan ayrımı, pompa bağlantısını, eşzamanlı kullanılabilirliği ve bakım senaryolarını doğrula. Kayıpları iki kez düşme. Doğrulanmamış dolum debisini hesaba katma.
6. Ölçülü yerleşimden eligible adayları oluştur. Taşıyıcı sistem uygunluğunu, erişimi, bakım boşluklarını, emişi ve bağlantıları incele. Kontrol alanlarını işaretlemeden önce basis içine kanıtı yaz. İnceleme sonrasında network_verified ve sites_screened alanlarını etkinleştir. Birlikte uygulanabilen ek depo gruplarını tercih sırasıyla options listesine gir. Yazılım açığı tamamen kapatan ilk grubu önerir. Alternatifleri birleştirmez.
7. coverage.json içinde before ve after_if_installed sonuçlarını, usable_m3, shortfall_m3, issues ve excluded alanlarını incele. review.svg içinde tank-existing, tank-proposed ve tank-gaps katmanlarını denetle. Halkalar elenen depoları ve review_node konumundaki rezerv açığını gösterir. coverage modunda existing-draft.svg yalnızca kontrolleri geçen kullanılabilir depoları içerir. Açığın sıfır olması sadece hacim hesabını doğrular. Hidrolik ve statik hesapları, saha doğrulamasını ve yetkili mühendis onayını ayrıca iste.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni sonuç klasörü kullan. Değerler yalnızca test içindir. Talep 120 m³, A'nın kullanılabilir rezervi 90 m³'tür. Kalan 30 m³ için B önerilir.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py site.pdf --kind tank --page 1
uv run --with ezdxf python scripts/find_call_points.py site.dxf --kind tank --block FWT_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"tank","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"network_verified":true,"review_node":"R",
  "demand":{"method":"preliminary","system":"combined","hazard":"medium",
            "flow_lpm":2000,"minutes":60,"basis":"test"},
  "nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "tanks":{
    "A":{"gross_m3":150,"fire_m3":100,"unusable_fire_m3":10,"basis":"test",
         "protected_reserve":true,"connected":true,"suction":true,"access":true,"structure":true},
    "B":{"gross_m3":35,"fire_m3":35,"unusable_fire_m3":5,"basis":"test",
         "protected_reserve":true,"connected":true,"suction":true,"access":true,"structure":true}
  }
}]
```

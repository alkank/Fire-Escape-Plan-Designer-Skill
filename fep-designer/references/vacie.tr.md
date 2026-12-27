# Acil anons santralleri

Ölçülü çizim ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. VACIE proje simgesidir. Her modelde tek bir koordineli santral ağını değerlendir.

1. Ölçeği doğrula. DWG'yi önce ölçülü DXF veya PDF'ye dönüştür. Simgeleri, blokları ve yazıları tara. Gerekiyorsa --template ile kırpılmış simge ver. Her eşleşmeyi ekipman listesi, kabin yerleşimi, bağlantı şeması ve sahayla doğrula. Lejant örneklerini, sıradan genel yayın kabinlerini, yangın alarm panellerini ve mikrofon istasyonlarını ayır. Birleşik sistemlerde iki işlevi de doğrula ve fiziksel donanımı iki kez sayma. Kurulu cihazları confirmed, kullanılabilirliği doğrulananları credited listesine ekle.
2. Türkiye için [Madde 81](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) kapsamında zorunluluğu, otomatik mesajları, yangın merkezinden canlı anonsu, tahliye aşamalarını ve acil yayın sırasında normal yayınların otomatik devre dışı kalmasını incele. Alarm arayüzü, arıza izleme, yedek besleme, erişim, soğutma, kablo yolları ve kabin alanını doğrula. Dayanakları basis alanına kaydet. Yazılım bu kontrolleri proje verilerinden okur. Fiziksel işlev testi ayrıca gerekir. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.
3. Yönlendirme, kapasite veya aday konumlar doğrulanmamışsa mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. coverage modunda hat kimliklerini [hoparlör incelemesiyle](speakers.tr.md) eşleştir. Her hattın toplam hoparlör güç kademesi yükünü load_w alanına gir. Anons bölgesini ve bu paftadaki inceleme noktasını belirt. Aynı donanımı kullanan diğer katları ve yükleri dahil et. Simge sayısından güç tahmini yapma.
4. Her santrali kendisine ayrılan amplifikatörlerle birlikte modelle. Gerekli paylar düşüldükten sonraki kullanılabilir gücü available_w, çıkış sınırlarını outputs_w ve bölge kapasitesini max_zones alanına gir. Ortak veya yedek gücü iki kez sayma. Paylaşımlı, yedekli veya dinamik anahtarlanan çıkışlar için ayrıca mühendislik incelemesi iste. scenarios listesine gereken tüm eşzamanlı ve kademeli bölge kombinasyonlarını ekle. Devreye girme matrisini doğruladıktan sonra routing_verified alanını etkinleştir.
5. Ölçülmüş montaj alanlarından eligible adaylarını oluştur. sites_screened alanını doğrula. routes içinde bağlı her hattı bir santral ve bir çıkışa ata. Her çıkış için tek bir toplam hat yükü kullan. Her seçenekte yeni bağlantıların tamamını, eklenecek cihaz kimliklerini ve uyumluluk doğrulamasını belirt. Mevcut düzende eksik varsa yazılım tüm kontrolleri geçen ilk seçeneği önerir. Ayrı seçenekleri birleştirmez.
6. coverage.json içindeki before, trials ve after_if_installed sonuçlarında eksik hatları, etkilenen hatları, sorunları ve senaryo yüklerini incele. review.svg içinde vacie-existing, vacie-proposed ve vacie-gaps katmanlarını denetle. Halkalar etkilenen cihazları ve hat inceleme noktalarını gösterir. existing-draft.svg önerileri ve mevcut durum kontrolünü geçemeyen santralleri içermez. Ortak kaynakları, mesaj iletimini, akustik kapsamayı, akü süresini, arıza senaryolarını ve devreye alma deneylerini ayrıca doğrula. Yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni bir sonuç klasörü kullan. Değerler yalnızca test içindir. A, L1 hattını besler. Öneride eksik L2 hattı B'ye bağlanır. Eşzamanlı aşırı yükü sınamak için mevcut routes alanına "L2":["A","2"] ekle. Tüm bölgeler çalıştığında A'nın 90 W kapasitesine karşılık 110 W yük oluşur.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind vacie --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind vacie --block VACIE_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"vacie","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"routing_verified":true,
  "nodes":{"A":[50,90],"B":[100,90],"P":[50,110],"Q":[100,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],
  "lines":{"L1":{"zone":"east","load_w":60,"point":"P"},
           "L2":{"zone":"west","load_w":50,"point":"Q"}},
  "scenarios":{"all":["east","west"],"east_only":["east"]},
  "controllers":{
    "A":{"basis":"test","access":true,"power_backup":true,"supervision":true,
         "alarm_interface":true,"automatic_message":true,"live_mic":true,
         "emergency_priority":true,"max_zones":2,"available_w":90,"outputs_w":{"1":75,"2":75}},
    "B":{"basis":"test","access":true,"power_backup":true,"supervision":true,
         "alarm_interface":true,"automatic_message":true,"live_mic":true,
         "emergency_priority":true,"max_zones":1,"available_w":60,"outputs_w":{"1":60}}
  },
  "routes":{"L1":["A","1"]},
  "options":[{"add":["B"],"compatible":true,"routes":{"L1":["A","1"],"L2":["B","1"]}}]
}]
```

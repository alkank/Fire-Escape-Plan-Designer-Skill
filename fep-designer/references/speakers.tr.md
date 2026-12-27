# Acil anons hoparlörleri

Ölçülü kat planı ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. VAS proje simgesidir.

1. Ölçeği doğrula. DWG'yi önce ölçülü DXF veya PDF'ye dönüştür. Her paftayı ayrı tara. Özel simgeler için --template ile kırpılmış lejant örneği ver. Eşleşmeleri lejant, hat listesi, acil anons yönlendirmesi ve sahayla karşılaştır. Sirenleri, tekrarları ve acil durum işlevi doğrulanmamış genel yayın hoparlörlerini ele. Kurulu cihazları confirmed, kullanılabilirliği doğrulananları credited listesine ekle.
2. Türkiye için [Madde 81](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) kapsamında zorunluluğu, otomatik mesajları, canlı mikrofonu, acil anons önceliğini ve kademeli tahliyeyi incele. Her etkinleştirme senaryosunu ayrı çalıştır. Görsel uyarıları ayrıca kontrol et. Tarama sonucu nedeniyle siren kaldırma. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.
3. Yönlendirme, akustik veri veya tasarım ölçütleri eksikse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. Yeterli veriyle coverage modunu kullan. Kullanım alanlarını, gürültülü odaları, uzak köşeleri ve kapalı kapı koşullarını örnekle. Anons bölgelerini kontrol et. Montaj, yön, yayılım, oda akustiği ve bakım erişimine göre eligible adayları oluştur. Besleme, yedek güç, hat izleme, uyumluluk ve otomatik acil anons önceliğini doğrula. Ardından sites_screened ve routing_verified alanlarını etkinleştir.
4. Türkiye için 1,5 m yükseklikteki dinleme sonuçlarını gir. Yazılım ortalama ortam sesinin en az 15 dBA üzerini, uyuma alanları, banyo ve duşlarda en az 75 dBA değerini ve daha sıkı proje sınırlarını kontrol eder. Cihazın 3 m seviyesini ayrıca 75–120 dBA aralığında doğrula. Her noktada onaylı asgari konuşma iletim indeksini min_sti alanına gir. [IEC 60268-16](https://webstore.iec.ch/en/publication/26771) gibi projede kabul edilen yöntemle ölçülmüş veya doğrulanmış tahminleri kullan. Ses düzeyinden STI türetme.
5. Mevcut durum (baseline) ve her tam yerleşim seçeneği için dayanağı basis alanına kaydet. İlgili senaryoda etkin tüm hoparlörlerin birlikte oluşturduğu dinleme noktası sonuçlarını gir. Tekil dBA veya STI değerlerini toplama. Eksik ölçümler incelemeye açık kalır. Hoparlör güç kademesini tap_w, diğer yük ve paylar sonrası bağımsız hat bütçesini available_w alanına gir. Ortak amplifikatör kapasitesini, hat kayıplarını ve yedek beslemeyi ayrıca kontrol et.
6. Birlikte uygulanabilir eklemeleri tercih sırasıyla options listesine gir. Modellenen tüm sorunları gideren ilk seçenek önerilir. coverage.json içinde before, trials, after_if_installed, issues ve excluded alanlarını incele. review.svg içinde speaker-existing, speaker-proposed ve speaker-gaps katmanlarını denetle. Halkalar açık kalan dinleme noktalarını ve cihaz sorunlarını gösterir. existing-draft.svg önerileri ve cihaz veya hat denetimini geçemeyen hoparlörleri içermez. Sonuçlar yalnızca örneklenen noktalar için geçerlidir. Mesaj anlaşılırlığını, cihazların çalışmasını ve devreye alma deneylerini sahada doğrula. Yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni bir sonuç klasörü kullan. Eşikler ve ölçümler yalnızca test içindir. A, P noktasında ses düzeyi kontrolünü geçer. A+B seçeneği anlaşılırlık kontrolünü de geçtiği için B önerilir.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind speaker --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind speaker --block VAS_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"speaker","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"routing_verified":true,"available_w":{"L":20},
  "nodes":{"A":[50,90],"B":[100,90],"P":[95,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],
  "points":{"P":{"zone":"Z","space":"other","height_m":1.5,"ambient_dba":55,
                 "margin_db":15,"min_dba":65,"min_sti":0.55}},
  "speakers":{
    "A":{"zone":"Z","line":"L","tap_w":6,"level_3m_dba":84,
         "emergency_priority":true,"compatible":true,"power_verified":true},
    "B":{"zone":"Z","line":"L","tap_w":6,"level_3m_dba":84,
         "emergency_priority":true,"compatible":true,"power_verified":true}
  },
  "baseline":{"basis":"test A","readings":{"P":{"dba":71,"sti":0.42}}},
  "options":[{"add":["B"],"basis":"test A+B","readings":{"P":{"dba":74,"sti":0.62}}}]
}]
```

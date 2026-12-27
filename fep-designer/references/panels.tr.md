# Yangın alarm panelleri

Ölçülü çizim ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. FACP proje simgesidir. Her analizde tek ana panelli bir sistemi değerlendir. Dağıtık sistemlerde veya farklı paftalardaki panellerde envanteri ayrı çıkar ve tüm ağı ayrıca doğrula.

1. Ölçeği kontrol et. Gerekiyorsa DWG'yi ölçülü DXF veya PDF'ye dönüştür. Simge, blok ve yazıları tara. Özel lejantlarda --template ile kırpılmış simge kullan. Her adayın görevini lejant, alarm şeması ve saha kayıtlarıyla doğrula. Lejantı, tekrarları, ilgisiz panoları ve ihbar butonlarını ele. Kurulu cihazları confirmed, kullanılabilirliği doğrulananları credited listesine al. Basılı lejantta ana (main), tali (secondary) ve tekrarlayıcı (repeater) panel görevlerini belirt.
2. Konum, kapasite veya personel verileri eksikse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. Oda adından personel bulunduğu sonucunu çıkarma. Öneri için doğrulanmış çalışma takvimi gerekir.
3. Türkiye için [Madde 76–80](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) kapsamını incele. Kolay erişilebilir zemin kat konumlarına öncelik ver. Ana paneli kimin izlediğini ve personelin olmadığı sürelerde hangi ikinci mahalde tekrarlayıcı panelin kesintisiz izlenebileceğini doğrula. periods listesinde molalar, geceler, hafta sonları ve tatiller dahil her farklı görev aralığını belirt. Personel değişiminde aralığı böl. Her mahal için tek kimlik kullan. staffed listesine yalnızca görevlinin tüm süre boyunca bulunduğu aralıkları ekle. Tüm takvimi denetledikten sonra schedule_verified alanını doğrula. 2026 yönetmeliğinde paneller m.78'de, ilgili sinyaller m.79–81'dedir.
4. Erişim, montaj, okunabilirlik, ana ve yedek besleme, haberleşme ve sistem uyumunu kontrol ederek eligible adayları oluştur. Alarm, arıza ve gözetim göstergeleriyle ilgili yağmurlama, söndürme, duman kontrolü ve diğer sistem bağlantılarını doğrula. Kontrol alanlarını işaretlemeden önce dayanağı basis alanına yaz. Ana panelin çevrim, bölge, adres, çıkış ve güç sınırlarını üretici verilerinden doğrula. Otomatik karşılaştırma için circuits içine cihaz sayılarını ve izin verilen sayıları gir. capacity_verified tüm tasarımın ayrıca incelenmesini gerektirir. Aday gruplarının birlikte uygulanabilirliğini kontrol ettikten sonra sites_screened alanını doğrula.
5. coverage modunda birlikte uygulanabilir aday gruplarını tercih sırasıyla options listesine ekle. Yazılım tek kullanılabilir ana panelle tüm dönemleri karşılayan ilk grubu seçer. Ana panel mahallinde personel yokken farklı bir mahalde o süre boyunca görevli personelin izlediği tekrarlayıcı gerekir. Tali panel bu ihtiyacı karşılamaz. Tekrarlayıcı, ana panel kapasite aşımını gidermez.
6. coverage.json içinde issues, excluded, before ve after_if_installed sonuçlarını incele. monitors ve unmonitored alanlarını görev takvimiyle karşılaştır. review.svg içinde panel-existing, panel-proposed ve panel-gaps katmanlarını denetle. Halkalar elenen cihazları ve review_node noktasındaki izleme eksiklerini gösterir. coverage modunda existing-draft.svg yalnızca kontrolleri geçen kullanılabilir cihazları içerir. Yazıları, lejantı ve simge çakışmalarını kontrol et. Alarm iletimini, yedek beslemeyi ve devreye alma deneylerini ayrıca doğrula. Kullanımdan önce yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni sonuç klasörü kullan. Değerler yalnızca test içindir. Gündüz A izlenir. Gece için farklı bir mahalde B önerilir.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind panel --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind panel --block FACP_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"panel","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "sites_screened":true,"schedule_verified":true,"review_node":"R",
  "periods":["day","night"],"nodes":{"A":[50,90],"B":[100,90],"R":[75,110]},
  "confirmed":["A"],"credited":["A"],"eligible":["B"],"options":[["B"]],
  "panels":{
    "A":{"role":"main","room":"entry","staffed":["day"],"basis":"test",
         "accessible":true,"power":true,"compatible":true,"signals_verified":true,
         "capacity_verified":true,"circuits":[{"load":40,"limit":50}]},
    "B":{"role":"repeater","room":"security","staffed":["night"],"basis":"test",
         "accessible":true,"power":true,"compatible":true,"signals_verified":true}
  }
}]
```

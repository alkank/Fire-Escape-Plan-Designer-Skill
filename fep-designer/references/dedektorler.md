# Noktasal duman ve ısı dedektörleri

Bu katmanları mühendislik incelemesinde kullan. Kullanıcıya asılacak planda cihazları yalnızca onaylı kapsam gerektiriyorsa göster. SD (duman) ve HD (ısı) proje simgeleridir. Onaylı lejantla eşleştir ve açıklamalarını ekle.

Türkiye için [Madde 75 ve Ek 7](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=39) kapsamında kullanım, bina yüksekliği, alan, algılama stratejisi ve istisnaları kontrol et. Yerleşimde geçerli TS EN 54-14 sürümünü, onaylı projeyi ve üretici sınırlarını kaydet. ISO 23601'i planın sunumu için kullan. Duman algılaması uygun değilse otomatik olarak ısı dedektörüne geçme. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.

## Tespit ve hazırlık

1. Ölçülendirilmiş plan iste. Ölçeği bağımsız ölçülerle doğrula. DWG'yi ölçülü DXF veya PDF'ye dönüştürüp tekrar kontrol et. Her türü ayrı tara. Gerekirse lejanttan kırpılmış bir simge veya tam blok adı kullan.
2. Adayları tavan planı, lejant ve saha envanteriyle karşılaştır. Lejant örneklerini, tekrarları ve belirsiz yazıları ele. Çok sensörlü cihazı iki kere sayma. Konumları pafta milimetresine dönüştür. Her kimlik için kanıtı kaydet. Kurulu cihazları confirmed, çalışır durumda olduğu doğrulananları credited listesine yaz.
3. Tavan yüksekliğini, eğimi, kirişleri, boşlukları, bölmeleri, hava akımını, tozu, buharı, ortam sıcaklığını ve riski değerlendir. Duvar, engel, armatür ve havalandırma mesafelerini onaylı projeden al. Uygun tavan alanlarında aday noktalar oluştur. Tüm aday kombinasyonlarının aralıklarını, uyumunu ve test erişimini doğrulayıp uygun noktaları eligible listesine al. Gerekçeleri kaydet.
4. Tasarım verileri eksikse mode için inventory, eligible için [] kullan. zones, device_zone ve doğrulama bayraklarını çıkar. Belirsiz alanları incelemeye bırak. Karmaşık geometrilerde uzman değerlendirmesi iste.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1 --kind smoke
uv run --with opencv-python-headless python scripts/find_call_points.py floor.png --kind heat --template legend-HD.png
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind heat --block HD_01
python scripts/equipment.py models.json base.svg results
```

## Model ve sonuçlar

Temiz SVG ve yeni sonuç klasörü için [ekipman akışını](ekipman.md) izle. Aynı pafta, kat, dil ve ölçekte her türden bir modeli tek JSON dizisine ekle. Taslak ve yapay zekâ notu gruplarını koru. Sol üstten itibaren box_mm sırasıyla x, y, genişlik ve yüksekliktir. grid sütun ve satır sayısıdır. Isı için kind ve type alanlarını heat yaparak tüm girdileri ayrıca doğrula.

Aşağıdaki sayılar yalnızca yazılım testi içindir. Projede tüm değerleri değiştir. Testte C önerilir ve açık kalan alan 16 m²'den sıfıra iner.

```json
[{
  "kind":"smoke","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","scale_denominator":100,
  "nodes":{"A":[60,90],"C":[100,90]},"device_zone":{"A":"Z","C":"Z"},
  "confirmed":["A"],"credited":["A"],"eligible":["C"],"review_label":[45,150],
  "ceiling_verified":true,"sites_screened":true,
  "zones":{"Z":{"type":"smoke","model":"fixture","basis":"test","suitability":"test",
    "height_m":3,"max_height_m":4,"grid":[4,2],"unobstructed":true,
    "box_mm":[40,70,80,40],"radius_m":3,"max_area_m2":16}}
}]
```

coverage modunda her mevcut ve aday noktayı kendi türünde tek bir tavan bölgesine ata. Bölgeler engelsiz, dikdörtgen ve çakışmasız olmalı. Bölge başına tek cihaz modeli ve aynı tasarım koşullarını kullan. Yarıçap, cihaz başına azami alan ve yükseklik sınırlarının kaynağını basis, tür seçiminin gerekçesini suitability alanına yaz. Bu hesap yalnızca onaylı yöntem destekliyorsa kullanılabilir. Her iki doğrulama bayrağını inceleme tamamlanınca etkinleştir.

Her hücrenin tamamı tek cihazın yarıçapı ve kalan alan kapasitesi içinde olmalıdır. Yazılım önce mevcut çalışır cihazları hesaba katar. Ardından en fazla açık hücreyi kapsayan adayı seçerek ilerler. Bölgeler ve türler arasında kapsama aktarılmaz. Hücreleri küçültüp testi yinele (bölge başına en fazla 10.000 hücre). Tam hücre kullanımı ve seçim sırası açık alanı fazla gösterebilir. minimum_by_area yalnızca alt sınırdır.

review.svg içinde smoke-existing, smoke-proposed, smoke-gaps ve heat-existing, heat-proposed, heat-gaps katmanlarını incele. coverage.json içinde before ve after_if_installed sonuçlarını karşılaştır. existing-draft.svg yalnızca doğrulanmış kullanılabilir cihazları içerir. Yazıları, lejantı ve çakışmaları denetle. Açık alanın sıfır olması performansı veya mevzuata uygunluğu kanıtlamaz. Kullanımdan önce yetkili mühendis onayı al.

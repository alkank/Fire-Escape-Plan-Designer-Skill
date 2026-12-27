# Metraj

Bu adım, [ekipman analizlerinde](ekipman.md) kullandığın modellerden projedeki yangın güvenliği kalemlerini sayar. Her analizi yeniden çalıştırır, bu yüzden liste çizimlerle hep aynıdır. Sonuç; toplamları, kat kat kalemleri ve açık konuları içeren bir Excel dosyasıdır.

1. Önce analizleri bitir ve kontrol et. equipment.py için olduğu gibi her pafta için bir model dosyası kullan.
2. Önerilen her cihazın ürününü specs alanına yaz. Belgeli dayanağı olmayan ürün seçme.
3. Programı bütün model dosyalarıyla çalıştır. Boru, kablo ve benzeri uzunlukları biri ölçtüyse --extras ile ekle.
4. Malzeme siparişinden önce "Açık konular" sayfasını oku.

```sh
python scripts/takeoff.py kat1.json kat2.json sonuc --extras ek.json
```

## Durumların anlamı

| Durum | Anlamı |
|---|---|
| Sağlam | Mevcut, analizde kullanılabilir sayılmış ve kusursuz |
| Onarılacak / değişecek | Mevcut, ama kullanılabilir sayılmamış veya kusurlu. Nedeni coverage.json dosyasında ve inceleme çiziminde yazar |
| Doğrulanmamış | Model inventory modunda. Analiz yapılmadı |
| Yeni | Analizin önerdiği veya ek dosyada yazan kalem |

- Yeni cihazlar, kusurlu olanlar yokmuş gibi hesaplanır. Kusurlu cihazı onarmak yeni cihazı gereksiz kılabilir. Onarımdan sonra modeli düzeltip yeniden çalıştır.
- Program fiyat vermez. Birim fiyatları sarı hücrelere yaz, Excel yalnızca yeni kalemlerin tutarını hesaplar. Onarımları ayrıca fiyatlandır.
- Miktarlar nettir. Yedek cihaz veya fire payı eklenmez.

## Sayım kuralları

- İki katta aynı kimlik iki ayrı cihaz demektir. Bir analiz türü bir katı yalnızca bir kez kapsayabilir, bu yüzden bölünmüş kat çizimleri için ortak bir model kullan.
- Merdivenler, su depoları, pompalar, acil anons santralleri, duman kontrol sistemleri, hidrantlar, itfaiye su verme bağlantıları, toplanma alanları ve itfaiye erişimi bütün binaya aittir. Bunlarda başka paftadaki aynı kimlik aynı kalemdir ve verisi aynı olmalıdır. Farklı kalemlere farklı kimlik ver.
- Hem mesafe hem genişlik analizinde geçen çıkış bir kez sayılır. Analizlerden biri kusur bulursa kusurlu yazılır.
- Uzunluklar çizimden ve scale_denominator değerinden gelir. Yeni ve kusurlu yangın duvarları metre, yollar eksen uzunluğu çarpı genişlik olarak m² yazılır. Dönemeçlerdeki çakışma düşülmez. Duvar yüksekliği bilinmediği için duvar alanını ayrıca hesapla.
- Önerilen yangın duvarı kapısını da ekler.
- Boru, kablo, askı, ekipman yanındaki levhalar, inşaat işleri ve işçilik ek dosyaya yazılmadıkça sayılmaz.

## Alanlar

| Alan | Anlamı |
|---|---|
| specs | Her modelde isteğe bağlı. Cihaz kimliğine göre tür, boyut ve söndürme maddesi gibi bir metin |
| extras | floor (kat), item (kalem), unit (birim), quantity (miktar) ve basis (dayanak) zorunlu, spec (özellik) isteğe bağlı. basis çizimin veya ölçümün adıdır |

Dedektör modeli, pompa debisi veya vana çapı gibi modelde zaten bulunan bilgiler kendiliğinden eklenir. "Açık konular" sayfası hiç bilgisi olmayan önerilen ürünleri, doğrulanmamış modelleri ve açık konusu kalan analizleri listeler.

takeoff.json aynı veriyi başka programlar için içerir. Excel sayfalarının üstündeki notu koru. Yetkili mühendis onaylamadan bu liste ihale belgesi değildir.

## Yazılım testi

İlk diziyi kat1.json, ikinciyi ek.json olarak kaydet. Değerler yalnızca deneme içindir. Sonuç bir sağlam söndürücü, iki yeni söndürücü ve 120 m kablodur.

```json
[{
  "kind":"ext",
  "country":"TR",
  "lang":"tr",
  "floor":"L1",
  "drawing":"fixture",
  "rule":"test",
  "dimensions":"synthetic",
  "verified_network":true,
  "sites_screened":true,
  "review_label":[45,150],
  "nodes":{"A":[40,90],"B":[110,90],"C":[180,90]},
  "links":[["A","B",20],["B","C",20]],
  "escape_route":["A","B","C"],
  "limit_m":10,
  "construction_area_m2":501,
  "hazard":"medium",
  "agent_basis":"test",
  "confirmed":["A"],
  "credited":["A"],
  "eligible":["B","C"],
  "site_checks":{"A":{"mass_kg":6}},
  "specs":{"B":"6 kg ABC tozlu","C":"6 kg ABC tozlu"}
}]
```

```json
[{"floor":"L1","item":"Kablo","spec":"2 x 1,5 mm²","unit":"m","quantity":120,"basis":"test"}]
```

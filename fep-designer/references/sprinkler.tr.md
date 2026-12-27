# Sprinkler başlıklarının incelenmesi

Ölçülü kaynak ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. Türkiye için [Madde 96](https://www.mevzuat.gov.tr/File/GeneratePdf?mevzuatNo=200712937&mevzuatTertip=5&mevzuatTur=21#page=17), geçerli TS EN 12845 sürümü, onaylı proje ve ürün verilerini kontrol et. Kuralı ve dayanağını kaydet. SPK proje simgesidir. Kullanıcıya asılacak planda yalnızca açıkça isteniyorsa başlıkları göster. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.

1. Ölçü ve ölçeği doğrula. DWG'yi ölçülü DXF veya PDF'ye dönüştürüp tekrar kontrol et. Yazı, blok ve görselleri tara. Farklı simgeler için --template ile lejanttan kırpılmış görüntü ver. Adayları tavan planı, borulama projesi, cihaz listesi ve sahayla karşılaştır. Lejant, boru, vana, açıklama ve tekrarları ele. Gerçek koordinatları koru. Kurulu başlıkları confirmed, kullanılabilirliği doğrulananları credited listesine al.
2. Veri eksikse veya geometri uygun değilse mode alanında inventory kullan. nodes, confirmed, credited ve review_label alanlarını koru. Izgara ayarlarını ve önerileri çıkar. Model dışında kalan alanları ayrıca bildir.
3. coverage yalnızca bağımsız, engelsiz, dikdörtgen bölgelerde, hücre merkezlerine yerleştirilmiş düzenli başlıklar ve iki eksende aynı aralık sınırları için kullanılabilir. Tehlike sınıfı, depolama, yükseklik, eğim, model, yön, sıcaklık sınıfı, tepki, deflektör mesafesi, kiriş, kanal, raf, tavan boşluğu ve borulama olanağını doğrula. Düzensiz, engelli, şaşırtmalı, duvar tipi ve özel uygulamalar için ayrı mühendislik incelemesi iste.
4. Onaylı ızgarayı ve sınırların kaynağını basis alanına kaydet. box_mm sol üstten x, y, genişlik ve yüksekliktir. grid sütun ve satır sayısıdır (bölge başına en çok 10.000 hücre). Yatay ve düşey başlık aralığı, yarım aralığa eşit duvar mesafesi ve hücre alanı yönteminin uygulanabilirliğini kontrol et. device_zone ile her mevcut başlığı bir bölgeye ata. Tüm merkezleri, komşu bölgelerle etkileşimi ve montaj koşullarını doğruladıktan sonra iki doğrulama bayrağını etkinleştir. eligible listesi verme.
5. Mevcut başlık merkezden saparsa veya geometrik sınırlar aşılırsa o bölgede öneriler durur. Boş merkezlere yeni başlık önerilir. Kullanılamayan başlığın üzerine ikinci başlık eklenmez. coverage.json içinde proposal_mm, issues, before ve after_if_installed alanlarını incele. Açık alan, kontrol bekleyen hücrelerin toplamıdır. Gerçek su dağılımını göstermez.
6. review.svg içindeki sprinkler-existing, sprinkler-proposed ve sprinkler-gaps katmanlarını kontrol et. existing-draft.svg yalnızca kullanılabilirliği doğrulanan başlıkları içerir. Lejantı, ölçeği, simge çakışmalarını ve yazıları denetle. Su kaynağı, debi, basınç ve tasarım talebini içeren ayrı hidrolik hesap, saha doğrulaması ve yetkili mühendis onayı iste.

## Yazılım testi

Skill klasöründe yeni bir sonuç dizini kullan. Diziyi models.json olarak kaydet. Değerler yalnızca test içindir. A mevcut kalır ve [85,85] mm konumunda SPK_Z_2_1 önerilir.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py ceiling.pdf --kind sprinkler --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind sprinkler --block SPK_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"sprinkler","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","scale_denominator":100,
  "nodes":{"A":[55,85]},"confirmed":["A"],"credited":["A"],"device_zone":{"A":"Z"},
  "review_label":[45,150],"ceiling_verified":true,"sites_screened":true,
  "zones":{"Z":{"box_mm":[40,70,60,30],"grid":[2,1],"unobstructed":true,
    "hazard":"fixture","model":"test","basis":"test","orientation":"pendent",
    "min_spacing_m":2,"max_spacing_m":3,"max_area_m2":9,
    "min_wall_m":0.2,"max_wall_m":1.5}}
}]
```

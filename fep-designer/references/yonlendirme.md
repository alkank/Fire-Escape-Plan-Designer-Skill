# Acil çıkış levhaları ve acil aydınlatma

## Kaynak ve tespit

[Ölçülü girdi ve onay koşullarını](workflow.tr.md) uygula. Ülkeyi, yürürlükteki resmî hükümleri, mevcut bina durumunu ve onaylı rotaları doğrula. Saha işaretleriyle elektrik projesini karşılaştır. Kapı yazısı, kaçış oku veya normal armatür tek başına acil durum cihazı kanıtı değildir.

[Taramayı](../scripts/find_call_points.py) beceri dizininden her katta tekrarla. Koordinat dönüşümü, simge boyutu, bağımlılıklar ve DWG aktarımı için [tarama kılavuzunu](butonlar.md) incele.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --page 1 --kind exit
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.png --kind light --template fixture.png
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind light --block EM_LUM
python scripts/equipment.py models.json base.svg results
```

exit taraması E001 ve E002 simgelerini, yazıları ve blokları arar. light taraması metin, blok ve EL proje simgesini arar. Farklı sembollerde gerçek lejant örneğini sıkı kırpıp --template ile kullan. Dönük veya atlanan simgeleri, tekrarları, lejantı, bakım kaydını ve konumları doğrula. Işıklı çıkış levhasını döşeme aydınlatması sayma. Çift işlevli cihazların iki işlevini ayrı doğrula.

## Girdi modeli

[Analiz aracına](../scripts/equipment.py) [temiz altlık ve liste biçiminde](ekipman.md) aynı paftada tür başına bir nesne ver. Farklı aydınlatma bölgelerini ayrı çalıştır. exit ve light için tüp ve dolap alanları yerine aşağıdaki alanları kullan. Örnekler tek cihaz kayıtlarıdır.

- Ortak alanlar kind (exit veya light), floor, country (iki büyük harf), lang (tr veya en), drawing, dimensions, rule, sites_screened, nodes, targets, confirmed, eligible, devices ve review_label. Dayanakları kaydet. Yalnızca montaj seçeneklerini doğruladıktan sonra sites_screened değerini true yap. nodes tüm konum ve örnek kimliklerini paftadaki [x,y] mm değerleriyle eşler. targets benzersiz yaklaşım veya ölçüm noktalarını listeler. confirmed kurulu cihazları, eligible uygun adayları, devices tam olarak bu cihazların kayıtlarını içerir. Çakışan simgeleri marker_mm ile bağlantı çizgisi kullanarak taşı. review_label için boş yer ayır.
- Türkiye'de gerçek kullanıcı yükünü occupant_load olarak gir. [Madde 72 ve 73](https://mevzuat.gov.tr/MevzuatMetin/21.5.200712937.pdf#page=37) kapsamında asgari acil çalışma süresi 60 dakika, kullanıcı yükü 200'ü aşarsa 120 dakikadır. Daha sıkı sınır veya diğer ülkelerde doğrulanmış yerel süre için minutes kullan. Her cihazın kendi minutes ve serviceable bilgisi gerekir. Adaylarda belgeli tasarım verisini esas al. Eksik bilgiyi varsayımla tamamlama, sayısal incelemeyi beklet. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.

## Yönlendirme levhaları

kind exit için kaçış stratejisini doğrula ve routes_verified değerini true yap. Çıkış, kavşak, dönüş, kot değişikliği ve aradaki yaklaşım noktalarını gereken her yönden incele. Her levha yüzüne farklı kimlik ver. Rota üzerindeki uygun montaj adaylarını belirle. views_m alanına yalnızca doğru yüz ve hedefin normal ve acil durumda engellenmeden görüldüğü doğrudan görüş mesafelerini metre olarak yaz. Eksik görüşe puan verme. Örnekler arasındaki sürekliliği ayrıca denetle. direction izleyiciye göre okun yönüdür. Piktogramdan veya plan dönüşünden türetme. Seçenekler left, right, up, down, up-left, up-right, down-left, down-right veya doğrulanmış oksuz levha için none. Çelişkili yönleri doğrulanmamış işaretle ve düzeltme iste.

```json
{"symbol":"E001","direction":"left","direction_verified":true,"mode":"internal","height_cm":15,"mount_cm":220,"minutes":120,"serviceable":true,"views_m":{"P":12,"Q":18}}
```

Türkiye'de birden fazla çıkışlı binalar için madde 73'ü incele. Yeşil zemin üzerindeki beyaz işaretleri, ÇIKIŞ veya ACİL ÇIKIŞ yazısını, aydınlatmayı ve kafa karıştırıcı işaretleri kontrol et. Levha yüksekliği en az 15 cm, montaj yüksekliği 200–240 cm olmalıdır. Azami görüş mesafesini fiziksel işaret yüksekliğinin external veya edge için 100, internal veya back için 200 katı üzerinden denetle. external için en olumsuz yöndeki luminance_cd_m2 ve contrast değerlerini gir. Alt sınırlar sırasıyla 2 cd/m² ve 0,5'tir. Kenardan aydınlatmalı ürünün sınıfını ayrıca doğrula. Diğer ülkelerde her levha için view_limit_m gir ve yerel kuralları ayrıca incele.

## Acil aydınlatma armatürleri

kind light için otomatik devreye girme, yedek besleme, çalışma süresi, devre kesintisi ve test kayıtlarını incele. Madde 72 kapsamındaki kaçış yolları, merdivenler, toplanma alanları, asansörler, riskli mahaller, teknik odalar, otoparklar, ilk yardım, yangın ekipmanı ve ihbar noktalarını denetle. Bina ve kullanıma göre kapsamı doğrula. Dönüşlerde, çıkışlarda ve kritik noktalarda uygun armatür yerlerini belirle. Kaçış yolu dışındaki alanları kendi kurallarıyla ayrı değerlendir.

- preliminary modunda her cihazda lux yerine örneğin `"near":["P","Q"]` ile ilgili yakın noktaları belirt. Araç atanmamış noktalara öncelik verir. Tüm noktalar fotometrik doğrulama bekler. Sabit kapsama yarıçapı varsayma.
- photometry modunda tek kaçış yolunun orta hattı için route_centreline değerini true yap. photometric_basis alanına acil mod ışık çıkışı, optik, montaj, engel, bakım kabulleri, süre ve hesap kaynağını yaz. Her armatür için doğrulanmış, tutarlı fotometrik hesaptan **her** yürüme yüzeyi noktasına [başlangıç, gerekli süre sonu] lux katkısını gir. Sıfırı yalnızca doğrulanmışsa kullan. Tüm sistemin ölçümünü her armatüre ayrı yazıp toplama. Saha ölçümünü ayrıca karşılaştır.

```json
{"minutes":120,"automatic":true,"serviceable":true,"lux":{"P":[1.2,0.7],"Q":[0.4,0.2]}}
```

Türkiye kaçış yolu taramasında başlangıç için 1 lx ve süre sonu için 0,5 lx eşikleri kullanılır. İki durumda da en yüksek/en düşük oranı 40'ı aşınca uyarı verilir. Sıfır alt değer açık kontrol olarak kalır. Düzgünlük hükmünün uygulanışını yetkili mühendisle doğrula. Diğer ülkelerde limits alanına [başlangıç alt sınırı, son alt sınır, azami oran] gir. Bu ölçütleri levha parlaklığına, pano yüzeyine veya özel alanlara uygulama.

## Teslim

coverage.json içindeki before ve after_if_installed sonuçlarını karşılaştır. Seçim her adımda görünmeyen yaklaşım, atanmamış konum veya toplam lux açığını azaltır. Aydınlatmada ikinci ölçüt düzgünlüktür. İki durumdaki uyarıları, dışlanan cihazları ve kalan açıkları raporla. Örnek noktaları kesintisiz kapsama kanıtı sayma. Yerinde ve bağımsız aydınlatma doğrulaması iste.

review.svg dosyasında exit-existing, exit-proposed, exit-gaps ile light-existing, light-proposed, light-gaps katmanları ayrıdır. Kesikli mor halkalar ilk, turuncu halkalar kalan kontrol noktalarıdır. Ön yerleşimde tüm halkalar kalır. Lejantı ekle. existing-draft.svg öneri ve kontrol içermez. Kullanıcı panosunda gereksiz teknik katmanları gösterme. Montaj doğrulaması, yetkili personel kontrolü ve mühendis onayı zorunludur.

[E001](https://commons.wikimedia.org/wiki/File:ISO_7010_E001.svg) · [E002](https://commons.wikimedia.org/wiki/File:ISO_7010_E002.svg) · MaxxL et al., Wikimedia Commons. Kaynak sayfalarında kamu malı olarak belirtilmiştir. EL projeye özgü teknik simgedir. Çizilen oklar levha listesini görselleştirir. Montajdan önce gerçek levha tasarımını ayrıca doğrula.

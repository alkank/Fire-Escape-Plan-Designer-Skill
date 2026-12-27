# ISO 23601:2020 odaklı pano tasarımı

Bu özet tasarım kontrolüne yardımcı olur. [ISO baskı kaydı](https://www.iso.org/standard/80678.html) ve kaynak dizinindeki İngilizce önizlemenin 5–7.6 bölümlerini esas al. Daha sonraki maddeler için Türkçe çeviri ikincil kaynaktır. Tam uygunluk değerlendirmesinde yürürlükteki tam metni ve yerel şartları doğrula.

## Ölçüler

- Varsayılan A3 (420 × 297 mm) veya daha büyük. Yalnız bireysel oda panosunda A4'e kadar küçültme seçeneği var. Boyut toleransı %5. Baskıyı %100 gerçek boyutta kontrol et.
- Asgari ölçekler büyük tesis için 1:250, küçük/orta için 1:100, bireysel oda panosu için 1:350. Daha küçük payda daha büyük çizim verir. Tesis sınıfını sırf sığdırmak için değiştirme. Aynı seride ölçeği tutarlı seç. Özel alan ve büyütülmüş ayrıntı istisnalarını ayrıca doğrula.
- Net çizim alanından hesapla. Örnek komut beceri dizininden çalışır. Gerçek en ve boy metre, kullanılabilir alan mm, son sayı ölçek paydasıdır. Ölçüleri izleyiciye göre döndürdükten sonra gir. Komut yalnız dikdörtgen sığmasını ve genel ölçek sınırını kontrol eder.

`python scripts/olcek.py orta 24 18 278 193 100`

- Son baskıda harf yüksekliği en az 2 mm, güvenlik işareti yüksekliği en az 7 mm. Başlık bandı kısa kenarın en az %7'si, başlık harfleri bandın en az %60'ı. A3 için örnek 21 mm bant ve 13 mm büyük harf. Font boyutu ile görünen harf yüksekliğini karıştırma. Yapısal duvar çizgisi en az 1,6 mm, iç bölme 0,6 mm, detay 0,15 mm.
- Vaziyet krokisi pano alanının en çok %10'u olsun. Tesis bütününü, vurgulanmış plan bölümünü, sade çevreyi ve toplanma yerlerini göster. Küçük tesiste ana çizim bu genel görünümü zaten içeriyorsa ayrıca gerekmeyebilir.

## Görsel düzen

- Başlıkta ülke dilinde “Kaçış Planı” karşılığını kullan. İkinci dil gerekiyorsa okunurluğu koruyacak alan aç. Tesis, kat, tasarımcı, tarih, revizyon ve plan numarasını ekle.
- Beyaz zemin üzerinde siyah mimari çizgiler, yeşil başlıkta kontrastlı yazı, açık yeşil yol üzerinde koyu güvenlik yeşili yön oku ve mavi konum işareti kullan. Renkleri baskı malzemesinde ISO 3864-4 ile doğrula. Ekran renkleri tek başına kanıt değildir.
- Yatay ve dikey yolları, çıkışları, merdivenleri ve tesisin erişilebilir tahliye düzenlemelerini işle. Konumdan yön veriliyorsa ISO 3864-3 D tipi ok kullan. Simgeleri tahliye yönüne göre seç. Yangın ekipmanını kırmızı, güvenli durum işaretlerini yeşil ve sahadaki ISO 7010 işaretleriyle tutarlı göster. Doğrulanmış simge yoksa taslakta metinle belirt. Simge konumu dar ise boş alana taşı ve bağlantı çizgisiyle gerçek noktayı göster.
- Lejantı kullanılan işaret, çizgi ve renklerden üret. Tesise ait güncel yangın ve acil durum talimatlarını panoya koy veya bitişiğinde bulunduğunu doğrula. Eski telefon listelerini, başka tesisin talimatlarını ve doğrulanmamış müdahale önerilerini kopyalama.
- Oda panosunda montaj noktasından çıkışı, geniş tesiste bölüm sınırları ve devam referanslarını, kampüste bina ve kat kimliğini vurgula. Vaziyet ile kat planında aynı toplanma kodunu kullan.
- Normal aydınlatmada düşey 50 lx, acil aydınlatma sağlandığında normal ışık kesintisinde 5 lx alt sınırlarını sahada ölçümle kontrol ettir. Malzeme, renk geri verimi, fosforesans ve görünürlük koşullarını ayrıca değerlendir.

## Proje verileri ve teslim kontrolleri

**Kapsam ve hazırlık (madde 1–5).** Bu inceleme bina kullanıcıları için asılan panolara yöneliktir. Uzman çizimleri ve dış müdahale ekiplerine ait planları ayrı değerlendir. Çizimden önce sahada doğrulanmış güncel yerleşimi, yangın prosedürlerini, kullanıcı hareketlerini, talimatların iletilme yöntemini, acil durum eylemlerini ve özel yardım ihtiyaçlarını karşılaştır. Belirlenmiş tüm yolları, alarmları, yangın ve kurtarma ekipmanlarını, tahliye yardımcılarını, geçici sığınma ve toplanma yerlerini kontrol et. Sahadaki yönlendirmelerle çelişkileri ve eksik kanıtları bildir. Ölçülü dosya tek başına tahliye stratejisini doğrulamaz.

**Çizim (madde 5–7).** Her montaj noktasında konumu ve sağ-sol yönünü kontrol et. Aynı tesisin paftalarında tutarlı gösterim kullan. Gereksiz ayrıntıları çıkar, uzun koridorlarda kullanıcıya konumunu anlatacak mimari öğeleri koru. Asansörleri mimari unsur olarak göster. Ekipman türlerini, konumlarını ve simgeleri sahadakilerle eşleştir. Toplanma yerini ana planda veya vaziyet krokisinde göster. Kullanılan ülke dilini, izleme mesafesini ve iki dilde de okunurluğu kontrol et. Normal metin ve yapı konturları siyah olsun. Vurgu ve başlıkta kontrast renkleri kullan. Beyaz veya fosforesan beyaz zemini ve güvenlik renklerini fiziksel numuneyle doğrula. Madde 2 kapsamında ISO 3864-1, ISO 3864-3, ISO 3864-4:2011, ISO 7010 ve ISO 17398 atıflarını incele. Tarihli atıflarda belirtilen baskıyı, tarihsizlerde değişiklikleriyle birlikte güncel baskıyı kullan.

**Baskı ölçü kontrolü (madde 5–7).** Ölçek testine ek olarak [print_check.py](../scripts/print_check.py) aracını son çıktıdan ölçülen mm değerleriyle çalıştır. Aşağıdaki değerler yalnızca örnektir.

```sh
python scripts/print_check.py --sheet 420 297 --band 21 --capital 13 --letter 2.4 --sign 8 --wall 1.6 --partition 0.6 --detail 0.15 --overview 113 78 --lang tr
```

Sırayla sayfa eni ve boyunu, bant yüksekliğini, başlıktaki en küçük görünür büyük harf yüksekliğini, en küçük metin harfi ve işaret yüksekliklerini, en ince yapısal duvar, bölme ve detay çizgilerini, vaziyet krokisinin en ve boyunu gir. --room yalnızca bireysel oda panosunda kullanılır. %5 tolerans sadece asgari sayfa boyutlarına uygulanır. Tasarımda nominal boyutu hedefle. İlgili öğe yoksa --no-wall, --no-partition veya --no-detail kullan. Yalnızca genel görünümü ana çizimde sağlayan küçük tesis için --overview W H yerine --integrated kullan ve gerekçeyi kaydet. Çıkış kodları 0 sayısal geçiş, 1 sınır ihlali, 2 geçersiz girdidir. Bilinmeyen ölçüye örnek değer atama, beklemede göster. Baskı sonrası ölçeği tekrar kontrol et. Araç çizimi kendisi ölçmez veya güvenliği onaylamaz.

**Aydınlatma ve malzeme (madde 5, 8).** Aydınlığı pano yüzeyinde ölçtür. Lambada Ra ≥ 40 değerini ve armatürün renk geri verimini koruduğunu doğrula. Düşük basınçlı sodyum lambaları kullanma. Fosforesan panoda ISO 17398 sınıf C veya üstü malzeme ve beyaz floresan ile uyarımı kontrol et. Aydınlatma kesintisini ve varsa ISO 16069 fosforesan yönlendirme sistemini değerlendir. Yol ile ok arasındaki kontrastı kullanım koşullarında doğrula. Panonun ve mürekkebin hizmet ömrü boyunca ışığa, neme ve diğer çevre etkilerine dayanacağına dair kanıt iste. Gerektiğinde ISO 17398 deneylerini incele.

**Montaj ve bakım (madde 9–10).** Kalıcı, dikkat çeken, erişilebilir ve okunabilir montaj noktalarını belirle. Kat girişlerini, asansör ve merdiven yakınlarını, kavşakları, otel odalarını ve kullanıcıların güzergâhı öğrenebileceği alanları tesis özelinde değerlendir. Montaj sonrasında yaklaşım yönünden okunurluğu doğrula. Kontrol eden kişiyi, tarihi ve tesisin belirlediği sonraki kontrolü kaydet. Görünürlük, okunurluk, anlaşılabilirlik ve güncelliği düzenli aralıklarla denetle. Tesis veya prosedür değiştiğinde etkilenen tüm planları gözden geçir. Gerekiyorsa revize et ve eski nüshaları değiştirmeden önce yeni onayı belgele. Evrensel bir denetim aralığı varsayma.

**Teslim.** Pano ve revizyon bazında kontrol maddesi, kanıt, ölçüm ve birim, sonuç (doğrulandı, başarısız, bekliyor veya gerekçeli kapsam dışı), düzeltme ve sorumlu bilgisini panodan ayrı kaydet. Açık bulgular kapanmadan kullanıma sunma. Ölçülü kaynak, yapay zekâ notu ve mühendis onayı FEP kurallarıdır. Bunları ISO hükmü olarak aktarma.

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

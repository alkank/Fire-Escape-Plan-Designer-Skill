# Bağlantı testi ve tatbikat

Önce [zorunlu ölçü kontrolünü](workflow.tr.md#zorunlu-ölçü-kontrolü) uygula. Senaryo JSON dosyası tek başına ölçülü kaynak plan yerine geçmez. Yalnız planlama çalışmasında kullan. Etkin bir acil durumda bu modeli çalıştırarak yön verme. Baskı panosuna hesaplanan önerileri otomatik aktarma. Taslak ağı ve onaylanmış yolları ayır. Güzergâh uzunluğu tek başına güvenlik ölçütü değildir.

## Hazırlık

- Konut için oda, mevcut ve belgelenen çıkışlar, dış buluşma yeri ve özel yardım gereksinimini sor. Kurumda kat, bölüm, başlangıçtaki kişi sayısı, merdiven eşleşmeleri, net geçiş genişlikleri, hareket kısıtları ve erişilebilirlik kaynaklarını incele. Kişileri isim yerine toplu sayı ile modelle.
- Altlıkta bilinen bir uzunluğun iki ucunu ölç. Metre/piksel = gerçek metre / iki noktanın piksel uzaklığı. Farklı doğrultuda ikinci ölçüyle kontrol et. Çarpıklık varsa ölçü üretme. Yol boyunu gerçek yürüyüş hattının parçalarını toplayarak bul. Merdiven boyunu plandaki izdüşümden alma.
- Açık geçişleri fiziksel bağlantılar olarak kur. Ortak kapı veya dar boğaz için tek düğüm kullan. Katlar arası bağlantının iki ucunu ayrı kimlikle, kat adıyla belirt. Buluşma konumunu çıkıştan sonra ayrıca incele. Bekleme alanını son çıkış gibi kodlama.
- Mesafe veya kişi sayısı bilinmiyorsa uydurma. Eksik veriyi belirt ve ilgili analizi beklet. İki yönlü olmayan, yalnız transit kullanıma kapalı veya gruba göre değişen geçişlerde modeli basitleştirerek yanıltıcı sonuç verme. Bu araç çift yönlü, geçilebilir bağlantılar varsayar. Erişim profillerini ayrı çalıştır.

## Çevrimdışı araç

[Çalışan örneği](../assets/tatbikat.html) tarayıcıda aç. Gerekirse çıktıya kopyala. JSON aç ve Senaryoyu kaydet işlemleri yereldir. Yeni bina için ayrı bir UTF-8 JSON üret. Tek dosya istenirse kopyadaki data kimlikli JSON bölümünü güvenli seri hale getirilmiş veriyle değiştir. Metindeki < karakterlerini JSON içinde \u003c olarak kaçır. Örnek kayıtların tamamını kaldır. Gerçek bina için başlığa TASLAK ekle.

- title ve source kısa metinlerdir. Kaynakta revizyonu, ölçü ve varsayımları belirt.
- nodes dizisindeki her nokta [kimlik, görünen ad, x, y, kişi sayısı] biçimindedir. ASCII harf, rakam, tire ve alt çizgiyle benzersiz kimlik oluştur. x 15–785, y 15–365 arası şematik koordinattır. Etiketlere pay bırak. Başlangıçlar pozitif tam sayılı, bağlantı noktaları sıfır kişilidir. Son çıkışta sıfırdan sonra altıncı öğe olarak toplanma yeri adını ekle. Bilinmiyorsa “Teyit bekliyor” yaz.
- edges satırı [ilk kimlik, ikinci kimlik, gerçek uzunluk (m), erişilebilirliği teyit edildi mi] dizisidir. Son değer true veya false. Aynı çifti tekrar girme. En fazla 120 nokta ve 400 geçiş.
- events dizisine [olay adı, kapanan kimlikler listesi] satırları koy. Örneğin [["Kapı kapanması",["A:H"]],["Çıkış kapanması",["X"]]]. Geçiş kodunun sırası edges ile aynı olsun. Olaylar birikimlidir. Boş olay dizisi mümkündür. state kaydedilen durumu taşır. Yeni model hazırlarken eski state alanını kaldır.

## Sonuçları yorumla

1. Önce engelsiz durumu çalıştır. Kopuk oda ve katları, çok uzun yolları, tek çıkışları, kör uçları ve erişilebilir bağlantıları incele. Ana ve ikinci yol farklı son çıkışlara göre hesaplanır. Aynı çıkışa giden başka güzergâhlar ayrıca araştırılmalıdır.
2. Haritada geçişleri ve noktaları kapat. Listeden tek nokta kaybını test et. Odanın kendisini kapatmakla geçiş kaybını ayır. Sırayla olayları uygula, geri al, erişilebilir bağlantılarla karşılaştır. Geçiş sayıları en kısa yol varsayımıyla atanmış yüklerdir. Eşit uzunluklarda paylaştırma yoktur.
3. Raporla birlikte senaryo JSON dosyasını ve istenirse yazdırılmış görünümü ver. Başlangıç, kapanmalar, bağlantısız kişi farkı, ortak geçiş, teyit ihtiyacı ve incelenecek düzeltmeyi listele. Öneriyi ayrı sürümde tekrar test et. Genişlik veya kapasiteyi ayrı incele. Model yangın fiziği, kalabalık, kuyruk, tahliye süresi, canlı navigasyon veya mevzuat uygunluğu hesaplamaz. Harici risk verisinde tarih, kaynak ve bölgeyi doğrula. Planı dış servise yükleme.

# Uygunluk ve eksiklik raporu

Bu adım bütün analizleri yeniden çalıştırır ve tüm katların sonuçlarını tek raporda toplar. [Ekipman analizlerinde](ekipman.md) ve [metrajda](takeoff.tr.md) kullandığın model dosyalarını kullan. Rapor mühendis için bir ön kontroldür. Uygunluk belgesi değildir ve hiçbir yerinde binanın uygun olduğunu söylemez.

1. Önce analizleri bitir. Her pafta için bir model dosyası kullan.
2. Programı bütün model dosyalarıyla çalıştır.
3. report.html dosyasını tarayıcıda aç. Her açık eksiği inceleme çizimiyle birlikte oku.
4. Tarayıcıdan yazdır veya PDF olarak kaydet (A4 yatay). Çizimlerle birlikte mühendise ver.

```sh
python scripts/report.py kat1.json kat2.json sonuc --project "İş merkezi" --date 2026-12-27
```

--date yazılmazsa rapor bugünün tarihini taşır. report.json aynı veriyi başka programlar için içerir.

## Bölümler

| Bölüm | Anlamı |
|---|---|
| Açık eksikler | Kırmızı. Önerilen ögelerin tamamı uygulansa da kalır. Ögeyi düzelt veya yeni aday gir ve yeniden çalıştır |
| Öneriyle kapanan eksikler | Mavi. Bugün eksiktir. Yalnızca o analizin önerdiği ögelerin tamamı uygulanırsa kapanır |
| Tavsiyeler | Kuralın mevcut binada zorunlu kılmadığı konular. Kararı mühendis verir |
| Elle kontrol | Programın karar veremediği konular |
| Doğrulanmamış veri | inventory modundaki modeller. Bunların sonucu yoktur |
| Kapsam | Analiz ve kat bazında sonuç ile yapılmayan analizlerin listesi |
| Elenen adaylar | Bir kontrolü geçemeyen önerilen yerler ve nedenleri |
| Kaynaklar | Çizim, ölçü kaynağı, modelde yazılı kural ve yönetmelik |

- "Eksik bulunmadı" yalnızca girilen verilerle yapılan kontroller için geçerlidir. Çizgi, o katta analiz yapılmadığını gösterir.
- "Mevcut" ölçülen değeri, "Sınır / gerekli" karşılaştırıldığı değeri gösterir. Öneri yarar sağlıyor ama yetmiyorsa öneriden sonraki değer parantez içinde yazar.
- Bir analiz bir katı yalnızca bir kez kapsayabilir. Merdiven veya pompa gibi bütün binaya ait bir ögenin bulgusu, birkaç paftada geçse de bir kez listelenir. Kapsam tablosu onu yine her katta sayar.
- Metni olmayan bir kod olduğu gibi görünür. Bunu program hatası olarak bildir.

## Dayanak sütunu

Türkiye'de bu sütun, modeldeki 2007 veya 2026 yönetmeliğine göre kontrol için açılacak maddeleri yazar. Modelde building existing ise mevcut binalar bölümünü gösterir. Toplanma alanları, OED ve ilk yardımın kendi yönetmelikleri vardır. Liste metne giden bir yol göstericidir, hukuki görüş değildir. İstisnaları, geçiş hükümlerini ve yerel koşulları mühendis değerlendirir. Başka ülkelerde sütun modeldeki kuralı yazar.

Maddeler Aralık 2026'da [2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) ve [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) metinleriyle karşılaştırıldı. Kullanmadan önce güncel metni doğrula.

## Teslim etmeden önce

- Yapılmayan her analizi söyle. Eksik analiz iyi sonuç demek değildir.
- Üstteki notu kaldırma, açık konuları elle değiştirme. Modeli düzelt ve yeniden çalıştır.
- İnceleme kutusunu mühendis için boş bırak. Ad, karar veya imza yazma.
- Rapor binanın zayıf noktalarını içerir. Yalnızca ihtiyacı olanlarla paylaş.

## Yazılım testi

kat1.json olarak kaydet. Değerler yalnızca deneme içindir. E2 çıkışındaki dar merdiven açık kalır. Aday çıkış X, yükün yarısı eksiğini kapatır.

```json
[{
  "kind":"width",
  "country":"TR",
  "lang":"tr",
  "floor":"L1",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"Ek-5",
  "mode":"analysis",
  "review_label":[45,160],
  "spaces_verified":true,
  "sites_screened":true,
  "scope":"floor",
  "occupancy":"office",
  "building":"new",
  "sprinklered":false,
  "high_rise":false,
  "nodes":{"E1":[40,100],"E2":[240,100],"X":[200,190]},
  "spaces":{"open":{"use":"office","area_m2":1500,"area_basis":"gross"}},
  "confirmed":["E1","E2"],
  "credited":["E1","E2"],
  "eligible":["X"],
  "exits":{"E1":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]},
    "E2":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":60}]},
    "X":{"basis":"test","safe_discharge":true,"clear":true,"openable":true,"parts":[{"type":"door","width_cm":100,"leaves":1,"height_cm":210,"opens_outward":true,"panic":true},{"type":"stair","width_cm":100}]}}
}]
```

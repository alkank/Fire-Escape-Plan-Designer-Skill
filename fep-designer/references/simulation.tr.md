# Tahliye simülasyonu

Bekleme noktasına varan kişi kurtarılana kadar içeride sayılır. rescue_pending durumunda tam tahliye süresi verilmez. Mor noktalar kurtarma bekleyen kişileri gösterir.

Bu adım herkesi mekân, koridor, kapı ve merdivenlerden oluşan bir ağda yürütür. Her katın ve binanın ne zaman boşalacağını tahmin eder. Kuyrukları gösterir, mevcut ve önerilen çıkışları karşılaştırır ve tahliyeyi plan üzerinde canlandırır. Sonuç mühendis için bir tahmindir, uygunluk belgesi değildir.

1. Önce [kaçış mesafesi, genişlik ve merdiven analizlerini](ekipman.md) bitir. Aynı kişi sayısını, çıkışları ve temiz genişlikleri kullan.
2. Bütün bina için tek model hazırla. Genişlik, uzunluk ve kişi sayısını yerinde veya ölçülü çizimde doğrula, sonra network_verified ve loads_verified değerlerini true yap.
3. Algılama, alarm ve harekete geçme sürelerini ve kullanılabilir süreyi mühendisten iste. Bunları asla uydurma.
4. Programı çalıştır, evacuation.html dosyasını aç, senaryo seç ve oynat. Çizimlerle birlikte mühendise ver.

```sh
python scripts/simulate.py bina.json sonuc
```

## Model

| Alan | Anlamı |
|---|---|
| floors | Her katın mm olarak pafta ölçüsü. İsteğe bağlı base, aynı ölçüdeki SVG, PNG veya JPG plandır. Yolu model dosyasına göre yazılır |
| nodes | Kat ve paftadaki mm konumu |
| links | İki düğüm, tür (door kapı, corridor koridor, stair merdiven, ramp rampa) ve temiz width_cm. Kapı dışındakilerde ölçülen yürüme uzunluğu length_m gerekir. Merdivende ayrıca riser_mm ve tread_mm yazılır, uzunluk eğim boyunca ölçülür |
| exits | Kişilerin güvende sayıldığı düğümler |
| refuges | Kurtarma beklenen düğümler. Buradakiler tahliye edilmiş sayılmaz |
| spaces | Düğüm, persons, inner_m (mekân içindeki en uzun yürüyüş), start_s (alarmdan sonra ilk ve son kişinin harekete geçmesi) ve isteğe bağlı speed_factor ile to |
| timing | detection_s, alarm_s ve kaynağı |
| available_s | İsteğe bağlı. Bina (building) ve/veya kat için saniye, margin_s güvenlik payı ve kaynağı. Yazılmazsa karşılaştırma yapılmaz |
| scenarios | id ve kapalı çıkış, bağlantı veya düğümler (blocked) |
| candidates | İncelenmiş öneriler: yeni bağlantı ve çıkışlar veya mevcut bağlantıyı genişleten widths_cm |

- Her çıkışın kaybını sırayla dene. Rapor hiçbir senaryoda kapatılmayan çıkışları yazar.
- Yavaş yürüyenleri düşük speed_factor ile ayrı mekân olarak gir. Merdiven kullanamayanları to ile bekleme noktasına gönder ve kurtarılmalarını ayrıca planla.
- to, mekândaki herkesi çıkış veya bekleme noktalarına dağıtır, örneğin {"E1":40,"E2":60}. Çıkışı kapanan kişi en yakın açık çıkışa gider. Bekleme noktası kapanan kişinin çıkış yolu yoktur.
- Gruplar aynı bağlantıyı ters yönlerde kullanamaz. Dağılımı değiştir veya modeli böl.
- Bir model en çok 5000 kişi alır.

## Hesap

- Hız ve akış [CFPA-E Kılavuz 19:2023](https://cfpa-e.eu/app/uploads/2022/05/CFPA_E_Guideline_No_19_2023-F.pdf) tablo 9–11'deki hidrolik modele uyar: düz yolda 1,40, merdivende 1,00–1,23, a = 0,266 m²/kişi. Düz yolda serbest yürüyüş 1,19 m/sn'dir.
- Etkili genişlik, temiz genişlikten kapı ve merdivende her yandan 15 cm, koridor ve rampada her yandan 20 cm düşülerek bulunur.
- Metrekarede 3,5 kişiyle dolan bağlantı arkadakileri bekletir. Birleşme noktasında geliş sırası geçerlidir.
- Son harekete geçen kişi mekânın çıkışına en uzak kişi sayılır.
- Kişiler yürüme süresine göre en yakın açık çıkışa gider. En fazla 5 sn uzaktaki diğer çıkışlar kapasiteye göre paylaşılır. Bu 5 sn bir standardın değil, programın kuralıdır. share_within_s ile değiştirip etkisini görmek için yeniden çalıştır.
- 191/254 mm'den dik merdiven için burada yayımlanmış değer yoktur. Mühendis k ve k_basis girer.

Duman, ısı, panik, geri dönenler, içeri giren itfaiye ve sıkışan kapılar hesaba katılmaz. Sonuç her çalıştırmada aynıdır, istatistiksel dağılım içermez. Mühendis bu etkileri istiyorsa uzman program kullan.

## Sonuç

- Süreler yangının başlangıcından itibaren verilir. Bir kat, orada bulunan herkes merdivene veya dışarıya geçtiğinde boşalmış sayılır.
- Güvenlik payı düşülmüş süreyi aşan sonuç kırmızıdır. Program bunu bütün senaryolarda gideren en az sayıda adayı (en çok üç) önerir. Hiçbiri yetmiyorsa en iyi seçeneği gösterir ve yetmediğini yazar.
- 2007 ve 2026 yönetmeliklerinde tahliye süresi sınırı bulunamadı. Yönetmelikler mesafeyi, genişliği ve çıkış sayısını sınırlar. Kısa süre o analizlerdeki eksiği ortadan kaldırmaz.
- Kuyruk tek başına kusur değil, bilgidir.
- evacuation.json aynı sonuçları içerir. Dosyalar binanın zayıf noktalarını gösterir. Yalnızca ihtiyacı olanlarla paylaş.

## Yazılım testi

bina.json olarak kaydet. Değerler yalnızca deneme içindir. E1 kaybedilince birinci kat aynı merdivenden inip zemin katı geçmek zorundadır. X çıkışı ona ikinci bir yol verir.

```json
{
  "kind":"evacuation",
  "lang":"tr",
  "project":"Örnek ofis",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "network_verified":true,
  "loads_verified":true,
  "scale_denominator":200,
  "floors":{
    "L1":{"size_mm": [297, 210]},
    "L0":{"size_mm": [297, 210]}},
  "nodes":{
    "A1":{"floor": "L1", "at": [100, 100]},
    "S1":{"floor": "L1", "at": [220, 100]},
    "L1a":{"floor": "L1", "at": [224, 100]},
    "X":{"floor": "L1", "at": [60, 100]},
    "P":{"floor": "L1", "at": [64, 100]},
    "S0":{"floor": "L0", "at": [224, 100]},
    "A0":{"floor": "L0", "at": [150, 100]},
    "E1":{"floor": "L0", "at": [230, 100]},
    "E2":{"floor": "L0", "at": [64, 100]},
    "H0":{"floor": "L0", "at": [70, 100]}},
  "links":{
    "C1":{"nodes": ["A1", "S1"], "type": "corridor", "width_cm": 150, "length_m": 24},
    "D1":{"nodes": ["S1", "L1a"], "type": "door", "width_cm": 90},
    "ST":{"nodes": ["L1a", "S0"], "type": "stair", "width_cm": 120, "length_m": 9, "riser_mm": 170, "tread_mm": 290},
    "D0":{"nodes": ["S0", "E1"], "type": "door", "width_cm": 100},
    "C0":{"nodes": ["A0", "H0"], "type": "corridor", "width_cm": 150, "length_m": 16},
    "C2":{"nodes": ["A0", "S0"], "type": "corridor", "width_cm": 150, "length_m": 14.8},
    "D2":{"nodes": ["H0", "E2"], "type": "door", "width_cm": 100}},
  "exits":["E1", "E2"],
  "spaces":{
    "ofis1":{"node": "A1", "persons": 120, "inner_m": 12, "start_s": [30, 90]},
    "ofis0":{"node": "A0", "persons": 60, "inner_m": 10, "start_s": [30, 90]}},
  "timing":{"detection_s": 60, "alarm_s": 30, "basis": "test"},
  "available_s":{"building": 390, "L1": 330, "margin_s": 60, "basis": "test"},
  "scenarios":[{"id": "Bütün çıkışlar açık"}, {"id": "E1 kullanılamıyor", "blocked": ["E1"]}, {"id": "E2 kullanılamıyor", "blocked": ["E2"]}],
  "candidates":{"X": {"basis": "test", "links": {"CX": {"nodes": ["A1", "P"], "type": "corridor", "width_cm": 150, "length_m": 7.2}, "DX": {"nodes": ["P", "X"], "type": "door", "width_cm": 100}}, "exits": ["X"]}}
}
```

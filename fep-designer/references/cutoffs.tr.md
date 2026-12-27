# Elektrik, gaz ve acil enerji kesme noktaları

Önce ölçek kontrolünü tamamla. [Ekipman kılavuzuna](ekipman.md) göre milimetre ölçülü, temiz bir SVG altlık hazırla. Her modelde tek katı incele. Bu analiz binadaki her elektrik, gaz ve acil enerji kaynağının kesilip kesilemediğini, bir kesme noktasının yangın pompası gibi acil bir yükü de durdurup durdurmadığını kontrol eder.

Bu modeli doldurmak için hiçbir şalteri veya vanayı çalıştırma. Devreleri tek hat şemasından ve gaz projesinden al. Elektrikçiye ve gaz şirketine sahada doğrulat.

1. Binanın bütün kaynaklarını supplies içine yaz. Jeneratör, kesintisiz güç kaynağı, batarya ve güneş panellerini de ekle. Unutulan kaynak enerjili kalır.
2. Yürüyüş ağını links içinde ölçülmüş metrelerle çiz. İtfaiyenin veya eğitimli personelin kullandığı girişleri arrivals içine yaz.
3. Belgeli kesme noktalarını confirmed, yalnızca sahada kontrol edilenleri credited listesine yaz. İncelenmiş yeni konumları eligible listesine ekle. Her birini points içinde tanımla.
4. Yangında çalışmaya devam etmesi gereken yükleri, onları besleyen kaynaklarla loads içine yaz. Yoksa {} gir.
5. Kazan dairesi bu kattaysa sınırını rooms içinde çiz.

## Türkiye'deki kurallar

| Konu | Kural |
|---|---|
| Kazan dairesi | Ana gaz vanası, ana devre kesici ve ana pano dairenin dışında, kolay ulaşılan yerdedir. Gaz vanasının yerini gösteren levha bina girişine asılır ([2007](https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=200712937&MevzuatTur=21&MevzuatTertip=5) ve [2026](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) m.55). Elektrik, daireye girmeden dışarıdan kesilir (2007 m.112, 2026 m.114) |
| Acil durum devreleri | Kaçış aydınlatması, yönlendirme, yangın alarmı ve benzeri sistemler diğer devrelerin kesilmesinden etkilenmez (2026 m.67) |
| Güneş panelleri | Acil durum devre kesicisi bulunur. Anahtar yangından etkilenmeyen ve kolay müdahale edilen yerde ya da en az 30 dakika dayanıklı kapalı bölmededir. Yerleşim planı devre kesicileri, kabloları ve eviricileri gösterir (2026 m.68, mevcut binalarda m.141) |
| Araç şarjı | Kapalı ve katlı açık otoparklarda acil elektrik kesme butonu bulunur (2026 m.60) |
| Deprem | Deprem tasarım sınıfı 1, 1a, 2 ve 2a olan binaların ana girişinde sarsıntıda gazı kesen cihaz bulunur (2026 m.114). 2007 kuralı deprem bölgelerini ve bina kullanımlarını sayar. Kararı kendin ver ve seismic_required alanına yaz |
| LPG tankları | Vana otomatik ve uzaktan kapanır (2007 m.111, 2026 m.113) |

- Bu metinler yürüme mesafesi ve ana şalter için genel bir yer vermez. Jeneratör, kesintisiz güç kaynağı ve batarya için kesme noktası da yazmaz. Program bunu kendi güvenlik kontrolü olarak ister, çünkü şebeke kesildikten sonra bu kaynaklar devreleri enerjili tutabilir.
- Ana vananın yerini gaz şirketleri belirler. Bir [şartname](https://udas.com.tr/wp-content/uploads/2020/11/Dogal-gaz-ic-tesisat-sartnamesi.pdf) vanayı bina dışında, ana girişe yakın ve 180–210 cm yükseklikte ister. Kendi şirketinin şartnamesini oku ve gas_outside ile gas_height_cm alanlarını doldur.
- Gaz dedektörleri ve onlara bağlı otomatik vanalar için [gaz algılama kılavuzunu](gas-detection.tr.md) kullan.
- 2026 kuralları 1 Ocak 2028'de başlar. regulation 2007 iken program güneş paneli ayrıntılarını yalnızca sen girersen kontrol eder.

Türkiye dışında özel alanlar yalnızca girildiğinde kontrol edilir. Örnek olarak [2023 National Electrical Code](https://nyeia.com/2023-national-electrical-code-article-230-85-emergency-disconnects/) konutlarda dışarıda, binanın üzerinde veya binadan görülen bir acil kesici ister.

## Ölçütler

| Alan | Anlamı |
|---|---|
| max_walk_m | İsteğe bağlı. Müdahale girişinden en uzun yürüyüş |
| gas_outside | İsteğe bağlı. Ana gaz vanası dışarıda olmalı |
| gas_height_cm | İsteğe bağlı. Vananın en düşük ve en yüksek konumu |
| basis | Değerlerin kaynağı ve belirleyen kişi |

## Kaynaklar ve yükler

Kaynak türleri: mains (şebeke), generator (jeneratör), ups (kesintisiz güç kaynağı), battery (batarya), solar (güneş paneli), ev (araç şarjı), gas (ana gaz), lpg, boiler_power (kazan dairesi elektriği), boiler_gas (kazan dairesi gazı).

| Alan | Anlamı |
|---|---|
| room | Bu kattaki kazan dairesinin sınırı |
| plate_at_entrance | boiler_gas. Vananın yerini gösteren levha |
| seismic_shutoff | gas. Depremde kapanan cihaz |
| plan_posted | solar. Yerleşim planı ve uyarı levhaları yerinde |

Yük türleri: pump (yangın pompası), smoke_control (duman tahliyesi), pressurisation (basınçlandırma), emergency_lift (acil durum asansörü), emergency_lighting (acil aydınlatma), alarm, voice_alarm (acil anons), other. battery true, yükün kendi bataryasıyla yeterli süre çalıştığını gösterir. upstream_of, yükün önünden beslendiği kesicileri sayar. Bu kesiciler yükü durdurmaz.

## Kesme noktaları

| Alan | Anlamı |
|---|---|
| isolates | Bu noktanın gerçekten kestiği kaynaklar |
| works | Yetkili kişi test etmiş |
| openable | Her saatte, anahtar aramadan ulaşılıp hemen kullanılıyor |
| clear | Önünde eşya veya araç yok |
| sign, status | Neyi kestiği yazılı, açık ve kapalı konumu ayırt ediliyor |
| outside_room | Daire veya nokta başka kattaysa kazan dairesi kaynakları için |
| fire_safe, remote | Tablodaki güneş paneli ve LPG kuralları |
| outside, height_cm | Ana gaz vanası |
| fire_service_only | Acil yükleri de durdurabilen, korumalı itfaiye anahtarı |
| floor, extra_m | Başka kattaki nokta. Yolun bu plandan çıktığı merdivene konur. extra_m kalan yoldur |

## Sonuçlar

- live, kullanılabilir hiçbir noktanın kesmediği kaynakları gösterir. Kırmızı yazılır.
- Çalışmayan, kilitli, önü kapalı veya çok uzak nokta sayılmaz. Kazan dairesi kaynaklarında dairenin içindeki veya yalnızca içinden geçilerek ulaşılan nokta da sayılmaz. Eksik işaret ve yanlış yükseklik sahada düzeltilir.
- cuts, tek bir noktanın durdurduğu acil yükleri gösterir. lost_if_all, bütün noktalar kullanılırsa duran yükleri gösterir. Pompa yanlışlıkla kapatılmasın diye bunları itfaiyeye bildir.
- Program enerjili kaynak bırakmayan en az sayıda incelenmiş noktayı ekler. max_new_points varsayılan olarak 3'tür. rejected uygun olmayan adayların nedenini verir.

Güneş paneli ile anahtar arasındaki kablolar kesmeden sonra da [gün ışığında enerjili kalır](https://iea-pvps.org/wp-content/uploads/2020/01/Task_12_Report_Photovoltaics_and_Firefighters__Operations_July_2017.pdf). Güzergâhlarını çizimde göster. Kapatma sırasını, her noktayı kimin kullanacağını, transfer şalterlerini, kabloların yangın dayanımını, asansörde kalanların kurtarılmasını ve durunca tehlike oluşturan makineleri de elle kontrol et.

## Çizim katmanları

| Katman | İçerik |
|---|---|
| cutoff-existing | Belgeli noktalar, yolları, neyi kestikleri ve kusurları |
| cutoff-proposed | Yeni noktalar |
| cutoff-gaps | Kesilemeyen kaynaklar, eksik levha veya cihazlar, duran yükler |

Yazıyı nokta, daire veya giriş adıyla label_mm içinde taşı. existing-draft.svg yalnızca credited noktaları içerir. Veri doğrulanmadıysa mode inventory ve eligible [] kullan. review.svg dosyasını asılacak plana ekleme. Yetkili elektrik, gaz ve yangın mühendislerinin onayı yine gerekir.

[Simge](../assets/CUT.svg) bu proje için çizildi ve yalnızca inceleme içindir. Sahada ve itfaiye planında kurumun ve gaz şirketinin istediği işaretleri kullan.

## Yazılım testi

Diziyi models.json olarak kaydet. Değerler yalnızca deneme içindir. Güneş panellerini hiçbir nokta kesmediği için S önerilir. Pompa yalnızca M ve G birlikte kullanılırsa durur.

```sh
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"cutoff",
  "country":"TR",
  "regulation":"2026",
  "lang":"tr",
  "floor":"0",
  "drawing":"fixture",
  "dimensions":"synthetic",
  "rule":"2026 m.55, 67, 68, 114",
  "mode":"analysis",
  "review_label":[40,190],
  "scale_denominator":1000,
  "verified_network":true,
  "sites_screened":true,
  "criteria":{"basis":"test","max_walk_m":200},
  "seismic_class":"1",
  "arrivals":["E"],
  "nodes":{"E":[50,120],"M":[95,120],"G":[165,120],"S":[215,120],"B":[290,120]},
  "links":[["E","M",45],["M","G",70],["G","S",50],["S","B",75]],
  "rooms":{"BR":{"outline_mm":[[255,95],[330,95],[330,145],[255,145]]}},
  "supplies":{"MAINS":{"type":"mains"},"GEN":{"type":"generator"},"PV":{"type":"solar","plan_posted":true},"GAS":{"type":"gas","seismic_shutoff":true},"BGAS":{"type":"boiler_gas","room":"BR","plate_at_entrance":true},"BPOW":{"type":"boiler_power","room":"BR"}},
  "points":{"M":{"isolates":["MAINS","BPOW"],"works":true,"openable":true,"clear":true,"sign":true,"status":true},"G":{"isolates":["GAS","BGAS","GEN"],"works":true,"openable":true,"clear":true,"sign":true,"status":true},"S":{"isolates":["PV"],"fire_safe":true,"works":true,"openable":true,"clear":true,"sign":true,"status":true}},
  "loads":{"PUMP":{"type":"pump","supplies":["MAINS","GEN"]},"EL":{"type":"emergency_lighting","supplies":["MAINS"],"battery":true}},
  "confirmed":["M","G"],
  "credited":["M","G"],
  "eligible":["S"]
}]
```

# Yangın Kaçış Planı Tasarım YZ Yeteneği 🔥🏃‍♂️‍➡️➜]

[English](README.md) · **Türkçe** [![Security: A — Skills Directory](https://www.skillsdirectory.com/api/skills/alkank-fep-designer/badge)](https://www.skillsdirectory.com/skills/alkank-fep-designer)

![İki çıkışlı kurgusal zemin kat kaçış planı](docs/plan-tr.svg)

FEP Designer ile kat çiziminden kaçış planı taslağı hazırlayabilir, baskı ölçeğini denetleyebilir ve kapanan geçişlerin etkisini çevrimdışı inceleyebilirsiniz. Tek [Agent Skills](https://agentskills.io/specification) paketi kullanılır. Varsayılan dil İngilizcedir. Türkçe isteklerde Türkçe çalışır.

## Geliştiriciden

Yetkili bir mühendis olarak FEP Designer’ı yangın kaçış planlarının hazırlanmasını kolaylaştırmak ve hızlandırmak için geliştirdim. Geliştirme sürecinde iş sağlığı ve güvenliği ile acil durum planlamasına ilişkin [eğitim dokümanlarından ve daha önce hazırlanmış kaçış planlarından](fep-designer/references/kaynaklar.md) yararlandım. Bu beceri, [ISO 23601:2020 — *Safety identification — Escape and evacuation plan signs*](https://www.iso.org/standard/80678.html) standardını temel alır.

## Son kontrol ve sorumluluk

Üretilen her plan bir taslaktır. Bu aracı geliştirmiş olmam, araçla hazırlanan planlara mühendis onayı verdiğim anlamına gelmez.

**Kullanımdan önce yetkili personelin son kontrolü zorunludur.** Yetkili personel her yeni veya güncellenmiş planı sahadaki koşullar ve geçerli mevzuat açısından kontrol etmelidir. Bu kontrol tamamlanmadan ve yetkili mühendis onayı alınmadan planı asmayın veya kullanmayın.

**Sorumluluk reddi**

Yürürlükteki hukukun izin verdiği azami ölçüde, bu deponun sahibi, bu araçla hazırlanan veya değiştirilen planlardaki hata ve eksikliklerden ya da bu planların kullanılmasından veya bunlara güvenilmesinden doğabilecek hiçbir zarar, kayıp, yaralanma, ölüm veya üçüncü kişi talebi için sorumluluk kabul etmez.

## Zorunlu girdi

**Kat planının üzerinde okunabilir uzunluk ölçüleri bulunmalıdır.** Ajanın açabildiği DXF, DWG, PDF, PNG, JPG/JPEG ve benzeri biçimler kullanılabilir. Her katta ölçü çizgileri, değerler ve birimler görünür olmalıdır. Yalnızca ölçek, alan bilgisi veya sohbete yazılan ölçüler yeterli değildir.

Plan yoksa veya ölçüleri doğrulanamıyorsa ajan çalışmaya başlamadan ölçülü plan ister. CAD dosyası açılamıyorsa ölçü katmanları görünür bir PDF veya DXF aktarımı gönderin. Görseller ve bağımsız tatbikat örneği yalnızca arayüzü tanıtır.

## Kurulum

[Skills CLI](https://github.com/vercel-labs/skills) ile aşağıdaki komutu çalıştırıp ajanlarınızı seçin.

```sh
npx skills add alkank/Fire-Escape-Plan-Designer-Skill --skill fep-designer
```

Elle kurulum için [fep-designer](fep-designer) klasörünü tüm içeriğiyle aşağıdaki proje veya kişisel beceri dizinlerinden birine kopyalayın. Yeni bir oturum açın.

| Ajan | Proje | Kişisel |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/` | `~/.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | `~/.claude/skills/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) | `.github/skills/` | `~/.copilot/skills/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills/` | `~/.gemini/skills/` |

Diğer ajanlarda beceri içe aktarma özelliğini kullanın veya klasörü ekleyip ajandan [SKILL.md](fep-designer/SKILL.md) dosyasını ve bağlantılı yönergeleri okumasını isteyin. Otomatik keşif ve çıktı oluşturma ajanın yeteneklerine bağlıdır. Temel iş akışı eklenti gerektirmez.

## Örnek istek

> fep-designer ile ekli ölçülü kat planından Türkçe A3 kaçış panosu taslağı hazırla. Doğrulanmamış çıkışları ve eksik saha bilgilerini listele.

- [Türkçe iş akışı](fep-designer/references/workflow.tr.md)
- [A3 SVG şablonu](fep-designer/assets/a3.tr.svg)
- [Python 3 ile ölçek kontrolü](fep-designer/references/tasarim.md)
- [Çevrimdışı tatbikat](fep-designer/assets/tatbikat.html) dosyasını indirip tarayıcıda açın. [Senaryo JSON biçimi](fep-designer/references/tatbikat.md) iki dilde de aynıdır.

## Baskı ve saha denetimi

[Tasarım kılavuzu](fep-designer/references/tasarim.md) ölçü, aydınlatma, malzeme, montaj ve düzenli kontrol adımlarını içerir. [Baskı aracı](fep-designer/scripts/print_check.py) elle girilen ölçüleri sınar. Sonuç bir ISO uygunluk belgesi değildir.

## Kaçış mesafesi ve çıkmaz koridorlar

[Mesafe kılavuzu](fep-designer/references/travel.tr.md) ölçülü planlarda güzergâh ölçümünü açıklar. Tek yön, iki yön ve çıkmaz koridor uzaklıklarını geçerli sınırlarla karşılaştır. Mevcut ve önerilen güzergâhları ayrı katmanlarda göster, aşımları kırmızıyla işaretle ve incelenmiş konumlardan alternatif çıkış öner. Önerileri teknik inceleme paftasında tut.

| Analiz | Mevcut | Önerilen | Aşımlar |
|---|---|---|---|
| <img src="fep-designer/assets/TX.svg" width="32" alt="TX"> Çıkışlar ve kaçış güzergâhları | `travel-existing` | `travel-proposed` | `travel-gaps` |

## Çıkış sayısı ve genişlikleri

[Genişlik kılavuzu](fep-designer/references/width.tr.md) kullanıcı yükü hesabını açıklar. Çıkış sayısını, temiz genişlikleri, yük dağılımını ve kapı koşullarını denetle. Eksikleri kırmızıyla işaretle ve incelenmiş konumlardan ek çıkış öner. Önerileri teknik inceleme paftasında tut.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/TX.svg" width="32" alt="TX"> Çıkış kapasitesi ve genişlikleri | `width-existing` | `width-proposed` | `width-gaps` |

## Kaçış merdivenleri

[Merdiven kılavuzu](fep-designer/references/stairs.tr.md) bütün katların kaçış merdivenlerini kapsar. Alttaki kolların gereğini en kalabalık kat belirler. Sayıyı, kapasiteyi, sürekliliği, basamak ve sahanlıkları, korunumu ve dışarı çıkışı denetle. Eksikleri kırmızıyla işaretle ve incelenmiş konumlardan ek merdiven öner. Önerileri teknik inceleme paftasında tut.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/ST.svg" width="32" alt="ST"> Merdiven kapasitesi ve ölçüleri | `stairs-existing` | `stairs-proposed` | `stairs-gaps` |

## Yangın kompartımanları ve yangın kapıları

[Kompartıman kılavuzu](fep-designer/references/compartments.tr.md) kattaki kompartıman alanlarını, çevreleyen duvarları, döşemeleri, yangın kapılarını ve diğer açıklıkları kapsar. Yetersiz duvar veya kapının iki yanındaki mekânlar tek alan sayılır. Eksikleri kırmızıyla işaretle ve incelenmiş konumlardan bölme duvarı öner. Önerileri teknik inceleme paftasında tut.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/FD.svg" width="32" alt="FD"> Kompartımanlar ve yangın kapıları | `compartment-existing` | `compartment-proposed` | `compartment-gaps` |

## Duman tahliyesi ve basınçlandırma

[Duman kontrolü kılavuzu](fep-designer/references/smoke-control.tr.md) otopark, depo ve diğer mekânlarda duman tahliyesini, merdiven ve asansör kuyularındaki açıklıkları, basınçlandırma fanlarını kapsar. Debiyi gereken değerle karşılaştır, eksikleri kırmızıyla işaretle ve incelenmiş konumlardan sistem öner. Türkiye için 2007 veya 2026 yönetmeliğini seç.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/SC.svg" width="32" alt="SC"> Duman tahliyesi ve basınçlandırma | `smokecontrol-existing` | `smokecontrol-proposed` | `smokecontrol-gaps` |

## Toplanma alanları

[Toplanma alanı kılavuzu](fep-designer/references/assembly.tr.md) vaziyet planında, çıkışlardan ayrılan herkesin yeterli büyüklükte ve güvenli bir alana ulaşıp ulaşmadığını denetler. Binalara ve tehlikelere uzaklığı, dış güzergâhları, levhaları ve sayımı kontrol et. Eksikleri kırmızıyla işaretle, kişileri yeniden dağıt ve incelenmiş konumlardan alan öner. Türkiye mevzuatı uzaklık veya kişi başına alan vermez, kullanılan değerlerin dayanağını kaydet.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/E007.svg" width="32" alt="E007"> Toplanma alanları | `assembly-existing` | `assembly-proposed` | `assembly-gaps` |

## Engelli erişimi ve bekleme noktaları

[Engelli erişimi kılavuzu](fep-designer/references/access.tr.md) merdiven kullanamayan kişiler içindir. Her katta engelsiz güzergâhları, kapı genişliklerini, rampaları, tahliye bekleme noktalarını, işaretleri, yardım çağrısını ve tahliye yöntemini kontrol et. Engelleri kırmızıyla işaretle ve incelenmiş konumlardan bekleme noktası öner. Yalnızca kişi sayısı kaydet, ad veya sağlık bilgisi yazma.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/REF.svg" width="32" alt="REF"> Güzergâh ve bekleme noktası | `access-existing` | `access-proposed` | `access-gaps` |

## İlk yardım noktaları ve AED (OED)

[İlk yardım kılavuzu](fep-designer/references/first-aid.tr.md) OED cihazları ve ilk yardım noktaları içindir. Yürüme süresini veya mesafesini, bina türüne göre OED sayısını, ilk yardımcıları, erişimi, işaretleri ve kullanıma hazır olmayı kontrol et. Sınırı aşan yolları kırmızıyla işaretle ve en az sayıda incelenmiş konum öner.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/AED.svg" width="32" alt="OED"> OED cihazları | `aed-existing` | `aed-proposed` | `aed-gaps` |
| <img src="fep-designer/assets/AID.svg" width="32" alt="İlk yardım"> İlk yardım noktaları | `aid-existing` | `aid-proposed` | `aid-gaps` |

## Elektrik, gaz ve acil enerji kesme noktaları

[Kesme noktaları kılavuzu](fep-designer/references/cutoffs.tr.md) elektrik, gaz, jeneratör, kesintisiz güç kaynağı, batarya, güneş paneli ve araç şarjı içindir. Kesilemeyen kaynakları kırmızı yaz, yangın pompasını veya başka bir acil yükü de durduran noktaları bul ve en az sayıda incelenmiş nokta öner.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/CUT.svg" width="32" alt="Kesme noktası"> Kesme noktaları | `cutoff-existing` | `cutoff-proposed` | `cutoff-gaps` |

## Gaz algılama ve otomatik gaz kesme

[Gaz algılama kılavuzu](fep-designer/references/gas-detection.tr.md) kazan dairesi, mutfak ve LPG istasyonlarındaki gaz dedektörleri ile otomatik kesme vanaları içindir. Gaz türünü, yüksekliği, kaçak noktalarına mesafeyi ve kumanda bağlantılarını kontrol et. Algılanmayan kaçak noktalarını kırmızıyla işaretle ve en az sayıda incelenmiş cihaz öner.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/GD.svg" width="32" alt="Gaz dedektörü"> <img src="fep-designer/assets/GV.svg" width="32" alt="Otomatik gaz vanası"> Gaz dedektörleri ve vanalar | `gas-existing` | `gas-proposed` | `gas-gaps` |

## Yangın battaniyeleri

[Yangın battaniyesi kılavuzu](fep-designer/references/fire-blankets.tr.md) ocak, tezgâh ve benzeri küçük riskler içindir. Odayı, yürüme mesafesini, boyutu, yağ sınırını ve battaniyenin durumunu kontrol et. Uygun battaniyesi olmayan riskleri kırmızıyla işaretle ve en az sayıda incelenmiş konum öner. Türkiye yangın yönetmeliklerinde battaniye zorunluluğu bulunmadı.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/BL.svg" width="32" alt="Yangın battaniyesi"> Yangın battaniyeleri | `blanket-existing` | `blanket-proposed` | `blanket-gaps` |

## İtfaiye araç erişimi

[İtfaiye araç erişimi kılavuzu](fep-designer/references/vehicle-access.tr.md) vaziyet planında itfaiye yolları, çıkmazlar, manevra alanları, zayıf duvarlar ve araç konumları içindir. Hortum yolunu binaların çevresinden ölç, ulaşılamayan cepheyi ve uygunsuz yolları kırmızıyla işaretle, en az sayıda incelenmiş konumu yollarıyla birlikte öner.

| Analiz | Mevcut | Önerilen | Eksikler |
|---|---|---|---|
| <img src="fep-designer/assets/FV.svg" width="32" alt="İtfaiye aracı"> İtfaiye yolları ve konumları | `vehicle-existing` | `vehicle-proposed` | `vehicle-gaps` |

## Metraj

Analizlerden sonra [metraj kılavuzuyla](fep-designer/references/takeoff.tr.md) sağlam, kusurlu, doğrulanmamış ve yeni kalemleri kat kat Excel dosyasına say. Ürün bilgisini specs alanına yaz, ölçülmüş boru ve kabloları ek kalem olarak gir, bütün açık konuları bildir. Ürün, uzunluk veya fiyat uydurma.

## Uygunluk ve eksiklik raporu

Analizlerden sonra [rapor kılavuzuyla](fep-designer/references/report.tr.md) bütün katları yazdırılabilir tek HTML raporunda topla: açık eksikler, öneriyle kapanan eksikler, tavsiyeler, elle kontroller, doğrulanmamış veri ve yapılmayan analizler. Her bulguda ölçülen değer, sınır ve madde yazar. Rapor ön kontroldür, uygunluk belgesi değildir. İnceleme kutusunu mühendise bırak.

## Tahliye simülasyonu

Kaçış mesafesi, genişlik ve merdiven analizlerinden sonra [simülasyon kılavuzuyla](fep-designer/references/simulation.tr.md) her katın ve binanın ne zaman boşalacağını tahmin et. Her çıkışın kaybını dene, kuyrukları göster, aday çıkışları karşılaştır ve tahliyeyi plan üzerinde canlandır. Harekete geçme sürelerini ve kullanılabilir süreyi mühendisten al. Sonuç tahmindir, uygunluk belgesi değildir.

## Türkiye yangın yönetmeliği

27 Kasım 2026'da [yeni yangın yönetmeliği](https://www.resmigazete.gov.tr/eskiler/2026/11/20261127-21.pdf) yayımlandı, 1 Ocak 2028'de yürürlüğe girer. O tarihe kadar 2007 yönetmeliği geçerlidir. Bütün analizler ikisini de kapsar. Her modelde regulation alanına 2007 veya 2026 yaz. Alan boşsa 2007 değerleri uygulanır. Yapı sahibi yeni kuralları seçmedikçe mevcut binalarda 2007 kuralları sürer. Farklar için [karşılaştırmaya](fep-designer/references/ekipman.md#türkiye-yangın-yönetmeliği) bak.

## Acil anons santralleri

[Santral kılavuzu](fep-designer/references/vacie.tr.md) ölçülü planlarda tespit ve yerleşim önerilerini açıklar. Anons bölgelerini, hoparlör hatlarını, eşzamanlı yükleri ve acil yayın önceliğini kontrol et. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İnceleme noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/VACIE.svg" width="32" alt="VACIE"> Acil anons santrali | `vacie-existing` | `vacie-proposed` | `vacie-gaps` |

## Acil anons hoparlörleri

[Hoparlör kılavuzu](fep-designer/references/speakers.tr.md) ölçülü kat planında tespit ve yerleşim önerilerini açıklar. Her anons bölgesinde dinleme noktalarındaki ses düzeyini, konuşma anlaşılırlığını ve hat yüklerini doğrula. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İnceleme noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/VAS.svg" width="32" alt="VAS"> Acil anons hoparlörü | `speaker-existing` | `speaker-proposed` | `speaker-gaps` |

## Yangın alarm panelleri

[Panel kılavuzu](fep-designer/references/panels.tr.md) ölçülü planlarda ana, tali ve tekrarlayıcı panellerin tespitini ve yerleşim önerilerini açıklar. Her vardiyada izlemeyi ve ana panel kapasitesini kontrol et. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İnceleme noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/FACP.svg" width="32" alt="FACP"> Yangın alarm paneli | `panel-existing` | `panel-proposed` | `panel-gaps` |

## Yangın su depoları

[Depo kılavuzu](fep-designer/references/tanks.tr.md) ölçülü planlarda tespit, yerleşim önerisi ve rezerv kontrolünü açıklar. Yalnızca yangına ayrılan ve çekilebilen suyu hesaba kat. Hidrolik hesap sonucuna öncelik ver. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İnceleme noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/FWT.svg" width="32" alt="FWT"> Yangın su deposu | `tank-existing` | `tank-proposed` | `tank-gaps` |

## Yangın pompaları

[Pompa kılavuzu](fep-designer/references/pumps.tr.md) ölçülü planlarda tespit, yerleşim önerisi ve kapasite kontrolünü açıklar. Ana ve yedek pompaları ayrı değerlendir. Jokey pompasını söndürme debisine katma. Önerileri teknik inceleme paftasında tut. Hidrolik hesap ve yetkili mühendis onayı ayrıca gereklidir.

| Cihaz | Mevcut | Önerilen | İnceleme noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/FP.svg" width="32" alt="FP"> Yangın pompası | `pump-existing` | `pump-proposed` | `pump-gaps` |

## İtfaiye su alma ağızları

[Su alma ağzı kılavuzu](fep-designer/references/outlets.tr.md) ölçülü kat planlarında tespit, yerleşim önerisi ve güzergâh boyunca erişim kontrolünü açıklar. Su alma ağızlarını su verme bağlantılarından, hidrantlardan ve yangın dolaplarından ayrı doğrula. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İncelenecek alanlar |
|---|---|---|---|
| <img src="fep-designer/assets/FHO.svg" width="32" alt="FHO"> İtfaiye su alma ağzı | `outlet-existing` | `outlet-proposed` | `outlet-gaps` |

## İtfaiye su verme bağlantıları

[Bağlantı kılavuzu](fep-designer/references/fdc.tr.md) ölçülü vaziyet planlarında tespit, yerleşim önerisi ve araç erişimi kontrolünü açıklar. Su verme ağızlarını hidrantlardan ve su alma ağızlarından ayrı doğrula. Her bağlantının beslediği sistemi kontrol et. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İnceleme noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/FDC.svg" width="32" alt="FDC"> İtfaiye su verme bağlantısı | `fdc-existing` | `fdc-proposed` | `fdc-gaps` |

## Dış yangın hidrantları

[Hidrant kılavuzu](fep-designer/references/hidrantlar.md) ölçülü vaziyet planlarında tespit ve yerleşim önerilerini açıklar. Hidrant aralıklarını ve hortum erişimini ayrı kontrol et. İtfaiye erişimi ve bağlantı koşullarını doğrula. Önerileri teknik inceleme paftasında tut. Hidrolik hesap ve yetkili mühendis onayı ayrıca gereklidir.

| Cihaz | Mevcut | Önerilen | Kontrol alanları |
|---|---|---|---|
| <img src="fep-designer/assets/HYD.svg" width="32" alt="HYD"> Yangın hidrantı | `hydrant-existing` | `hydrant-proposed` | `hydrant-gaps` |

## Sprinkler başlıkları

[Sprinkler kılavuzu](fep-designer/references/sprinkler.tr.md) ölçülü planlarda başlık tespitini ve doğrulanmış dikdörtgen yerleşimlerde eksik başlık önerilerini açıklar. Başlık aralığını, duvar mesafesini ve başlık başına alanı proje sınırlarıyla karşılaştır. Hidrolik hesap ve yetkili mühendis onayı ayrıca gereklidir. Önerileri teknik inceleme paftasında tut.

| Cihaz | Mevcut | Önerilen | İncelenecek alanlar |
|---|---|---|---|
| <img src="fep-designer/assets/SPK.svg" width="32" alt="SPK"> Sprinkler başlığı | `sprinkler-existing` | `sprinkler-proposed` | `sprinkler-gaps` |

## Yangın alarm sirenleri ve flaşörleri

[Sesli ve görsel uyarı kılavuzu](fep-designer/references/uyarilar.md) cihaz tespitini, yerleşim önerilerini ve nokta bazlı kapsama kontrolünü açıklar. Ölçülü planda siren ve flaşörleri ayrı tara. Birleşik cihazları tek fiziksel kimlikle kaydet ve iki işlevi ayrı değerlendir. Doğrulanmamış noktaları incelemeye bırak. Önerileri yalnızca teknik inceleme paftasında göster.

| Cihaz | Mevcut | Önerilen | Kontrol noktaları |
|---|---|---|---|
| <img src="fep-designer/assets/FS.svg" width="32" alt="FS"> Siren | `siren-existing` | `siren-proposed` | `siren-gaps` |
| <img src="fep-designer/assets/VAD.svg" width="32" alt="VAD"> Flaşör | `strobe-existing` | `strobe-proposed` | `strobe-gaps` |

## Duman ve ısı dedektörleri

[Dedektör kılavuzu](fep-designer/references/dedektorler.md) tarama, aday yerleşim ve tavan bölümü bazında kapsama incelemesini açıklar. SD ve HD teknik proje simgeleridir. Hesap için doğrulanmış cihaz ve tavan verileri gerekir.

| Tür | Mevcut | Öneri | İncelenecek alanlar |
|---|---|---|---|
| <img src="fep-designer/assets/SD.svg" width="32" alt="SD"> Duman | `smoke-existing` | `smoke-proposed` | `smoke-gaps` |
| <img src="fep-designer/assets/HD.svg" width="32" alt="HD"> Isı | `heat-existing` | `heat-proposed` | `heat-gaps` |

## Acil çıkış levhaları ve acil aydınlatma

[Tarama ve yerleşim kılavuzu](fep-designer/references/yonlendirme.md) görüş mesafesi, yön, çalışma süresi ve aydınlık kontrollerini açıklar. Fotometrik veri olmadan yalnızca ön yerleşim önerilir.

| Cihaz | Mevcut | Öneri | Kontrol |
|---|---|---|---|
| <img src="fep-designer/assets/E001.svg" width="32" alt="E001"> <img src="fep-designer/assets/E002.svg" width="32" alt="E002"> Yönlendirme | `exit-existing` | `exit-proposed` | `exit-gaps` |
| <img src="fep-designer/assets/EL.svg" width="32" alt="EL"> Acil aydınlatma | `light-existing` | `light-proposed` | `light-gaps` |

## Yangın söndürme tüpleri ve dolapları

[Ekipman kılavuzu](fep-designer/references/ekipman.md) otomatik tarama, öneri ve kapsama adımlarını açıklar. Tüp adedi ve yürüyüş mesafesi, dolap aralığı ve kullanılabilir hortum erişimi ayrı incelenir.

| Cihaz | Mevcut | Öneri | Erişim açığı |
|---|---|---|---|
| <img src="fep-designer/assets/F001.svg" width="36" alt="F001"> Söndürücü | `ext-existing` | `ext-proposed` | `ext-gaps` |
| <img src="fep-designer/assets/F002.svg" width="36" alt="F002"> Dolap (F002 yalnız hortum makarası) | `cab-existing` | `cab-proposed` | `cab-gaps` |

## Yangın ihbar butonları

[Buton kılavuzu](fep-designer/references/butonlar.md) PDF, görsel ve DXF taramasını, aynı katta erişim hesabını ve aday yerleşimlerin karşılaştırmasını açıklar. Teknik SVG'de mevcut ve önerilen F005 işaretleri ayrı katmanlardadır. Mevcut durum taslağına yalnızca doğrulanmış cihazlar girer. DWG için ölçülü DXF veya PDF aktarımı gerekir.

<img src="fep-designer/assets/F005.svg" alt="F005" width="54">

## Tatbikat örneği

Batı çıkışı ve orta geçiş kapandığında kurgusal modelde 36 kişiden 32’sinin çıkış bağlantısı kesiliyor.

![İki kapanma sonrası erişilemeyen çıkışlar ve ortak geçişler](docs/drill-tr.png)

**Güvenlik**  
Tatbikat aracı yalnızca bağlantıları değerlendirir. Yangın yayılımını veya tahliye süresini hesaplamaz. Acil durumda yönlendirme için kullanmayın.

Her planın altında ayrı bir metin nesnesi bulunur. Düzenlenebilir kaynakta yalnızca `ai-notice` öğesini silerek notu kaldırabilirsiniz.

> Bu plan yapay zeka tarafından üretilmiştir. Yetkili mühendis onayı olmadan kullanılmamalıdır.

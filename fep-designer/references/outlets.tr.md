# İtfaiye su alma ağızları

Ölçülü kat planı ve milimetre birimli temiz SVG için [ekipman akışını](ekipman.md) izle. FHO, itfaiye veya eğitimli personelin tesisattan su aldığı ağzın proje simgesidir. FDC ise sisteme dışarıdan su verme bağlantısıdır.

1. Ölçeği ölçülerle karşılaştır. DWG'yi önce ölçülü DXF veya PDF'ye dönüştür. Her katı ayrı tara. Özel simgeler için --template ile kırpılmış lejant örneği ver. Eşleşmeleri lejant, kolon şeması ve saha kayıtlarıyla doğrula. Lejant örneklerini, tekrarları, hidrantları ve su verme bağlantılarını ele. Dolap içindeki su alma ağzını ancak ayrıca doğrulanmışsa kaydet. Çakışan simgeleri marker_mm ile kaydır.
2. Türkiye için [Madde 94 ve 164](https://www.mevzuat.gov.tr/anasayfa/MevzuatFihristDetayIframe?MevzuatNo=200712937&MevzuatTertip=5&MevzuatTur=21) kapsamını incele ve dayanağı rule alanına yaz. Yüksek bina durumunu, kat alanı 1.000 m² üzerindeki alışveriş merkezlerini, otoparkları ve benzeri yerleri değerlendir. Herhangi bir kat boyutu 60 m'yi aşıyorsa hem yangın dolabını hem su alma ağzını incele. Mevcut bina hükümlerini ayrıca değerlendir. Sonrasında applicability_verified alanını etkinleştir. Önerilen bir ağız nedeniyle dolap aralığını artırma. 2026 yönetmeliğine tabi projede [ekipman tablosuna](ekipman.md#türkiye-yangın-yönetmeliği) bak.
3. Kurulu ağızları confirmed, kullanılabilirliği doğrulananları credited listesine ekle. Veri eksikse mode için inventory, eligible için [] kullan ve analiz alanlarını çıkar. Bu durumda kapsama hesaplanmaz.
4. coverage modunda tüm katı metre cinsinden ölçülmüş çift yönlü links hatlarıyla modelle. Uzak köşeleri, oda girişlerini, dönüşleri, kapıları ve çıkmazları ekle. Engelleri aşan veya katları birbirine bağlayan hatlar çizme. Ölçüm yöntemini yetkiliyle doğruladıktan sonra verified_network alanını etkinleştir. Türkiye için limit_m en fazla 60 m olabilir. Bu sınır herhangi bir noktadan su alma ağzına olan mesafeyi değerlendirir.
5. Açık kalan güzergâhlara yakın kaçış merdiveni ve yangın güvenlik holü gibi korunmuş alanlarda eligible adayları oluştur. Kullanım erişimini, tesisat olanağını ve uyumluluğu doğrula. Her noktanın kanıtını basis alanına yaz. Islak veya kuru sabit boru tipini kontrol et. Türkiye için korunmuş konumu, yerel itfaiye uyumunu ve 50 veya 65 mm Storz rakoru doğrula. Yağmurlama ve dolap beslemesiyle ortak tesisatta doğrudan ana kolon bağlantısını kontrol et. Diğer ülkelerde yerel ölçütleri kaydet ve inceleme sonrası local_spec_verified alanını etkinleştir. Ardından sites_screened alanını doğrula.
6. Yazılım kontrolleri geçemeyen noktaları eler. Her adımda açık uzunluğu en fazla azaltan adayı seçer. coverage.json içinde issues, excluded, before ve after_if_installed sonuçlarını incele. review.svg içinde outlet-existing, outlet-proposed ve outlet-gaps katmanlarını denetle. Halkalar hesaba katılmayan mevcut ağızları, mor kesikli hatlar ilk açıkları, turuncu hatlar kalan açıkları gösterir. coverage modunda existing-draft.svg yalnızca kontrolleri geçen kullanılabilir ağızları içerir.
7. Açık kalmaması yalnızca modellenen güzergâhlar için geçerlidir. Model dışı alanları, hidrolik talebi, basıncı, saha deneylerini, yazıları ve simge çakışmalarını ayrıca denetle. Asılacak planda ekipmanı onaylı kapsamda göster. Yetkili mühendis onayı al.

## Yazılım testi

Diziyi models.json olarak kaydet ve yeni bir sonuç klasörü kullan. Değerler yalnızca test içindir. A mevcut kalır. C eklendiğinde açık kalan 40 m güzergâh kapsanır.

```sh
uv run --with pymupdf --with opencv-python-headless python scripts/find_call_points.py floor.pdf --kind outlet --page 1
uv run --with ezdxf python scripts/find_call_points.py floor.dxf --kind outlet --block FHO_01
python scripts/equipment.py models.json base.svg results
```

```json
[{
  "kind":"outlet","country":"TR","lang":"tr","floor":"L1","drawing":"fixture",
  "dimensions":"synthetic","rule":"test","mode":"coverage","review_label":[45,160],
  "verified_network":true,"sites_screened":true,"applicability_verified":true,"limit_m":60,
  "nodes":{"A":[40,90],"B":[160,90],"C":[240,90]},
  "links":[["A","B",60],["B","C",40]],
  "confirmed":["A"],"credited":["A"],"eligible":["C"],
  "site_checks":{
    "A":{"accessible":true,"standpipe":"wet","protected":true,"basis":"test",
         "storz_mm":65,"compatible":true,"shared_supply":true,"direct_riser":true},
    "C":{"accessible":true,"standpipe":"dry","protected":true,"basis":"test",
         "storz_mm":50,"compatible":true,"shared_supply":false}
  }
}]
```

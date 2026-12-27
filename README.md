# Fire-Escape-Plan-Designer-Skill
Fire Escape Plan Designer AI Skill

## FEP Designer

Codex ile kat planlarından yangın kaçış panoları hazırlayın, mevcut krokileri inceleyin ve alternatif çıkışları tatbikat senaryolarında karşılaştırın.

### Kurulum

Depoyu indirin ve [fep-designer](fep-designer) klasörünü tüm içeriğiyle birlikte `~/.codex/skills/` dizinine kopyalayın. Windows'ta hedef klasör `%USERPROFILE%\.codex\skills\fep-designer` olur. Yeni bir Codex oturumunda `$fep-designer` ile çağırın.

### Örnek istek

> $fep-designer ile ekli kat planından Türkçe A3 kaçış panosu taslağı hazırla. Doğrulanmamış çıkışları ve eksik saha bilgilerini listele.

- [A3 SVG altlığı](fep-designer/assets/a3.svg) düzenlenebilir bir başlangıç şablonudur.
- [Ölçek aracı](fep-designer/scripts/olcek.py) Python 3 ile çalışır. [Kullanım örneği](fep-designer/references/tasarim.md) çizim alanını ve ölçeği açıklar.
- [Çevrimdışı tatbikat](fep-designer/assets/tatbikat.html) için HTML dosyasını bilgisayarınızda tarayıcıyla açın. [Senaryo kılavuzu](fep-designer/references/tatbikat.md) kendi verilerinizi nasıl gireceğinizi açıklar.

**Güvenlik sınırları**  
Taslakları sahada doğrulatmadan asmayın. Tatbikat aracı yalnızca girilen bağlantıları değerlendirir. Yangın yayılımını veya tahliye süresini hesaplamaz. Acil durumda yönlendirme için kullanmayın.

"""Pano için dikdörtgen sığma hesabı. Güvenlik veya uygunluk onayı vermez."""
import argparse
from decimal import Decimal, InvalidOperation

def positive(raw):
    try:
        value = Decimal(raw.replace(",", "."))
        if value.is_finite() and 0 < value <= 10**9:
            return value
    except InvalidOperation:
        pass
    raise argparse.ArgumentTypeError("Sonlu, pozitif ölçü gerekli")

limits = {"orta": 100, "buyuk": 250, "oda": 350}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("tur", choices=limits, help="orta = küçük veya orta tesis")
for key in ("en_m", "boy_m", "alan_en_mm", "alan_boy_mm", "payda"):
    parser.add_argument(key, type=positive)
a = parser.parse_args()
w, h = a.en_m * 1000, a.boy_m * 1000
p = a.payda
print(f"Çizim {w/p:.2f} × {h/p:.2f} mm. Genel payda üst sınırı {limits[a.tur]}.")
errors = []
if w > a.alan_en_mm*p or h > a.alan_boy_mm*p:
    errors.append("Sığmıyor. Alanı büyüt veya bölümlere ayır.")
if p > limits[a.tur]:
    errors.append("Genel ölçek sınırı aşılıyor.")
if errors:
    parser.exit(1, " ".join(errors)+"\n")
print("Boyut ve genel ölçek kontrolü geçti. İşaret ve yazı alanlarını ayrıca incele.")

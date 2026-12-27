"""Check drawing fit and scale only. No safety or compliance assessment."""
import argparse
from decimal import Decimal, InvalidOperation

def positive(raw):
    try:
        value = Decimal(raw.replace(",", "."))
        if value.is_finite() and 0 < value <= 10**9:
            return value
    except InvalidOperation:
        pass
    raise argparse.ArgumentTypeError("Enter a positive finite dimension")

limits = {"medium": 100, "large": 250, "room": 350}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("category", choices=limits, help="medium = small or medium facility")
for key in ("width_m", "height_m", "available_width_mm", "available_height_mm", "denominator"):
    parser.add_argument(key, type=positive)
a = parser.parse_args()
w, h = a.width_m * 1000, a.height_m * 1000
p = a.denominator
print(f"Drawing {w/p:.2f} × {h/p:.2f} mm. General maximum denominator {limits[a.category]}.")
errors = []
if w > a.available_width_mm*p or h > a.available_height_mm*p:
    errors.append("Does not fit. Enlarge the sheet or divide the drawing.")
if p > limits[a.category]:
    errors.append("Scale exceeds the general denominator limit.")
if errors:
    parser.exit(1, " ".join(errors)+"\n")
print("Fit and scale checks passed. Check space for signs and labels separately.")

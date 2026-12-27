"""Screen measured output dimensions only. No safety or compliance determination."""
import argparse
from decimal import Decimal as D, InvalidOperation


def positive(raw):
    try:
        v = D(raw.replace(",", "."))
        if v.is_finite() and D("0") < v <= D("100000"):
            return v
    except InvalidOperation:
        pass
    raise argparse.ArgumentTypeError("Expected positive mm / Pozitif mm girin")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lang", choices=["en", "tr"], default="en")
    ap.add_argument("--room", action="store_true", help="Individual room / Bireysel oda")
    ap.add_argument("--sheet", nargs=2, type=positive, required=True, metavar=("W", "H"))
    for name in ("band", "capital", "letter", "sign"):
        ap.add_argument("--"+name, type=positive, required=True)
    for name in ("wall", "partition", "detail"):
        g = ap.add_mutually_exclusive_group(required=True)
        g.add_argument("--"+name, type=positive)
        g.add_argument("--no-"+name, action="store_true", help="Absent / Çizimde yok")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--overview", nargs=2, type=positive, metavar=("W", "H"))
    g.add_argument("--integrated", action="store_true",
                   help="Small facility with overview in main drawing / Küçük tesiste ana çizim vaziyeti de gösteriyor")
    a = ap.parse_args()
    tr = a.lang == "tr"
    failures = []

    def check(ok, label, value, rule):
        if not ok:
            failures.append(label)
        status = ("GEÇTİ" if tr else "PASS") if ok else ("HATA" if tr else "FAIL")
        print(f"{status} | {label} | {value} | {rule}")

    w, h = a.sheet
    short, long = sorted(a.sheet)
    minima = (210, 297) if a.room else (297, 420)
    for v, nominal, label in zip((short, long), minima,
                                 ("kısa", "uzun") if tr else ("short", "long")):
        bound = D("0.95") * nominal
        check(v >= bound, label, v, f">= {bound} mm")
    check(a.band <= h and a.capital <= a.band and max(a.sign, a.letter) <= h,
          "dikey sınır" if tr else "vertical bounds", f"{a.capital}/{a.band}/{h}",
          "Harf <= bant <= yükseklik, işaret ve yazı sayfaya sığmalı" if tr else
          "capital <= band <= height, sign and text must fit height")
    for name, turkish, limit in [
        ("band", "başlık bandı", short*D("0.07")),
        ("capital", "başlık harfi", a.band*D("0.60")),
        ("letter", "metin", D(2)), ("sign", "işaret", D(7)),
        ("wall", "yapısal duvar", D("1.6")), ("partition", "bölme", D("0.6")),
        ("detail", "ayrıntı", D("0.15"))]:
        v = getattr(a, name)
        if v is None:
            print(("YOK | "+turkish) if tr else ("ABSENT | "+name))
        else:
            check(v >= limit, turkish if tr else name, v, f">= {limit} mm")
    if a.overview:
        x, y = a.overview
        check(x <= w and y <= h and x*y*10 <= w*h,
              "vaziyet" if tr else "overview", f"{x} x {y} mm ({x*y*100/(w*h):.3f}%)",
              f"<= 10%, {x} <= {w}, {y} <= {h}")
    else:
        print("Bütünleşik vaziyeti elle doğrula." if tr else "Verify integrated overview manually.")
    print("Yalnızca girilen ölçüler denetlendi. Saha kontrolü ve onay gerekir." if tr else
          "Input measurements only. Site review and approval required.")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())

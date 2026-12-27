"""Locate possible fire equipment symbols and labels. All hits require human review."""
import argparse
import json
from pathlib import Path
from call_points import EQUIPMENT_ICONS
import re

ICON = Path(__file__).resolve().parents[1] / "assets" / "F005.svg"
LABEL = re.compile(r"(?:^|[^A-Z0-9])(?:F005|MCP|MANUAL[ _-]+CALL[ _-]+POINT|FIRE[ _-]+ALARM[ _-]+(?:BUTTON|CALL[ _-]+POINT)|YANGIN[ _-]+(?:(?:İHBAR|IHBAR|ALARM|UYARI)[ _-]+)?BUTON[U]?)(?:$|[^A-Z0-9])", re.I)


PATTERNS = {
    "vacie": re.compile(r"(?:^|[^A-Z0-9])(?:VACIE|VACP|AAS|AC[İI]L[ _-]+(?:DURUM[ _-]+)?ANONS[ _-]+(?:S[İI]STEM[İI][ _-]+)?(?:SANTRAL(?:[İI]|LER[İI])?|KONTROL[ _-]+PANEL[İI]?)|(?:VOICE[ _-]+(?:ALARM|EVACUATION)|EMERGENCY[ _-]+(?:PA|ANNOUNCEMENT|VOICE))[ _-]+(?:CONTROLLER|CONTROL[ _-]+(?:PANEL|UNIT|AND[ _-]+INDICATING[ _-]+EQUIPMENT)))(?=$|[^A-Z])",re.I),
    "speaker": re.compile(r"(?:^|[^A-Z0-9])(?:VAS|VA[ _-]?SPK|AAH|AC[İI]L[ _-]+(?:DURUM[ _-]+)?ANONS[ _-]+(?:S[İI]STEM[İI][ _-]+)?HOPARL[ÖO]R(?:[ÜU]|LER[İI])?|(?:VOICE[ _-]+(?:ALARM|EVACUATION)|EMERGENCY[ _-]+(?:PA|ANNOUNCEMENT|VOICE|EVACUATION))[ _-]+(?:LOUD)?SPEAKERS?)(?=$|[^A-Z])",re.I),
    "panel": re.compile(r"(?:^|[^A-Z0-9])(?:FACP|FAP|YAP|YKP|FIRE[ _-]+(?:ALARM[ _-]+)?(?:CONTROL[ _-]+|REPEATER[ _-]+)?PANEL|YANGIN[ _-]+(?:(?:ALARM|ALGILAMA|KONTROL|[İI]HBAR|TEKRARLAYICI)[ _-]+)+(?:PANEL[İI]?|SANTRAL[İI]?)|TEKRARLAYICI[ _-]+PANEL[İI]?)(?=$|[^A-Z])",re.I),
    "tank": re.compile(r"(?:^|[^A-Z0-9])(?:FWT|YSD|FIRE[ _-]*(?:FIGHTING[ _-]+|PROTECTION[ _-]+)?WATER[ _-]+(?:STORAGE[ _-]+)?(?:TANK|RESERVOIR)|YANGIN[ _-]+SU(?:YU)?[ _-]+(?:DEPO(?:SU|LARI)?|TANK(?:I|LARI)?))(?=$|[^A-Z])",re.I),
    "pump": re.compile(r"(?:^|[^A-Z0-9])(?:FP|YP|(?:FIRE|JOCKEY)[ _-]+PUMP|(?:YANGIN|JOKEY)[ _-]+POMPA(?:SI|LARI)?)(?![ _-]+(?:ROOM|ODASI|PANEL|DA[İI]RES[İI]))(?=$|[^A-Z])",re.I),
    "outlet": re.compile(r"(?:^|[^A-Z0-9])(?:FHO|[İI]SAA|LANDING[ _-]+VALVE|(?:STANDPIPE|FIRE[ _-]+(?:DEPARTMENT|BRIGADE|SERVICE))[ _-]+(?:HOSE[ _-]+)?OUTLET|(?:[İI]TFA[İI]YE[ _-]+)?SU[ _-]+ALMA[ _-]+(?:A[ĞG]ZI|A[ĞG]IZLARI|BA[ĞG]LANTI(?:SI|LARI)?))(?=$|[^A-Z])",re.I),
    "fdc": re.compile(r"(?:^|[^A-Z0-9])(?:FDC|[İI]SVB|FIRE[ _-]+(?:DEPARTMENT|BRIGADE)[ _-]+(?:CONNECTION|INLET)|BREECHING[ _-]+INLET|(?:[İI]TFA[İI]YE[ _-]+)?SU[ _-]+VERME[ _-]+(?:BA[ĞG]LANTI(?:SI|LARI)?|A[ĞG]ZI|A[ĞG]IZLARI))(?=$|[^A-Z])",re.I),
    "hydrant": re.compile(r"(?:^|[^A-Z0-9])(?:HYD|FH|HYDRANT|H[İI]DRANT(?:I|LARI)?)(?=$|[^A-Z])",re.I),
    "sprinkler": re.compile(r"(?:^|[^A-Z0-9])(?:(?<!VA[ _-])SPK|SPR[İI]NKLER(?:[ _-]+HEAD)?|YA[ĞG]MURLAMA[ _-]+BA[ŞS]LI[ĞG][Iİ])(?=$|[^A-Z])",re.I),
    "siren": re.compile(r"(?:^|[^A-Z0-9])(?:FS|SOUNDER|HORN|S[İI]REN[İI]?)(?=$|[^A-Z])",re.I),
    "strobe": re.compile(r"(?:^|[^A-Z0-9])(?:VAD|STROBE|BEACON|VISUAL[ _-]+ALARM[ _-]+DEVICE|FLA[ŞS][ÖO]R(?:L[ÜU]|[ÜU])?)(?=$|[^A-Z])",re.I),
    "exit": re.compile(r"(?:^|[^A-Z0-9])(?:E00[12]|EXIT[ _-]+SIGN|EMERGENCY[ _-]+EXIT|AC[İI]L[ _-]+(?:[ÇC]IKI[ŞS]|Y[ÖO]NLEND[İI]RME)|[ÇC]IKI[ŞS][ _-]+LEVHASI)(?:$|[^A-Z0-9])",re.I),
    "light": re.compile(r"(?:^|[^A-Z0-9])(?:EL|EMERGENCY[ _-]+(?:LIGHT(?:ING)?|LUMINAIRE)|AC[İI]L[ _-]+(?:DURUM[ _-]+)?AYDINLATMA)(?:$|[^A-Z0-9])",re.I),
    "smoke": re.compile(r"(?:^|[^A-Z0-9])(?:SD|SMOKE[ _-]+(?:DETECTOR|SENSOR)|DUMAN[ _-]+(?:DE[DT]EKT[ÖO]R[ÜU]?|ALGILAYICI(?:SI)?))(?=$|[^A-Z])",re.I),
    "heat": re.compile(r"(?:^|[^A-Z0-9])(?:HD|HEAT[ _-]+(?:DETECTOR|SENSOR)|(?:ISI|SICAKLIK)[ _-]+(?:DE[DT]EKT[ÖO]R[ÜU]?|ALGILAYICI(?:SI)?))(?=$|[^A-Z])",re.I),
    "mcp": LABEL,
    "ext": re.compile(r"(?:^|[^A-Z0-9])(?:F001|FE|YSC|YSÇ|YSC6|YANGIN[ _-]+(?:T[ÜU]P[ÜU]?|S[ÖO]ND[ÜU]R(?:[ÜU]C[ÜU]|ME[ _-]+(?:C[İI]HAZI|T[ÜU]P[ÜU])))|(?:FIRE[ _-]+)?EXTINGUISHER)(?:$|[^A-Z0-9])",re.I),
    "cab": re.compile(r"(?:^|[^A-Z0-9])(?:F002|YD|FHC|FHR|YANGIN[ _-]+DOLA(?:BI|Bİ|P)|(?:FIRE[ _-]+)?HOSE[ _-]+(?:REEL|CABINET)|FIRE[ _-]+CABINET)(?:$|[^A-Z0-9])",re.I),
}
ICONS = EQUIPMENT_ICONS


# Review symbols share the exact asset names used by the layer renderer.
REVIEW_LABELS = {
    "travel": r"TX|ESCAPE[ _-]+EXIT|KA[ÇC]I[ŞS][ _-]+[ÇC]IKI[ŞS]I",
    "width": r"TX|EXIT[ _-]+DOOR|[ÇC]IKI[ŞS][ _-]+KAPISI",
    "stairs": r"ST|(?:ESCAPE|FIRE)[ _-]+STAIRS?|(?:YANGIN|KA[ÇC]I[ŞS])[ _-]+MERD[İI]VEN[İI]?",
    "compartment": r"FD|FIRE[ _-]+DOOR|YANGIN[ _-]+KAPISI",
    "smokecontrol": r"SC|SMOKE[ _-]+(?:EXTRACT|EXHAUST)|PRESSURI[ZS]ATION[ _-]+FAN|DUMAN[ _-]+TAHL[İI]YE|BASIN[ÇC]LANDIRMA[ _-]+FANI",
    "assembly": r"E007|ASSEMBLY[ _-]+(?:AREA|POINT)|TOPLANMA[ _-]+(?:ALANI|NOKTASI)",
    "access": r"REF|REFUGE(?:[ _-]+POINT)?|TAHL[İI]YE[ _-]+BEKLEME[ _-]+NOKTASI",
    "aed": r"AED|OED|DEFIBRILLATOR|DEF[İI]BR[İI]LAT[ÖO]R",
    "aid": r"AID|FIRST[ _-]+AID|[İI]LK[ _-]*YARDIM",
    "cutoff": r"CUT|EMERGENCY[ _-]+SHUT[ _-]*OFF|(?:GAZ|ELEKTR[İI]K|ENERJ[İI])[ _-]+KESME",
    "gas": r"GD|GV|GAS[ _-]+(?:DETECTOR|VALVE)|GAZ[ _-]+(?:DE[DT]EKT[ÖO]R[ÜU]?|VANASI)",
    "blanket": r"BL|FIRE[ _-]+BLANKET|YANGIN[ _-]+BATTAN[İI]YES[İI]",
    "vehicle": r"FV|FIRE[ _-]+VEHICLE[ _-]+POSITION|[İI]TFA[İI]YE[ _-]+ARA[ÇC][ _-]+KONUMU",
}
for key,pattern in REVIEW_LABELS.items():
    PATTERNS[key]=re.compile(r"(?:^|[^A-Z0-9])(?:"+pattern+r")(?=$|[^A-Z])",re.I)


def scan_dxf(path, allowed, kind):
    import ezdxf
    doc = ezdxf.readfile(path)
    hits = []
    for e in doc.modelspace().query("INSERT TEXT MTEXT"):
        insert = e.dxftype() == "INSERT"
        value = e.dxf.name if insert else e.plain_text()
        if not (PATTERNS[kind].search(value) or (insert and value.casefold() in allowed)):
            continue
        pt = e.ocs().to_wcs(e.dxf.insert)
        hits.append(dict(kind=e.dxftype(), label=value, layer=e.dxf.layer,
                         handle=e.dxf.handle, xy=[pt.x, pt.y]))
    return dict(space="DXF modelspace XY / drawing units", insunits=doc.units, hits=hits)


def scan_page(args):
    import cv2
    import numpy as np
    import pymupdf as pdf

    def read(path):
        a = cv2.imdecode(np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_GRAYSCALE)
        if a is None:
            raise ValueError("Unreadable image")
        return a

    def raster(page, matrix):
        pix = page.get_pixmap(matrix=matrix, colorspace=pdf.csGRAY, alpha=False)
        return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)

    labels = []
    if args.source.suffix.lower() == ".pdf":
        with pdf.open(args.source) as doc:
            if args.page>len(doc):
                raise ValueError("PDF page outside document")
            page = doc[args.page - 1]
            scale = args.dpi / 72
            img = raster(page, pdf.Matrix(scale, scale))
            # A PDF block can contain several different equipment labels.
            for block in page.get_text("dict",flags=pdf.TEXTFLAGS_DICT & ~pdf.TEXT_PRESERVE_IMAGES)["blocks"]:
                for line in block.get("lines",[]):
                    text="".join(span["text"] for span in line["spans"])
                    if PATTERNS[args.kind].search(text):
                        r = pdf.Rect(line["bbox"]) * page.rotation_matrix
                        labels.append(dict(kind="text", label=text[:140],
                                           xy=[(r.x0+r.x1)*scale/2, (r.y0+r.y1)*scale/2]))
    else:
        img = read(args.source)
    choices={"exit":["E001.svg","E002.svg"],"gas":["GD.svg","GV.svg"]}
    targets=choices.get(args.kind,[ICONS[args.kind]])
    compare=not args.template and args.kind not in ("exit","cab","ext","mcp")
    names=list(targets)
    if compare:
        others={v for k,v in ICONS.items() if k not in ("exit","cab","ext","mcp")}
        names.extend(sorted((others|{"GV.svg"})-set(targets)))
    refs=[args.template] if args.template else [ICON.with_name(name) for name in names]
    hits = []
    for path in refs:
        if compare and path.name not in targets and not hits:
            break
        if args.template:
            ref = read(path)
        else:
            with pdf.open(path) as doc:
                ref = raster(doc[0], pdf.Matrix(1, 1))
        for hit in match(img, ref, args):
            hits.append(dict(hit, reference=path.name))
    if compare:
        def stronger(hit):
            x,y,w,h = hit["bbox"]
            for other in hits:
                if other["reference"]==hit["reference"] or other["score"]<=hit["score"]:
                    continue
                a,b,c,d = other["bbox"]
                if abs((x+w/2)-(a+c/2)) < min(w,c)/3 and abs((y+h/2)-(b+d/2)) < min(h,d)/3:
                    return True
            return False
        hits = [hit for hit in hits if hit["reference"] in targets and not stronger(hit)]
    h,w = img.shape
    return dict(space="pixels from top left", width=w, height=h, page=args.page,
                dpi=args.dpi if args.source.suffix.lower()==".pdf" else None,
                hits=hits+labels)


def match(img, ref, args):
    import cv2
    import numpy as np
    if ref.std() < 2:
        raise ValueError("Template needs contrast")
    h, w = img.shape
    boxes, scores = [], []
    for width in sorted(set(np.geomspace(args.low, args.high, 30).round().astype(int))):
        width = int(width)
        height = round(width * ref.shape[0] / ref.shape[1])
        if not (4 <= height <= h and width <= w):
            continue
        tpl = cv2.resize(ref, (width, height), interpolation=cv2.INTER_AREA)
        if tpl.std()<2:
            continue
        sim = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
        ys, xs = np.where((sim >= args.score) & (sim == cv2.dilate(sim, np.ones((5,5), np.uint8))))
        for x, y in zip(xs, ys):
            boxes.append([int(x), int(y), width, height])
            scores.append(float(sim[y,x]))
    hits = []
    for i in np.asarray(cv2.dnn.NMSBoxes(boxes, scores, 0.0, 0.32)).reshape(-1):
        x,y,ww,hh = boxes[i]
        hits.append(dict(kind="template", score=round(scores[i],4), bbox=boxes[i],
                         xy=[x+ww/2,y+hh/2]))
    return hits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--kind", choices=PATTERNS, default="mcp")
    p.add_argument("--page", type=int, default=1)
    p.add_argument("--dpi", type=int, default=150)
    p.add_argument("--template", type=Path, help="Tightly cropped reference image")
    p.add_argument("--block", action="append", default=[], help="Exact DXF block name")
    p.add_argument("--low", type=int, default=12)
    p.add_argument("--high", type=int, default=110)
    p.add_argument("--score", type=float, default=.80)
    args = p.parse_args()
    ext = args.source.suffix.lower()
    if ext not in (".png",".jpg",".jpeg",".webp",".bmp",".pdf",".dxf"):
        p.error("Export a dimensioned DXF, PDF or image first")
    if args.page < 1 or (ext != ".pdf" and args.page != 1) or not (36 <= args.dpi <= 600 and
            6 <= args.low <= args.high <= 2000 and 0 < args.score <= 1):
        p.error("Invalid page, DPI, width range or threshold")
    result = scan_dxf(args.source, {x.casefold() for x in args.block}, args.kind) if ext==".dxf" else scan_page(args)
    print(json.dumps(dict(equipment=args.kind, source=args.source.name, status="unverified", **result), indent=2))


if __name__ == "__main__":
    main()

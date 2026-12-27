"""Count existing, faulty and proposed fire safety items from the floor analyses. No prices, pipework or cable design."""
import argparse
import json
from math import hypot
from pathlib import Path
from xml.sax.saxutils import escape
import zipfile
from call_points import num, require
from equipment import screen_sheet

# Kind: Turkish and English name, model field with the device data, and the fields that describe the product.
KINDS = {
    "exit":("Acil çıkış levhası","Exit sign","devices",(("symbol","{}"),("height_cm","{} cm"),("minutes","{} min"))),
    "light":("Acil aydınlatma armatürü","Emergency luminaire","devices",(("minutes","{} min"),)),
    "ext":("Yangın söndürücü","Fire extinguisher","site_checks",(("mass_kg","{} kg"),)),
    "cab":("Yangın dolabı","Hose cabinet","site_checks",()),
    "blanket":("Yangın battaniyesi","Fire blanket","devices",(("size_cm","{} cm"),)),
    "mcp":("Yangın ihbar butonu","Manual call point","site_checks",()),
    "smoke":("Duman dedektörü","Smoke detector","zones",(("model","{}"),)),
    "heat":("Isı dedektörü","Heat detector","zones",(("model","{}"),)),
    "siren":("Yangın alarm sireni","Fire alarm sounder","devices",()),
    "strobe":("Yangın alarm flaşörü","Fire alarm strobe","devices",()),
    "panel":("Yangın alarm paneli","Fire alarm panel","panels",(("role","{}"),)),
    "speaker":("Acil anons hoparlörü","Voice alarm loudspeaker","speakers",(("tap_w","{} W"),)),
    "vacie":("Acil anons santrali","Voice alarm controller","controllers",(("available_w","{} W"),("max_zones","{} zone"))),
    "gas":("Gaz algılama cihazı","Gas detection device","devices",(("gas","{}"),("dn_mm","DN {}"))),
    "cutoff":("Kesme noktası","Cut-off point","points",(("isolates","{}"),)),
    "sprinkler":("Sprinkler başlığı","Sprinkler head","zones",(("model","{}"),("orientation","{}"))),
    "tank":("Yangın su deposu","Fire water tank","tanks",(("gross_m3","{} m³"),)),
    "pump":("Yangın pompası","Fire pump","pumps",(("role","{}"),("rated_lpm","{} l/min"),("rated_head_m","{} m"))),
    "outlet":("İtfaiye su alma ağzı","Fire service outlet","site_checks",(("standpipe","{}"),("storz_mm","Storz {} mm"))),
    "fdc":("İtfaiye su verme bağlantısı","Fire department connection","site_checks",(("dn_mm","DN {}"),("storz_65_count","{} × Storz 65"))),
    "hydrant":("Yangın hidrantı","Fire hydrant","site_checks",(("dn_mm","DN {}"),)),
    "smokecontrol":("Duman kontrol sistemi","Smoke control system","systems",(("type","{}"),)),
    "compartment":("Yangın bölmesi açıklığı","Opening in a fire barrier","openings",(("type","{}"),("rating_min","{} min"))),
    "wall":("Yangın duvarı","Fire wall",None,()),
    "door":("Çıkış","Exit",None,()),
    "stairs":("Kaçış merdiveni","Escape stair","stairs",(("type","{}"),("width_cm","{} cm"))),
    "element":("Engelsiz güzergâh elemanı","Accessible route element","elements",(("type","{}"),)),
    "access":("Bekleme noktası","Refuge","refuges",(("spaces","{} ×"),("space_cm","{} cm"),("method","{}"))),
    "aed":("AED (OED)","AED","devices",()),
    "aid":("İlk yardım noktası","First aid point","devices",()),
    "assembly":("Toplanma alanı","Assembly area","areas",(("usable_m2","{} m²"),)),
    "vehicle":("İtfaiye aracı konumu","Fire vehicle position",None,()),
    "road":("İtfaiye yolu","Fire vehicle road",None,()),
    "turning":("Manevra alanı","Turning area",None,()),
    "weakwall":("Zayıf duvar","Weak wall",None,()),
    "extra":("Ek kalem","Extra item",None,()),
}
GAS = {"detector":("Gaz dedektörü","Gas detector"),"valve":("Otomatik gaz kesme vanası","Gas shut-off valve")}
WORDS = {  # Turkish and English for the codes used in the models
    "main":("ana","main"),"repeater":("tekrarlayıcı","repeater"),"duty":("asıl","duty"),"standby":("yedek","standby"),"jockey":("jokey","jockey"),
    "natural":("doğal gaz","natural gas"),"lpg":("LPG","LPG"),"wet":("ıslak","wet"),"dry":("kuru","dry"),"pendent":("sarkık","pendent"),"upright":("dik","upright"),
    "sidewall":("duvar tipi","sidewall"),"exhaust":("duman tahliyesi","smoke exhaust"),"pressure":("basınçlandırma","pressurisation"),
    "door":("kapı","door"),"hatch":("kapak","hatch"),"duct":("kanal geçişi","duct crossing"),"glazing":("cam bölme","glazing"),"vent":("doğal tahliye","natural vent"),"winder":("dengelenmiş","winder"),"spiral":("dairesel","spiral"),"penetration":("tesisat geçişi yalıtımı","penetration seal"),
    "lift_door":("asansör kapısı","lift door"),"straight":("düz","straight"),"ramp":("rampa","ramp"),"passage":("geçit","passage"),"steps":("basamak","steps"),
    "evacuation_chair":("tahliye sandalyesi","evacuation chair"),"emergency_lift":("acil durum asansörü","emergency lift"),"carried":("taşıma","carried"),"none":("yöntem yok","no method")}
# One item can serve the whole building, so the same ID on another sheet is the same item.
SITE = {"stairs","tank","pump","vacie","assembly","vehicle","hydrant","fdc","smokecontrol","road","turning","weakwall"}
# Products that cannot be ordered without a type. The others are building work.
PRODUCTS = set(KINDS)-{"door","stairs","wall","element","access","assembly","vehicle","road","turning","weakwall","extra"}
# These reports flag a drawing anchor for a missing capacity, not a faulty device.
ANCHORED = {"panel","pump","tank"}
LEFT = ("pending_dead_ends","gaps","uncovered_m","unresolved_m2","count_shortfall","spacing_violations","spacing_issues","no_credited_cabinet","unmonitored","uncovered","unassigned_locations","missing")
ORDER = list(KINDS)


def takeoff(sheets,extras=()):
    """Take one list of models per sheet and return every item, the totals and what is still open."""
    require(isinstance(sheets,list) and sheets,"Give at least one sheet")
    require(all(isinstance(sheet,list) and sheet for sheet in sheets),"Empty sheet")
    first = sheets[0][0]
    side = 0 if first.get("lang")=="tr" else 1
    items,opened,done = {},[],set()

    def words(v):
        if isinstance(v,list):
            return (" × " if all(type(n) in (int,float) for n in v) else ", ").join(words(n) for n in v)
        text = WORDS.get(v,(v,v))[side] if isinstance(v,str) else f"{v:g}"
        return text if isinstance(v,str) or side else text.replace(".",",")

    def add(kind,floor,ident,state,spec,quantity=1,unit=None,item=None):
        place = None if kind in SITE else floor
        row = dict(kind=kind,item=item or KINDS[kind][side],spec=spec,unit=unit or ("adet" if side==0 else "pcs"),
                   floor=floor,id=ident,state=state,quantity=quantity)
        old = items.get((kind,place,ident))
        if old and kind=="door":
            states = {state,old["state"]}
            require("new" not in states or len(states)==1,"Conflicting exit status: "+ident)
            row["state"] = "fix" if "fix" in states else "unverified" if "unverified" in states else state
            row["spec"] = spec or old["spec"]
        elif old:
            require({k:old[k] for k in row if k!="floor"}=={k:row[k] for k in row if k!="floor"},"Sheets disagree about "+ident)
            return
        items[kind,place,ident] = row

    for sheet in sheets:
        for m,r in screen_sheet(sheet):
            kind,floor = m["kind"],m["floor"]
            require(m["country"]==first["country"] and m.get("lang")==first.get("lang"),"Use one country and language")
            require((kind,floor) not in done,f"Floor counted twice: {floor}, {kind}")
            done.add((kind,floor))
            specs,after = m.get("specs",{}),r["after_if_installed"]
            waiting = r["status"].startswith("PENDING")
            flagged = set(r["before"].get("flags",[]))|set(after.get("flags",[]))
            poor = set(r["confirmed"])-set(r.get("credited",r["confirmed"]))
            if kind not in ANCHORED:
                poor |= flagged
            for k,c in r.get("site_checks",{}).items():
                if kind=="ext" and c.get("tr_approx_height_review") or kind=="mcp" and False in (c.get("visible"),c.get("accessible"),c.get("tr_height_in_range")):
                    poor.add(k)

            def state(k,bad=False):
                return "unverified" if waiting else "fix" if bad or k in poor else "good"

            def describe(k):
                """Product data from the model, then the text given in specs."""
                if kind in ("travel","width"):
                    parts = [p for p in m.get("exits",{}).get(k,{}).get("parts",[]) if p.get("type") in ("door","final_door")]
                    text = [words("door")+f" {words(p['width_cm'])} cm" for p in parts]
                elif kind=="vehicle":
                    text = []
                else:
                    _,_,field,fields = KINDS[kind]
                    data = m.get(field) or {}
                    if field=="zones":
                        zone = m.get("device_zone",{}).get(k) or next((z for z in data if k.startswith(f"SPK_{z}_") and k[len(z)+5:].replace("_","").isdigit()),None)
                        d = data.get(zone,{})
                    else:
                        d = data.get(k,{})
                    text = [form.format(words(d[f])) for f,form in fields if d.get(f) not in (None,"",[])]
                    if side==0:
                        text = [t.replace(" min"," dk").replace(" zone"," bölge") if t.endswith((" min"," zone")) else t.replace("l/min","l/dk") for t in text]
                return " • ".join(text+([specs[k]] if k in specs else []))

            known = set(r["confirmed"])|set(r["proposed"])|set(m.get("eligible",[]))
            require(isinstance(specs,dict) and set(specs)<=known and all(isinstance(v,str) and v.strip() for v in specs.values()),
                    "Check the IDs and texts in specs")
            name = "door" if kind in ("travel","width") else kind
            blank = []
            for k in r["confirmed"]+r["proposed"]:
                new = k in r["proposed"]
                now = "new" if new else state(k)
                if kind=="compartment" and new:
                    continue
                spec = describe(k)
                title = GAS[m["devices"][k]["type"]][side] if kind=="gas" and k in m.get("devices",{}) else None
                add(name,floor,k,now,spec,item=title)
                if new and kind in PRODUCTS and not spec:
                    blank.append(k)
            if blank:
                opened.append(dict(floor=floor,kind=kind,item=KINDS[kind][side],issue="spec",ids=blank))
            if waiting:
                opened.append(dict(floor=floor,kind=kind,item=KINDS[name][side],issue="unverified",ids=list(r["confirmed"])))
                continue

            scale = float(num(m.get("scale_denominator",0)))/1000
            def metres(line):
                return round(sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(line,line[1:]))*scale,2)
            minutes = "{} dk" if side==0 else "{} min"
            if kind=="compartment":
                for k,w in r["before"]["barriers"].items():
                    if w["issues"]:
                        add("wall",floor,k,"fix",minutes.format(words(w["needed_min"])),metres(m["barriers"][k]["line_mm"]),"m")
                for k in r["proposed"]:
                    d = m["dividers"][k]
                    add("wall",floor,k,"new"," • ".join([minutes.format(words(d["rating_min"]))]+([specs[k]] if k in specs else [])),metres(d["line_mm"]),"m")
                    add("compartment",floor,k,"new",words(d["door"]["type"])+" • "+minutes.format(words(d["door"]["rating_min"])))
            if kind=="access":
                for k,e in r["before"]["elements"].items():
                    add("element",floor,k,"fix" if e["issues"] else "good",words(e["type"]))
            if kind=="vehicle":
                for k,bad in r["after_if_installed"]["roads"].items():
                    d = m["roads"][k]
                    length = metres([m["nodes"][v] for v in d["nodes"]])
                    add("road",floor,k,"new" if k in r["new_roads"] else "fix" if bad else "good",("genişlik " if side==0 else "width ")+words(d["width_m"])+" m",
                        round(length*float(num(d["width_m"])),2),"m²")
                for k,d in m.get("turnings",{}).items():
                    if d.get("proposed") and k not in r["new_turnings"]:
                        continue
                    sizes = [words(d[f])+" m" for f in ("diameter_m","arm_m","arm_width_m","road_m") if f in d]
                    add("turning",floor,k,"new" if d.get("proposed") else "good"," • ".join([{"circle":("daire","circle")[side]}.get(d["shape"],d["shape"])]+sizes))
                for k,bad in r["before"]["barriers"].items():
                    if m["barriers"][k]["weak"]:
                        add("weakwall",floor,k,"fix" if bad else "good","",metres(m["barriers"][k]["line_mm"]),"m")
            if r["status"].endswith("ISSUES_REMAIN") or any(after.get(k) for k in LEFT) or set(after.get("flags",[]))-set(r["confirmed"]):
                opened.append(dict(floor=floor,kind=kind,item=KINDS[name][side],issue="remains",ids=[]))

    require(isinstance(extras,(list,tuple)),"Use a list of extra items")
    for n,x in enumerate(extras,1):
        require(all(isinstance(x.get(k),str) and x[k].strip() for k in ("floor","item","unit","basis")),"Give floor, item, unit and basis for each extra item")
        require(type(x.get("quantity")) in (int,float) and num(x["quantity"])>0,"Check the quantity of "+x["item"])
        spec = " • ".join(v for v in (x.get("spec",""),x["basis"]) if v)
        add("extra",x["floor"],"EK"+str(n) if side==0 else "X"+str(n),"new",spec,x["quantity"],x["unit"],x["item"])

    rows = sorted(items.values(),key=lambda x:ORDER.index(x["kind"]))
    totals = {}
    for x in rows:
        t = totals.setdefault((x["kind"],x["item"],x["spec"],x["unit"]),dict(kind=x["kind"],item=x["item"],spec=x["spec"],unit=x["unit"],good=0,fix=0,unverified=0,new=0))
        t[x["state"]] = round(t[x["state"]]+x["quantity"],2)
    return dict(lang="tr" if side==0 else "en",country=first["country"],floors=list(dict.fromkeys(x["floor"] for x in rows)),
                items=rows,summary=list(totals.values()),open=opened)


def workbook(result,path):
    """Write an Excel file with totals, items per floor and open points. Texts are stored as text, never as formulas."""
    tr = result["lang"]=="tr"
    states = dict(good="Sağlam",fix="Onarılacak / değişecek",unverified="Doğrulanmamış",new="Yeni") if tr else \
        dict(good="Good",fix="Repair or replace",unverified="Unverified",new="New")
    issues = dict(spec="Ürün özelliği belirtilmedi",unverified="Veri doğrulanmadı, analiz yapılmadı",remains="Analizde açık konu var, miktar değişebilir") if tr else \
        dict(spec="Product type not given",unverified="Data unverified, not analysed",remains="The analysis has open issues, quantities can change")
    note = "Bu metraj yapay zeka tarafından üretilmiştir. Yetkili mühendis onayı olmadan kullanılmamalıdır." if tr else \
        "This take-off was generated by AI. It should not be used without approval from an authorized engineer."
    head = ["No","Kalem","Özellik","Birim",*states.values(),"Birim fiyat","Tutar (yeni)"] if tr else ["No","Item","Specification","Unit",*states.values(),"Unit price","Amount (new)"]
    total = [[(n,3) for n in head]]
    for i,x in enumerate(result["summary"],1):
        row = len(total)+3
        total.append([(i,0),(x["item"],1),(x["spec"],1),(x["unit"],0),*((x[k],0) for k in states),(None,4),({"f":f'IF(I{row}="","",H{row}*I{row})'},5)])
    last = len(total)+2
    total.append([(None,0)]*8+[("Toplam" if tr else "Total",3),({"f":f"SUM(J4:J{last})"},5)])
    floors = [[(n,3) for n in (("Kat","Kalem","Özellik","Kimlik","Durum","Miktar","Birim") if tr else ("Floor","Item","Specification","ID","State","Quantity","Unit"))]]
    for f in result["floors"]:
        floors += [[(x["floor"],1),(x["item"],1),(x["spec"],1),(x["id"],0),(states[x["state"]],1),(x["quantity"],0),(x["unit"],0)] for x in result["items"] if x["floor"]==f]
    left = [[(n,3) for n in (("Kat","Kalem","Konu","Kimlikler") if tr else ("Floor","Item","Open point","IDs"))]]
    left += [[(x["floor"],1),(x["item"],1),(issues[x["issue"]],1),(", ".join(x["ids"]),1)] for x in result["open"]]
    pages = [("Metraj" if tr else "Take-off",total,(5,32,34,8,10,16,16,10,13,15)),("Katlar" if tr else "Floors",floors,(16,32,34,16,24,10,8)),
             ("Açık konular" if tr else "Open points",left,(16,32,50,40))]

    def sheet(rows,widths):
        def cell(r,c,v,style):
            ref = f'r="{chr(65+c)}{r}" s="{style}"'
            if isinstance(v,dict):
                return f'<c {ref}><f>{escape(v["f"])}</f></c>'
            if isinstance(v,str):
                return f'<c {ref} t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'
            return f'<c {ref}/>' if v is None else f'<c {ref}><v>{v}</v></c>'
        lines = [[(note,2)],[]]+rows
        body = "".join(f'<row r="{r}">'+"".join(cell(r,c,*v) for c,v in enumerate(line))+"</row>" for r,line in enumerate(lines,1))
        cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i,w in enumerate(widths,1))
        return ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
                '<sheetViews><sheetView workbookViewId="0"><pane ySplit="3" topLeftCell="A4" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
                f'<cols>{cols}</cols><sheetData>{body}</sheetData><pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/>'
                '<pageSetup paperSize="9" orientation="landscape" fitToHeight="0"/></worksheet>')
    align = '<alignment horizontal="center" vertical="top"/>','<alignment vertical="top" wrapText="1"/>'
    styles = ('<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="3"><font><sz val="11"/><name val="Calibri"/></font>'
              '<font><b/><color rgb="FFC00000"/><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
              '<fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFD9EAE3"/></patternFill></fill>'
              '<fill><patternFill patternType="solid"><fgColor rgb="FFFFF8DC"/></patternFill></fill></fills>'
              '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="6">'
              f'<xf applyAlignment="1">{align[0]}</xf><xf applyAlignment="1">{align[1]}</xf><xf fontId="1" applyFont="1"/>'
              f'<xf fontId="2" fillId="2" applyFont="1" applyFill="1" applyAlignment="1">{align[1]}</xf>'
              f'<xf numFmtId="4" fillId="3" applyFill="1" applyNumberFormat="1" applyAlignment="1"><alignment vertical="top"/></xf><xf numFmtId="4" applyNumberFormat="1" applyAlignment="1"><alignment vertical="top"/></xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
    office = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    package = "http://schemas.openxmlformats.org/package/2006/"
    spread = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    files = {"[Content_Types].xml":f'<Types xmlns="{package}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 f'<Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{spread}sheet.main+xml"/>'
                 f'<Override PartName="/xl/styles.xml" ContentType="{spread}styles+xml"/>'+
                 "".join(f'<Override PartName="/xl/worksheets/sheet{n}.xml" ContentType="{spread}worksheet+xml"/>' for n in (1,2,3))+"</Types>",
             "_rels/.rels":f'<Relationships xmlns="{package}relationships"><Relationship Id="rId1" Type="{office}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
             "xl/workbook.xml":f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{office}"><sheets>'+
                 "".join(f'<sheet name="{p[0]}" sheetId="{n}" r:id="rId{n}"/>' for n,p in enumerate(pages,1))+'</sheets><calcPr calcId="0" fullCalcOnLoad="1"/></workbook>',
             "xl/_rels/workbook.xml.rels":f'<Relationships xmlns="{package}relationships">'+
                 "".join(f'<Relationship Id="rId{n}" Type="{office}/worksheet" Target="worksheets/sheet{n}.xml"/>' for n in (1,2,3))+
                 f'<Relationship Id="rId4" Type="{office}/styles" Target="styles.xml"/></Relationships>',
             "xl/styles.xml":styles,**{f"xl/worksheets/sheet{n}.xml":sheet(p[1],p[2]) for n,p in enumerate(pages,1)}}
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        for name,text in files.items():
            z.writestr(name,'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'+text)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("models",type=Path,nargs="+",help="one JSON file per sheet")
    p.add_argument("out",type=Path)
    p.add_argument("--extras",type=Path,help="JSON list of items measured elsewhere, such as pipes and cables")
    args = p.parse_args()
    read = lambda path: json.loads(path.read_text(encoding="utf-8-sig"))
    result = takeoff([read(f) for f in args.models],read(args.extras) if args.extras else ())
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"takeoff.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    workbook(result,args.out/"takeoff.xlsx")


if __name__=="__main__":
    main()

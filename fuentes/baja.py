# uso: python3 baja.py [fármaco…]; sin argumentos, todos
import json,urllib.request,time,re,html,os
from html.parser import HTMLParser
P={ # principal primero
"noradrenalina":["62002","70000","85228","89669","89183","67043"],
"adrenalina":["68552","89175","81446","80831"],
"dopamina":["55454","90395"],"dobutamina":["85914"],"vasopresina":["83405"],
"amiodarona":["54723"],"adenosina":["60375","86371","81604"],"nitroglicerina":["57127"],"nitroprusiato":["54575"],
"labetalol":["55318","89082"],"atropina":["27535","43064","81510"],
"morfina":["42221","37473","82748"],"fentanilo":["41764","85456","88464"],
"midazolam":["68903","65796","65314"],"propofol":["67164","62953","84394"],
"dexmedetomidina":["85428","11718002","84372","84826","82586"],"ketamina":["47034"],
"potasio":["60354","61371","72540","60353"],"magnesio":["78350"],"bicarbonato":["60324","49811"],
"insulina":["02230003","80664"],"heparina":["58691","58693","56465","56029"],
"naloxona":["69533","54276","82819"],"flumazenilo":["67260","69020","68190","82049","57806"],
# segunda tanda
"paracetamol":["75594","71530"],"ketorolaco":["70102","58976"],"diazepam":["39943","89559"],"digoxina":["34753"],
"manitol":["43560","43559","42569"],"albumina":["46162","46964","70739"],"pantoprazol":["69698","62023","85793"],"ondansetron":["69380","68195","59071"],
"metoclopramida":["40256","78556"],"esomeprazol":["76898","66038"],"dexametasona":["67455","57036","86438"],"hidrocortisona":["28824","90505","86292"],
"metilprednisolona":["34023","53202","71866"],"octreotida":["59559","69524"],"fenitoina":["56245","65372"],"levetiracetam":["76285","100146033"],
"fenobarbital":["3905"],"lacosamida":["08470016","88055"],"tranexamico":["53939","90522"],"vitaminak":["27262"],"protamina":["86529"],
"acetilcisteina":["58931"],"sugammadex":["08466001","88606"],"hidroxocobalamina":["07420002"],"oxitocina":["39393","83282"],"tiamina":["17464"],
# tercera tanda
"vancomicina":["85651","78671","67283"],"ceftriaxona":["62635","62637","64539"],"cefazolina":["64849","64850","86542"],"pipetazo":["71601","71824","89485"],
"meropenem":["72611","88778","89435"],"metronidazol":["59662","62224"],"cefepima":["78773","78772","72751"],"ceftazidima":["67007","67008","72674"],
"cefuroxima":["62908","62907","84566"],"imipenem":["71285","72637"],"ertapenem":["02216001","83011"],"linezolid":["64106","80679"],
"clindamicina":["63669","89847"],"gentamicina":["51885","63854"],"amikacina":["57012","63879"],"azitromicina":["64834","73962"],
"levofloxacino":["69386","72160"],"ciprofloxacino":["62646","68095"],"aciclovir":["88775","88776","65237","85222"],"cotrimoxazol":["54920"],"cefoxitina":["63814","84252"],
# cuarta tanda
"furosemida":["39968","56508","62168","68258","69097"],"cisatracurio":["76000","75987","86087"],"remifentanilo":["61489","61488","61490","76234","73024","79907"],
"milrinona":["58849","91153"],"cloruro_ca":["49072"],"gluconato_ca":["69465"],
# quinta tanda (clonidina, diltiazem y vecuronio no tienen presentación inyectable en CIMA)
"argatroban":["74548"],"fenilefrina":["85084","84988","70638","80352"],"isoprenalina":["47131","89777","91119","91715"],
"metadona":["17128"],"somatostatina":["69159","69157","63672","69158","60163"],"verapamilo":["39784"]}
class T(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.o=[]
    def handle_starttag(s,t,a):
        if t in("p","tr","li","h1","h2","h3","br","table"): s.o.append("\n")
        if t in("td","th"): s.o.append(" | ")
        if t=="img": s.o.append("[IMAGEN]")
    def handle_data(s,d): s.o.append(re.sub(r"[\r\n\t ]+"," ",d))
def tx(h):
    t=T(); t.feed(h or ""); x="".join(t.o).replace("\xa0"," ")
    x=re.sub(r"[ ]+"," ",x); x=re.sub(r"\n\s*(\|\s*)?\n","\n",x); x=re.sub(r"\n\s*\n+","\n",x); x=re.sub(r"\|\s*\n\s*"," | ",x); return x.strip()
def g(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=60) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(2+i*2)
    print("ERR",u,err); return None
import sys
from concurrent.futures import ThreadPoolExecutor
os.makedirs("ft",exist_ok=True)
meta=json.load(open("meta.json")) if os.path.exists("meta.json") else {}
def uno(dn):
    d,n=dn; f=f"ft/{d}_{n}.txt"
    m=g(f"https://cima.aemps.es/cima/rest/medicamento?nregistro={n}")
    if not m: return
    doc=[x for x in m["docs"] if x["tipo"]==1]
    c=None
    if not os.path.exists(f):
        c=g(f"https://cima.aemps.es/cima/rest/docSegmentado/contenido/1?nregistro={n}")
        if isinstance(c,list): t="".join(f"\n=== {x['seccion']} {x['titulo']}\n{tx(x.get('contenido'))}\n" for x in c)
        else:
            u=doc[0].get("urlHtml") if doc else None; t=""
            if u:
                try: t="(sin segmentar)\n"+tx(urllib.request.urlopen(u,timeout=60).read().decode("utf-8","replace"))
                except Exception as e: t=""; print("HTML ERR",n,e,doc)
            else: print("SIN HTML",n,doc)
        if t: open(f,"w").write(t)
    meta[n]=dict(d=d,nom=m["nombre"],lab=m["labtitular"],comerc=m["comerc"],psum=m["psum"],pres=[(p["nombre"],p.get("comerc"),p.get("psum")) for p in m["presentaciones"]],doc=doc[0].get("fecha") if doc else None)
    print(d,n,m["nombre"],"| suministro:",m["psum"],"| chars:",os.path.getsize(f) if os.path.exists(f) else 0,flush=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(uno,[(d,n) for d,ns in P.items() if not sys.argv[1:] or d in sys.argv[1:] for n in ns]))
json.dump(meta,open("meta.json","w"),ensure_ascii=False,indent=1)

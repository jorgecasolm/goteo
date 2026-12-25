"""Presentaciones IV comercializadas en CIMA de la tercera tanda."""
import json,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
P={"vancomicina":"vancomicina","ceftriaxona":"ceftriaxona","cefazolina":"cefazolina","pipetazo":"piperacilina","meropenem":"meropenem","metronidazol":"metronidazol",
"cefepima":"cefepima","ceftazidima":"ceftazidima","cefuroxima":"cefuroxima","imipenem":"imipenem","ertapenem":"ertapenem","linezolid":"linezolid","clindamicina":"clindamicina",
"gentamicina":"gentamicina","amikacina":"amikacina","azitromicina":"azitromicina","levofloxacino":"levofloxacino","ciprofloxacino":"ciprofloxacino","aciclovir":"aciclovir",
"cotrimoxazol":"sulfametoxazol","cefoxitina":"cefoxitina"}
def g(u):
    for i in range(5):
        try:
            with urllib.request.urlopen(u,timeout=60) as r: return json.load(r)
        except Exception as e: err=e; time.sleep(2+i*2)
    print("ERR",u,err); return {"resultados":[]}
def uno(kv):
    k,q=kv; r=[]; 
    for pg in range(1,12):
        d=g(f"https://cima.aemps.es/cima/rest/medicamentos?practiv1={urllib.parse.quote(q)}&comerc=1&pagina={pg}")
        x=d.get("resultados") or []; r+=x
        if len(r)>=d.get("totalFilas",0) or not x: break
    iv=[m for m in r if any(("INTRAVEN" in v["nombre"].upper()) for v in m.get("viasAdministracion",[]))]
    return k,[(m["nregistro"],m["nombre"],m["labtitular"],m.get("psum")) for m in iv]
with ThreadPoolExecutor(6) as ex: R=dict(ex.map(uno,P.items()))
for k,v in R.items():
    print("##",k,len(v))
    for m in v[:22]: print("  ",*m,sep=" | ")
json.dump(R,open("lista3.json","w"),ensure_ascii=False,indent=1)

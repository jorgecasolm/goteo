import json,urllib.request,urllib.parse,sys,time
Q=["noradrenalina","adrenalina","dopamina","dobutamina","argipresina","vasopresina","amiodarona","adenosina","nitroglicerina","nitroprusiato","labetalol","atropina","morfina","fentanilo","midazolam","propofol","dexmedetomidina","ketamina","cloruro potasico","sulfato de magnesio","bicarbonato","insulina","heparina","naloxona","flumazenil"]
def g(u):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(u,timeout=60))
        except Exception as e: err=e; time.sleep(2)
    print("ERR",u,err); return {"resultados":[]}
out={}
for q in Q:
    r=[]
    for campo in ("practiv1","nombre"):
        p=1
        while True:
            d=g("https://cima.aemps.es/cima/rest/medicamentos?"+urllib.parse.urlencode({campo:q,"comerc":1,"pagina":p}))
            r+=d["resultados"]
            if len(d["resultados"])<25 or p>8: break
            p+=1
    seen={}
    for m in r:
        via=" ".join(v["nombre"] for v in m.get("viasAdministracion",[]))
        if "INTRAV" in via.upper() or "INTRAC" in via.upper(): seen[m["nregistro"]]=(m["nombre"],m["labtitular"],m.get("formaFarmaceutica",{}).get("nombre"))
    out[q]=seen
    print("##",q,len(seen))
    for k,x in list(seen.items())[:30]: print("  ",k,"|",x[0],"|",x[1])
json.dump(out,open("lista.json","w"),ensure_ascii=False,indent=1)

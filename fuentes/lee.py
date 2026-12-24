import re,sys,glob
K=re.compile(r"extravas|necros|vía|vena|cat[eé]ter|perfusi|infusi|bolo|monitor|ECG|electrocard|tensi[oó]n|bomba|v[aá]lvula|flebi|diluid|sin diluir|luz|r[aá]pid|lent|interrump|suspen|filtro|mezcl|control|reanim|disponib|respirator|antag|parada|embarazo no",re.I)
def secs(f):
    t=open(f).read(); r={}
    for m in re.finditer(r"\n=== (\S+) (.*)\n([\s\S]*?)(?=\n=== |\Z)",t): r[m[1].rstrip(".")]=m[3].strip()
    return r
if __name__=="__main__":
    for n in sys.argv[1].split(","):
        f=glob.glob(f"ft/*_{n}.txt")[0]; s=secs(f); print(f"\n########## {f}")
        for k in sys.argv[2].split(","):
            if k=="4.4k":
                print("--4.4 (filtrada)"); 
                for l in s.get("4.4","").split("\n"):
                    if K.search(l): print(l)
            else:
                for kk in [x for x in s if x==k or x.startswith(k+".")] or [k]: print("--"+kk); print(s.get(kk,"(no hay)"))

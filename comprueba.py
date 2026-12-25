#!/usr/bin/env python3
"""Comprueba datos.js contra las fichas de fuentes/ft y sella la versión en sw.js.
Uso: python3 comprueba.py          -> errores y avisos
     python3 comprueba.py revisa   -> además, cada afirmación con la frase de la ficha que más se le parece"""
import json,re,subprocess,sys,glob,hashlib,unicodedata,os
R=os.path.dirname(os.path.abspath(__file__)); os.chdir(R)
D=json.loads(subprocess.check_output(['node','-e',"global.window={};require('./datos.js');process.stdout.write(JSON.stringify(window.DATOS))"]))
def secs(reg):
    g=glob.glob(f'fuentes/ft/*_{reg}.txt')
    if not g: return {}
    t=open(g[0]).read()
    t=re.sub(r'\n(\d\.\d)\.? (?=[A-ZÁÉ][a-záéíóúñ ]{4,}[^.\n]*\n)',r'\n=== \1 ',t)   # secciones pegadas dentro de otra
    r={}
    for m in re.finditer(r'\n=== (\S+) (.*)\n([\s\S]*?)(?=\n=== |\Z)',t):
        k=m[1].rstrip('.'); r[k]=r.get(k,'')+'\n'+m[3]
    return r
S={}
def sec(reg,k):
    s=S.setdefault(reg,secs(reg)); return '\n'.join(v for x,v in s.items() if x==k or x.startswith(k+'.'))
norm=lambda s:unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
NUM=re.compile(r'(?<![\w,.])\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?')
def nums(s):
    out=set()
    for x in NUM.findall(s): out.add(float(x.replace('.','').replace(',','.')))
    return out
def numsft(s):
    out=set()
    for x in re.findall(r'\d+(?:[.,]\d+)*',s):
        for y in {x.replace('.','').replace(',','.'),x.replace(',','.')}:
            try: out.add(float(y))
            except ValueError: pass
    pal={'un':1,'una':1,'dos':2,'tres':3,'cuatro':4,'cinco':5,'quince':15,'seis':6}
    for p,n in pal.items():
        if re.search(rf'\b{p}\b',s.lower()): out.add(n)
    return out
err=[];avi=[];rev=[]
js=subprocess.run(['node','--check','app.js'],capture_output=True,text=True)
if js.returncode: err.append('app.js: '+js.stderr.strip()[-200:])
ids={f['id'] for f in D['farmacos']}; gr={g['id'] for g in D['grupos']}
cols={'violeta','azul','amarillo','naranja','verde','rojo','blanco'}; ico={'ampolla','vial','bolsa','bomba','jeringa'}
def cita(f,ft):
    """devuelve [(reg,seccion)]"""
    out=[]; base=f['fuente']['reg']; otras={o['k']:o['reg'] for o in f['fuente'].get('otras',[])}
    for trozo in ft.split(';'):
        reg=base; trozo=trozo.strip()
        for k,r in otras.items():
            if trozo.startswith(k): reg=r; trozo=trozo[len(k):]
        for s in re.findall(r'\d+(?:\.\d+)*',trozo): out.append((reg,s))
    return out
def mejor(txt,frase):
    w={x for x in re.findall(r'\w{4,}|\d+',norm(frase))}
    c=[l.strip() for l in re.split(r'\n|(?<=[a-z)])\. ',txt) if l.strip()]
    return max(c,key=lambda l:len(w&set(re.findall(r'\w{4,}|\d+',norm(l))))/(8+len(l)**.5),default='')
def mira(f,donde,frase,ft):
    if ft=='CIMA': return
    if not ft: err.append(f"{f['id']}: sin cita en {donde}"); return
    cs=cita(f,ft)
    if not cs: err.append(f"{f['id']}: cita ilegible {ft!r}"); return
    txt='\n'.join(sec(r,s) for r,s in cs)
    for r,s in cs:
        if not sec(r,s).strip(): err.append(f"{f['id']}: la sección {s} de {r} no existe ({donde})")
    falta=nums(frase)-numsft(txt)
    if falta: avi.append((f['id'],donde,sorted(falta),frase))
    rev.append((f['id'],donde,frase,ft,mejor(txt,frase)))
for f in D['farmacos']:
    i=f['id']
    if f['g'] not in gr or f['color'] not in cols: err.append(f'{i}: grupo o color')
    for k in ('n','clase','con','pres','alerta','pasos','error','nunca','vigila','estab','conf','fuente'):
        if not f.get(k): err.append(f'{i}: falta {k}')
    for p in f['pasos']:
        if p['i'] not in ico: err.append(f"{i}: icono {p['i']}")
        mira(f,'paso '+p['t'],f"{p['k']}. {p['d']} {' '.join(p.get('si',[])+p.get('no',[]))}",p['ft'])
    mira(f,'error',f['error']['por'],f['error']['ft'])
    for k in ('dosis','nunca','vigila','estab'):
        for p in f.get(k,[]): mira(f,k,f"{p['t']}. {p['d']}",p['ft'])
    if f.get('y'): mira(f,'y',f['y']['t'],f['y']['ft'])
    for fu in [f['fuente']]+f['fuente'].get('otras',[]):
        if not S.setdefault(fu['reg'],secs(fu['reg'])): err.append(f"{i}: no hay ficha {fu['reg']}")
        s10=norm(sec(fu['reg'],'10')); 
        if fu.get('rev'):
            mes,an=fu['rev'].split(' de '); M='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split().index(mes)+1
            if an not in s10 or not (mes in s10 or re.search(rf'\b0?{M}[/.]',s10)): err.append(f"{i}: fecha {fu['nom']}: {fu['rev']} / {s10[:60]!r}")
    for t in f.get('tablas',[]):
        if any(len(r)!=len(t['c']) for r in t['r']): err.append(f"{i}: tabla descuadrada {t['t']}")
for p in D['pares']:
    if p['a'] not in ids or p['b'] not in ids: err.append(f'par {p}')
    if p['s']==D['rev']['s']: err.append(f'par con la revisión como fuente {p}'); continue
    for k in p['s'].split('+'): m=re.search(r'reg\. (\w+)\), FT ([\d.]+)',D['fuentesY'][k]); rev.append(('PAR',p['a']+'+'+p['b']+' '+p['v'],p['d']+' '+p.get('cond',''),m[0],mejor(sec(m[1],m[2]),' '.join((p['a'],p['b'],p['d'])))))
# ---- revisión del Hospital Clínic: parejas únicas, con concentración, y sin chocar con las fichas sin avisar
R=D['rev']; vis={}
for k in 'cgi':
    for a,bs in R[k].items():
        for b in bs.split(): vis.setdefault(frozenset((a,b)),[]).append(k)
for a,_,b,_,su in R['ic']:
    vis.setdefault(frozenset((a,b)),[]).append('ic')
    if su not in ('','g','f'): err.append(f'rev suero {a}+{b}')
for q,v in vis.items():
    if len(q)!=2 or len(v)!=1 or any(x not in ids or x not in R['conc'] for x in q): err.append(f'rev {sorted(q)} {v}')
cuenta={k:sum(v==[k] for v in vis.values()) for k in ('c','g','i','ic')}
if cuenta!={'c':244,'g':55,'i':67,'ic':27}: err.append(f'rev: totales {cuenta}')
for p in D['pares']:
    v=vis.get(frozenset((p['a'],p['b'])))
    choca=v and p['v']!={'c':'si','i':'no'}.get(v[0])   # manda la ficha, pero hay que decir que la revisión opina otra cosa
    if choca and (p['v'] not in ('si','no','con') or 'manda la ficha' not in p['d']): err.append(f"no avisa de que la revisión dice otra cosa: {p['a']}+{p['b']}")
    if 'manda la ficha' in p['d'] and not choca: err.append(f"dice que la revisión no coincide, y sí: {p['a']}+{p['b']}")
# ---- la ficha a veces prohíbe un tipo de sustancia sin nombrar el fármaco: ninguna de estas parejas puede salir en verde
CLASES=[('alcalinas','bicarbonato furosemida pantoprazol esomeprazol','adrenalina noradrenalina dopamina dobutamina isoprenalina fenilefrina midazolam morfina cisatracurio naloxona somatostatina ceftazidima'),
 ('con sulfitos','adrenalina noradrenalina dopamina dobutamina isoprenalina','insulina naloxona'),
 ('muy ácidas','adrenalina noradrenalina remifentanilo','furosemida'),
 ('que precipitan con el calcio','magnesio isoprenalina adrenalina noradrenalina fentanilo','cloruro_ca gluconato_ca'),
 ('con magnesio','magnesio','morfina cloruro_ca gluconato_ca bicarbonato'),
 ('simpaticomiméticas','dobutamina adrenalina','isoprenalina'),('simpaticomiméticas','dobutamina dopamina noradrenalina fenilefrina','adrenalina')]
yd={f['id']:f.get('y') or {} for f in D['farmacos']}; pf={frozenset((p['a'],p['b'])):p['v'] for p in D['pares']}
for cl,xs,ys in CLASES:
    for x in xs.split():
        for y in ys.split():
            q=frozenset((x,y)); k=vis.get(q)
            verde=pf.get(q)=='si' or (q not in pf and k and k[0]!='i' and not any(yd[z].get('solo') or yd[z].get('parte') for z in q))
            if len(q)==2 and verde: err.append(f'una ficha no admite sustancias {cl} y la pareja sale compatible: {x}+{y}')
# ---- tablas mL/h recalculadas
n=lambda s:float(re.search(r'\d[\d.]*(?:,\d+)?',s)[0].replace('.','').replace(',','.'))
F={f['id']:f for f in D['farmacos']}
def peso(i,j,fn):
    t=F[i]['tablas'][j]
    for r in t['r']:
        for c,x in zip(t['c'][1:],r[1:]):
            e=fn(n(r[0]),n(c))
            if abs(e-n(x))>.0501: err.append(f'{i}: {t["t"]} {r[0]} {c}: pone {x}, sale {e:.3f}')
minu=lambda c:lambda d,p:d*p*60/c
peso('noradrenalina',0,minu(40)); peso('dopamina',0,minu(800)); peso('dobutamina',0,minu(1000)); peso('nitroprusiato',0,minu(100))
peso('propofol',0,lambda d,p:d*p/10); peso('dexmedetomidina',0,lambda d,p:d*p/4); peso('midazolam',0,lambda d,p:d*p); peso('ketamina',0,lambda d,p:d*p/50)
def filas(i,j,*fns):
    t=F[i]['tablas'][j]
    for r in t['r']:
        for x,fn in zip(r[1:],fns):
            if abs(fn(n(r[0]))-n(x))>.0501: err.append(f'{i}: {t["t"]} {r[0]}: pone {x}, sale {fn(n(r[0])):.3f}')
filas('noradrenalina',1,lambda v:v,lambda v:v/2); filas('adrenalina',0,lambda d:d,lambda d:d*10); filas('vasopresina',0,lambda d:d*60,lambda d:d*60/.8)
filas('amiodarona',0,lambda p:5*p,lambda p:p/10); filas('atropina',0,lambda d:d,lambda d:d*10); filas('nitroglicerina',0,lambda d:round(d*.06,1),lambda d:round(d*.06,1)*10)
filas('morfina',0,lambda d:d,lambda d:d/10,lambda d:d/20); filas('fentanilo',0,lambda d:d/1000,lambda d:d/50); filas('naloxona',0,lambda d:d/.4)
filas('flumazenilo',0,lambda d:d*10); filas('potasio',0,lambda d:d*25,lambda d:d*50); filas('magnesio',0,lambda g:g/.15,lambda g:g/1.5)
filas('bicarbonato',0,lambda p:p,lambda p:1.5*p); filas('heparina',0,lambda p:80*p,lambda p:.08*p,lambda p:.016*p,lambda p:18*p)
filas('digoxina',0,lambda d:d/.25,lambda d:d/.25*4); filas('diazepam',0,lambda p:.15*p,lambda p:.25*p); filas('paracetamol',0,lambda p:15*p,lambda p:1.5*p,lambda p:.06*p)
filas('ketorolaco',0,lambda d:round(d/30,2)); filas('fenitoina',0,lambda p:18*p,lambda p:.36*p,lambda p:-(-18*p//50)); filas('levetiracetam',0,lambda d:d/100,lambda d:d/500)
filas('lacosamida',0,lambda d:d/10,lambda d:d/10*4,lambda d:d/10*2); filas('fenobarbital',0,lambda d:d/200,lambda d:d/60)
filas('protamina',0,lambda u:u/140,lambda u:u/1400); filas('hidroxocobalamina',0,lambda p:.07*p,lambda p:2.8*p); peso('sugammadex',0,lambda p,d:p*d/100)
filas('vitaminak',0,lambda d:d/10); filas('octreotida',0,lambda d:d/500*60,lambda d:500/d); peso('manitol',0,lambda p,d:p*d*5); filas('albumina',0,lambda g:g*5,lambda g:g*20)
filas('esomeprazol',0,lambda d:d/.8,lambda d:80/d); filas('dexametasona',0,lambda d:d/4,lambda d:d/8); filas('oxitocina',0,lambda d:d*6)
filas('aciclovir',0,lambda p:10*p,lambda p:.4*p,lambda p:-(-10*p//500)); filas('amikacina',0,lambda p:15*p,lambda p:.06*p)
filas('azitromicina',0,lambda v:500/v); filas('gentamicina',0,lambda p:5*p,lambda p:p/8,lambda p:p/16)
filas('clindamicina',0,lambda d:50 if d<600 else 100); filas('vancomicina',0,lambda d:d/50,lambda d:d/5,lambda d:max(60,d/10))
peso('milrinona',0,minu(200)); peso('remifentanilo',0,minu(50)); peso('cisatracurio',0,minu(2000))
filas('furosemida',0,lambda d:d/10,lambda d:d/4,lambda d:d/2.5)
if F['cloruro_ca']['tablas']!=F['gluconato_ca']['tablas']: err.append('calcios: tablas distintas')
# acetilcisteína: con el peso medio de cada franja (45, 55… 110 kg) y la velocidad con el volumen añadido
for a,b,w in zip(F['acetilcisteina']['tablas'][0]['r'],F['acetilcisteina']['tablas'][1]['r'],(45,55,65,75,85,95,105,110)):
    if a[0]!=b[0]: err.append(f'acetilcisteina: franjas {a[0]} / {b[0]}')
    for x,v,mgkg,suero,h in zip(a[1:],b[1:],(150,50,100),(200,500,1000),(1,4,16)):
        if abs(w*mgkg/200-n(x))>1: err.append(f'acetilcisteina {a[0]}: {x} mL, sale {w*mgkg/200}')
        if abs((suero+n(x))/h-n(v))>1: err.append(f'acetilcisteina {a[0]}: {v} mL/h, sale {(suero+n(x))/h}')
filas('fenilefrina',0,lambda d:d*.6,lambda d:d*3); peso('isoprenalina',0,minu(4)); filas('verapamilo',0,lambda d:d/2.5,lambda d:d/5,lambda d:d/7.5)
filas('somatostatina',0,lambda v:v/12,lambda v:v/24); filas('argatroban',0,lambda p:round(p*.12),lambda p:p*.03)
print('ERRORES',len(err)); print(*err,sep='\n')
print('\nCIFRAS QUE NO ESTÁN EN LA SECCIÓN CITADA (cálculos o por revisar)',len(avi))
for a in avi: print('-',a[0],'|',a[1],'|',a[2],'|',a[3])
if 'revisa' in sys.argv:
    for r in rev: print(f'\n[{r[0]}] {r[1]} <{r[3]}>\n  APP: {r[2]}\n  FT : {r[4][:420]}')
if not err:
    h=hashlib.sha256(b''.join(open(x,'rb').read() for x in ('index.html','app.js','datos.js','manifest.webmanifest'))).hexdigest()[:8]
    s=open('sw.js').read(); s=re.sub(r"const V = '[^']*'",f"const V = 'goteo-{D['version']}-{h}'",s); open('sw.js','w').write(s); print('\nsw.js sellado:',h)

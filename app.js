{
'use strict';
const D = window.DATOS, F = D.farmacos, $ = s => document.querySelector(s), v = $('#v');
const html = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
/* une cada cifra a su unidad para que no se partan en dos líneas */
const esc = s => html(s).replace(/(\d) (?=(?:mL|mg|g|kg|UI|mEq|mmol|%|h|min|s|°C)(?![\wáéíóúñ]))/g, '$1\u00a0');
const llano = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
const porId = Object.fromEntries(F.map(f => [f.id, f]));
const ft = s => !s ? '' : ` <span class="ft">${s === 'CIMA' ? 'Presentaciones en CIMA' : 'FT ' + esc(s)}</span>`;

/* ---------- notas: solo en este móvil ---------- */
const CLAVE = 'goteo.notas.v1';
let notas = {};
try { notas = JSON.parse(localStorage.getItem(CLAVE)) || {}; } catch {}
const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(notas)); return true; } catch { return false; } };
const hoy = () => new Date().toLocaleDateString('es-ES', {day:'numeric', month:'short', year:'numeric'});
let tAviso;
const avisa = t => { const a = $('#aviso'); a.textContent = t; a.hidden = false; clearTimeout(tAviso); tAviso = setTimeout(() => a.hidden = true, 2600); };

/* ---------- lista ---------- */
let q = '';
const etiqueta = f => `<li><a class="etq ${f.color}${f.antag ? ' antag' : ''}" href="#f-${f.id}"><span><b>${esc(f.n)}</b><small>${esc(f.clase)}${notas[f.id] ? ' · con nota' : ''}</small></span><span class="con">${esc(f.con)}</span></a></li>`;
function resultados() {
  const t = llano(q.trim());
  const ok = F.filter(f => !t || llano([f.n, f.alt, f.clase].join(' ')).includes(t));
  const sin = t.length < 3 ? '' : D.sinFicha.filter(x => llano(x.n + ' ' + x.alt).includes(t)).map(x => `<p style="margin-top:20px"><b>${esc(x.n)}: sin inyectable en CIMA.</b></p><p class="soft">${esc(x.t)} Sin esa ficha técnica, la app no puede darte la preparación. Si lo tenéis en la unidad, pide las instrucciones a farmacia.</p>`).join('');
  if (!ok.length) return sin || `<p style="margin-top:20px"><b>«${esc(q)}» no está en la app.</b></p><p class="soft">Esta versión tiene ${F.length} fármacos. Para cualquier otro, consulta la ficha técnica en CIMA o llama a farmacia.</p>`;
  return sin + D.grupos.map(g => { const l = ok.filter(f => f.g === g.id); return l.length ? `<h2>${esc(g.n)}</h2><ul class="lista">${l.map(etiqueta).join('')}</ul>` : ''; }).join('');
}
function lista() {
  v.innerHTML = `<h1>Fármacos</h1><div class="busca"><input id="q" type="search" placeholder="Buscar fármaco" aria-label="Buscar fármaco" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="search"></div><div id="r">${resultados()}</div>
  <p class="soft peq" style="margin-top:28px">El color solo agrupa: violeta, vasoactivos; azul, opioides; naranja, benzodiacepinas; amarillo, hipnóticos; rojo, relajantes musculares. Puede no coincidir con las etiquetas de tu hospital. Lee siempre el nombre y la concentración.</p>`;
  $('#q').value = q;
  $('#q').oninput = e => { q = e.target.value; $('#r').innerHTML = resultados(); };
}

/* ---------- ficha ---------- */
const urlFT = reg => `https://cima.aemps.es/cima/dochtml/ft/${encodeURIComponent(reg)}/FichaTecnica.html`;
const punto = p => `<li><b>${esc(p.t)}</b>${p.d ? esc(p.d) : ''}${ft(p.ft)}</li>`;
function cajaNota(f, edita) {
  const n = notas[f.id];
  if (edita) return `<div class="nota"><label for="nt"><b>Dilución de mi unidad</b></label><textarea id="nt" maxlength="800" placeholder="Copia aquí la dilución del protocolo de tu unidad">${html(n?.t || '')}</textarea><p class="peq" style="font-weight:400;font-size:15px">No escribas datos de pacientes.</p><div class="fila"><button class="btn" id="ng" style="background:var(--act);color:var(--on-act)">Guardar nota</button><button class="btn" id="nc">Cancelar</button>${n ? '<button class="btn txt" id="nb">Borrar nota</button>' : ''}</div></div>`;
  if (n) return `<div class="nota"><b>En mi unidad</b><p>${esc(n.t)}</p><div class="fila"><button class="btn" id="ne">Editar nota</button><span class="peq">Escrita por ti el ${esc(n.f)}</span></div></div>`;
  return `<div class="nota vacia"><div class="fila"><span class="peq" style="flex:1 1 180px">¿En tu unidad se prepara de otra forma?</span><button class="btn" id="ne">Añadir nota</button></div></div>`;
}
function pintaNota(f, edita) {
  $('#nota').innerHTML = cajaNota(f, edita);
  const on = (id, fn) => { const b = $(id); if (b) b.onclick = fn; };
  on('#ne', () => { pintaNota(f, true); $('#nt').focus(); });
  on('#nc', () => pintaNota(f));
  on('#ng', () => { const t = $('#nt').value.trim(); if (t) notas[f.id] = {t, f: hoy()}; else delete notas[f.id]; const ok = guardar(); pintaNota(f); avisa(ok ? (t ? 'Nota guardada' : 'Nota borrada') : 'Este navegador no deja guardar notas'); });
  on('#nb', () => { const antes = notas[f.id]; delete notas[f.id]; guardar(); pintaNota(f); avisa('Nota borrada'); });
}
/* las tablas de dosis por peso se giran: cada fila es un peso, para que quepan en el móvil */
const gira = t => t.c[1].endsWith(' kg') ? {...t, u: t.c[0], c: ['Peso', ...t.r.map(r => r[0])], r: t.c.slice(1).map((p, i) => [p, ...t.r.map(r => r[i + 1])])} : t;
function tabla(t0) {
  const t = gira(t0);
  return `<h2>${esc(t.t)}</h2><div class="scroll" tabindex="0" role="region" aria-label="${esc(t.t)}"><table><thead>${t.u ? `<tr><th class="u" colspan="${t.c.length}">${esc(t.u)}</th></tr>` : ''}<tr>${t.c.map(c => `<th scope="col">${esc(c)}</th>`).join('')}</tr></thead><tbody>${t.r.map(r => `<tr>${r.map((c, i) => i ? `<td>${esc(c)}</td>` : `<th scope="row">${esc(c)}</th>`).join('')}</tr>`).join('')}</tbody></table></div><p class="soft peq" style="margin-top:8px">${esc(t.n)}</p>`;
}
/* «microgramos/kg/min» baja entero de línea y solo se parte tras la barra si ni así cabe */
const junta = s => s.replace(/microgramos\/\S+/g, u => `<span class="ud">${u.replace(/\//g, '/<wbr>')}</span>`);
function ficha(f) {
  const paso = (p, i) => `<li><svg aria-hidden="true"><use href="#${p.i}"/></svg><div><h3>${i + 1}. ${esc(p.t)}</h3><div class="k${p.k.includes('microgramos/kg/') ? ' largo' : ''}">${junta(esc(p.k))}</div><p>${esc(p.d)}${ft(p.ft)}</p>${p.si || p.no ? `<div class="chips">${(p.si || []).map(s => `<span class="chip si">✓ ${esc(s)}</span>`).join('')}${(p.no || []).map(s => `<span class="chip no">✕ ${esc(s)}</span>`).join('')}</div>` : ''}${p.x ? `<p style="margin:0"><b>${esc(p.x)}</b></p>` : ''}</div></li>`;
  v.innerHTML = `<button class="atras" id="at"><svg width="14" height="22" viewBox="0 0 14 22" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M11 3L3 11l8 8"/></svg>Fármacos</button>
  <div class="cab ${f.color}${f.antag ? ' antag' : ''}"><h1>${esc(f.n)}</h1><p>${esc(f.clase)}</p><p class="con">${esc(f.pres)}</p></div>
  <div class="alerta"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"><path d="M12 3L2 21h20z"/><path d="M12 10v5M12 18v.01"/></svg><span>${esc(f.alerta)}</span></div>
  <div id="nota"></div>
  <h2>Preparación en ${f.pasos.length} pasos</h2><ol class="pasos">${f.pasos.map(paso).join('')}</ol>
  <h2>El error que debes evitar</h2><div class="error"><div><h3>✕ ${esc(f.error.mal)}</h3><p>${esc(f.error.por)}${ft(f.error.ft)}</p></div><div class="ok">✓ ${esc(f.error.bien)}</div></div>
  ${f.dosis ? `<h2>Otras dosis</h2><ul class="pts">${f.dosis.map(punto).join('')}</ul>` : ''}
  ${(f.tablas || []).map(tabla).join('')}
  <div class="nunca" style="margin-top:30px"><h2>Nunca</h2><ul class="pts">${f.nunca.map(punto).join('')}</ul></div>
  <h2>Vigila mientras pasa</h2><ul class="pts">${f.vigila.map(punto).join('')}</ul>
  <div class="dos"><div><h2>Estabilidad</h2><ul class="pts">${f.estab.map(punto).join('')}</ul></div>
  <div><h2>Confirma en tu hospital</h2><ul class="pts">${f.conf.map(c => `<li>${esc(c)}</li>`).join('')}</ul></div></div>
  <p style="margin-top:22px"><a class="btn sec" style="display:inline-block;text-decoration:none" href="#en-y" id="iy">Ver con qué va en Y</a></p>
  <div class="fuente peq soft"><p>Fuente: ficha técnica de <b>${esc(f.fuente.nom)}</b>, n.º de registro ${esc(f.fuente.reg)}${f.fuente.rev ? `, texto revisado en ${esc(f.fuente.rev)}` : ''}. Consultada en CIMA (AEMPS) el ${esc(D.consulta)}. «FT» indica la sección.</p>${f.fuente.otras ? `<p>También: ${f.fuente.otras.map(o => `<a href="${urlFT(o.reg)}" rel="noopener">${esc(o.nom)}</a> (n.º ${esc(o.reg)}${o.rev ? `, ${esc(o.rev)}` : ''})`).join('; ')}.</p>` : ''}<p><a href="${urlFT(f.fuente.reg)}" rel="noopener">Abrir la ficha técnica completa</a> (necesita conexión)</p><p>Si tu envase es de otro laboratorio, comprueba su ficha: la concentración y el diluyente pueden cambiar. Mandan la prescripción y el protocolo de tu unidad.</p></div>`;
  pintaNota(f);
  $('#at').onclick = () => vieneDeLista ? history.back() : (location.hash = '#farmacos');
  $('#iy').onclick = () => { ya = f.id; yb = ''; };
}

/* ---------- compatibilidad en Y ---------- */
let ya = '', yb = '';
const VER = {no: ['✕', 'Incompatibles'], si: ['✓', 'Compatibles en Y'], con: ['!', 'Solo con condiciones'], duda: ['?', 'Datos contradictorios']};
const rot = p => `${VER[p.v][0]} ${p.e || VER[p.v][1]}`;
const clave = (a, b) => [a, b].sort().join('|');
const PARES = {};
/* Primero, la revisión del Hospital Clínic (D.rev). Si no coincide con la ficha técnica, manda la ficha:
   y.solo, vía exclusiva o no IV; y.parte, depende de la presentación. */
const min = s => s[0].toLowerCase() + s.slice(1), REV = 'La revisión del Hospital Clínic los da ';
const citaY = f => { const o = (f.fuente.otras || []).find(o => f.y.ft.startsWith(o.k)); return `${(o || f.fuente).nom} (reg. ${(o || f.fuente).reg}), FT ${o ? f.y.ft.slice(o.k.length).trim() : f.y.ft}`; };
const soloY = s => s.y.por ? s.y.t : `${s.n} necesita una vía exclusiva. ${s.y.t}`;
const SUERO = {g: 'suero glucosado', f: 'suero fisiológico'};
function anota(a, b, v, ca, cb, su) {
  const [solo, parte] = ['solo', 'parte'].map(k => [a, b].map(i => porId[i]).find(f => f.y?.[k])), en = su ? ` solo en ${SUERO[su]}` : '';
  const p = PARES[clave(a, b)] = {a, b, v, s: D.rev.s};
  if (v === 'no') { p.d = REV + 'incompatibles en Y.'; return; }
  if (solo) { Object.assign(p, {v: 'no', e: solo.y.e || 'Vía exclusiva', solo, s: citaY(solo), rev: true, d: `${soloY(solo)} ${REV}compatibles${en}, pero manda la ficha${solo.y.por ? '' : ': usa otra luz'}.`}); return; }
  p.cond = `${porId[a].n} ${ca} y ${min(porId[b].n)} ${cb}${su ? `, en ${SUERO[su]}` : ''}.`;
  if (parte) { p.v = 'con'; p.e = parte.y.e; p.d = `${REV}compatibles en Y${en}. ${parte.y.parte}`; }
  else if (v === 'ic') { p.v = 'con'; p.e = 'Según concentración'; p.d = `${REV}compatibles${en && en + ' y'} hasta las concentraciones de abajo. Si alguno va más concentrado, usa otra luz.`; }
  else if (su) { p.v = 'con'; p.e = 'Solo en ' + SUERO[su]; p.d = `${REV}compatibles en Y${en}.`; }
  else p.d = REV + 'compatibles en Y.';
}
for (const [k, v, su] of [['c', 'si'], ['g', 'si', 'g'], ['i', 'no']]) for (const [a, bs] of Object.entries(D.rev[k])) for (const b of bs.split(' ')) anota(a, b, v, D.rev.conc[a], D.rev.conc[b], su);
for (const [a, ca, b, cb, su] of D.rev.ic) anota(a, b, 'ic', ca, cb, su);
/* Después, las fichas técnicas, que mandan. Si la revisión recoge la misma pareja, se cita también. */
for (const p of D.pares) { const k = clave(p.a, p.b), r = PARES[k]; PARES[k] = {...p, cond: p.cond || (p.v === 'si' && r?.cond), rev: !!r}; }
/* sin pareja anotada, los fármacos con y.solo no van con ninguno */
const par = (a, b) => { const p = PARES[clave(a, b)], s = [a, b].map(i => porId[i]).find(f => f.y?.solo); return p || (s && {a, b, v: 'no', e: s.y.e || 'Vía exclusiva', solo: s, d: soloY(s), s: citaY(s)}); };
function resY() {
  if (!ya && !yb) return `<div class="res"><p>Elige los dos fármacos que quieres pasar por la misma vía.</p></div>`;
  if (ya && yb) {
    if (ya === yb) return `<div class="res"><p>Has elegido el mismo fármaco dos veces.</p></div>`;
    const p = par(ya, yb), a = porId[ya], b = porId[yb];
    const avisos = [a, b].filter(f => f.y && p?.solo !== f).map(f => `<p><b>${esc(f.n)}:</b> ${esc(f.y.t)}${ft(f.y.ft)}</p>`).join('');
    if (!p) return `<div class="res"><h2>Sin datos</h2><p>No hay información de ${esc(a.n)} con ${esc(b.n)} en las fuentes consultadas. Trátalos como incompatibles: usa otra luz o pregunta a farmacia.</p>${avisos}</div>`;
    return `<div class="res ${p.v}"><h2>${rot(p)}</h2><p>${esc(p.d)}</p>${p.cond ? `<p><b>Condiciones del estudio:</b> ${esc(p.cond)}</p>` : ''}${avisos}<p class="peq">Fuente: ${esc(D.fuentesY[p.s] || p.s)}${p.rev ? `. También: ${esc(D.fuentesY[D.rev.s])}` : ''}.</p></div>`;
  }
  const id = ya || yb, f = porId[id];
  const con = F.filter(o => o.id !== id).map(o => ({p: par(id, o.id), o})).filter(x => x.p);
  const orden = {no: 0, duda: 1, con: 2, si: 3};
  con.sort((x, y) => orden[x.p.v] - orden[y.p.v] || x.o.n.localeCompare(y.o.n));
  return `${f.y ? `<div class="res"><p><b>${esc(f.n)}:</b> ${esc(f.y.t)}${ft(f.y.ft)}</p></div>` : ''}<h2>${esc(f.n)} con…</h2>${con.map(({p, o}) => `<button class="par ${o.color}" data-o="${o.id}"><i></i><span>${esc(o.n)}</span><em class="${p.v}">${rot(p)}</em></button>`).join('')}${con.length < F.length - 1 ? '<p class="soft peq" style="border-top:1px solid var(--line);padding-top:12px">Con los demás fármacos de la app no hay datos: trátalos como incompatibles.</p>' : ''}`;
}
function enY() {
  const sel = (id, val, l) => `<label for="${id}">${l}<span class="sel ${val ? porId[val].color : 'blanco'}"><select id="${id}"><option value="">Elegir</option>${F.slice().sort((a, b) => a.n.localeCompare(b.n)).map(f => `<option value="${f.id}"${f.id === val ? ' selected' : ''}>${esc(f.corto || f.n)}</option>`).join('')}</select><svg viewBox="0 0 14 14" fill="none" stroke="#101317" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 4.5l5 5 5-5"/></svg></span></label>`;
  const c = id => id ? `var(--${porId[id].color === 'blanco' ? 'soft' : porId[id].color})` : 'var(--line)';
  const p = ya && yb && ya !== yb ? par(ya, yb) : null, fin = p ? {no: 'var(--mal)', si: 'var(--bien)', con: 'var(--ojo)', duda: 'var(--ojo)'}[p.v] : 'var(--line)';
  v.innerHTML = `<h1>¿Van juntos en Y?</h1><div class="ye">${sel('ya', ya, 'Por una rama')}${sel('yb', yb, 'Por la otra')}</div>
  <svg class="tubo" viewBox="0 0 360 92" preserveAspectRatio="none" aria-hidden="true" fill="none" stroke-width="9"><path vector-effect="non-scaling-stroke" d="M88 0v14c0 26 92 20 92 48" stroke="${c(ya)}"/><path vector-effect="non-scaling-stroke" d="M272 0v14c0 26-92 20-92 48" stroke="${c(yb)}"/><path vector-effect="non-scaling-stroke" d="M180 58v34" stroke="${fin}" stroke-width="13"/></svg>
  <div id="ry" aria-live="polite">${resY()}</div>
  <h2>Antes de conectar</h2><p>«Compatible en Y» vale solo para las concentraciones y sueros que se probaron. No significa que se puedan mezclar en la misma bolsa o jeringa.</p><p>Si la ficha técnica y la revisión del Hospital Clínic no coinciden, manda la ficha.</p><p>Los estudios probaron los fármacos de dos en dos y a partes iguales. Con un tercero en la misma vía, el dato ya no sirve.</p><p>No pongas bolos por la vía de un vasoactivo: empujas de golpe lo que queda en el sistema.</p>`;
  $('#ya').onchange = e => { ya = e.target.value; enY(); };
  $('#yb').onchange = e => { yb = e.target.value; enY(); };
  v.querySelectorAll('[data-o]').forEach(b => b.onclick = () => { if (ya) yb = b.dataset.o; else ya = b.dataset.o; enY(); scrollTo(0, 0); });
}

/* ---------- mi unidad ---------- */
let sinRed = window === window.top ? 'no' : 'previa';
const textoRed = () => ({
  previa: ['', 'Vista previa', 'Aquí hace falta conexión y las notas pueden no guardarse. La versión sin conexión es la que se instala en el móvil.'],
  si: ['ok', 'Lista sin conexión', 'Toda la app está guardada en este móvil.'],
  espera: ['', 'Guardando la app en el móvil', 'Deja esta pantalla abierta unos segundos.'],
  no: ['', 'Aún necesita conexión', 'Instálala desde Safari: Compartir, «Añadir a pantalla de inicio», y ábrela una vez con internet.'],
}[sinRed]);
const cajaRed = () => { const [c, t, d] = textoRed(); return `<div class="off ${c}" id="red"><svg viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2" width="14" height="24" rx="3"/>${c ? '<path d="M10.5 14l2.5 2.5 4.5-5"/>' : '<path d="M14 9v6M14 19v.01"/>'}</svg><span><b>${t}</b><br><span class="peq">${d}</span></span></div>`; };
function unidad() {
  const con = F.filter(f => notas[f.id]);
  v.innerHTML = `<h1>Mi unidad</h1>${cajaRed()}
  <h2>Mis notas</h2>${con.length ? con.map(f => `<a href="#f-${f.id}" style="text-decoration:none;color:inherit"><div class="nota"><b>${esc(f.n)}</b><p>${esc(notas[f.id].t)}</p><span class="peq">${esc(notas[f.id].f)}</span></div></a>`).join('') : '<p>Todavía no hay notas. Abre un fármaco y toca «Añadir nota» para copiar la dilución de tu protocolo. Aparecerá destacada al principio de su ficha.</p>'}
  <h2>Copia de seguridad</h2><p>Las notas viven solo en este móvil: si borras la app, se pierden. Copia el texto y guárdalo donde quieras. Para recuperarlas, pégalo aquí.</p>
  <textarea id="cs" aria-label="Copia de seguridad de las notas" autocapitalize="off" autocorrect="off" spellcheck="false" style="width:100%;min-height:92px;border:1.5px solid var(--line);border-radius:12px;padding:12px;background:var(--bg);font-size:16px" placeholder="Pega aquí una copia para recuperarla"></textarea>
  <div class="fila" style="margin-top:8px"><button class="btn" id="cc"${con.length ? '' : ' disabled style="opacity:.45"'}>Copiar mis notas</button><button class="btn sec" id="cr">Recuperar notas</button></div>
  <h2>Sobre los datos</h2><p>${esc(D.acerca)}</p><h2>Fuentes de «En Y»</h2><ul class="pts">${Object.entries(D.fuentesY).map(([, t]) => `<li class="peq">${esc(t)}</li>`).join('')}</ul>
  <p class="soft peq" style="margin-top:14px">Versión ${esc(D.version)}. Datos consultados el ${esc(D.consulta)}.</p>`;
  $('#cc').onclick = async () => { const t = JSON.stringify({goteo: 1, notas}); $('#cs').value = t; try { await navigator.clipboard.writeText(t); avisa('Notas copiadas'); } catch { $('#cs').select(); avisa('Selecciona el texto y cópialo'); } };
  $('#cr').onclick = () => {
    let o; try { o = JSON.parse($('#cs').value); } catch {}
    if (o?.goteo !== 1 || !o.notas || typeof o.notas !== 'object') return avisa('Ese texto no es una copia de Goteo');
    let n = 0; for (const [id, x] of Object.entries(o.notas)) if (porId[id] && typeof x?.t === 'string') { notas[id] = {t: x.t.slice(0, 800), f: String(x.f || hoy()).slice(0, 30)}; n++; }
    guardar(); unidad(); avisa(n === 1 ? '1 nota recuperada' : `${n} notas recuperadas`);
  };
}

/* ---------- rutas ---------- */
let vieneDeLista = false, posLista = 0, ruta = '';
function pinta() {
  const h = location.hash.slice(1) || 'farmacos', f = h.startsWith('f-') && porId[h.slice(2)];
  const antes = ruta; ruta = f ? h : ['en-y', 'mi-unidad'].includes(h) ? h : 'farmacos';
  vieneDeLista = !!f && antes === 'farmacos';
  if (f) ficha(f); else ({'en-y': enY, 'mi-unidad': unidad}[ruta] || lista)();
  $('#aviso').hidden = true;
  document.title = f ? `${f.n} | Goteo` : 'Goteo, medicación IV';
  document.querySelectorAll('nav a').forEach(a => { const s = a.hash.slice(1) === (f ? 'farmacos' : ruta); s ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'); });
  scrollTo(0, ruta === 'farmacos' && antes.startsWith('f-') ? posLista : 0);
}
addEventListener('scroll', () => { if (ruta === 'farmacos') posLista = scrollY; }, {passive: true});
addEventListener('hashchange', pinta);
history.scrollRestoration = 'manual';
pinta();

/* ---------- sin conexión ---------- */
const red = s => { sinRed = s; const r = $('#red'); if (r) r.outerHTML = cajaRed(); };
if ('serviceWorker' in navigator && window === window.top) {
  navigator.serviceWorker.register('sw.js').then(() => { if (sinRed !== 'si') red('espera'); return navigator.serviceWorker.ready; }).then(() => red('si')).catch(() => red('no'));
  let habia = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', () => { if (habia) avisa('App actualizada. Ciérrala y ábrela para ver los cambios'); habia = true; });
}
}

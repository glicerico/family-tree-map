{
'use strict';
// ------------------------------------------------------------------ datos y utilidades
const D=JSON.parse(document.getElementById('datos').textContent);
const M=D.meta,P=D.personas,S=D.resumen,LANG=M.idioma==='en'?'en':'es';
const tr=(es,en)=>LANG==='es'?es:en;
const NF=new Intl.NumberFormat(LANG==='es'?'es-MX':'en-US'),fmt=n=>NF.format(n);
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const byId=new Map(P.map(p=>[p.id,p])),kids=new Map();
for(const p of P)for(const x of[p.f,p.m])if(x){if(!kids.has(x))kids.set(x,[]);kids.get(x).push(p.id)}
const ROOT=byId.get(M.raiz),NOW=M.anio,N=P.length;
const NAMES=M.nombres||{},place=c=>NAMES[c]||c||'';
const hav=(a,b,c,d)=>{const r=Math.PI/180,h=Math.sin((c-a)*r/2)**2+Math.cos(a*r)*Math.cos(c*r)*Math.sin((d-b)*r/2)**2;return 12742*Math.asin(Math.min(1,Math.sqrt(h)))};

// parentesco y fechas
const UNI=['','primer','segund','tercer','cuart','quint','sext','séptim','octav','noven'];
function ordEs(n,f){const w=(b,ap)=>f?b+'a':(ap?b:b+'o');
 if(n<10)return w(UNI[n],n===1||n===3);if(n===10)return f?'décima':'décimo';if(n===11)return f?'undécima':'undécimo';if(n===12)return f?'duodécima':'duodécimo';
 if(n<20){const u=n-10;return w('decimo'+(u===8?'ctav':UNI[u]),u===3)}
 if(n<30){const u=n-20;return(f?'vigésima':'vigésimo')+(u?' '+w(UNI[u],u===1||u===3):'')}
 return n+(f?'.ª':'.º')}
const ordEn=n=>n+((n%100>=11&&n%100<=13)?'th':(['th','st','nd','rd'][n%10]||'th'));
function rel(g,s){const f=s==='F';
 if(LANG==='es'){if(g===0)return'Tú';if(g<5)return(f?['','Madre','Abuela','Bisabuela','Tatarabuela']:['','Padre','Abuelo','Bisabuelo','Tatarabuelo'])[g];const o=ordEs(g-1,f);return o[0].toUpperCase()+o.slice(1)+(f?' abuela':' abuelo')}
 if(g===0)return'You';if(g<4)return(f?['','Mother','Grandmother','Great-grandmother']:['','Father','Grandfather','Great-grandfather'])[g];return`${ordEn(g-2)} great-grand${f?'mother':'father'}`}
const relLow=(g,s)=>{const r=rel(g,s);return LANG==='es'?r.toLowerCase():r[0].toLowerCase()+r.slice(1)};
const tu=(g,s)=>g===0?tr('tú','you'):tr('tu ','your ')+relLow(g,s);
const GN=g=>LANG==='es'?(['','Padres','Abuelos','Bisabuelos','Tatarabuelos'][g]||`${g-1}.os abuelos`):(['','Parents','Grandparents','Great-grandparents'][g]||`${ordEn(g-2)} great-grandparents`);
function primos(r){if(!r)return'';const{g,r:rm}=r;if(r.err||g<0)return tr('registrados como ancestro uno del otro (probable error en el árbol)','recorded as each other\'s ancestor (probably a tree error)');
 if(LANG==='es'){let t=g===0?(rm===0?'hermanos':rm===1?'tío(a) y sobrino(a)':'tío(a) abuelo(a) y sobrino(a) nieto(a)'):(['','primos hermanos','primos segundos','primos terceros','primos cuartos','primos quintos','primos sextos','primos séptimos','primos octavos'][g]||`primos en grado ${g}`);
  if(g>0&&rm)t+=`, ${rm===1?'una vez':rm+' veces'} removidos`;return t}
 let t=g===0?(rm===0?'siblings':rm===1?'aunt/uncle and niece/nephew':'great-aunt/uncle and grandniece/nephew'):`${ordEn(g)} cousins`;if(g>0&&rm)t+=`, ${rm===1?'once':rm===2?'twice':rm+' times'} removed`;return t}
const yy=(y,q)=>!y?'?':q==='d'?tr(`década de ${y}`,`${y}s`):((q==='e'||q==='~')?'≈':q==='<'?tr('antes de ','before '):q==='>'?tr('después de ','after '):'')+y;
const nm=p=>p?(p.n||(p.id===M.raiz?tr('tú','you'):tr('tu ','your ')+relLow(p.g,p.s))):'?';
const cap=s=>s?s[0].toUpperCase()+s.slice(1):s;
const life=p=>p.viv?(p.n?yy(p.by,p.bq)+'–':tr('persona viva','living')):`${yy(p.by,p.bq)}–${p.dy?yy(p.dy,p.dq):'?'}`;
const pbtn=p=>p?`<button class="linkish" data-p="${esc(p.id)}">${esc(nm(p))}</button>`:'?';
const fsLink=p=>p&&p.fs?`<a href="https://www.familysearch.org/tree/person/details/${encodeURIComponent(p.fs)}" target="_blank" rel="noopener">${tr('Abrir en FamilySearch','Open in FamilySearch')}</a>`:'';
const roman=n=>{const v=[[10,'X'],[9,'IX'],[5,'V'],[4,'IV'],[1,'I']];let s='';for(const[a,b]of[[20,'XX'],...v])while(n>=a){s+=b;n-=a}return s};
const plural=(n,a,b)=>n===1?a:b;

// colores: regiones y ramas
const RG={};for(const r of M.regiones)RG[r.k]={n:r.n||{oh:tr(`Otros lugares de ${M.hogar_n||'tu país'}`,`Elsewhere in ${M.hogar_n||'your country'}`),ot:tr('Otros países','Other countries'),sl:tr('Sin lugar conocido','No known place')}[r.k],c:r.c};
RG.nf={n:tr('Ancestro no encontrado','Ancestor not found'),c:null};
const RGORD=[...M.regiones.map(r=>r.k),'nf'];
const BR={};for(const b of M.ramas)BR[b.k]=b;const BRORD=M.ramas.map(b=>b.k);
const brc=k=>BR[k]?BR[k].c:(k===2||k===3?'#8fc8ff':'#f2ede4');
const rgc=k=>RG[k]&&RG[k].c||'#3e5670';
let colorMode='br';const colorOf=p=>colorMode==='br'?brc(p.br):rgc(p.rg);
const brOn=new Set(BRORD),rgOn=new Set(RGORD);let focus=null;
const isOn=p=>(colorMode==='br'?(!BR[p.br]||brOn.has(p.br)):rgOn.has(p.rg))&&(!focus||focus.has(p.id));

// tooltip
const tip=$('#tip');
function showTip(x,y,html){tip.innerHTML=html;tip.style.display='block';tip.style.left=Math.max(8,Math.min(x+14,innerWidth-tip.offsetWidth-8))+'px';tip.style.top=Math.max(8,Math.min(y+14,innerHeight-tip.offsetHeight-8))+'px'}
const hideTip=()=>{tip.style.display='none'};

// cadena hasta ti y eslabón débil
function chainOf(p){const c=[p];let x=p;const seen=new Set([p.id]);while(x.via&&!seen.has(x.via)){x=byId.get(x.via);if(!x)break;seen.add(x.id);c.push(x)}return c.reverse()}
function weakTxt(ch){const mid=ch.filter(q=>q.g>=3&&!q.viv);const z=mid.filter(q=>q.src===0);
 if(z.length)return`<p class="small"><span class="weak">${tr('Eslabones sin ninguna fuente en esta línea:','Links with no source on this line:')}</span> ${z.slice(0,6).map(q=>`${pbtn(q)} (${tr('gen.','gen.')} ${q.g})`).join(', ')}${z.length>6?` ${tr('y','and')} ${z.length-6} ${tr('más','more')}`:''}.</p>`;
 const w=mid.reduce((a,q)=>!a||q.src<a.src?q:a,null);return w?`<p class="small">${tr('Todos los eslabones de esta línea tienen al menos una fuente; el más débil es','Every link on this line has at least one source; the weakest is')} ${pbtn(w)}, ${tr('con','with')} ${w.src}.</p>`:''}
const chainList=ch=>`<details><summary>${tr(`Ver las ${ch.length-1} generaciones de la línea más corta`,`Show the ${ch.length-1} generations of the shortest line`)}</summary><ol class="chain">${ch.map(q=>`<li>${q.id===M.raiz?`<b>${tr('Tú','You')}</b>`:pbtn(q)} <span class="t">${esc(yy(q.by,q.bq))}${q.bp?' · '+esc(q.bp):''}${q.viv?'':` · ${q.src} ${tr('fuentes','sources')}`}</span></li>`).join('')}</ol></details>`;

// ------------------------------------------------------------------ textos de portada
const paisCuenta=d3.rollup(P.filter(p=>p.pa),v=>v.length,p=>p.pa);
const totPa=d3.sum([...paisCuenta.values()]);
const foraneos=[...paisCuenta].filter(([k])=>k!==M.hogar).sort((a,b)=>b[1]-a[1]),foraneo=foraneos[0];
// orígenes que merecen el titular: al menos 6 % de los ancestros y 40 % del principal; como máximo tres
let origenes=foraneo?foraneos.filter(([,n])=>n/totPa>=.06&&n>=foraneo[1]*.4).slice(0,3).map(([k])=>k):[];
// familias de muchos lados: los demás orígenes con peso (≥2 %) se cuentan en vez de callarlos
const totFor=d3.sum(foraneos,d=>d[1]),cubierto=d3.sum(foraneos.filter(([k])=>origenes.includes(k)),d=>d[1]);
let otrosPaises=cubierto>=.8*totFor?0:foraneos.filter(([k,n])=>!origenes.includes(k)&&n/totPa>=.02).length;
if(otrosPaises&&origenes.length===3){origenes=origenes.slice(0,2);otrosPaises++}
const nForaneos=foraneos.filter(([,n])=>n>=2).length;
const muchosChicos=!origenes.length&&nForaneos>=3&&d3.sum(foraneos,d=>d[1])/totPa>=.15;
// «the United States», «the Netherlands»: en inglés algunos países llevan artículo dentro de una frase
const conThe=n=>{if(!n)return n;if(LANG==='en')return /^(United |Netherlands|Philippines|Dominican Republic|Czech Republic|Bahamas|Gambia|Central African|Democratic Republic|Republic of|Comoros|Maldives|Marshall Is|Solomon Is|Seychelles|Vatican|Falkland|Cayman|Virgin Is|Faroe)/.test(n)?'the '+n:n;
 const art=/^(Reino Unido|Vaticano)/.test(n)?'el ':/^(Países Bajos|Emiratos)/.test(n)?'los ':/^República/.test(n)?'la ':'';return art+n};
const contraer=t=>t.replace(/^De el /,'Del ').replace(/ a el /,' al ');
const Y0=Math.max(1000,Math.floor((S.minby-12)/10)*10);
const END=Math.min(NOW,(d3.max(P,p=>p.by)||NOW)+6);
const MIGR=S.migr.filter(m=>!m.i),MIGI=S.migr.filter(m=>m.i);
const nMigr=new Set(MIGR.map(m=>m.id)).size;
function portada(){
 $('#marca').textContent=M.familia?tr(`Familia ${M.familia}`,`${M.familia} family`):tr('Atlas familiar','Family atlas');
 $('#kicker').textContent=M.subtitulo||(M.familia?tr(`Atlas de la familia ${M.familia}`,`The ${M.familia} family atlas`):tr('Atlas familiar','Family atlas'));
 let h=M.titulo;
 if(!h){if(muchosChicos&&M.hogar_n)h=tr(`De ${nForaneos} países a ${conThe(M.hogar_n)}: ${fmt(N)} ancestros en ${S.maxg} generaciones`,`From ${nForaneos} countries to ${conThe(M.hogar_n)}: ${fmt(N)} ancestors over ${S.maxg} generations`);
  else if(origenes.length&&M.hogar_n){const de=lista(origenes.map(k=>conThe(place(k))).concat(otrosPaises?[otrosPaises===1?tr('otro país','one other country'):tr(`otros ${otrosPaises} países`,`${otrosPaises} other countries`)]:[]));h=tr(contraer(`De ${de} a ${conThe(M.hogar_n)}: ${fmt(N)} ancestros en ${S.maxg} generaciones`),`From ${de} to ${conThe(M.hogar_n)}: ${fmt(N)} ancestors over ${S.maxg} generations`)}
  else{const top=M.regiones[0];h=tr(`${fmt(N)} ancestros en ${S.maxg} generaciones${top&&top.n?`, con raíces en ${top.n}`:''}`,`${fmt(N)} ancestors over ${S.maxg} generations${top&&top.n?`, rooted in ${top.n}`:''}`)}}
 $('#h1').textContent=h;
 $('#lede').textContent=tr(`El más antiguo con fecha registrada nació en ${S.minby}. Cada punto es un ancestro vivo ese año; cada línea une el lugar donde nació un padre con el de su hijo. Arrastra el mapa, acércate y toca un punto para conocer a esa persona.`,
  `The earliest with a recorded date was born in ${S.minby}. Each dot is an ancestor alive that year; each line joins a parent's birthplace to their child's. Drag the map, zoom in and tap a dot to meet that person.`);
 const maxk=P.filter(p=>p.g>=3).sort((a,b)=>b.k-a.k)[0];
 const F=[[fmt(N),tr('ancestros identificados','ancestors identified')],[S.maxg,tr('generaciones','generations')],[fmt(NOW-S.minby),tr(`años de historia, desde ${S.minby}`,`years of history, since ${S.minby}`)],[paisCuenta.size,tr('países de nacimiento','birth countries')]];
 if(nMigr)F.push([fmt(nMigr),tr('nacieron en un país y tuvieron hijos en otro','were born in one country and had children in another')]);
 if(maxk&&maxk.k>1)F.push([fmt(maxk.k),tr(`caminos te llevan a ${nm(maxk)}`,`paths lead you to ${nm(maxk)}`)]);
 $('#figs').innerHTML=F.slice(0,6).map(([a,b])=>`<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join('');
 for(const id of['destacados','notas'])if(!(id==='destacados'?M.destacados.length:P.some(p=>(p.nt&&p.nt.length>140)||(p.x||[]).some(x=>x.t==='casta'))))$$(`a[href="#${id}"]`).forEach(a=>a.remove());
}

// ------------------------------------------------------------------ mapa (canvas, arrastre y zoom)
const stage=$('#stage'),cv=$('#map'),ctx=cv.getContext('2d');
const proj=d3.geoMercator().scale(1000/(2*Math.PI)).translate([500,500]);
const gp=d3.geoPath(proj);
const TP=D.mapa.paises,TE=D.mapa.estados;
const featP=topojson.feature(TP,TP.objects.paises).features.filter(f=>f.properties.id!=='AQ');
const LAND=new Path2D(gp({type:'FeatureCollection',features:featP}));
const HOME=new Path2D(gp({type:'FeatureCollection',features:featP.filter(f=>f.properties.id===M.hogar)})||'');
const BORD=new Path2D(gp(topojson.mesh(TP,TP.objects.paises,(a,b)=>a!==b))||'');
const EST=TE.objects.estados.geometries.length?new Path2D(gp(topojson.mesh(TE,TE.objects.estados,(a,b)=>a!==b&&a.properties.id.slice(0,2)===b.properties.id.slice(0,2)))||''):null;
const DOTS=[];
for(const p of P){if(p.bla==null||!p.by)continue;p._xy=proj([p.blo,p.bla]);p._v=p.bpr==='pais'||p.bpr==='estado';
 p._tr=(p.pts||[]).filter(t=>t.y&&t.la!=null&&t.pr==='lugar'&&t.y>p.by).map(t=>({y:t.y,xy:proj([t.lo,t.la])}));DOTS.push(p)}
const ARCS=[];
for(const p of DOTS){if(p._v||p.binf)continue;
 for(const pid of[p.f,p.m]){const q=pid&&byId.get(pid);if(!q||!q._xy||q._v||q.binf)continue;
  const a=q._xy,b=p._xy,dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy);if(L<.03)continue;
  const far=L>40;ARCS.push({p,q,a,b,c:[(a[0]+b[0])/2-dy*.22,(a[1]+b[1])/2+dx*.22],far,tv:far?10:4})}}
ARCS.sort((x,y)=>x.p.by-y.p.by);
const LAB=M.etiquetas.map(([n,la,lo,c])=>{const xy=proj([lo,la]);const y0=d3.min(DOTS.filter(p=>Math.abs(p.bla-la)<.04&&Math.abs(p.blo-lo)<.04),p=>p.by)||0;return{n,c,la,lo,xy,y0,f:c>=40?14:c>=10?13:12}});

let W=1,H=1,DPR=1,Tz=d3.zoomIdentity,year=Y0,playing=false,follow=!reduce,speed=1,HIT=[],LBOX=[],rastro=false;
const sel=d3.select(cv);
const zoomB=d3.zoom().scaleExtent([.5,900]).on('zoom',e=>{Tz=e.transform;if(e.sourceEvent&&follow)setFollow(false);req()});
let active=false;
zoomB.filter(e=>{if(e.type==='wheel'){if(active||e.ctrlKey||e.metaKey)return true;hint(tr('Haz clic en el mapa o usa Ctrl + rueda para acercar','Click the map or use Ctrl + scroll to zoom'));return false}
 if(e.type==='touchstart'){if(e.touches.length<2){hint(tr('Usa dos dedos para mover y acercar el mapa','Use two fingers to move and zoom the map'));return false}return true}
 return!e.button});
sel.call(zoomB);cv.style.touchAction='pan-y';
cv.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'){active=true;cv.classList.add('drag')}});
addEventListener('pointerup',()=>cv.classList.remove('drag'));
stage.addEventListener('pointerleave',()=>{active=false;hideTip()});
let hintT=0;function hint(t){const h=$('#hint');h.textContent=t;h.classList.add('on');clearTimeout(hintT);hintT=setTimeout(()=>h.classList.remove('on'),1800)}

function fit(b,pad=.08){const p0=proj([b[0],b[3]]),p1=proj([b[2],b[1]]);const w=Math.max(1e-3,p1[0]-p0[0]),h=Math.max(1e-3,p1[1]-p0[1]);
 const k=Math.min(W/w,H/h)*(1-2*pad);return d3.zoomIdentity.translate(W/2-k*(p0[0]+w/2),H/2-k*(p0[1]+h/2)).scale(k)}
function fitPts(ps){const xs=ps.filter(p=>p._xy);if(!xs.length)return null;const lo=d3.extent(xs,p=>p.blo),la=d3.extent(xs,p=>p.bla);const cx=(lo[0]+lo[1])/2,cy=(la[0]+la[1])/2,w=Math.max(4,lo[1]-lo[0]),h=Math.max(3,la[1]-la[0]);return[cx-w/2,cy-h/2,cx+w/2,cy+h/2]}
function go(t,ms=900){sel.interrupt();if(reduce||!ms)sel.call(zoomB.transform,t);else sel.transition().duration(ms).ease(d3.easeCubicInOut).call(zoomB.transform,t)}
function resize(){const r=stage.getBoundingClientRect();const ow=W,oh=H;W=Math.max(1,r.width);H=Math.max(1,r.height);DPR=Math.min(2,devicePixelRatio||1);cv.width=Math.round(W*DPR);cv.height=Math.round(H*DPR);
 zoomB.extent([[0,0],[W,H]]).scaleExtent([W/1400,900]).translateExtent([[-300,40],[1300,960]]);
 if(ow>1){sel.call(zoomB.translateBy,(W-ow)/2/Tz.k,(H-oh)/2/Tz.k)}draw()}

// vistas
const VIEWS=[...M.vistas.map(v=>({id:v.id,n:v.n||tr('Todo el árbol','Whole tree'),b:v.b})),{id:'mundo',n:tr('Mundo','World'),b:[-165,-50,175,72]}];
let view=VIEWS.find(v=>v.id==='todo')?'todo':VIEWS[0].id;
function setView(id,ms){view=id;setFollow(false);$$('#vistas .pill').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===id));go(fit(VIEWS.find(v=>v.id===id).b),ms)}
function setFollow(on){follow=on;$('#seguir').checked=on;if(on)$$('#vistas .pill').forEach(b=>b.setAttribute('aria-pressed','false'))}

// cámara que sigue la historia: cuadros cada 10 años, suavizados
const KF=[];
(function(){const raw=[];for(let y=Y0;y<=END+10;y+=10){const pts=DOTS.filter(p=>!p._v&&p.by<=y&&y<=(p.de||p.by+62)+4).map(p=>p._xy);
  if(pts.length<3){raw.push(null);continue}const xs=pts.map(p=>p[0]).sort(d3.ascending),ys=pts.map(p=>p[1]).sort(d3.ascending);
  const q=(a,f)=>a[Math.min(a.length-1,Math.max(0,Math.round(f*(a.length-1))))];let x0=q(xs,.06),x1=q(xs,.94),y0=q(ys,.06),y1=q(ys,.94);
  const w=Math.max(46,(x1-x0)*1.35),h=Math.max(30,(y1-y0)*1.35),cx=(x0+x1)/2,cy=(y0+y1)/2;raw.push([cx,cy,w,h])}
 for(let i=1;i<raw.length;i++)if(!raw[i])raw[i]=raw[i-1];for(let i=raw.length-2;i>=0;i--)if(!raw[i])raw[i]=raw[i+1];
 for(let i=0;i<raw.length;i++){const win=raw.slice(Math.max(0,i-2),i+3).filter(Boolean);if(!win.length){KF.push([500,450,300,200]);continue}const m=[0,1,2,3].map(j=>d3.mean(win,r=>r[j]));m[2]=Math.max(m[2],raw[i][2]+2*Math.abs(m[0]-raw[i][0]));m[3]=Math.max(m[3],raw[i][3]+2*Math.abs(m[1]-raw[i][1]));KF.push(m)}})();
function camT(y){const f=Math.max(0,Math.min(KF.length-1,(y-Y0)/10)),i=Math.floor(f),t=f-i,a=KF[i],b=KF[Math.min(KF.length-1,i+1)];
 const c=a.map((v,j)=>v+(b[j]-v)*t);const k=Math.min(W/c[2],H/c[3])*.92;return d3.zoomIdentity.translate(W/2-k*c[0],H/2-k*c[1]).scale(k)}

// sprites de brillo por color
const SPR=new Map();
function sprite(c){if(SPR.has(c))return SPR.get(c);const s=document.createElement('canvas'),R=32;s.width=s.height=R*2;const g=s.getContext('2d'),gr=g.createRadialGradient(R,R,0,R,R,R);
 gr.addColorStop(0,c);gr.addColorStop(.25,c+'aa');gr.addColorStop(1,c+'00');g.fillStyle=gr;g.fillRect(0,0,R*2,R*2);SPR.set(c,s);return s}
const bez=(a,c,b,t)=>{const u=1-t;return[u*u*a[0]+2*u*t*c[0]+t*t*b[0],u*u*a[1]+2*u*t*c[1]+t*t*b[1]]};
function posAt(p,y){let xy=p._xy;for(const t of p._tr){if(t.y<=y)xy=t.xy;else break}return xy}
const FONT=f=>`600 ${f}px "Hanken Grotesk",system-ui,sans-serif`,WID=new Map();

let pend=false;const req=()=>{if(!pend){pend=true;requestAnimationFrame(()=>{pend=false;draw()})}};
function draw(){
 const k=Tz.k;ctx.setTransform(DPR,0,0,DPR,0,0);ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over';ctx.fillStyle='#070d18';ctx.fillRect(0,0,W,H);
 ctx.setTransform(DPR*k,0,0,DPR*k,DPR*Tz.x,DPR*Tz.y);
 ctx.fillStyle='#15233a';ctx.fill(LAND);ctx.fillStyle='#1b2c47';ctx.fill(HOME);
 if(EST){ctx.lineWidth=.6/k;ctx.strokeStyle=k>8?'#2a3f60':'rgba(42,63,96,.55)';ctx.stroke(EST)}
 ctx.lineWidth=.9/k;ctx.strokeStyle='#30476b';ctx.stroke(BORD);
 // líneas padre → hijo
 const heads=[];ctx.lineCap='round';
 for(const A of ARCS){if(year<A.p.by-10)break;const st=A.p.by-A.tv;if(year<st)continue;
  const pr=Math.min(1,(year-st)/A.tv),on=isOn(A.p)&&isOn(A.q),fo=focus&&focus.has(A.p.id)&&focus.has(A.q.id);
  // la línea dura lo que vive el hijo y luego se desvanece (salvo con «conservar el rastro»)
  const fin=A.p.de||A.p.by+62;if(!fo&&!rastro&&year>fin+8)continue;
  let al=pr<1?.95:year<=fin?Math.max(.4,.85*Math.exp(-(year-A.p.by)/60)):rastro?(A.far?.16:.07):.4*(1-(year-fin)/8);if(!on)al*=.08;if(fo)al=.95;
  ctx.globalAlpha=al;ctx.strokeStyle=colorOf(A.p);ctx.lineWidth=(A.far?1.7:1.15)/k;ctx.beginPath();ctx.moveTo(A.a[0],A.a[1]);
  if(pr>=1)ctx.quadraticCurveTo(A.c[0],A.c[1],A.b[0],A.b[1]);
  else{const cp=[A.a[0]+pr*(A.c[0]-A.a[0]),A.a[1]+pr*(A.c[1]-A.a[1])],e=bez(A.a,A.c,A.b,pr);ctx.quadraticCurveTo(cp[0],cp[1],e[0],e[1]);if(on)heads.push([e,colorOf(A.p)])}
  ctx.stroke()}
 // puntos (tamaño fijo en pantalla)
 ctx.setTransform(DPR,0,0,DPR,0,0);ctx.globalAlpha=1;HIT=[];const dim=[],ring=[],core=[];
 ctx.globalCompositeOperation='lighter';
 for(const[e,c]of heads){const x=Tz.x+k*e[0],y=Tz.y+k*e[1];ctx.drawImage(sprite(c),x-14,y-14,28,28)}
 for(const p of DOTS){const fo=focus&&focus.has(p.id);const alive=p.by<=year&&year<=(p.de||p.by+62);if(!alive&&!fo)continue;
  const xy=posAt(p,year),x=Tz.x+k*xy[0],y=Tz.y+k*xy[1];if(x<-20||y<-20||x>W+20||y>H+20)continue;
  HIT.push({p,x,y});const on=isOn(p);
  if(!on){dim.push([x,y]);continue}if(p._v||!alive){ring.push([x,y,colorOf(p)]);continue}
  const young=year-p.by,s=young<3?30-young*4:14;ctx.drawImage(sprite(colorOf(p)),x-s/2,y-s/2,s,s);core.push([x,y,colorOf(p)])}
 ctx.globalCompositeOperation='source-over';
 ctx.fillStyle='rgba(169,180,195,.22)';for(const[x,y]of dim){ctx.fillRect(x-1,y-1,2,2)}
 for(const[x,y,c]of core){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,2.3,0,7);ctx.fill()}
 ctx.lineWidth=1.4;for(const[x,y,c]of ring){ctx.strokeStyle=c;ctx.beginPath();ctx.arc(x,y,4,0,7);ctx.stroke()}
 // nombres de lugares que no se encimen
 LBOX=[];const occ=[];let n=0;ctx.textBaseline='middle';ctx.lineJoin='round';
 for(const L of LAB){if(n>=60)break;if(L.y0>year)continue;const x=Tz.x+k*L.xy[0],y=Tz.y+k*L.xy[1];if(x<0||y<10||x>W-10||y>H-10)continue;
  const key=L.n+L.f;if(!WID.has(key)){ctx.font=FONT(L.f);WID.set(key,ctx.measureText(L.n).width)}const w=WID.get(key);
  const bx=[x+6,y-L.f/2-2,w+4,L.f+4];if(bx[0]+bx[2]>W-60&&bx[1]<130)continue;
  if(occ.some(o=>bx[0]<o[0]+o[2]&&bx[0]+bx[2]>o[0]&&bx[1]<o[1]+o[3]&&bx[1]+bx[3]>o[1]))continue;
  occ.push(bx);LBOX.push({L,bx});n++;ctx.font=FONT(L.f);ctx.lineWidth=3.5;ctx.strokeStyle='rgba(7,13,24,.92)';ctx.strokeText(L.n,x+8,y);ctx.fillStyle='rgba(242,237,228,.92)';ctx.fillText(L.n,x+8,y)}
 // año y suceso
 const yi=Math.floor(year);if($('#yr').textContent!==String(yi)){$('#yr').textContent=yi;const ev=M.sucesos.filter(e=>e[0]<=yi&&yi-e[0]<25).pop();$('#evcap').innerHTML=ev?`<b>${ev[0]}</b> · ${esc(ev[1])}`:''}
 if(cursor)cursor.attr('transform',`translate(${xs(year)},0)`);
}

// interacción con puntos y lugares
function hitAt(x,y){let best=null,bd=144;for(const h of HIT){const d=(h.x-x)**2+(h.y-y)**2;if(d<bd){bd=d;best=h}}return best}
function labAt(x,y){return LBOX.find(({bx})=>x>=bx[0]-2&&x<=bx[0]+bx[2]+2&&y>=bx[1]&&y<=bx[1]+bx[3])}
cv.addEventListener('pointermove',e=>{if(e.buttons)return;const r=cv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,h=hitAt(x,y),l=!h&&labAt(x,y);
 cv.classList.toggle('sobre',!!(h||l));
 if(h){const near=HIT.filter(o=>Math.abs(o.x-h.x)<5&&Math.abs(o.y-h.y)<5);
  if(near.length>1)showTip(e.clientX,e.clientY,`<b>${esc(h.p.bp||'')}</b>${tr(`${near.length} ancestros aquí en ${Math.floor(year)}`,`${near.length} ancestors here in ${Math.floor(year)}`)}<br>${near.slice(0,4).map(o=>esc(nm(o.p))).join('<br>')}${near.length>4?'<br>…':''}`);
  else showTip(e.clientX,e.clientY,`<b>${esc(cap(nm(h.p)))}</b>${esc(life(h.p))} · ${esc(rel(h.p.g,h.p.s))}<br>${esc(h.p.bp||'')}`)}
 else if(l)showTip(e.clientX,e.clientY,`<b>${esc(l.L.n)}</b>${tr(`${l.L.c} nacimientos · toca para ver quiénes`,`${l.L.c} births · tap to see who`)}`);else hideTip()});
cv.addEventListener('click',e=>{const r=cv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,h=hitAt(x,y);
 if(h){const near=HIT.filter(o=>Math.abs(o.x-h.x)<5&&Math.abs(o.y-h.y)<5);if(near.length>1)openPlace(h.p.bla,h.p.blo,h.p.bp);else openP(h.p.id);return}
 const l=labAt(x,y);if(l)openPlace(l.L.la,l.L.lo,l.L.n)});

// ------------------------------------------------------------------ franja de vivos (línea de tiempo)
let xs,cursor;
function buildAlive(){
 const el=$('#alive'),Wd=Math.round(el.getBoundingClientRect().width)||800,Hd=96,pad=8;const s=d3.select(el).attr('viewBox',`0 0 ${Wd} ${Hd}`);s.selectAll('*').remove();
 xs=d3.scaleLinear([Y0,END],[pad,Wd-pad]).clamp(true);
 const keys=colorMode==='br'?BRORD:RGORD.filter(k=>k!=='nf');const kf=p=>colorMode==='br'?p.br:p.rg;
 const step=Math.max(1,Math.round((END-Y0)/360)),rows=[];
 for(let y=Y0;y<=END;y+=step){const r={y};for(const k of keys)r[k]=0;rows.push(r)}
 for(const p of P){if(!p.by)continue;const k=kf(p);if(!(k in rows[0]))continue;const a=Math.max(0,Math.ceil((p.by-Y0)/step)),b=Math.min(rows.length-1,Math.floor(((p.de||p.by+62)-Y0)/step));for(let i=a;i<=b;i++)rows[i][k]++}
 const st=d3.stack().keys(keys)(rows),ymax=d3.max(rows,r=>d3.sum(keys,k=>r[k]))||1,ys=d3.scaleLinear([0,ymax],[Hd-24,4]);
 s.append('g').selectAll('path').data(st).join('path').attr('fill',d=>colorMode==='br'?brc(+d.key):rgc(d.key)).attr('opacity',.92).attr('d',d3.area().x(d=>xs(d.data.y)).y0(d=>ys(d[0])).y1(d=>ys(d[1])).curve(d3.curveBasis));
 s.append('line').attr('x1',pad).attr('x2',Wd-pad).attr('y1',Hd-24).attr('y2',Hd-24).attr('stroke','#2a3d5c');
 const span=END-Y0,stp=span/(Wd/70)>100?200:span/(Wd/70)>50?100:50;
 for(const t of d3.range(Math.ceil(Y0/stp)*stp,END+1,stp))s.append('text').attr('x',xs(t)).attr('y',Hd-8).attr('text-anchor','middle').text(t);
 s.append('g').selectAll('path').data(M.sucesos.filter(e=>e[0]>=Y0)).join('path').attr('d',e=>`M${xs(e[0])},${Hd-30}l4,6l-4,6l-4,-6z`).attr('fill','#ff7a8a').append('title').text(e=>`${e[0]} · ${e[1]}`);
 cursor=s.append('g');cursor.append('line').attr('y1',0).attr('y2',Hd-20).attr('stroke','#ff7a8a').attr('stroke-width',2);
 const scrub=e=>{const r=el.getBoundingClientRect();year=xs.invert((e.clientX-r.left)*Wd/r.width);stop();if(follow)sel.call(zoomB.transform,camT(year));req()};
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);scrub(e);el.onpointermove=scrub};el.onpointerup=()=>{el.onpointermove=null};
 req()}

// ------------------------------------------------------------------ reproducción
let last=0,raf=0;
const rate=y=>(y<1450?40:y<1560?22:12)*speed;
function tick(t){if(!playing)return;const dt=last?Math.min(.1,(t-last)/1000):0;last=t;year=Math.min(END,year+dt*rate(year));if(follow)sel.call(zoomB.transform,camT(year));if(year>=END)stop();draw();if(grab)grab.cuadro();if(playing)raf=requestAnimationFrame(tick)}
function play(from){if(from!=null)year=from;else if(year>=END-1)year=Y0;playing=true;last=0;$('#play').textContent='❚❚';$('#play').setAttribute('aria-label',tr('Pausar','Pause'));sel.interrupt();raf=requestAnimationFrame(tick)}
function stop(){if(grab)grab.fin();playing=false;cancelAnimationFrame(raf);$('#play').textContent='▶';$('#play').setAttribute('aria-label',tr('Reproducir','Play'))}
$('#play').onclick=()=>playing?stop():play();

// ------------------------------------------------------------------ guardar video
// Graba la animación completa (cámara siguiendo la historia) en un lienzo 16:9 (o 9:16 en el teléfono) con el año,
// el suceso y el nombre de la familia encima. MP4 donde el navegador lo sabe grabar (Chrome/Edge recientes, Safari),
// WebM en los demás. Todo ocurre en el navegador: el video no se sube a ningún lado.
let grab=null;
function formatoVideo(){for(const t of['video/mp4;codecs=avc1.42E01E','video/mp4','video/webm;codecs=vp9','video/webm'])if(MediaRecorder.isTypeSupported(t))return t;return ''}
function notaVideo(html){const n=$('#video-nota');n.innerHTML=html;n.hidden=!html}
$('#video').onclick=()=>{
 if(grab){grab.cancelar();return}
 if(!window.MediaRecorder||!HTMLCanvasElement.prototype.captureStream)return notaVideo(tr('Este navegador no sabe grabar video. Prueba con Chrome, Edge, Firefox o Safari actualizados.','This browser cannot record video. Try an up-to-date Chrome, Edge, Firefox or Safari.'));
 const tipo=formatoVideo(),vertical=W/H<.9,VW=vertical?720:1280,VH=vertical?1280:720;
 const rc=document.createElement('canvas');rc.width=VW;rc.height=VH;const g=rc.getContext('2d');
 const rec=new MediaRecorder(rc.captureStream(30),{mimeType:tipo||undefined,videoBitsPerSecond:6e6}),trozos=[];
 rec.ondataavailable=e=>{if(e.data.size)trozos.push(e.data)};
 const antes={speed,follow,rastro};let cancelado=false,cola=0;
 const titulo=M.familia?tr(`Familia ${M.familia}`,`The ${M.familia} family`):tr('Atlas familiar','Family atlas');
 function cuadro(){
  g.fillStyle='#070d18';g.fillRect(0,0,VW,VH);
  const s=Math.min(VW/cv.width,VH/cv.height),w=cv.width*s,h=cv.height*s;g.drawImage(cv,(VW-w)/2,(VH-h)/2,w,h);
  const m=vertical?40:48,grande=vertical?120:104;
  const fundido=(y0,y1,a0,a1)=>{const gr=g.createLinearGradient(0,y0,0,y1);gr.addColorStop(0,`rgba(7,13,24,${a0})`);gr.addColorStop(1,`rgba(7,13,24,${a1})`);g.fillStyle=gr;g.fillRect(0,Math.min(y0,y1),VW,Math.abs(y1-y0))};
  fundido(0,m+grande+80,.8,0);
  g.fillStyle='#f2ede4';g.font=`300 ${grande}px Fraunces, Georgia, serif`;g.textBaseline='top';g.fillText(String(Math.floor(year)),m,m-8);
  const ev=M.sucesos.filter(e=>e[0]<=year&&year-e[0]<25).pop();
  g.font='500 22px "Hanken Grotesk", system-ui, sans-serif';g.fillStyle='#a9b4c3';
  if(ev){let t=ev[1];while(g.measureText(t).width>VW-2*m&&t.length>8)t=t.slice(0,-2);g.fillText(t===ev[1]?t:t+'…',m,m+grande+8)}
  fundido(VH-120,VH,0,.85);
  g.fillStyle='#f2ede4';g.font='400 30px Fraunces, Georgia, serif';g.textBaseline='middle';g.fillText(titulo,m,VH-37);
  g.font='500 18px "Hanken Grotesk", system-ui, sans-serif';g.fillStyle='#728099';g.textAlign='right';g.fillText('Family Tree Map',VW-m,VH-37);g.textAlign='left';
  $('#video').textContent=tr(`Grabando… ${Math.round(100*(year-Y0)/(END-Y0))} % · detener`,`Recording… ${Math.round(100*(year-Y0)/(END-Y0))}% · stop`);
 }
 function terminar(){
  clearInterval(cola);speed=antes.speed;rastro=antes.rastro;setFollow(antes.follow);grab=null;
  $('#video').textContent=tr('Guardar video','Save video');
  rec.onstop=()=>{
   if(cancelado)return notaVideo('');
   const tipoReal=(rec.mimeType||tipo||'video/webm').split(';')[0],ext=tipoReal.includes('mp4')?'mp4':'webm';
   const url=URL.createObjectURL(new Blob(trozos,{type:tipoReal}));
   const a=document.createElement('a');a.href=url;a.download=`atlas-${(M.familia||'familia').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-')}.${ext}`;document.body.append(a);a.click();a.remove();
   notaVideo(tr(`Listo: se descargó <a href="${url}" download="${a.download}">${a.download}</a>.`,`Done: <a href="${url}" download="${a.download}">${a.download}</a> was downloaded.`)+(ext==='webm'?' '+tr('Está en formato WebM: si WhatsApp no lo acepta, grábalo desde Chrome, Edge o Safari actualizados, que guardan MP4.','It is in WebM format: if WhatsApp refuses it, record it from an up-to-date Chrome, Edge or Safari, which save MP4.'):''));
  };
  rec.stop();
 }
 grab={cuadro,
  fin(){if(!grab||cola)return;let n=0;cola=setInterval(()=>{cuadro();if(++n>=60)terminar()},33)}, // dos segundos quietos al final
  cancelar(){cancelado=true;grab.fin=()=>{};stop();terminar()}};
 notaVideo(tr('Grabando la animación completa (unos 30 segundos). Deja esta pestaña a la vista hasta que termine.','Recording the whole animation (about 30 seconds). Keep this tab visible until it finishes.'));
 speed=1.5;rastro=false;setFollow(true);year=Y0;sel.call(zoomB.transform,camT(Y0));draw();
 rec.start(1000);cuadro();play(Y0);
};
$('#seguir').onchange=e=>{setFollow(e.target.checked);if(follow)go(camT(year),600)};
$('#rastro').onchange=e=>{rastro=e.target.checked;req()};
for(const v of[1,2,4])$('#v'+v).onclick=()=>{speed=v;[1,2,4].forEach(x=>$('#v'+x).setAttribute('aria-pressed',x===v))};
$('#z-in').onclick=()=>{setFollow(false);sel.transition().duration(reduce?0:300).call(zoomB.scaleBy,1.7)};
$('#z-out').onclick=()=>{setFollow(false);sel.transition().duration(reduce?0:300).call(zoomB.scaleBy,1/1.7)};
function setColor(m){colorMode=m;$('#c-br').setAttribute('aria-pressed',m==='br');$('#c-rg').setAttribute('aria-pressed',m==='rg');buildLegend();buildAlive()}
$('#c-br').onclick=()=>setColor('br');$('#c-rg').onclick=()=>setColor('rg');
function buildLegend(){
 const items=colorMode==='br'?BRORD.map(k=>[k,BR[k].c,`${BR[k].n}${BR[k].d?' · '+BR[k].d:''}`,brOn.has(k)]):RGORD.filter(k=>k!=='nf').map(k=>[k,RG[k].c,RG[k].n,rgOn.has(k)]);
 $('#legend').innerHTML=items.map(([k,c,t,on])=>`<button data-k="${esc(k)}" aria-pressed="${on}"><span class="dot" style="background:${c}"></span>${esc(t)}</button>`).join('')+(focus?`<button class="clear" id="clearfocus" aria-pressed="true">${tr('Ver todo el árbol','Show the whole tree')}</button>`:'');
 $$('#legend [data-k]').forEach(b=>b.onclick=()=>{const set=colorMode==='br'?brOn:rgOn,k=colorMode==='br'?+b.dataset.k:b.dataset.k;set.has(k)?set.delete(k):set.add(k);if(!set.size)(colorMode==='br'?BRORD:RGORD).forEach(x=>set.add(x));buildLegend();req()});
 if(focus)$('#clearfocus').onclick=()=>{focus=null;buildLegend();req()}}
const toMap=()=>$('#stage').scrollIntoView({behavior:reduce?'auto':'smooth',block:'center'});
function lineToYou(id){const s=new Set(),st=[id];while(st.length){const x=st.pop();if(s.has(x))continue;s.add(x);for(const c of kids.get(x)||[])st.push(c)}
 const up=(x,d)=>{const p=byId.get(x);if(!p||d>2)return;s.add(x);up(p.f,d+1);up(p.m,d+1)};up(id,0);return s}
function focusOn(set,y){focus=set;stop();setFollow(false);year=y??END;buildLegend();const b=fitPts([...set].map(i=>byId.get(i)).filter(Boolean));if(b)go(fit(b,.12));toMap();req()}
const showOnMap=id=>{closeP();focusOn(lineToYou(id),END)};

// ------------------------------------------------------------------ ficha de persona y de lugar
const castaKey=v=>{const t=norm(v);if(!D.castas)return null;if(t.includes('lobo'))return'lobo';if(t.includes('mulat'))return t.includes('libre')?'mulatolibre':'mulato';if(t.includes('mestiz'))return'mestizo';if(t.includes('castiz'))return'castizo';if(t.includes('coyot'))return'coyote';if(t.includes('albin'))return'albino';if(t.includes('morisc'))return'morisco';if(t.includes('negr'))return'negro';if(t.includes('indi')||t.includes('native'))return'indio';if(t.startsWith('espan')||t.startsWith('spani'))return'espanol';return null};
const castaTag=v=>{const k=castaKey(v);return k&&D.castas[k]?`<span class="tag" data-casta="${k}" tabindex="0">${esc(v)}</span>`:`<span class="tag">${esc(v)}</span>`};
const castaHTML=k=>`<b>${esc(D.castas[k][0])}</b>${esc(D.castas[k][1])}<br><span style="color:var(--dim)">${esc(D.castas._aviso||'')}</span>`;
const FACT={casta:tr('Casta','Casta'),calidad:tr('Calidad','Calidad'),origen:tr('Origen','Origin'),oficio:tr('Oficio','Occupation'),milicia:tr('Milicia','Military'),inmigracion:tr('Inmigración','Immigration'),emigracion:tr('Emigración','Emigration'),naturalizacion:tr('Naturalización','Naturalization'),titulo:tr('Título','Title'),religion:tr('Religión','Religion'),estudios:tr('Estudios','Education')};
const TAG={BIRT:tr('Nacimiento','Birth'),CHR:tr('Bautizo','Christening'),BAPM:tr('Bautizo','Baptism'),DEAT:tr('Defunción','Death'),BURI:tr('Sepultura','Burial'),CREM:tr('Cremación','Cremation'),RESI:tr('Residencia','Residence'),IMMI:tr('Inmigración','Immigration'),EMIG:tr('Emigración','Emigration'),NATU:tr('Naturalización','Naturalization'),OCCU:tr('Oficio','Occupation'),CAST:'Casta',NATI:tr('Calidad','Calidad'),_MILT:tr('Milicia','Military'),MARR:tr('Matrimonio','Marriage'),CENS:tr('Censo','Census'),EVEN:tr('Registro','Record'),EDUC:tr('Estudios','Education'),RELI:tr('Religión','Religion'),TITL:tr('Título','Title'),PROB:tr('Testamentaría','Probate'),WILL:tr('Testamento','Will')};
function openP(id){const p=byId.get(id);if(!p)return;hideTip();
 const par=[p.f,p.m].map(x=>byId.get(x)).filter(Boolean),ch=(kids.get(id)||[]).map(x=>byId.get(x)).filter(Boolean),b=BR[p.br];
 const evs=(p.pts||[]).map(t=>`<div class="ev"><span>${t.y?esc(t.y):'—'}</span><span>${esc(t.l||TAG[t.t]||t.t)}${t.v?': '+esc(t.v):''}<br><span class="small">${esc(t.sp||t.pl||'')}${t.fx?' · '+tr('ubicación corregida','location corrected'):''}</span></span></div>`).join('');
 const fx=(p.x||[]).map(x=>(x.t==='casta'||x.t==='calidad'||(x.t==='origen'&&castaKey(x.v)))?`<span class="tag">${esc(FACT[x.t])}</span>${castaTag(x.v)}`:`<span class="tag">${esc(FACT[x.t]||x.t)}</span>${esc(x.v)}${x.y?' · '+esc(x.y):''}${x.p?' · '+esc(x.p):''}`).join('<br>');
 const ch_=p.g>=2?chainOf(p):null;
 $('#fbody').innerHTML=`<p class="chip"><span class="dot" style="background:${brc(p.br)}"></span>${esc(b?tr('Rama ','Branch ')+b.n:tr('Línea directa','Direct line'))} · ${esc(rel(p.g,p.s))} · ${tr('generación','generation')} ${p.g}</p>
 <h2>${esc(cap(nm(p)))}</h2><p class="lede">${esc(life(p))}</p>
 <p>${p.bp?tr('Nace en ','Born in ')+esc(p.bp):tr('Lugar de nacimiento desconocido','Birthplace unknown')}${p.binf?` <span class="small">(${tr('en el mapa','on the map')}: ${p.binf==='hijo'?tr('lugar de nacimiento de su hijo','child\'s birthplace'):tr('primer lugar conocido','first known place')})</span>`:''}${p.dp?'<br>'+tr('Muere en ','Dies in ')+esc(p.dp):''}</p>
 ${p.k>1?`<p class="callout">${tr(`Aparece <b>${fmt(p.k)} veces</b> en tu árbol, entre las generaciones ${p.g} y ${p.gx}: desciendes de esta persona por ${fmt(p.k)} caminos.`,`Appears <b>${fmt(p.k)} times</b> in your tree, between generations ${p.g} and ${p.gx}: you descend from this person by ${fmt(p.k)} paths.`)}</p>`:''}
 ${p.viv&&!p.n?`<p class="small">${tr('Persona viva: su nombre y sus datos no se incluyen en esta página.','Living person: their name and details are not included in this page.')}</p>`:`<p class="small">${fmt(p.src)} ${tr('fuentes','sources')}${p.nh?` · ${fmt(p.nh)} ${tr('hijos registrados','recorded children')}`:''}${p.aka?` · ${tr('también','also')}: ${esc(p.aka.join(', '))}`:''}</p>`}
 ${fx?`<p>${fx}</p>`:''}
 ${evs?`<h3 class="mt">${tr('Eventos con lugar','Events with a place')}</h3>${evs}`:''}
 ${p.nt?`<h3 class="mt">${tr('Nota','Note')}</h3><blockquote>${esc(p.nt)}</blockquote>`:''}
 ${par.length?`<p><b>${tr('Padres','Parents')}:</b> ${par.map(pbtn).join(' · ')}</p>`:p.id===M.raiz?'':`<p class="small">${tr('Sin padres registrados en el árbol.','No parents recorded in the tree.')}</p>`}
 ${ch.length?`<p><b>${tr('Hijo en tu línea','Child in your line')}:</b> ${ch.map(pbtn).join(' · ')}</p>`:''}
 ${ch_?weakTxt(ch_)+chainList(ch_):''}
 <p style="display:flex;gap:18px;flex-wrap:wrap">${p._xy?`<button class="linkish" data-map="${esc(p.id)}">${tr('Ver su línea en el mapa','Show their line on the map')}</button>`:''} ${fsLink(p)}</p>`;
 $('#ficha').hidden=false;$('#ficha').scrollTop=0;$('#cerrar').focus()}
function openPlace(la,lo,name){hideTip();const ps=DOTS.filter(p=>Math.abs(p.bla-la)<.04&&Math.abs(p.blo-lo)<.04).sort((a,b)=>a.by-b.by);
 $('#fbody').innerHTML=`<p class="chip">${tr('Lugar','Place')}</p><h2>${esc(name||'')}</h2><p class="lede">${tr(`${ps.length} ${plural(ps.length,'ancestro nació','ancestros nacieron')} aquí`,`${ps.length} ${plural(ps.length,'ancestor was','ancestors were')} born here`)}${ps.length?`, ${ps[0].by}–${ps[ps.length-1].by}`:''}</p>
 <ul class="list">${ps.map(p=>`<li>${pbtn(p)} <span class="t">${esc(life(p))} · ${esc(rel(p.g,p.s))}</span></li>`).join('')}</ul>
 ${ps.length?`<button class="linkish" id="placefocus">${tr('Resaltar sus líneas en el mapa','Highlight their lines on the map')}</button>`:''}`;
 $('#ficha').hidden=false;$('#cerrar').focus();const b=$('#placefocus');if(b)b.onclick=()=>{closeP();const s=new Set();for(const p of ps)for(const x of lineToYou(p.id))s.add(x);focusOn(s,END)}}
const closeP=()=>{$('#ficha').hidden=true};
$('#cerrar').onclick=closeP;addEventListener('keydown',e=>{if(e.key==='Escape')closeP()});
document.addEventListener('click',e=>{const b=e.target.closest('[data-p]');if(b){openP(b.dataset.p);return}const m=e.target.closest('[data-map]');if(m){showOnMap(m.dataset.map);return}
 const c=e.target.closest('[data-casta]');if(c){const r=c.getBoundingClientRect();showTip(r.left,r.bottom,castaHTML(c.dataset.casta))}});
document.addEventListener('pointerover',e=>{const t=e.target.closest&&e.target.closest('[data-casta]');if(t)showTip(e.clientX,e.clientY,castaHTML(t.dataset.casta))});
document.addEventListener('pointerout',e=>{if(e.target.closest&&e.target.closest('[data-casta]'))hideTip()});
document.addEventListener('focusin',e=>{const t=e.target.closest('[data-casta]');if(t){const r=t.getBoundingClientRect();showTip(r.left,r.bottom,castaHTML(t.dataset.casta))}});

// buscador
const IDX=P.filter(p=>p.n).map(p=>({p,t:norm([p.n,...(p.aka||[])].join(' '))}));
let qsel=-1;
function search(){const q=norm($('#q').value.trim()),ul=$('#qres');if(q.length<2){ul.hidden=true;return}const ws=q.split(/\s+/);
 const r=IDX.filter(o=>ws.every(w=>o.t.includes(w))).sort((a,b)=>a.p.g-b.p.g).slice(0,9);qsel=-1;
 ul.innerHTML=r.length?r.map((o,i)=>`<li role="option" data-i="${esc(o.p.id)}" aria-selected="false">${esc(o.p.n)}<span class="t">${esc(life(o.p))} · ${esc(rel(o.p.g,o.p.s))}${o.p.bp?' · '+esc(o.p.bp):''}</span></li>`).join(''):`<li class="t">${tr('Nadie con ese nombre','No one by that name')}</li>`;ul.hidden=false}
$('#q').addEventListener('input',search);
$('#q').addEventListener('keydown',e=>{const li=$$('#qres li[data-i]');if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();qsel=(qsel+(e.key==='ArrowDown'?1:-1)+li.length)%li.length;li.forEach((x,i)=>x.setAttribute('aria-selected',i===qsel))}
 else if(e.key==='Enter'&&li.length){openP(li[Math.max(0,qsel)].dataset.i);$('#qres').hidden=true}else if(e.key==='Escape')$('#qres').hidden=true});
$('#qres').addEventListener('click',e=>{const li=e.target.closest('[data-i]');if(li){openP(li.dataset.i);$('#qres').hidden=true}});
document.addEventListener('click',e=>{if(!e.target.closest('.buscar'))$('#qres').hidden=true});

// ------------------------------------------------------------------ capítulos por siglo
function regionBar(ps,h=12){const c=d3.rollup(ps,v=>v.length,p=>p.rg),t=ps.length||1;return`<div class="bar" style="height:${h}px;background:none">${RGORD.filter(k=>c.get(k)).map(k=>`<i style="width:${c.get(k)/t*100}%;background:${rgc(k)}" title="${esc(RG[k].n)}: ${c.get(k)}"></i>`).join('')}</div>`}
function topRegions(ps,n=3){const c=d3.rollup(ps,v=>v.length,p=>p.rg),t=ps.length;return[...c].filter(([k])=>k!=='sl').sort((a,b)=>b[1]-a[1]).slice(0,n).filter(([,v])=>v/t>=.08).map(([k,v])=>`<span class="chip"><span class="dot" style="background:${rgc(k)}"></span>${esc(RG[k].n)} ${Math.round(v/t*100)}%</span>`).join(' ')}
function lista(a){a=a.filter(Boolean);if(a.length<2)return a[0]||'';const u=a[a.length-1];return a.slice(0,-1).join(', ')+tr(/^h?i(?![aeou])/i.test(u)?' e ':' y ',' and ')+u}
function buildCaps(){
 const c0=Math.floor(Y0/100),c1=Math.floor(END/100),out=[];
 for(let c=c0;c<=c1;c++){const ps=P.filter(p=>p.by>=c*100&&p.by<c*100+100);if(ps.length<2)continue;
  const lug=d3.rollups(ps.filter(p=>p.bp&&p.bpr==='lugar'),v=>v.length,p=>p.bp.split(',')[0]).sort((a,b)=>b[1]-a[1]).slice(0,3).map(d=>d[0]);
  const mi=MIGR.filter(m=>m.y>=c*100&&m.y<c*100+100),rutas=d3.rollups(mi,v=>new Set(v.map(m=>m.id)).size,m=>m.de+'>'+m.a).sort((a,b)=>b[1]-a[1]).slice(0,2);
  const mint=new Set(MIGI.filter(m=>m.y>=c*100&&m.y<c*100+100).map(m=>m.id)).size;
  const star=ps.filter(p=>p.k>1).sort((a,b)=>b.k-a.k)[0];const ev=M.sucesos.filter(e=>e[0]>=c*100&&e[0]<c*100+100).slice(0,3);
  const tit=LANG==='es'?`Siglo ${roman(c+1)}`:`${c*100}s`;
  out.push(`<li class="cap"><div class="sig">${tit}<small>${c*100}–${c*100+99}</small></div><div>
   <h3>${tr(`${fmt(ps.length)} ${plural(ps.length,'nacimiento','nacimientos')}`,`${fmt(ps.length)} ${plural(ps.length,'birth','births')}`)}${lug.length?tr(', sobre todo en ',', mostly in ')+esc(lista(lug)):''}</h3>
   ${regionBar(ps)}<p>${topRegions(ps)}</p>
   ${rutas.map(([k,n])=>{const[a,b]=k.split('>');return`<p>${tr(`<b>${fmt(n)}</b> ${plural(n,'ancestro nacido','ancestros nacidos')} en ${esc(place(a))} ${plural(n,'tuvo','tuvieron')} hijos en ${esc(place(b))}.`,`<b>${fmt(n)}</b> ${plural(n,'ancestor','ancestors')} born in ${esc(place(a))} had children in ${esc(place(b))}.`)}</p>`}).join('')}
   ${mint?`<p>${tr(`${fmt(mint)} se mudaron entre regiones de ${esc(M.hogar_n||'')}.`,`${fmt(mint)} moved between regions of ${esc(M.hogar_n||'')}.`)}</p>`:''}
   ${star?`<p>${tr('Nace','Born:')} ${pbtn(star)}${star.bp?` (${esc(star.bp)})`:''}${tr(`, de quien desciendes por ${fmt(star.k)} caminos.`,`, from whom you descend by ${fmt(star.k)} paths.`)}</p>`:''}
   ${ev.length?`<p class="ev">${ev.map(e=>`${e[0]} · ${esc(e[1])}`).join('<br>')}</p>`:''}
   <div class="acts"><button class="linkish" data-siglo="${c*100}">${tr('Ver este siglo en el mapa','Show this century on the map')}</button></div></div></li>`)}
 $('#caps').innerHTML=out.join('');
 $$('[data-siglo]').forEach(b=>b.onclick=()=>{focus=null;buildLegend();setFollow(true);const y=Math.max(Y0,+b.dataset.siglo);toMap();if(reduce){year=Math.min(END,y+99);go(camT(year),0);req()}else play(y)})}

// ------------------------------------------------------------------ ramas
function buildRamas(){
 const info=BRORD.map(k=>{const b=BR[k],ps=P.filter(p=>p.bm&(1<<(k-4))),gp=byId.get(b.id);return{k,b,ps,gp,deep:d3.max(ps,p=>p.g)||2,mig:new Set(MIGR.filter(m=>ps.some(p=>p.id===m.id)).map(m=>m.id)).size}});
 if(info.length>1){const d=info.slice().sort((a,b)=>b.deep-a.deep||b.ps.length-a.ps.length)[0],m=info.slice().sort((a,b)=>b.mig-a.mig)[0];
  const same=d===m;$('#ramas-lede').textContent=tr(`Cada abuelo abre una rama con su propia geografía. La más profunda${same&&m.mig?' y la más viajera':''} es la de ${d.b.n}, que llega a ${d.deep} generaciones${m.mig?(same?` y suma ${m.mig} ${plural(m.mig,'ancestro que cruzó','ancestros que cruzaron')} una frontera`:`; la más viajera, la de ${m.b.n}, con ${m.mig} ${plural(m.mig,'ancestro que cruzó','ancestros que cruzaron')} una frontera`):''}.`,`Each grandparent opens a branch with its own geography. The deepest${same&&m.mig?' and most travelled':''} is ${d.b.n}, reaching ${d.deep} generations${m.mig?(same?` with ${m.mig} ${plural(m.mig,'ancestor','ancestors')} who crossed a border`:`; the most travelled, ${m.b.n}, with ${m.mig} ${plural(m.mig,'ancestor','ancestors')} who crossed a border`):''}.`)}
 $('#ramas-g').innerHTML=info.map(({k,b,ps,gp,deep,mig})=>{const old=ps.filter(p=>p.by&&(p.bq===''||p.bq==='~')).sort((a,c)=>a.by-c.by)[0];const shared=ps.filter(p=>(p.bm&(p.bm-1))!==0).length;
  const rt=d3.rollups(MIGR.filter(m=>ps.some(p=>p.id===m.id)),v=>new Set(v.map(m=>m.id)).size,m=>place(m.de)+' → '+place(m.a)).sort((a,c)=>c[1]-a[1])[0];
  return`<div class="rama"><h3><span class="dot" style="background:${b.c};width:14px;height:14px"></span>${esc(b.n)}</h3><p class="who">${pbtn(gp)}${gp?' · '+esc(life(gp)):''}${b.d?' · '+esc(b.d):''}</p>
  ${regionBar(ps,14)}<dl class="kv"><dt>${tr('Ancestros','Ancestors')}</dt><dd>${fmt(ps.length)}${shared?` <span class="small">(${fmt(shared)} ${tr('compartidos con otras ramas','shared with other branches')})</span>`:''}</dd>
  <dt>${tr('Generaciones','Generations')}</dt><dd>${tr('hasta la','up to')} ${deep}</dd>
  ${old?`<dt>${tr('El más antiguo con fecha','Earliest with a date')}</dt><dd>${pbtn(old)}, ${esc(yy(old.by,old.bq))}</dd>`:''}
  <dt>${tr('Llegaron de otro país','Came from another country')}</dt><dd>${mig?`${fmt(mig)}${rt?` <span class="small">(${tr('sobre todo','mostly')} ${esc(rt[0])})</span>`:''}`:tr('ninguno registrado','none recorded')}</dd></dl>
  <button class="linkish" data-rama="${k}">${tr('Ver solo esta rama en el mapa','Show only this branch on the map')}</button></div>`}).join('');
 $$('[data-rama]').forEach(x=>x.onclick=()=>{const k=+x.dataset.rama;setColor('br');brOn.clear();brOn.add(k);buildLegend();focus=null;stop();setFollow(false);year=END;const b=fitPts(P.filter(p=>p.bm&(1<<(k-4))));if(b)go(fit(b,.1));toMap();req()})}

// ------------------------------------------------------------------ rutas
function buildRutas(){
 $('#rutas-dentro-h').textContent=tr(`Dentro de ${M.hogar_n||'tu país'}`,`Within ${M.hogar_n||'your country'}`);
 const make=(arr,el,vacio)=>{const g=d3.rollups(arr,v=>v,m=>m.de+'>'+m.a).map(([k,v])=>{const ids=[...new Set(v.map(m=>m.id))];return{k,v,n:ids.length,ids}}).sort((a,b)=>b.n-a.n).slice(0,8);
  if(!g.length){$(el).innerHTML=`<p class="small">${vacio}</p>`;return}const mx=g[0].n;
  $(el).innerHTML=g.map((r,i)=>{const[a,b]=r.k.split('>'),ys=r.v.map(m=>m.y).filter(Boolean),sig=d3.rollups(ys,v=>v.length,y=>Math.floor(y/100)).sort((x,y)=>y[1]-x[1]);
   const first=r.v.filter(m=>m.y).sort((x,y)=>x.y-y.y),f=first[0],l=first[first.length-1];
   return`<div class="route"><div class="rh"><b>${esc(place(a))} → ${esc(place(b))}</b><span>${fmt(r.n)} ${plural(r.n,tr('ancestro','ancestor'),tr('ancestros','ancestors'))}</span></div><div class="rb" style="width:${Math.max(3,r.n/mx*100)}%"></div>
   <div class="rt">${sig.length?(LANG==='es'?sig.slice(0,3).map(([c,n])=>`siglo ${roman(c+1)}: ${n}`).join(' · '):sig.slice(0,3).map(([c,n])=>`${c*100}s: ${n}`).join(' · ')):''}${f?` · ${tr('primero','first')}: ${pbtn(byId.get(f.id))} (${tr('hijo en','child in')} ${f.d?yy(f.y,'d'):f.y})`:''}${l&&l!==f?` · ${tr('último','last')}: ${pbtn(byId.get(l.id))} (${tr('hijo en','child in')} ${l.d?yy(l.y,'d'):l.y})`:''}</div>
   <button class="linkish small" data-ruta="${esc(el)}|${i}">${tr('Ver en el mapa','Show on map')}</button></div>`}).join('');
  $$(`[data-ruta^="${el}|"]`).forEach(x=>x.onclick=()=>{const r=g[+x.dataset.ruta.split('|')[1]],s=new Set();for(const m of r.v){s.add(m.id);s.add(m.h)}focusOn(s,END)})};
 make(MIGR,'#rutas-int',tr('No hay ancestros nacidos en un país con hijos nacidos en otro.','No ancestors born in one country with children born in another.'));
 make(MIGI,'#rutas-nac',tr('No hay mudanzas registradas entre regiones.','No recorded moves between regions.'));
 if(!MIGR.length&&MIGI.length)$('#rutas-h').textContent=tr('Las rutas de tu familia','Your family\'s routes')}

// ------------------------------------------------------------------ hallazgos
function card(num,html,p,extra=''){return`<article class="card"><div class="num">${esc(num)}</div>${html}${extra}<div class="acts">${p&&p._xy?`<button class="linkish" data-map="${esc(p.id)}">${tr('Ver su línea en el mapa','Show their line on the map')}</button>`:''}${p?`<button class="linkish" data-p="${esc(p.id)}">${tr('Ficha','Details')}</button>`:''}${fsLink(p)}</div></article>`}
function buildHall(){
 const C=[],anc=P.filter(p=>p.g>=1&&!p.viv);
 const top=anc.filter(p=>p.g>=3).sort((a,b)=>b.k-a.k);
 if(top[0]&&top[0].k>1){const t=top[0],ch=chainOf(t);C.push(card(`${fmt(t.k)} ${tr('caminos','paths')}`,`<p>${tr(`Desciendes de ${pbtn(t)} (${esc(life(t))}${t.bp?', '+esc(t.bp):''}) por ${fmt(t.k)} caminos distintos: es ${tu(t.g,t.s)} y aparece entre las generaciones ${t.g} y ${t.gx}.`,`You descend from ${pbtn(t)} (${esc(life(t))}${t.bp?', '+esc(t.bp):''}) by ${fmt(t.k)} different paths: they are ${tu(t.g,t.s)}, appearing between generations ${t.g} and ${t.gx}.`)}</p>
  ${top.length>1&&top[1].k>1?`<p class="small">${tr('Le siguen','Followed by')} ${top.slice(1,5).filter(p=>p.k>1).map(p=>`${pbtn(p)} (${fmt(p.k)})`).join(', ')}.</p>`:''}`,t,weakTxt(ch)+chainList(ch)))}
 const old=anc.filter(p=>p.by&&(p.bq===''||p.bq==='~')).sort((a,b)=>a.by-b.by)[0];
 if(old){const ch=chainOf(old);C.push(card(old.by,`<p>${tr(`${pbtn(old)} es tu ancestro más antiguo con fecha registrada: nació ${old.bq?'hacia ':'en '}${old.by}${old.bp?' en '+esc(old.bp):''}, hace ${fmt(NOW-old.by)} años. Es ${tu(old.g,old.s)}.`,`${pbtn(old)} is your earliest ancestor with a recorded date: born ${old.bq?'around ':'in '}${old.by}${old.bp?' in '+esc(old.bp):''}, ${fmt(NOW-old.by)} years ago. They are ${tu(old.g,old.s)}.`)}</p>`,old,weakTxt(ch)+chainList(ch)))}
 const home=ROOT&&ROOT.bla!=null?ROOT:P.filter(p=>p.g===1&&p.bla!=null)[0];
 if(home){const far=anc.filter(p=>p.bpr==='lugar'&&!p.binf).map(p=>[p,hav(home.bla,home.blo,p.bla,p.blo)]).sort((a,b)=>b[1]-a[1])[0];
  if(far&&far[1]>300)C.push(card(`${fmt(Math.round(far[1]/10)*10)} km`,`<p>${tr(`${pbtn(far[0])} nació en ${esc(far[0].bp)}, el lugar más lejano de tu árbol: a unos ${fmt(Math.round(far[1]/10)*10)} km de donde naciste tú.`,`${pbtn(far[0])} was born in ${esc(far[0].bp)}, the furthest place in your tree: about ${fmt(Math.round(far[1]/10)*10)} km from where you were born.`)}</p>`,far[0]))}
 const imm=MIGR.filter(m=>m.y).sort((a,b)=>b.y-a.y)[0];
 if(imm){const p=byId.get(imm.id),h=byId.get(imm.h),iy=imm.d?yy(imm.y,'d'):imm.y;C.push(card(iy,`<p>${tr(`La llegada más reciente: ${pbtn(p)} nació en ${esc(place(imm.de))} y su hijo ${pbtn(h)} nació en ${esc(place(imm.a))} ${imm.d?'en la ':'en '}${esc(iy)}.`,`The most recent arrival: ${pbtn(p)} was born in ${esc(place(imm.de))} and their child ${pbtn(h)} was born in ${esc(place(imm.a))} in ${imm.d?'the ':''}${esc(iy)}.`).replace(tr(`su hijo ${pbtn(h)} nació`,`their child ${pbtn(h)} was born`),h.id===M.raiz?tr('tú naciste','you were born'):h.n?tr(`su hijo ${pbtn(h)} nació`,`their child ${pbtn(h)} was born`):tr(`${pbtn(h)} nació`,`${pbtn(h)} was born`))}</p>`,p))}
 const lon=anc.filter(p=>p.by&&p.dy&&p.bq===''&&!p.dq).map(p=>[p,p.dy-p.by]).filter(x=>x[1]<=110).sort((a,b)=>b[1]-a[1])[0];
 if(lon&&lon[1]>=85)C.push(card(tr(`${lon[1]} años`,`${lon[1]} years`),`<p>${tr(`${pbtn(lon[0])} vivió ${lon[1]} años (${lon[0].by}–${lon[0].dy}): la vida más larga registrada en tu árbol.`,`${pbtn(lon[0])} lived ${lon[1]} years (${lon[0].by}–${lon[0].dy}): the longest recorded life in your tree.`)}</p>`,lon[0]));
 const big=anc.filter(p=>p.nh).sort((a,b)=>b.nh-a.nh)[0];
 if(big&&big.nh>=8)C.push(card(tr(`${big.nh} hijos`,`${big.nh} children`),`<p>${tr(`${pbtn(big)} tuvo ${big.nh} hijos registrados, la familia más grande entre tus ancestros.`,`${pbtn(big)} had ${big.nh} recorded children, the largest family among your ancestors.`)}</p>`,big));
 const rp=S.parejas.filter(c=>c.rel&&!c.rel.err),closest=rp.slice().sort((a,b)=>(a.rel.g+a.rel.r/2)-(b.rel.g+b.rel.r/2)||byId.get(a.c).g-byId.get(b.c).g)[0];
 if(closest){const h=byId.get(closest.h),w=byId.get(closest.w);C.push(card(`${fmt(rp.length)} ${tr(plural(rp.length,'pareja','parejas'),plural(rp.length,'couple','couples'))}`,`<p>${tr(`De ${fmt(S.parejas.length)} parejas de ancestros, ${fmt(rp.length)} eran parientes entre sí. Las más cercanas: ${pbtn(h)} y ${pbtn(w)}, que eran ${primos(closest.rel)}.`,`Of ${fmt(S.parejas.length)} ancestral couples, ${fmt(rp.length)} were related to each other. The closest: ${pbtn(h)} and ${pbtn(w)}, who were ${primos(closest.rel)}.`)}</p>`,h))}
 const doc=anc.slice().sort((a,b)=>b.src-a.src)[0];
 if(doc&&doc.src>=10)C.push(card(tr(`${doc.src} fuentes`,`${doc.src} sources`),`<p>${tr(`${pbtn(doc)} es el ancestro mejor documentado de tu árbol.`,`${pbtn(doc)} is the best-documented ancestor in your tree.`)}</p>`,doc));
 $('#hall').innerHTML=C.join('');
 if(M.destacados.length){$('#destacados').hidden=false;$('#dest').innerHTML=M.destacados.map(d=>{const p=byId.get(d.id);if(!p)return'';const ch=chainOf(p);
  return`<article class="card"><h3>${esc(nm(p))}</h3><div class="meta">${esc(p.bq==='e'?tr('sin fecha registrada','no recorded date'):life(p))}${p.bp?' · '+esc(p.bp):''} · ${esc(rel(p.g,p.s))}${p.k>1?` · ${fmt(p.k)} ${tr('caminos','paths')}`:''}</div>${d.nota?`<p>${esc(d.nota)}</p>`:''}${weakTxt(ch)}${chainList(ch)}<div class="acts">${p._xy?`<button class="linkish" data-map="${esc(p.id)}">${tr('Ver su línea en el mapa','Show their line on the map')}</button>`:''}${fsLink(p)}</div></article>`}).join('')}}

// ------------------------------------------------------------------ abanico
let fanMode='br';
const centC=d3.scaleSequential([Math.floor(S.minby/100)*100,1950],d3.interpolateRgb('#cce3fd','#1757ac'));
function fanColor(p){if(!p)return'#101b2d';if(fanMode==='br')return brc(p.br);if(fanMode==='rg')return rgc(p.rg);if(fanMode==='c')return p.by?centC(Math.floor(p.by/100)*100):'#3e5670';const s=p.src;return p.viv?'#3e5670':s===0?'#ff7a8a':s<5?'#84b9f3':s<20?'#338ced':'#1757ac'}
function buildFan(){
 const G=Math.min(10,S.maxg),R=[0,46];let r=46;const w=[38,34,31,28,26,24,22,20,19,18];for(let g=1;g<=G;g++){r+=w[g-1];R.push(r)}const sc=318/r;
 const slot=new Map([[1,ROOT]]);for(let n=1;n<2**G;n++){const p=slot.get(n);if(!p)continue;if(p.f)slot.set(2*n,byId.get(p.f));if(p.m)slot.set(2*n+1,byId.get(p.m))}
 const data=[];for(let g=1;g<=G;g++){const Nn=2**g,sp=2*Math.PI/Nn;for(let i=0;i<Nn;i++){const n=Nn+i;data.push({n,g,p:slot.get(n),a0:-Math.PI/2+i*sp,a1:-Math.PI/2+(i+1)*sp})}}
 const arc=d3.arc().innerRadius(d=>R[d.g]*sc).outerRadius(d=>R[d.g+1]*sc-.6).startAngle(d=>d.a0).endAngle(d=>d.a1).padAngle(d=>d.g<7?.004:0);
 const s=d3.select('#fan');s.selectAll('*').remove();
 const paths=s.append('g').selectAll('path').data(data).join('path').attr('d',arc).attr('fill',d=>fanColor(d.p)).attr('stroke',d=>d.p&&d.p.k>1?'#ff7a8a':'#0b1220').attr('stroke-width',d=>d.p&&d.p.k>1?1.4:.5);
 s.append('circle').attr('r',R[1]*sc-2).attr('fill','#f2ede4');
 s.append('text').attr('text-anchor','middle').attr('dy','.35em').attr('fill','#0b1220').attr('font-size',18).attr('font-weight',600).text(tr('Tú','You'));
 const read=$('#fanread');
 paths.on('pointerenter',(e,d)=>{const p=d.p;if(!p){read.innerHTML=`<b>${tr('Lugar vacío','Empty slot')}</b><br><span class="small">${tr(`Generación ${d.g}. Nadie lo ha documentado aún.`,`Generation ${d.g}. No one has documented it yet.`)}</span>`;return}
  paths.attr('opacity',x=>x.p&&x.p.id===p.id?1:.5);read.innerHTML=`<b>${esc(cap(nm(p)))}</b>${esc(life(p))} · ${esc(rel(p.g,p.s))}<br><span class="small">${esc(p.bp||tr('lugar desconocido','unknown place'))}${p.viv?'':` · ${p.src} ${tr('fuentes','sources')}`}${p.k>1?` · ${tr('aparece','appears')} ${fmt(p.k)} ${tr('veces','times')}`:''}</span>`})
  .on('pointerleave',()=>paths.attr('opacity',1)).on('click',(e,d)=>d.p&&openP(d.p.id));
 const leg=fanMode==='br'?BRORD.map(k=>[BR[k].c,BR[k].n]):fanMode==='rg'?RGORD.filter(k=>k!=='nf').map(k=>[RG[k].c,RG[k].n]):fanMode==='c'?d3.range(Math.floor(S.minby/100)*100,2000,100).filter((c,i,a)=>a.length<7||i%2===0).map(c=>[centC(c),LANG==='es'?`s. ${roman(c/100+1)}`:`${c}s`]):[['#ff7a8a',tr('sin fuentes','no sources')],['#84b9f3','1–4'],['#338ced','5–19'],['#1757ac',tr('20 o más','20 or more')]];
 $('#fanleg').innerHTML=leg.map(([c,t])=>`<span><i class="dot" style="background:${c}"></i>${esc(t)}</span>`).join('')+`<span><i class="dot" style="background:#101b2d;border:1px solid #2a3d5c"></i>${tr('vacío','empty')}</span><span><i class="dot" style="border:2px solid #ff7a8a"></i>${tr('aparece varias veces','appears several times')}</span>`;
 $('#fan-t1').textContent=tr(`El centro eres tú; a la izquierda la línea de tu padre y a la derecha la de tu madre. El anillo exterior tiene ${fmt(2**G)} lugares, uno por cada ancestro posible en la generación ${G}.${S.maxg>G?` Tu árbol sigue ${S.maxg-G} generaciones más allá del borde.`:''} Pasa el cursor para ver quién ocupa cada lugar y toca para abrir su ficha.`,`You are at the centre; your father's line is on the left and your mother's on the right. The outer ring has ${fmt(2**G)} slots, one per possible ancestor in generation ${G}.${S.maxg>G?` Your tree goes ${S.maxg-G} generations beyond the edge.`:''} Hover to see who fills each slot and tap to open their details.`)}
for(const[k,id]of[['br','m-br'],['rg','m-rg'],['c','m-c'],['src','m-src']])$('#'+id).onclick=()=>{fanMode=k;['m-br','m-rg','m-c','m-src'].forEach(x=>$('#'+x).setAttribute('aria-pressed',x===id));buildFan()};

// ------------------------------------------------------------------ composición por generación
const seg=(c,tot)=>RGORD.filter(k=>c[k]).map(k=>`<i class="${k==='nf'?'nf':''}" style="width:${c[k]/tot*100}%;${k==='nf'?'':'background:'+rgc(k)}" title="${esc(RG[k].n)}: ${fmt(c[k])}"></i>`).join('');
function buildComp(){
 $('#rgleg').innerHTML=RGORD.map(k=>`<span><i class="dot ${k==='nf'?'sw-nf':''}" style="${k==='nf'?'':'background:'+rgc(k)}"></i>${esc(RG[k].n)}</span>`).join('');
 const rows=S.comp.filter(r=>r.enc>0&&r.g<=S.maxg);
 $('#comp').innerHTML=rows.map(r=>`<div class="row"><div class="lab"><b>${esc(GN(r.g))}</b>${tr(`${fmt(r.enc)} de ${fmt(r.tot)}`,`${fmt(r.enc)} of ${fmt(r.tot)}`)}</div><div class="bar">${seg(r.c,r.tot)}</div></div>`).join('');
 // título con el hallazgo: dónde cambia la región dominante
 const dom=r=>Object.entries(r.c).filter(([k])=>!['nf','sl','oh','ot'].includes(k)).sort((a,b)=>b[1]-a[1])[0]?.[0];
 const rs=rows.filter(r=>r.g>=3&&r.enc>=6),ds=rs.map(dom),mode=a=>{const c=d3.rollup(a.filter(Boolean),v=>v.length,x=>x);return[...c].sort((x,y)=>y[1]-x[1])[0]};
 let cut=null,best=0;for(let i=1;i<rs.length-1;i++){const A=mode(ds.slice(0,i+1)),B=mode(ds.slice(i+1));if(!A||!B||A[0]===B[0]||i<1||rs.length-i-1<2)continue;const sc=A[1]+B[1];if(sc>best){best=sc;cut=[rs[i].g,B[0],A[0]]}}
 if(cut&&best<.75*rs.length)cut=null;
 const share=(k,a)=>d3.mean(a,r=>(r.c[k]||0)/r.enc);if(cut&&(share(cut[2],rs.filter(r=>r.g<=cut[0]))<.3||share(cut[1],rs.filter(r=>r.g>cut[0]))<.3))cut=null;let d0=cut?cut[2]:(mode(ds)&&mode(ds)[1]>=.6*ds.length?mode(ds)[0]:null);if(d0&&!cut&&share(d0,rs)<.3)d0=null;
 if(!d0)$('#origen-h').textContent=tr('De dónde venía cada generación','Where each generation came from');
 else if(d0&&cut)$('#origen-h').textContent=tr(`Hasta la ${cut[0]}.ª generación tu árbol es sobre todo de ${RG[d0].n}; más arriba, de ${RG[cut[1]].n}`,`Up to generation ${cut[0]} your tree is mostly ${RG[d0].n}; further back, ${RG[cut[1]].n}`);
 else if(d0)$('#origen-h').textContent=tr(`Generación tras generación, tu árbol es sobre todo de ${RG[d0].n}`,`Generation after generation, your tree is mostly ${RG[d0].n}`);
 const pc=S.papel,ks=RGORD.filter(k=>pc[k]>.0005);
 $('#papel').innerHTML=`<div class="row"><div class="lab"><b>${tr('Tu árbol completo','Your whole tree')}</b>${tr('hasta el ancestro más lejano de cada línea','to the furthest ancestor on each line')}</div><div class="bar" style="height:34px">${ks.map(k=>`<i class="${k==='nf'?'nf':''}" style="width:${pc[k]*100}%;${k==='nf'?'':'background:'+rgc(k)}" title="${esc(RG[k].n)}"></i>`).join('')}</div></div>
 <div class="leg2">${ks.slice().sort((a,b)=>pc[b]-pc[a]).map(k=>`<span><b style="color:var(--ink)">${(pc[k]*100).toFixed(1)}%</b> ${esc(RG[k].n)}</span>`).join('')}</div>`}

// ------------------------------------------------------------------ distancias entre cónyuges
function buildDist(){
 const el=$('#dist'),Wd=Math.round(el.getBoundingClientRect().width)||600,Hd=380,m={l:84,r:12,t:14,b:34};
 const cs=S.parejas.filter(c=>c.km!=null).map(c=>{const h=byId.get(c.h),w=byId.get(c.w);return{...c,x:(h.bq!=='e'&&h.by)||w.by,ykm:Math.max(1,c.km),br:byId.get(c.c).br}}).filter(c=>c.x);
 const s=d3.select(el).attr('viewBox',`0 0 ${Wd} ${Hd}`);s.selectAll('*').remove();
 if(cs.length<3){s.append('text').attr('x',10).attr('y',30).text(tr('Hay pocas parejas con ambos lugares conocidos.','Few couples have both places known.'));return}
 const x=d3.scaleLinear(d3.extent(cs,c=>c.x),[m.l,Wd-m.r]).nice(),y=d3.scaleLog([1,20000],[Hd-m.b,m.t]);
 for(const t of[1,10,100,1000,10000]){s.append('line').attr('x1',m.l).attr('x2',Wd-m.r).attr('y1',y(t)).attr('y2',y(t)).attr('stroke','#1e2f4a').attr('stroke-dasharray',t===10?'4 4':null);s.append('text').attr('x',m.l-8).attr('y',y(t)).attr('dy','.32em').attr('text-anchor','end').text(t===1?tr('mismo lugar','same place'):fmt(t)+' km')}
 for(const t of x.ticks(Math.max(2,Math.floor(Wd/110))))s.append('text').attr('x',x(t)).attr('y',Hd-10).attr('text-anchor','middle').text(t);
 const jit=d=>((d.h.length*37+d.w.charCodeAt(d.w.length-2)*11)%9-4)*1.3;
 s.append('g').selectAll('circle').data(cs).join('circle').attr('cx',d=>x(d.x)).attr('cy',d=>y(d.ykm)+(d.km<1?jit(d):0)).attr('r',5).attr('fill',d=>brc(d.br)).attr('stroke','#0f1828').attr('stroke-width',1.5).style('cursor','pointer')
  .on('pointermove',(e,d)=>{const h=byId.get(d.h),w=byId.get(d.w);showTip(e.clientX,e.clientY,`<b>${esc(nm(h))} ${tr('y','and')} ${esc(nm(w))}</b>${esc(h.bp||'?')} · ${esc(w.bp||'?')}<br>${fmt(d.km)} km${d.rel?'<br>'+tr('Eran ','They were ')+esc(primos(d.rel)):''}`)}).on('pointerleave',hideTip).on('click',(e,d)=>openP(d.c));
 const near=cs.filter(c=>c.km<10).length;$('#d-same').textContent=Math.round(near/cs.length*100)+'%';
 $('#d-same-t').textContent=tr(`de las ${fmt(cs.length)} parejas con ambos lugares conocidos nacieron a menos de 10 km una de otra.`,`of the ${fmt(cs.length)} couples with both places known were born less than 10 km apart.`);
 $('#distleg').innerHTML=BRORD.map(k=>`<span><i class="dot" style="background:${BR[k].c}"></i>${esc(BR[k].n)}</span>`).join('')+`<span>${tr('Eje horizontal: año de nacimiento del esposo','Horizontal axis: husband\'s birth year')}</span>`;
 const rp=S.parejas.filter(c=>c.rel&&!c.rel.err).sort((a,b)=>byId.get(a.c).g-byId.get(b.c).g);
 $('#rel-t').innerHTML=rp.length?tr(`Cuando el pueblo es chico, casarse cerca termina en casarse con parientes. En tu árbol, <b>${fmt(rp.length)}</b> de ${fmt(S.parejas.length)} parejas de ancestros eran parientes entre sí. Las más cercanas a ti:`,`When the town is small, marrying nearby ends in marrying relatives. In your tree, <b>${fmt(rp.length)}</b> of ${fmt(S.parejas.length)} ancestral couples were related. Those closest to you:`):tr('No encontré parejas de ancestros emparentadas entre sí.','No related ancestral couples were found.');
 $('#rel').innerHTML=rp.slice(0,10).map(c=>{const via=(c.rel.via||[]).map(i=>byId.get(i)).filter(Boolean);return`<li>${pbtn(byId.get(c.h))} ${tr('y','and')} ${pbtn(byId.get(c.w))}<br><span class="t">${tr('Eran','They were')} ${esc(primos(c.rel))}${via.length?`, ${tr('por','through')} ${via.map(pbtn).join(tr(' y ',' and '))}`:(c.rel.vn?`, ${tr('por','through')} ${esc(c.rel.vn.join(tr(' y ',' and ')))}`:'')}.</span></li>`}).join('')}

// ------------------------------------------------------------------ notas y castas
function buildNotas(){
 const ns=P.filter(p=>p.nt&&p.nt.length>140).sort((a,b)=>(b.nt.length/(1+b.g/6))-(a.nt.length/(1+a.g/6))).slice(0,6);
 const cs=[];for(const p of P)for(const x of p.x||[])if(x.t==='casta'||((x.t==='calidad'||x.t==='origen')&&castaKey(x.v)))cs.push([p,x]);
 if(!ns.length&&!cs.length)return;$('#notas').hidden=false;
 $('#notas-c').innerHTML=ns.map(p=>`<article class="card"><h3>${esc(nm(p))}</h3><div class="meta">${esc(life(p))}${p.bp?' · '+esc(p.bp):''} · ${esc(rel(p.g,p.s))}</div><p class="small" style="white-space:pre-line">${esc(p.nt.slice(0,360))}${p.nt.length>360?'…':''}</p><div class="acts"><button class="linkish" data-p="${esc(p.id)}">${tr('Leer completa','Read in full')}</button>${p._xy?`<button class="linkish" data-map="${esc(p.id)}">${tr('Ver en el mapa','Show on map')}</button>`:''}</div></article>`).join('');
 if(cs.length&&D.castas){$('#castas-b').hidden=false;cs.sort((a,b)=>a[0].g-b[0].g||(a[0].by||0)-(b[0].by||0));
  const cuenta=d3.rollups(cs,v=>v.length,([,x])=>castaKey(x.v)||x.v).sort((a,b)=>b[1]-a[1]);
  $('#castas-n').innerHTML=tr(`${fmt(cs.length)} ${plural(cs.length,'registro','registros')} en tu árbol: `,`${fmt(cs.length)} ${plural(cs.length,'record','records')} in your tree: `)+cuenta.map(([k,n])=>`${D.castas[k]?castaTag(D.castas[k][0]):esc(k)} ${fmt(n)}`).join(' ');
  const ver=n=>{$('#castas').innerHTML=cs.slice(0,n).map(([p,x])=>`<li>${castaTag(x.v)}${pbtn(p)} <span class="t">${esc(yy(p.by,p.bq))}${p.bp?' · '+esc(p.bp):''} · ${esc(rel(p.g,p.s))}</span></li>`).join('')+(cs.length>n?`<li><button class="linkish" id="castas-mas">${tr(`Ver los ${fmt(cs.length)}`,`Show all ${fmt(cs.length)}`)}</button></li>`:'');const b=$('#castas-mas');if(b)b.onclick=()=>ver(cs.length)};ver(24)}}

// ------------------------------------------------------------------ pistas
function buildPistas(){
 const li=(p,t)=>`<li>${pbtn(p)} <span class="t">· ${esc(rel(p.g,p.s))}</span><br><span class="t">${t}</span> ${fsLink(p)}</li>`;
 const muros=P.filter(p=>!p.f&&!p.m&&p.g>=1&&p.g<=8&&!p.viv).map(p=>[p,tr('Sin padres','No parents')]).concat(P.filter(p=>!!p.f!==!!p.m&&p.g<=8&&!p.viv).map(p=>[p,p.f?tr('Falta la madre','Mother missing'):tr('Falta el padre','Father missing')])).sort((a,b)=>a[0].g-b[0].g);
 $('#p-muros').innerHTML=muros.slice(0,14).map(([p,t])=>li(p,`${esc(t)} · ${esc(yy(p.by,p.bq))} · ${esc(p.bp||tr('lugar desconocido','unknown place'))}`)).join('')||`<li class="t">${tr('Ninguno en las primeras 8 generaciones.','None in the first 8 generations.')}</li>`;
 const I=k=>S.pistas.filter(i=>i.k===k).map(i=>({...i,p:byId.get(i.id)})).filter(x=>x.p);
 const ROL={padre:tr('padre','father'),madre:tr('madre','mother')};
 const ed=[...I('anacronismo'),...I('edad')].sort((a,b)=>a.p.g-b.p.g);
 const txt=x=>x.k==='anacronismo'?tr(`${TAG[x.t]||x.t} en ${x.l} en ${x.y}, pero la ciudad se fundó en ${x.fy}.`,`${TAG[x.t]||x.t} in ${x.l} in ${x.y}, but the town was founded in ${x.fy}.`)
  :x.t==='edad'?tr(`Su ${ROL[x.rol]} tendría ${x.e} años al nacer (${nm(byId.get(x.par))}).`,`Their ${ROL[x.rol]} would have been ${x.e} at the birth (${nm(byId.get(x.par))}).`)
  :x.t==='postumo'?tr(`Nace después de la muerte de su ${ROL[x.rol]} (${x.dy}).`,`Born after their ${ROL[x.rol]}'s death (${x.dy}).`):tr(`Viviría ${x.e} años.`,`Would have lived ${x.e} years.`);
 $('#p-edad').innerHTML=ed.slice(0,12).map(x=>li(x.p,esc(txt(x)))).join('')+(ed.length>12?`<li class="t">${tr(`y ${ed.length-12} más`,`and ${ed.length-12} more`)}</li>`:'')||`<li class="t">${tr('No encontré fechas imposibles.','No impossible dates found.')}</li>`;
 const lg=I('lugar').sort((a,b)=>a.p.g-b.p.g);
 $('#p-lugar').innerHTML=lg.slice(0,8).map(x=>li(x.p,tr(`Lugar de nacimiento solo a nivel país: «${esc(x.l)}»`,`Birthplace given only as a country: "${esc(x.l)}"`))).join('')+S.correcciones.slice(0,12).map(g=>`<li><span class="tag">${g.ahora&&g.como?tr('corregido','corrected'):tr('descartado','dropped')}</span>«${esc(g.lugar)}» ${tr('estaba en','was at')} ${esc((g.antes||[]).join(', '))}${g.ahora&&g.como?tr('; ahora en ','; now at ')+esc(g.como):tr('; no coincide con el texto','; did not match the text')}</li>`).join('')+((lg.length>8||S.correcciones.length>12)?`<li class="t">${tr('y más','and more')}</li>`:'');
 const src=I('fuentes').sort((a,b)=>a.p.g-b.p.g);
 $('#p-src').innerHTML=src.slice(0,12).map(x=>li(x.p,`${esc(yy(x.p.by,x.p.bq))} · ${esc(x.p.bp||tr('lugar desconocido','unknown place'))}`)).join('')+(src.length>12?`<li class="t">${tr(`y ${src.length-12} más`,`and ${src.length-12} more`)}</li>`:'')||`<li class="t">${tr('Todos tienen al menos una fuente.','All have at least one source.')}</li>`;
 const fecha=new Date(M.generado+'T12:00:00').toLocaleDateString(LANG==='es'?'es-MX':'en-US',{year:'numeric',month:'long',day:'numeric'});
 $('#m-datos').innerHTML=tr(`<b>Datos.</b> ${fmt(N)} ancestros directos tomados de un archivo GEDCOM${M.programa?` (${esc(M.programa)})`:''}, procesado el ${esc(fecha)}.`,`<b>Data.</b> ${fmt(N)} direct ancestors taken from a GEDCOM file${M.programa?` (${esc(M.programa)})`:''}, processed on ${esc(fecha)}.`);
 $('#m-lugares').innerHTML=tr(`<b>Lugares.</b> Se usan las coordenadas del archivo cuando coinciden con el texto del lugar; ${fmt(S.correcciones.length)} se corrigieron o descartaron. Los lugares registrados solo con estado o país se dibujan como círculos huecos y no generan líneas.`,`<b>Places.</b> The file's coordinates are used when they match the place text; ${fmt(S.correcciones.length)} were corrected or dropped. Places recorded only to state or country level are drawn as hollow circles and draw no lines.`);
 $('#m-vivos').innerHTML=M.vivos==='ocultar'?tr('<b>Personas vivas.</b> Sus nombres, fechas exactas y lugares precisos no se incluyen en esta página.','<b>Living people.</b> Their names, exact dates and precise places are not included in this page.'):tr('<b>Personas vivas.</b> Esta página incluye nombres y fechas de personas vivas. Compártela solo con su permiso.','<b>Living people.</b> This page includes names and dates of living people. Share it only with their permission.');
 $('#m-pie').innerHTML=tr(`Hecho con ${M.repo?`<a href="${esc(M.repo)}">Family Tree Map</a>`:'Family Tree Map'} ${esc(M.version||'')}. Mapa base: Natural Earth (dominio público). Gráficas: D3.`,`Made with ${M.repo?`<a href="${esc(M.repo)}">Family Tree Map</a>`:'Family Tree Map'} ${esc(M.version||'')}. Base map: Natural Earth (public domain). Charts: D3.`);
 if(M.cta&&M.crear){const a=document.createElement('a');a.className='cta-top';a.href=M.crear;a.innerHTML=tr('<span class="largo">Haz el de tu familia</span><span class="corto">Haz el tuyo</span> <span aria-hidden="true">→</span>','<span class="largo">Make your family\'s map</span><span class="corto">Make yours</span> <span aria-hidden="true">→</span>');document.querySelector('.top').append(a)}
 if(M.crear)$('#m-pie').insertAdjacentHTML('beforeend',' '+tr(`¿Quieres el mapa de tu familia? <a href="${esc(M.crear)}">Hazlo gratis en tu navegador</a>.`,`Want a map of your own family? <a href="${esc(M.crear)}">Make it free in your browser</a>.`))}

// ------------------------------------------------------------------ arranque
function seguro(f){try{f()}catch(e){console.error(e)}}
seguro(portada);
$('#vistas').innerHTML=VIEWS.map(v=>`<button class="pill" data-v="${esc(v.id)}" aria-pressed="false">${esc(v.n)}</button>`).join('');
$$('#vistas .pill').forEach(b=>b.onclick=()=>setView(b.dataset.v));
resize();buildLegend();
if(reduce){year=END;setView(view,0)}else{sel.call(zoomB.transform,camT(Y0))}
for(const f of[buildAlive,buildCaps,buildRamas,buildRutas,buildHall,buildFan,buildComp,buildDist,buildNotas,buildPistas])seguro(f);
const ro=new ResizeObserver(()=>{resize();buildAlive();buildDist()});ro.observe(stage);
if(document.fonts)document.fonts.ready.then(()=>{WID.clear();req()});
const hy=/[#&]y=(\d{3,4})/.exec(location.hash);
if(hy){year=Math.max(Y0,Math.min(END,+hy[1]));sel.call(zoomB.transform,camT(year));setFollow(false);req()}
else if(!reduce){year=Y0;setTimeout(()=>play(Y0),500)}else req();
}

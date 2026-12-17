{
const $=id=>document.getElementById(id);let P=null;const A=window.__ATLAS;const {GEO,esc,fmt}=A;
const BL={NDA:{n:'BJP + MGP',c:'#f58220'},OPP:{n:'Congress + GFP + RGP',c:'#1f77d0'},AAP:{n:'AAP',c:'#0b7285'},OTH:{n:'Others / independents',c:'#8a9499'}};
const BLOC={BJP:'NDA',MGP:'NDA',INC:'OPP',GFP:'OPP',RGP:'OPP',AAP:'AAP'};
const DEF={sw:0,w:35,d:50,ka:60,ko:60,n:2000};
const CTL=[['sw','Statewide swing to BJP + MGP (points)',-10,10,0.5],['w','Weight given to 2024 Lok Sabha vote (%)',0,100,5],['d','Share of a party-switching MLA\'s 2022 vote that follows them (%)',0,100,5],['ka','Share of 2022 AAP vote AAP keeps (%)',0,100,5],['ko','Share of the top independent\'s 2022 vote they keep (%)',0,100,5]];
let S={...DEF};
$('pjCtl').innerHTML=CTL.map(([k,l,a,b,st])=>`<label style="display:grid;gap:2px;font-size:15px">${l} <span style="display:flex;gap:10px;align-items:center"><input type="range" id="pj_${k}" min="${a}" max="${b}" step="${st}" value="${S[k]}" style="flex:1;min-height:30px"><b id="pjv_${k}" style="min-width:3.2em;text-align:right"></b></span></label>`).join('');
// deterministic RNG so the page shows the same numbers for the same settings
function rng(seed){let s=seed>>>0;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296}}
function gauss(r){let u=0,v=0;while(!u)u=r();v=r();return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v)}
function base(s){const t=s.tot22,b={NDA:0,OPP:0,AAP:0},oth=[];
 for(const [c,p,v] of s.c22){const bl=BLOC[p];if(bl)b[bl]+=v/t;else oth.push(v/t)}
 // MLA who switched party: move part of their 2022 vote to the new bloc
 let mv=0;if(s.party&&s.p22&&s.party!==s.p22&&BLOC[s.party]&&BLOC[s.p22]){const w=s.c22.find(x=>x[0]===s.w22)||s.c22[0];mv=w[2]/t*S.d/100;b[BLOC[s.p22]]-=mv;b[BLOC[s.party]]+=mv}
 const top=oth.length?Math.max(...oth):0,pool=oth.reduce((a,x)=>a+x,0);
 return {b,top,pool,mv}}
function seatShares(s,sw,noise,am,om){const {b,top,pool}=base(s);
 const lsN=s.ls.BJP/100,lsO=s.ls.INC/100;const fa=b.NDA/(b.NDA+b.OPP||1),fl=lsN/(lsN+lsO||1);
 let f=(1-S.w/100)*fa+S.w/100*fl+sw+noise;f=Math.min(.98,Math.max(.02,f));
 const aap=b.AAP*S.ka/100*am, oth=top*S.ko/100*om;
 const free=Math.max(0,1-aap-oth-0.012); // ~1.2% NOTA and minor candidates
 return {NDA:free*f,OPP:free*(1-f),AAP:aap,OTH:oth}}
function lead(sh){return Object.entries(sh).sort((a,b)=>b[1]-a[1])}
let R=null,sel=11;
function run(){const r=rng(20270101+S.sw*100+S.w*7+S.d*13+S.ka*17+S.ko*19),n=S.n,seats=P.seats;
 const win=seats.map(()=>({NDA:0,OPP:0,AAP:0,OTH:0})),tot={NDA:[],OPP:[],AAP:[],OTH:[]};
 for(let i=0;i<n;i++){const sw=S.sw/100+gauss(r)*0.035,c={NDA:0,OPP:0,AAP:0,OTH:0};
  seats.forEach((s,j)=>{const sh=seatShares(s,sw,gauss(r)*0.05,Math.exp(gauss(r)*0.25),Math.exp(gauss(r)*0.3));const w=lead(sh)[0][0];win[j][w]++;c[w]++});
  for(const k in c)tot[k].push(c[k])}
 const q=(a,p)=>{const x=[...a].sort((u,v)=>u-v);return x[Math.floor(p*(x.length-1))]};
 R={win:win.map(w=>{const o={};for(const k in w)o[k]=w[k]/n;return o}),sum:Object.fromEntries(Object.entries(tot).map(([k,a])=>[k,{med:q(a,.5),lo:q(a,.1),hi:q(a,.9)}])),maj:tot.NDA.filter(x=>x>=21).length/n,majO:tot.OPP.filter(x=>x>=21).length/n,
  pt:seats.map(s=>seatShares(s,S.sw/100,0,1,1))}}
const pctx=x=>(x*100).toFixed(0)+'%';
function render(){for(const [k] of CTL){$('pjv_'+k).textContent=(k==='sw'&&S[k]>0?'+':'')+S[k]+(k==='sw'?'':'%')}
 run();
 $('pjSeats').innerHTML=['NDA','OPP','AAP','OTH'].map(k=>{const s=R.sum[k];return `<div class="bar" style="grid-template-columns:11em minmax(0,1fr) 6.5em"><span><span class="pd" style="background:${BL[k].c}"></span>${BL[k].n}</span><span class="t" style="position:relative"><i style="width:${s.med/40*100}%;background:${BL[k].c}"></i><i style="position:absolute;left:${s.lo/40*100}%;width:${(s.hi-s.lo)/40*100}%;top:16px;height:4px;background:currentColor;opacity:.5"></i></span><b>${s.med} <span class="note" style="font-weight:400">${s.lo}–${s.hi}</span></b></div>`}).join('')+`<p class="note" style="margin:8px 0 0">Middle value of 2,000 simulated elections; the small line and range show the middle 80%. 21 seats is a majority.</p>`;
 $('pjMaj').textContent=`BJP + MGP reach 21 seats in ${pctx(R.maj)} of simulations; Congress + GFP + RGP in ${pctx(R.majO)}.`;
 const col=j=>{const e=lead(R.win[j])[0];return [BL[e[0]].c,e[1]]};
 $('pjMap').setAttribute('viewBox',`0 0 ${GEO.W} ${GEO.H}`);
 $('pjMap').innerHTML=GEO.acs.map(g=>{const j=P.seats.findIndex(s=>s.no===g.no),[c,p]=col(j);return `<path class="ac${g.no===sel?' sel':''}" data-no="${g.no}" d="${g.d}" fill="${c}" fill-opacity="${(0.25+0.75*Math.max(0,(p-.4)/.6)).toFixed(2)}"><title>${esc(P.seats[j].name)}: ${BL[lead(R.win[j])[0][0]].n} ${pctx(p)}</title></path>`}).join('');
 const s=$('pjMap').querySelector('.ac.sel');if(s)s.parentNode.appendChild(s);
 $('pjLeg').innerHTML=Object.values(BL).map(b=>`<span><i style="background:${b.c}"></i>${b.n}</span>`).join('')+'<span class="note">Paler = less certain</span>';
 $('pjTab').innerHTML=`<thead><tr><th>Seat</th><th>Won in 2022</th><th>Lok Sabha 2024 lead</th><th>Projected leader</th><th class="n">Chance</th><th class="n">BJP+MGP</th><th class="n">Cong+GFP+RGP</th><th class="n">AAP</th><th class="n">Others</th></tr></thead><tbody>`+P.seats.map((s,j)=>{const l=lead(R.win[j])[0],pt=R.pt[j],ll=s.ls.BJP>=s.ls.INC?'BJP':'INC';
  return `<tr data-no="${s.no}" style="cursor:pointer"><td>${s.no}. ${esc(s.name)}</td><td>${esc(s.p22)}${s.party!==s.p22?` <span class="note">(MLA now ${esc(s.party)})</span>`:''}</td><td>${ll} by ${Math.abs(s.ls.BJP-s.ls.INC).toFixed(1)} pts</td><td><span class="pd" style="background:${BL[l[0]].c}"></span>${BL[l[0]].n}</td><td class="n">${pctx(l[1])}</td><td class="n">${pctx(pt.NDA)}</td><td class="n">${pctx(pt.OPP)}</td><td class="n">${pctx(pt.AAP)}</td><td class="n">${pctx(pt.OTH)}</td></tr>`}).join('')+'</tbody>';
 det()}
function det(){const j=P.seats.findIndex(s=>s.no===sel),s=P.seats[j],w=R.win[j],pt=R.pt[j],bs=base(s);
 const c22=s.c22.slice().sort((a,b)=>b[2]-a[2]).slice(0,5).map(([c,p,v])=>`<span>${esc(c)} (${esc(p)})</span><span>${fmt(v)}</span>`).join('');
 $('pjDet').innerHTML=`<p class="note" style="margin:0">Seat ${s.no}</p><h3 style="font-size:26px">${esc(s.name)}</h3>
 <p style="margin:6px 0 4px;font-weight:600">Chance of winning (model)</p>${['NDA','OPP','AAP','OTH'].map(k=>`<div class="bar" style="grid-template-columns:11em minmax(0,1fr) 3.5em"><span>${BL[k].n}</span><span class="t"><i style="width:${w[k]*100}%;background:${BL[k].c}"></i></span><b>${pctx(w[k])}</b></div>`).join('')}
 <p style="margin:12px 0 4px;font-weight:600">Projected vote share (no random swing)</p><div class="kv">${['NDA','OPP','AAP','OTH'].map(k=>`<span>${BL[k].n}</span><span>${pctx(pt[k])}</span>`).join('')}</div>
 <p style="margin:12px 0 4px;font-weight:600">2022 Assembly, top candidates</p><div class="kv">${c22}</div>
 <p style="margin:12px 0 4px;font-weight:600">2024 Lok Sabha in this seat</p><div class="kv"><span>BJP</span><span>${s.ls.BJP.toFixed(1)}%</span><span>Congress</span><span>${s.ls.INC.toFixed(1)}%</span><span>Others</span><span>${s.ls.OTH.toFixed(1)}%</span></div>
 ${bs.mv?`<p class="note">${esc(s.w22)} won in 2022 for ${esc(s.p22)} and is now with ${esc(s.party)}. The model moves ${pctx(bs.mv)} of the vote with them.</p>`:''}
 ${s.party==='VACANT'?'<p class="note">The seat is vacant and no by-election will be held before the 2027 polls.</p>':''}`}
function init(){
for(const [k] of CTL)$('pj_'+k).oninput=e=>{S[k]=+e.target.value;render()};
$('pjReset').onclick=()=>{S={...DEF};for(const [k] of CTL)$('pj_'+k).value=S[k];render()};
$('pjMap').addEventListener('click',e=>{const p=e.target.closest('.ac');if(p){sel=+p.dataset.no;render()}});
$('pjTab').addEventListener('click',e=>{const t=e.target.closest('tr[data-no]');if(t){sel=+t.dataset.no;render();$('pjDet').scrollIntoView({behavior:'smooth',block:'nearest'})}});
$('pjHow').innerHTML=[
 ['Start from 2022','Each seat\'s 2022 Assembly vote, candidate by candidate (Election Commission figures as published on Wikipedia constituency pages).'],
 ['Group into 2027 alliances','BJP + MGP; Congress + Goa Forward + RGP; AAP alone; everyone else as "others". Alliances follow the 2027 tracker and are not final.'],
 ['Move party-switchers','Eight MLAs elected for Congress in 2022 joined the BJP. A share of their 2022 vote (slider) moves with them.'],
 ['Mix in 2024','The 2024 Lok Sabha result in each Assembly segment shows how the seat leans in a straight BJP-vs-Congress fight. The slider sets how much weight that gets against the 2022 Assembly pattern.'],
 ['Third forces','AAP keeps part of its 2022 vote (slider). The strongest independent or small-party candidate keeps part of theirs; the rest of the small-party vote splits between the two alliances in proportion to the seat\'s lean.'],
 ['Add uncertainty','Each run adds a random statewide swing (about ±3.5 points) and a random seat swing (about ±5 points), and varies AAP and independent strength. 2,000 runs give the chances and ranges.'],
 ['Booth-level data','Booth-wise Form 20 results are being added seat by seat (see the Booth results tab). The next version will use booth-level 2022-to-2024 swings instead of seat totals.']
].map(([a,b])=>`<li><b>${a}</b>${b}</li>`).join('');

render()}
let started=false;window.__pj=()=>{if(started)return;started=true;fetch('data/proj27.json').then(r=>r.json()).then(j=>{P=j;init()}).catch(()=>{$('pjWarn').textContent='Could not load the projection data.'})};if(location.hash==='#proj27')window.__pj();window.addEventListener('hashchange',()=>{if(location.hash==='#proj27')window.__pj()});
}
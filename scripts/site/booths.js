{
const $=id=>document.getElementById(id);const A=window.__ATLAS;const {esc,fmt,PC}=A;const pc=p=>PC[p]||'#999';
let IDX=null,year=2022,cur=null;
const NM=['Mandrem','Pernem','Bicholim','Tivim','Mapusa','Siolim','Saligao','Calangute','Porvorim','Aldona','Panaji','Taleigao','Santa Cruz','St. Andre','Cumbarjua','Maem','Sanquelim','Poriem','Valpoi','Priol','Ponda','Siroda','Marcaim','Mormugao','Vasco da Gama','Dabolim','Cortalim','Nuvem','Curtorim','Fatorda','Margao','Benaulim','Navelim','Cuncolim','Velim','Quepem','Curchorem','Sanvordem','Sanguem','Canacona'];
function opts(){const have=new Set((IDX[year]||[]));$('bSel').innerHTML=NM.map((n,i)=>`<option value="${i+1}"${have.has(i+1)?'':' disabled'}>${i+1}. ${esc(n)}${have.has(i+1)?'':' (coming soon)'}</option>`).join('');
 const first=[...have][0];if(cur&&have.has(cur))$('bSel').value=cur;else if(first){$('bSel').value=first;cur=first}else cur=null}
function load(){if(!cur){$('bNote').textContent='Booth data for this election is still being processed.';$('bSum').innerHTML='';$('bTab').innerHTML='';return}
 fetch(`data/booths/${year}/${String(cur).padStart(2,'0')}.json`).then(r=>r.json()).then(draw)}
function draw(d){const c=d.cands,rows=d.rows,q=d.quality;
 const won=c.map(()=>0);rows.forEach(r=>{let m=-1,mi=-1;r[1].forEach((v,i)=>{if(v>m){m=v;mi=i}});won[mi]++});
 const top=c.map((x,i)=>i).filter(i=>c[i].evm>0).slice(0,6);
 $('bNote').innerHTML=`${rows.length} polling stations. ${q.rows.ok||0} rows read cleanly, ${q.rows.fixed||0} auto-fixed${q.rows.bad?`, ${q.rows.bad} could not be checked`:''}. Booth totals for each candidate match the official seat totals to within ${(q.colDev*100).toFixed(1)}% (the gap is mostly postal votes).`;
 $('bSum').innerHTML=`<div class="cols">${top.map(i=>`<div class="card" style="padding:12px 14px"><span class="pd" style="background:${pc(c[i].party)}"></span><b>${esc(c[i].name)}</b> <span class="note">${esc(c[i].party)}</span><div class="kv" style="margin:6px 0 0"><span>Booth (EVM) votes</span><span>${fmt(c[i].evm)}</span><span>Official total</span><span>${fmt(c[i].total)}</span><span>Booths led</span><span>${won[i]}</span></div></div>`).join('')}</div>`;
 const sh=top.slice(0,5);
 $('bTab').className='stack';
 $('bTab').innerHTML=`<thead><tr><th>Booth</th><th>Leader</th>${sh.map(i=>`<th class="n">${esc(c[i].name.split(' ').slice(-1)[0])} (${esc(c[i].party)})</th>`).join('')}<th class="n">Others</th><th class="n">Valid votes</th><th class="n">NOTA</th><th>Check</th></tr></thead><tbody>`+rows.map(r=>{let mi=0;r[1].forEach((v,i)=>{if(v>r[1][mi])mi=i});const oth=r[2]-sh.reduce((a,i)=>a+r[1][i],0);
  return `<tr><td>${r[0]}</td><td><span class="pd" style="background:${pc(c[mi].party)}"></span>${esc(c[mi].party)}</td>${sh.map(i=>`<td class="n">${fmt(r[1][i])} <span class="note">${r[2]?Math.round(r[1][i]/r[2]*100):0}%</span></td>`).join('')}<td class="n">${fmt(oth)}</td><td class="n">${fmt(r[2])}</td><td class="n">${fmt(r[3])}</td><td>${r[4]==='ok'?'✓':r[4]==='fixed'?'auto-fixed':'unchecked'}</td></tr>`}).join('')+'</tbody>'}
document.querySelectorAll('#bYear button').forEach(b=>b.onclick=()=>{year=+b.dataset.y;document.querySelectorAll('#bYear button').forEach(x=>x.setAttribute('aria-pressed',x===b));opts();load()});
$('bSel').onchange=()=>{cur=+$('bSel').value;load()};
let started=false;const go=()=>{if(started||location.hash!=='#booths')return;started=true;fetch('data/booths/index.json').then(r=>r.json()).then(j=>{IDX=j;opts();load()})};go();window.addEventListener('hashchange',go);
}

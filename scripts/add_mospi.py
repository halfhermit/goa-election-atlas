"""Insert the MoSPI panel into the site template (idempotent).
Usage: python3 scripts/add_mospi.py template.html data/mospi.json
Data comes from the MoSPI eSankhyiki API (PLFS, HCES, NAS, Economic Census)."""
import json, sys
tp, mp = sys.argv[1], sys.argv[2]
t = open(tp).read()
if 'id="mospi"' in t:
    print('already patched'); sys.exit()
M = json.load(open(mp))

css = ".mo{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr));gap:12px;margin:14px 0}.mo .card b{display:block;font:800 30px/1.1 Mukta,sans-serif;margin:4px 0}.mo .card small{display:block;color:var(--mut);font-size:13.5px}\n"
t = t.replace('.kv{display:grid;', css + '.kv{display:grid;', 1)

html = '''<div id="mospi" style="margin-top:34px">
 <h2>Goa today: jobs, income and spending (MoSPI)</h2>
 <p>Recent official survey figures for Goa from the Ministry of Statistics (MoSPI). Most MoSPI surveys are only published for the whole state, so these figures describe Goa as a whole, not single seats. The Economic Census is the one source here split by district.</p>
 <div class="mo" id="moTiles"></div>
 <h3>Unemployment rate by year, Goa vs India</h3>
 <div class="bars" id="moUR" style="max-width:820px"></div>
 <h3 style="margin-top:22px">Businesses and jobs by district (Economic Census 2013-14)</h3>
 <div class="scroll"><table class="stack" id="moEC"></table></div>
 <p class="note">Source: MoSPI eSankhyiki data API, pulled 13 Dec 2026. Unemployment and participation: Periodic Labour Force Survey (PLFS) calendar-year reports, current weekly status, age 15+, unless noted. Youth unemployment: PLFS 2025, usual status, age 15-29. Spending and inequality: Household Consumption Expenditure Survey 2023-24 (without imputation). Income: National Accounts, per capita Net State Domestic Product at current prices, base 2011-12. District counts: Sixth Economic Census 2013-14, North and South Goa as they were before Kushavati district was formed. PLFS state samples for Goa are small, so year-to-year moves can be large.</p>
</div>
'''
anchor = '<p class="note">Population, literacy (age 7+) and urban share: DPSE Goa'
i = t.index(anchor); j = t.index('</p>', i) + 4
t = t[:j] + '\n' + html + t[j:]

js = '''const MOSPI=__MOSPI__;
const N_GOA=['Pernem','Bardez','Tiswadi','Bicholim','Sattari','Ponda'];
const distOf=tal=>N_GOA.includes(tal)?'North Goa':'South Goa';
function moDist(tal){const d=distOf(tal),e=MOSPI.ec6[d];return {d,e}}
function renderMospi(){const m=MOSPI,inr=n=>'₹'+fmt(n);
 const tiles=[
  ['Unemployment, 2025',m.ur.goa['2025'].p+'%','India '+m.ur.india['2025'].p+'%. Age 15+, PLFS'],
  ['Youth unemployment, 2025',m.youth_ur.goa.total+'%','Age 15-29. Rural '+m.youth_ur.goa.rural+'%, urban '+m.youth_ur.goa.urban+'%. India '+m.youth_ur.india.total+'%'],
  ['Women in the workforce',m.lfpr.goa.f+'%','Share of women 15+ working or seeking work. India '+m.lfpr.india.f+'%. Men '+m.lfpr.goa.m+'%'],
  ['Monthly salary, regular jobs',inr(m.salary.goa.total),'Average, PLFS 2025. India '+inr(m.salary.india.total)],
  ['Spending per person, rural',inr(m.mpce.goa['2023-24'].rural),'Per month, 2023-24. India '+inr(m.mpce.india['2023-24'].rural)],
  ['Spending per person, urban',inr(m.mpce.goa['2023-24'].urban),'Per month, 2023-24. India '+inr(m.mpce.india['2023-24'].urban)],
  ['Income per person, 2024-25',inr(m.nsdp_pc.goa['2024-25']),'Per capita NSDP, current prices. Up from '+inr(m.nsdp_pc.goa['2022-23'])+' in 2022-23'],
  ['Inequality of spending',m.gini.goa.urban.toFixed(2),'Gini, urban 2023-24 (rural '+m.gini.goa.rural.toFixed(2)+'). India '+m.gini.india.urban.toFixed(2)+'. Lower is more equal']];
 $('moTiles').innerHTML=tiles.map(([a,b,c])=>`<div class="card"><small>${a}</small><b>${b}</b><small>${c}</small></div>`).join('');
 const ys=Object.keys(m.ur.goa),mx=Math.max(...ys.map(y=>m.ur.goa[y].p))*1.1;
 $('moUR').innerHTML=ys.map(y=>[['Goa',m.ur.goa[y].p,'var(--lat)'],['India',m.ur.india[y].p,'var(--mut)']].map(([k,v,c],i)=>`<div class="bar"><span>${i?'':y} ${k}</span><div class="t"><i style="width:${v/mx*100}%;background:${c}"></i></div><b>${v.toFixed(1)}%</b></div>`).join('')).join('');
 const ec=m.ec6,row=(d,x)=>`<tr><td data-l="District">${d}</td><td data-l="Establishments">${fmt(x.est)}</td><td data-l="Workers">${fmt(x.workers)}</td><td data-l="Workers per establishment">${(x.workers/x.est).toFixed(1)}</td><td data-l="Talukas">${d==='Goa'?'All':d==='North Goa'?N_GOA.join(', '):'Mormugao, Salcete, Quepem, Sanguem, Canacona (incl. Dharbandora)'}</td></tr>`;
 $('moEC').innerHTML=`<thead><tr><th>District</th><th>Establishments</th><th>Workers</th><th>Workers per establishment</th><th>Talukas</th></tr></thead><tbody>${row('North Goa',ec['North Goa'])}${row('South Goa',ec['South Goa'])}${row('Goa',ec.Goa)}</tbody>`}
renderMospi();
'''
anchor = 'function renderAC(){'
t = t.replace(anchor, js.replace('__MOSPI__', json.dumps(M, ensure_ascii=False, separators=(',', ':'))) + anchor, 1)

# seat profile (Seat lookup)
old = "<span>Taluka urban share</span><span>${pct(t.urb,0)}</span></div>`;"
assert old in t
t = t.replace(old, "<span>Taluka urban share</span><span>${pct(t.urb,0)}</span><span>${moDist(a.taluka).d}: businesses / workers (EC 2013-14)</span><span>${fmt(moDist(a.taluka).e.est)} / ${fmt(moDist(a.taluka).e.workers)}</span><span>Goa unemployment, 2025 (PLFS)</span><span>${MOSPI.ur.goa['2025'].p}%</span><span>Goa youth unemployment, 2025</span><span>${MOSPI.youth_ur.goa.total}%</span></div><p class=\"note\">District and state figures from MoSPI. MoSPI does not publish these by seat.</p>`;", 1)

# map seat card
old = "<span>Urban share*</span><span>${pct(t.urb,0)}</span></div>"
assert old in t
t = t.replace(old, "<span>Urban share*</span><span>${pct(t.urb,0)}</span><span>${moDist(a.taluka).d} businesses / workers†</span><span>${fmt(moDist(a.taluka).e.est)} / ${fmt(moDist(a.taluka).e.workers)}</span><span>Goa unemployment 2025‡</span><span>${MOSPI.ur.goa['2025'].p}%</span><span>Goa youth unemployment 2025‡</span><span>${MOSPI.youth_ur.goa.total}%</span></div>", 1)
old = "Population is estimated from the seat's share of its taluka's 2022 electors.</p>"
assert old in t
t = t.replace(old, "Population is estimated from the seat's share of its taluka's 2022 electors. † District total, MoSPI Economic Census 2013-14. ‡ Whole state, MoSPI PLFS 2025 (age 15+ and 15-29).</p>", 1)

# Method / nav label: point Demographics heading to new content
t = t.replace('<p>Pick a measure to compare the 11 talukas. ST share is the measure that decides reserved seats.</p>',
              '<p>Pick a measure to compare the 11 talukas. ST share is the measure that decides reserved seats. Jobs, income and spending figures from MoSPI are <a href="#mospi" style="color:inherit">further down</a>.</p>', 1)
open(tp, 'w').write(t)
print('patched')

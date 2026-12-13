import json, re, collections
R={}
yr=None
for line in open('/tmp/build/results.txt'):
    line=line.rstrip('\n')
    if line.startswith('#'): yr=line[1:]; R[yr]=[]; continue
    if not line: continue
    no,name,w,p,ru,rp,m=line.split('|')
    R[yr].append([int(no),name,w,p,ru,rp,int(m) if m else None])
# party summaries (seats from source summary tables; votes %)
META={
'1963':dict(seats=30,era='Union Territory (Goa, Daman and Diu)',turnout=None,cm='Dayanand Bandodkar (MGP)',
  tally={'MGP':14,'UGP':12,'INC':1,'IND':3},vote={'MGP':40.13,'UGP':29.69,'INC':17.27,'FP':1.82,'IND':11.08},
  note='Party totals are from the official summary. The seat-by-seat list on the source page counts two winners (Sattari, Ponda) as PSP and gives UGP 13 seats, so it does not fully match the totals.'),
'1967':dict(seats=30,era='Union Territory (Goa, Daman and Diu)',turnout=68.25,cm='Dayanand Bandodkar (MGP)',vote={'MGP':40.42,'UGP':37.98,'IND':17.63},note='Held weeks before the January 1967 Opinion Poll on merger with Maharashtra, which Goa rejected.'),
'1972':dict(seats=30,era='Union Territory (Goa, Daman and Diu)',turnout=None,cm='Dayanand Bandodkar (MGP); Shashikala Kakodkar from 1973',vote={'MGP':38.30,'UGP':32.50,'INC':13.64,'IND':9.64}),
'1977':dict(seats=30,era='Union Territory (Goa, Daman and Diu)',turnout=None,cm='Shashikala Kakodkar (MGP)',vote={'MGP':38.49,'INC':28.94,'JP':23.10,'IND':9.27}),
'1980':dict(seats=30,era='Union Territory (Goa, Daman and Diu)',turnout=69.51,cm='Pratapsingh Rane (INC-U, later INC)',vote={'INC-U':38.36,'MGP':36.36,'JP':4.11,'INC':3.51,'IND':15.60}),
'1984':dict(seats=30,era='Union Territory (Goa, Daman and Diu)',turnout=71.86,cm='Pratapsingh Rane (INC)',vote={'INC':39.48,'MGP':21.12,'BJP':1.21,'IND':36.90}),
'1989':dict(seats=40,era='State of Goa (statehood 30 May 1987)',turnout=72.47,cm='Pratapsingh Rane (INC); several changes of government 1990–91',vote={'INC':40.52,'MGP':38.78,'GLP':3.15,'JD':1.40,'SHS':0.98,'BJP':0.39,'IND':13.95},note='First election as a state, with 40 seats drawn after statehood.'),
'1994':dict(seats=40,era='State of Goa',turnout=71.2,cm='Pratapsingh Rane (INC); Wilfred de Souza from 1998',vote={'INC':37.54,'MGP':22.24,'BJP':9.05,'UGDP':8.30,'IND':18.25,'BSP':1.58,'SHS':1.45}),
'1999':dict(seats=40,era='State of Goa',turnout=65,cm='Luizinho Faleiro (INC); Francisco Sardinha, then Manohar Parrikar (BJP) from Oct 2000',vote=None),
'2002':dict(seats=40,era='State of Goa',turnout=68.75,cm='Manohar Parrikar (BJP); Pratapsingh Rane (INC) from 2005',vote=None),
'2007':dict(seats=40,era='State of Goa',turnout=70,cm='Digambar Kamat (INC)',vote=None),
'2012':dict(seats=40,era='State of Goa, 2008 delimitation',turnout=82.94,cm='Manohar Parrikar (BJP); Laxmikant Parsekar from Nov 2014',vote={'BJP':34.68,'INC':30.78,'MGP':6.72,'NCP':4.08,'GVP':3.5,'UGDP':1.17,'IND':16.67},note='First election on the 2008 delimitation map, which is still in force.'),
'2017':dict(seats=40,era='State of Goa, 2008 delimitation',turnout=82.56,cm='Manohar Parrikar (BJP); Pramod Sawant from Mar 2019',vote={'BJP':32.5,'INC':28.4,'MGP':11.3,'IND':11.1,'AAP':6.3,'GFP':3.5,'NCP':2.3,'GSM':1.2,'NOTA':1.2},note='Congress won most seats, but BJP formed the government with MGP, GFP and independents.'),
'2022':dict(seats=40,era='State of Goa, 2008 delimitation',turnout=79.61,cm='Pramod Sawant (BJP)',vote={'BJP':33.31,'INC':23.46,'RGP':9.81,'IND':9.35,'MGP':7.6,'AAP':6.77,'AITC':5.21,'GFP':1.84,'NCP':1.14,'NOTA':1.12}),
}
E=[]
for y,rows in R.items():
    m=META[y]; c=collections.Counter(r[3] for r in rows)
    tally=m.get('tally') or dict(c)
    E.append(dict(y=int(y),**{k:v for k,v in m.items() if k!='tally'},tally=dict(sorted(tally.items(),key=lambda kv:-kv[1])),rows=rows))
    if not m.get('tally'): pass
    print(y,dict(c))

# --- Census 2011 taluka data (from profile workbook v1) ---
T=[ # name, district2026, pop, male, female, lit, urban, sc, st
('Pernem','North Goa',75747,38652,37095,.8805,.397,.0405,.0006),
('Bardez','North Goa',237440,119892,117548,.9098,.687,.025,.007),
('Bicholim','North Goa',97955,49931,48024,.8924,.431,.0231,.0459),
('Sattari','North Goa',63817,32574,31243,.8524,.226,None,None),
('Tiswadi','North Goa',177219,90136,87083,.9037,.788,.0181,.106),
('Ponda','South Goa',165830,85492,80338,.8921,.625,.0116,.1664),
('Mormugao','South Goa',154561,81138,73423,.893,.856,.0166,.0444),
('Salcete','South Goa',294464,145448,149016,.8934,.722,.0117,.1106),
('Quepem','Kushavati',81193,40722,40471,.8293,.554,.0115,.3115),
('Sanguem','Kushavati',65147,32623,32524,.8343,.177,.0112,.2194),
('Canacona','Kushavati',45172,22532,22640,.8468,.275,.0038,.3023),
]
# Sattari SC/ST: workbook formula = North Goa published total minus other North Goa talukas (Census 2011 districts: Ponda was North Goa)
NG_SC=round(818008*.0215); NG_ST=round(818008*.0692)
ng=['Pernem','Bardez','Bicholim','Tiswadi','Ponda']
d={t[0]:t for t in T}
sc_o=sum(d[n][2]*d[n][7] for n in ng); st_o=sum(d[n][2]*d[n][8] for n in ng)
sat=list(d['Sattari']); sat[7]=(NG_SC-sc_o)/sat[2]; sat[8]=(NG_ST-st_o)/sat[2]; d['Sattari']=tuple(sat)
T=[d[t[0]] for t in T]
print('Sattari est SC/ST',sat[7],sat[8])
TOT=sum(t[2] for t in T); print('total',TOT)
# Use published state totals for reservation counts
ST_STATE=149275; SC_STATE=25449
# --- current 40 ACs (2008 order), main taluka (approx, from workbook), electors 2022 ---
AC=[(1,'Mandrem','Pernem',32732),(2,'Pernem','Pernem',33212),(3,'Bicholim','Bicholim',28231),(4,'Tivim','Bardez',29132),(5,'Mapusa','Bardez',29294),(6,'Siolim','Bardez',29661),(7,'Saligao','Bardez',27576),(8,'Calangute','Bardez',25632),(9,'Porvorim','Bardez',27097),(10,'Aldona','Bardez',28994),(11,'Panaji','Tiswadi',22408),(12,'Taleigao','Tiswadi',30023),(13,'Santa Cruz','Tiswadi',29298),(14,'St. Andre','Tiswadi',21428),(15,'Cumbarjua','Tiswadi',26601),(16,'Maem','Bicholim',28919),(17,'Sanquelim','Bicholim',27919),(18,'Poriem','Sattari',32985),(19,'Valpoi','Sattari',31958),(20,'Priol','Ponda',31017),(21,'Ponda','Ponda',32160),(22,'Siroda','Ponda',29678),(23,'Marcaim','Ponda',28275),(24,'Mormugao','Mormugao',20418),(25,'Vasco da Gama','Mormugao',35613),(26,'Dabolim','Mormugao',24661),(27,'Cortalim','Mormugao',30782),(28,'Nuvem','Salcete',28427),(29,'Curtorim','Salcete',29850),(30,'Fatorda','Salcete',30845),(31,'Margao','Salcete',29508),(32,'Benaulim','Salcete',28959),(33,'Navelim','Salcete',28892),(34,'Cuncolim','Salcete',29526),(35,'Velim','Salcete',31534),(36,'Quepem','Quepem',33080),(37,'Curchorem','Quepem',27484),(38,'Sanvordem','Sanguem',29808),(39,'Sanguem','Sanguem',26659),(40,'Canacona','Canacona',34246)]
# order ACs within taluka roughly north->south / along the ground for chunking
ORDER={'Salcete':[28,29,30,31,33,32,35,34],'Bardez':[6,4,5,10,7,8,9],'Tiswadi':[14,15,13,12,11],'Mormugao':[27,26,25,24],'Ponda':[20,21,23,22],'Bicholim':[3,17,16],'Sattari':[19,18],'Pernem':[1,2],'Quepem':[37,36],'Sanguem':[38,39],'Canacona':[40]}
acd={a[0]:a for a in AC}
# estimated 2011 pop per AC = taluka pop * AC electors share within taluka
tal={t[0]:t for t in T}
acpop={}
for tn,ids in ORDER.items():
    s=sum(acd[i][3] for i in ids)
    for i in ids: acpop[i]=tal[tn][2]*acd[i][3]/s
# --- allocate 60 seats to talukas, largest remainder ---
N=60; q=TOT/N
quota={t[0]:t[2]/q for t in T}
alloc={k:int(v) for k,v in quota.items()}
for k in sorted(quota,key=lambda k:-(quota[k]-int(quota[k])))[:N-sum(alloc.values())]: alloc[k]+=1
print(alloc,sum(alloc.values()))
# --- build seats by chunking ordered ACs into equal-pop pieces ---
seats=[]; sid=0
for t in T:
    tn=t[0]; n=alloc[tn]; ids=ORDER[tn]; target=t[2]/n
    # cumulative intervals
    iv=[];c=0
    for i in ids: iv.append((i,c,c+acpop[i])); c+=acpop[i]
    for k in range(n):
        a,b=k*target,(k+1)*target
        parts=[]
        for i,s0,s1 in iv:
            ov=min(b,s1)-max(a,s0)
            if ov/acpop[i]>0.03: parts.append((i,ov))
        parts.sort(key=lambda p:-p[1])
        sid+=1
        seats.append(dict(id=sid,taluka=tn,dist=t[1],pop=round(target),
          parts=[[acd[i][1],round(ov/acpop[i]*100)] for i,ov in parts],
          main=acd[parts[0][0]][1],
          sc=t[7],st=t[8],lit=t[5],urb=t[6],sr=round(t[4]/t[3]*1000)))
# names: dominant AC; duplicates get North/South style suffix by order
cnt=collections.Counter(s['main'] for s in seats); seen=collections.Counter()
for s in seats:
    m=s['main']
    if cnt[m]>1:
        seen[m]+=1; s['name']=f"{m} {['I','II','III','IV'][seen[m]-1]}"
    else: s['name']=m
# reservation: ST seats = round(60*ST share); SC = round(60*SC share)
nST=round(N*ST_STATE/TOT); nSC=round(N*SC_STATE/TOT)
print('ST',N*ST_STATE/TOT,nST,'SC',N*SC_STATE/TOT,nSC)
# rank by ST share; ties broken by more rural (lower urban share in taluka) then by dominant AC being interior (prefer seat whose name in TRIBAL list)
TRIBAL=['Sanguem','Canacona','Quepem','Sanvordem','Priol','Poriem','Valpoi']
order=sorted(seats,key=lambda s:(-s['st'],TRIBAL.index(s['main']) if s['main'] in TRIBAL else 99,s['id']))
for r,s in enumerate(order): s['strank']=r+1
for s in seats: s['res']='GEN'
for s in order[:nST]: s['res']='ST'
osc=sorted([s for s in seats if s['res']=='GEN'],key=lambda s:(-s['sc'],0 if s['main']=='Pernem' else 1,s['id']))
for s in osc[:nSC]: s['res']='SC'
for s in seats: s['dev']=round((s['pop']-q)/q*100,1)
for s in seats: print(s['id'],s['name'],s['taluka'],s['pop'],s['dev'],s['res'],s['parts'])
model=dict(N=N,quota=round(q),total=TOT,nST=nST,nSC=nSC,stShare=ST_STATE/TOT,scShare=SC_STATE/TOT,alloc=alloc,quotaExact={k:round(v,2) for k,v in quota.items()})
talukas=[dict(name=t[0],dist=t[1],pop=t[2],m=t[3],f=t[4],lit=t[5],urb=t[6],sc=t[7],st=t[8],sr=round(t[4]/t[3]*1000),est=t[0]=='Sattari',seats40=len(ORDER[t[0]]),seats60=alloc[t[0]]) for t in T]
cur=[dict(no=a[0],name=a[1],taluka=a[2],el=a[3],pop=round(acpop[a[0]])) for a in AC]
json.dump(dict(E=E,T=talukas,S=seats,M=model,AC=cur),open('/tmp/build/data.json','w'),separators=(',',':'))

import json,shapefile,math,collections
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely.strtree import STRtree
exec(open('/tmp/scripts/geo.py').read().split("print('whole'")[0])  # reuse A, V; builds pieces
D=json.load(open('/tmp/build/data.json'))
ACP={a['no']:a for a in D['AC']}
TAL={'Satari':'Sattari'}
# units: (geom, ac, taluka)
U=[]
for p,g in V:
    tal=TAL.get(p['SUB_DIST'],p['SUB_DIST'])
    ov={k:g.intersection(a).area for k,a in A.items() if g.intersects(a)}
    top=max(ov,key=ov.get) if ov else min(A,key=lambda k:A[k].distance(g))
    if not ov or ov[top]/g.area>=0.75: U.append([g,top,tal]); continue
    used=None
    for k in ov:
        if ov[k]/g.area>0.03:
            pc=g.intersection(A[k]).buffer(0)
            if pc.area>0: U.append([pc,k,tal]); used=pc if used is None else used.union(pc)
    rest=g.difference(used)
    if rest.area>1e-7: U.append([rest,top,tal])
# population weight: AC pop spread by area across that AC's units
acarea=collections.defaultdict(float)
for g,k,t in U: acarea[k]+=g.area
for u in U: u.append(ACP[u[1]]['pop']*u[0].area/acarea[u[1]])
# Rescale so each taluka sums to Census taluka pop (units follow Census taluka lines)
Tpop={t['name']:t['pop'] for t in D['T']}
alloc_=D['M']['alloc']
ts=collections.defaultdict(float)
for u in U: ts[u[2]]+=u[3]
for u in U: u[3]*=Tpop[u[2]]/ts[u[2]]
# split big units with a grid so towns can be divided
from shapely.geometry import box
NU=[]
for g,k,t,p in U:
    T_=Tpop[t]/alloc_[t]
    if p<=0.3*T_: NU.append([g,k,t,p]); continue
    n=math.ceil(p/(0.2*T_)); sz=math.sqrt(g.area/n); x0,y0,x1,y1=g.bounds
    xs=int((x1-x0)/sz)+1; ys=int((y1-y0)/sz)+1
    for a in range(xs):
        for b in range(ys):
            c=g.intersection(box(x0+a*sz,y0+b*sz,x0+(a+1)*sz,y0+(b+1)*sz))
            if c.area>1e-9: NU.append([c,k,t,p*c.area/g.area])
U=NU
print('units',len(U))
geoms=[u[0] for u in U]; tree=STRtree(geoms)
adj=collections.defaultdict(set)
for i,g in enumerate(geoms):
    for j in tree.query(g.buffer(0.003)):
        j=int(j)
        if j!=i and U[j][2]==U[i][2] and g.buffer(0.003).intersects(geoms[j]): adj[i].add(j)
alloc=D['M']['alloc']; seats=[]
# connect components within each taluka (islands)
for tal in alloc:
    ids=[i for i,u in enumerate(U) if u[2]==tal]
    while True:
        st=[ids[0]];seen={ids[0]}
        while st:
            x=st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y);st.append(y)
        rest=[i for i in ids if i not in seen]
        if not rest: break
        i,j=min(((i,j) for i in rest for j in seen),key=lambda p:geoms[p[0]].distance(geoms[p[1]]))
        adj[i].add(j);adj[j].add(i)
cent=[g.representative_point() for g in geoms]
def connected(S):
    S=set(S)
    if not S: return True
    st=[next(iter(S))];seen={st[0]}
    while st:
        x=st.pop()
        for y in adj[x]:
            if y in S and y not in seen: seen.add(y);st.append(y)
    return len(seen)==len(S)
def bisect(ids,n):
    if n==1: return [set(ids)]
    n1=n//2; tot=sum(U[i][3] for i in ids); goal=tot*n1/n
    xs=[cent[i].x*kx_ for i in ids]; ys=[cent[i].y for i in ids]
    mx,my=sum(xs)/len(xs),sum(ys)/len(ys)
    sxx=sum((x-mx)**2 for x in xs);syy=sum((y-my)**2 for y in ys);sxy=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    ang=0.5*math.atan2(2*sxy,sxx-syy); ux,uy=math.cos(ang),math.sin(ang)
    best=None
    for rot in [0,0.35,-0.35,0.7,-0.7]:
        c,s_=math.cos(rot),math.sin(rot); vx,vy=ux*c-uy*s_,ux*s_+uy*c
        o=sorted(ids,key=lambda i:-(cent[i].x*kx_*vx+cent[i].y*vy))
        acc=0;k=0
        while acc+U[o[k]][3]/2<goal: acc+=U[o[k]][3];k+=1
        A_,B_=o[:k],o[k:]
        score=(0 if connected(A_) else 1)+(0 if connected(B_) else 1)
        if best is None or score<best[0]: best=(score,A_,B_)
        if score==0: break
    return bisect(best[1],n1)+bisect(best[2],n-n1)
kx_=math.cos(math.radians(15.35))
for tal,n in alloc.items():
    ids=[i for i,u in enumerate(U) if u[2]==tal]
    groups=bisect(ids,n); target=Tpop[tal]/n
    P=lambda G:sum(U[i][3] for i in G)
    print(tal,n,[round(P(G)) for G in groups],round(target),[connected(G) for G in groups])
    for G in groups: seats.append((tal,G))
# build seat records
T={t['name']:t for t in D['T']}; q=D['M']['quota']
exec_part=open('/tmp/scripts/geo.py').read()
lat0=15.35;kx=math.cos(math.radians(lat0))
allg=unary_union(geoms);minx,miny,maxx,maxy=allg.bounds;SC=1000/((maxx-minx)*kx)
def Pt(x,y): return ((x-minx)*kx*SC,(maxy-y)*SC)
def path(geom,tol):
    g=geom.simplify(tol,preserve_topology=True);polys=[g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]));out=[]
    for pg in polys:
        if pg.geom_type!='Polygon' or pg.area<1e-7: continue
        for ring in [pg.exterior]+list(pg.interiors):
            pts=[Pt(*c) for c in ring.coords];out.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts[:-1])+'Z')
    return ''.join(out)
S=[]
for sid,(tal,G) in enumerate(seats,1):
    t=T[tal];pop=sum(U[i][3] for i in G)
    acp=collections.defaultdict(float)
    for i in G: acp[U[i][1]]+=U[i][3]
    parts=sorted(([ACP[k]['name'],round(v/ACP[k]['pop']*100)] for k,v in acp.items() if v/ACP[k]['pop']>0.03),key=lambda p:-p[1])
    main=ACP[max(acp,key=acp.get)]['name']
    g=unary_union([U[i][0] for i in G]).buffer(0.00005).buffer(-0.00005);c=g.representative_point();cx,cy=Pt(c.x,c.y)
    S.append(dict(id=sid,taluka=tal,dist=t['dist'],pop=round(pop),parts=parts,main=main,sc=t['sc'],st=t['st'],lit=t['lit'],urb=t['urb'],sr=t['sr'],dev=round((pop-q)/q*100,1),d=path(g,0.00025),cx=round(cx),cy=round(cy),km2=round(g.area*(111.32**2)*kx,1),vill=len(G)))
cnt=collections.Counter(s['main'] for s in S);seen=collections.Counter()
for s in S:
    m=s['main']
    if cnt[m]>1: seen[m]+=1;s['name']=f"{m} {['I','II','III','IV'][seen[m]-1]}"
    else: s['name']=m
TRIBAL=['Sanguem','Canacona','Quepem','Sanvordem','Priol','Poriem','Valpoi']
order=sorted(S,key=lambda s:(-s['st'],TRIBAL.index(s['main']) if s['main'] in TRIBAL else 99,s['id']))
for r,s in enumerate(order): s['strank']=r+1
for s in S: s['res']='GEN'
for s in order[:D['M']['nST']]: s['res']='ST'
osc=sorted([s for s in S if s['res']=='GEN'],key=lambda s:(-s['sc'],0 if s['main']=='Pernem' else 1,s['id']))
for s in osc[:D['M']['nSC']]: s['res']='SC'
for s in S: print(s['id'],s['name'],s['taluka'],s['pop'],s['dev'],s['res'],s['km2'],s['parts'])
D['S']=S;D['M']['devRange']=[min(s['dev'] for s in S),max(s['dev'] for s in S)]
json.dump(D,open('/tmp/build/data.json','w'),separators=(',',':'))

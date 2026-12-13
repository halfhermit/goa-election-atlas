# Rebuild 40-seat outlines from whole villages, using verified village->seat corrections.
import json,shapefile,math,csv,collections
from shapely.geometry import shape
from shapely.ops import unary_union
R='/home/user/goa-election-atlas/data/'
v=json.load(open('/tmp/geo/vb/ga/ga.geojson'))
V=[(f['properties'],shape(f['geometry']).buffer(0)) for f in v['features']]
r=shapefile.Reader('/tmp/geo/dm/assembly-constituencies/India_AC')
A={int(rec['AC_NO']):shape(s.__geo_interface__).buffer(0) for rec,s in zip(r.records(),r.shapes()) if rec['ST_NAME']=='GOA' and rec['AC_NO']}
D=json.load(open(R+'data.json'));no={a['name']:a['no'] for a in D['AC']}
STAT={'Pernem','Mapusa','Bicholim','Sanquelim','Valpoi','Ponda','Mormugao','Margao','Curchorem Cacora','Sanguem','Quepem','Cuncolim','Canacona','Panaji'}
# (name, census taluka) -> seat; checked against Assembly factbook village lists / LGD / press (see audit notes)
FIX={('Moitem','Bardez'):'Tivim',('Canca','Bardez'):'Siolim',('Nagoa','Bardez'):'Calangute',('Vadi','Ponda'):'Marcaim',
 ('Sirvoi','Quepem'):'Quepem',('Comproi','Sanguem'):'Sanvordem',('Ansolem','Satari'):'Valpoi',('Sanvorcem','Satari'):'Valpoi',
('Edorem','Satari'):'Poriem',('Corla','Quepem'):'Sanguem',('Carapur','Bicholim'):'Maem',
 ('Oxel','Sanguem'):'Sanguem',('Dongurli','Sanguem'):'Sanguem',('Chicalim','Mormugao'):'Dabolim'}
pieces=collections.defaultdict(list);rows=[];assign=[]
for p,g in V:
    nmv=p['NAME'].strip();tal=p['SUB_DIST']
    ov={k:g.intersection(a).area for k,a in A.items() if g.intersects(a)}
    if not ov: ov={min(A,key=lambda k:A[k].distance(g)):g.area}
    tot=sum(ov.values())
    if p['TYPE']=='Town' and nmv in STAT:
        parts=[(k,a/tot) for k,a in ov.items() if a/tot>0.03]
        top=max(ov,key=ov.get);used=None
        for k,s in parts:
            pc=g.intersection(A[k]).buffer(0);pieces[k].append(pc);used=pc if used is None else used.union(pc)
        rest=g.difference(used)
        if not rest.is_empty: pieces[top].append(rest)
        sh=sorted([[k,round(s*100)] for k,s in parts],key=lambda x:-x[1]);how='town split by 2008 seat outline'
    else:
        k=no[FIX[(nmv,tal)]] if (nmv,tal) in FIX else max(ov,key=ov.get)
        pieces[k].append(g);sh=[[k,100]];how='corrected' if (nmv,tal) in FIX else 'whole village'
    assign.append(sh)
    for k,s in sh: rows.append((nmv,tal,p['TYPE'],k,round(s/100,2),how))
G={k:unary_union(ps).buffer(0.00005).buffer(-0.00005) for k,ps in pieces.items()}
lat0=15.35;kx=math.cos(math.radians(lat0))
old=json.load(open(R+'geo.json'))
allv=unary_union([g for p,g in V]);minx,miny,maxx,maxy=allv.bounds
SC=1000/((maxx-minx)*kx)
def P(x,y): return ((x-minx)*kx*SC,(maxy-y)*SC)
def path(geom,tol):
    g=geom.simplify(tol,preserve_topology=True);polys=[g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]));out=[]
    for pg in polys:
        if pg.geom_type!='Polygon' or pg.area<1e-7: continue
        for ring in [pg.exterior]+list(pg.interiors):
            pts=[P(*c) for c in ring.coords];out.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts[:-1])+'Z')
    return ''.join(out)
print('H',round((maxy-miny)*SC),old['H'])
acs=[]
for k,g in sorted(G.items()):
    c=g.representative_point();cx,cy=P(c.x,c.y)
    acs.append(dict(no=k,d=path(g,0.00025),cx=round(cx),cy=round(cy),km2=round(g.area*(111.32**2)*kx,1)))
old['acs']=acs
for vv,sh in zip(old['vils'],assign): vv['a']=sh
json.dump(old,open(R+'geo.json','w'),separators=(',',':'))
w=csv.writer(open(R+'village_to_ac_estimate.csv','w'));w.writerow(['village_or_town','taluka','type','ac_no_2008','share','method']);w.writerows(rows)
# checks
km=lambda g:g.area*(111.32**2)*kx
print('villages',len(V),'total km2',round(km(allv),1),'sum of village km2',round(sum(km(g) for p,g in V),1))
ov=0
for i,(p,g) in enumerate(V):
    for q,h in V[i+1:]:
        if g.intersects(h): ov+=g.intersection(h).area
print('village overlap km2',round(km_:=ov*(111.32**2)*kx,3))
holes=[pg for pg in (allv.geoms if allv.geom_type=='MultiPolygon' else [allv]) for ring in pg.interiors]
print('interior gaps',len(holes))
acsum=sum(km(g) for g in G.values());print('sum of seat km2',round(acsum,1))

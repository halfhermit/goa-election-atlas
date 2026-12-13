import json,shapefile,math
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
v=json.load(open('/tmp/geo/vb/ga/ga.geojson'))
V=[(f['properties'],shape(f['geometry']).buffer(0)) for f in v['features']]
r=shapefile.Reader('/tmp/geo/dm/assembly-constituencies/India_AC')
A={int(rec['AC_NO']):shape(s.__geo_interface__).buffer(0) for rec,s in zip(r.records(),r.shapes()) if rec['ST_NAME']=='GOA' and rec['AC_NO']}
pieces={k:[] for k in A}; whole=0; split=0
vil_ac=[]
for p,g in V:
    ov={k:g.intersection(a).area for k,a in A.items() if g.intersects(a)}
    tot=g.area; top=max(ov,key=ov.get) if ov else None
    if top is None:
        # nearest AC
        top=min(A,key=lambda k:A[k].distance(g)); ov={top:tot}
    if ov[top]/tot>=0.75:
        pieces[top].append(g); whole+=1; vil_ac.append((p['NAME'].strip(),p['SUB_DIST'],p['TYPE'],top,1.0))
    else:
        split+=1; used=unary_union([])
        for k in ov:
            if ov[k]/tot>0.03:
                pc=g.intersection(A[k]); pieces[k].append(pc); used=used.union(pc)
                vil_ac.append((p['NAME'].strip(),p['SUB_DIST'],p['TYPE'],k,round(ov[k]/tot,2)))
        rest=g.difference(used)
        if not rest.is_empty: pieces[top].append(rest)
print('whole',whole,'split',split)
G={k:unary_union(ps).buffer(0.00005).buffer(-0.00005) for k,ps in pieces.items()}
T={}
for p,g in V: T.setdefault(p['SUB_DIST'],[]).append(g)
TG={k:unary_union(g) for k,g in T.items()}
lat0=15.35; kx=math.cos(math.radians(lat0))
minx,miny,maxx,maxy=unary_union(list(G.values())).bounds
SC=1000/((maxx-minx)*kx)
def P(x,y): return ((x-minx)*kx*SC, (maxy-y)*SC)
def path(geom,tol):
    g=geom.simplify(tol,preserve_topology=True)
    polys=[g] if g.geom_type=='Polygon' else list(getattr(g,'geoms',[]))
    out=[]
    for pg in polys:
        if pg.geom_type!='Polygon' or pg.area<1e-7: continue
        for ring in [pg.exterior]+list(pg.interiors):
            pts=[P(*c) for c in ring.coords]
            out.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts[:-1])+'Z')
    return ''.join(out)
W=1000; H=(maxy-miny)*SC
acs=[]
for k,g in sorted(G.items()):
    c=g.representative_point(); cx,cy=P(c.x,c.y)
    acs.append(dict(no=k,d=path(g,0.00025),cx=round(cx),cy=round(cy),km2=round(g.area*(111.32**2)*kx,1)))
tal=[dict(name=k,d=path(g.boundary.buffer(0) if False else g,0.0004)) for k,g in TG.items()]
vill=path(unary_union([g for p,g in V]).boundary.buffer(0.00001),0.0003) if False else None
# village outlines as one path of boundaries
vl=[]
for p,g in V:
    vl.append(path(g,0.0004))
out=dict(W=W,H=round(H),acs=acs,tal=tal,vil=''.join(vl))
s=json.dumps(out,separators=(',',':'));print(len(s),'bytes; H',H)
for a in acs: print(a['no'],a['km2'],len(a['d']))
json.dump(out,open('/tmp/build/geo.json','w'),separators=(',',':'))
import csv
w=csv.writer(open('/mnt/project-files/goa-website/village_to_ac_estimate.csv','w'));w.writerow(['village_or_town','taluka','type','ac_no_2008','share_of_area']);w.writerows(vil_ac)

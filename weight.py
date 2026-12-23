from draw import *
from extra import extras
from tifinagh import tif
from fixes import fixes
import shapely as sh
import numpy as np

def outlines(shape):
    return [[list(r.coords)[:-1] for r in (poly.exterior,*poly.interiors)] for poly in get_parts(orient_polygons(shape)) if isinstance(poly,Polygon)]
def polygonize(cs):
    return MultiPolygon([Polygon(z[0],z[1:]) for z in cs])
def blend(s1,s2,f):
    return polygonize([[[(x*(1-f)+xx*f,y*(1-f)+yy*f) for (x,y),(xx,yy) in zip(r1,r2)] for r1,r2 in zip(a,b)] for a,b in zip(outlines(s1),outlines(s2))])
def offset_ring(r,dist):
    # Miter straight edges while keeping the outline topology fixed.
    vs=np.array(r)
    e=vs-np.roll(vs,1,axis=0)
    nn=np.linalg.norm(e,axis=1)[:,None]
    normals=np.column_stack((e[:,1],-e[:,0]))/nn
    nxt=np.roll(normals,-1,axis=0)
    m=normals+nxt
    ratio=np.maximum((m*normals).sum(1),.001)[:,None]
    m=m/ratio
    m/=np.maximum(1,np.linalg.norm(m,axis=1)[:,None]/2.45)
    return vs+dist*m

def draw_offset(orig,dist,portion=.92):
    cs=outlines(orig)
    nw=polygonize([[offset_ring(r,dist) for r in z] for z in cs])
    l,t,r,b=orig.bounds;ll,tt,rr,bb=nw.bounds
    if b-t<32:portion=.03
    yscale=1+(max(.80,min(1.26,(b-t)/max(1,bb-tt)))-1)*portion
    xscale=1+(max(.82,min(1.3,(r-l)/max(1,rr-ll)))-1)*.85 if r-l>52 else 1
    return mv(scale(mv(nw,-(ll+rr)/2,-(tt+bb)/2),xscale,yscale),(l+r)/2,(t+b)/2)

def square(new,old):
    """edges that are exactly level or upright in the drawing stay so after the offset"""
    cs=[]
    for z,zo in zip(outlines(new),outlines(old)):
        rs=[]
        for r,ro in zip(z,zo):
            r=[list(p) for p in r];n=len(r)
            for ax in(0,1):
                for i in range(n):
                    if abs(ro[i-1][ax]-ro[i][ax])<.02 and abs(r[i-1][ax]-r[i][ax])>1e-6:
                        run=[i-1,i];k=i+1                       # the whole straight run moves together
                        while abs(ro[k%n][ax]-ro[i][ax])<.02 and len(run)<n:run.append(k%n);k+=1
                        a=sum(r[j][ax] for j in run)/len(run)
                        for j in run:r[j][ax]=a
            rs.append(r)
        cs.append(rs)
    return polygonize(cs)
def countpts(shape):
    return [[len(r) for r in z] for z in outlines(shape)]
def valid(shp,orig):
    if not shp.is_valid or countpts(shp)!=countpts(orig):return False
    for z,v in zip(outlines(shp),outlines(orig)):
        for a,b in zip(z,v):
            if Polygon(a).area<Polygon(b).area*.13:return False
            for i in range(len(a)):
                x1,y1=a[i-1]; x2,y2=a[i];u1,v1=b[i-1];u2,v2=b[i]
                if (x2-x1)*(u2-u1)+(y2-y1)*(v2-v1) < .04:return False
    return True

def weightreg():
    d=fixes(tif(extras(design())))
    d['ⵛ']=p("19 0 82 0 90 26 68 43 46 26 48 19 33 19 22 55 48 75 54 71 50 60 59 46 87 46 94 69 72 86 66 82 48 100 0 62")-pent(68,20,20,19)-pent(72,65,19,18)
    d['«']=combine(d['‹'],mv(d['‹'],35))
    d['»']=mirror(d['«'])
    d['≤']=combine(mv(scale(d['<'],1,.81),0,-2),box(0,83,65,98))
    d['≥']=mirror(d['≤'])
    d['A']=p("0 110 34 0 66 0 100 110 73 90 68 74 32 74 27 90")-p("36.5 55 46.5 20 53.5 20 63.5 55")
    d['æ']=(d['æ']-p("78 44 100 44 102 50 73 59"))
    d['®']=(node(54,50,59,12)-node(54,50,49,12)).union(mv(scale(d['R'],.35),34,22))
    d['®']=mv(scale(d['®'],.68),0,5)
    return OrderedDict((c,orient_polygons(s.simplify(.08,preserve_topology=True))) for c,s in d.items())

def masters(d=None,debug=False):
    if d is None:d=weightreg()
    versions={400:d}
    for weight,t,off in [(300,12.4,-4.38),(700,26.1,2.52)]:
        ref=reference(t)[0]
        ref['W']=mv(upside(ref['M']),0,100-ref['M'].bounds[3])
        ref['M.short']=scale(ref['M'],.86,.849)
        ref['W.short']=upside(ref['M.short'])
        ref['☆']=centered(scale(ref['☆'],.44),58,50)
        ref.update({'ⵔ':ref['O'],'ⴰ':mv(scale(ref['O'],.545),0,45.5),'o':mv(scale(ref['O'],.742,.72),0,28),'c':mv(scale(ref['C'],.742,.72),0,28)})
        out=OrderedDict()
        ratios={}
        for c,s in d.items():
            if c in ref:
                v=orient_polygons(ref[c])
                assert countpts(v)==countpts(s) and v.is_valid and blend(s,v,.5).is_valid,c
            else:
                h=s.bounds[3]-s.bounds[1]
                f=.805 if c.islower() and len(c)==1 else 1
                if c in 'ⴻⵓ' or c in '¶£€¥¢$#÷§&%‰@⁄™°' or c=='.notdef':f=.69
                if c in '½¼¾':f=.42
                if h<71:f=min(f,.41 if h<32 else .61)
                if c in '©®℗':f=.34
                if c in 'ⵡⴼⵅⵟⵥⵖⴱⵀⵙⵛ':f=.78
                if c in 'ⴻⵓⵛ':f=.42 if weight==300 else .55
                if c in '⁰¹²³⁴⁵⁶⁷⁸⁹':f=.47
                if c in 'øØð' or c=='0.slash': f=.52 if weight==700 else .72
                if c=='A' and weight==300: f=.94
                if weight==700:f={'e':.3,'8':.6,'!':.3,'¡':.3,'?':.3,'¿':.3,'A':.75,'I':.75,'ⵏ':.75,'l':.6,'i':.6,'ı':.6,'j':.6,'œ':.35,'æ':.35,'ⴳ':.6}.get(c,f)
                if weight==300:f={'I':.87,'ⵏ':.87,'l':.685,'i':.685,'ı':.685,'j':.685,'L':1.11}.get(c,f)
                for ratio in [1,.9,.8,.7,.6,.5,.4,.3,.2,.1,0]:
                    v=square(draw_offset(s,f*off*ratio),s)
                    if not v.is_valid:v=draw_offset(s,f*off*ratio)
                    if valid(v,s) and v.minimum_clearance>.92 and blend(s,v,.5).is_valid:break
                else:v=s
                if ratio<1:ratios[c]=ratio
            if c=='A' and weight==300:
                v=Polygon(outlines(v)[0][0],[[(46,13),(32,62),(68,62),(54,13)]])
            out[c]=orient_polygons(v)
        if debug:print('adjusted',weight,ratios)
        versions[weight]=out
    for weight,shapes in versions.items():
        for c,s in shapes.items():
            assert s.is_valid,c
            assert countpts(d[c])==countpts(s),c
    return versions

if __name__=='__main__':
    from proof import sheet
    vv=masters(debug=True)
    for w in (300,700):sheet(vv[w],'wt'+str(w),['ABCDEFG','HIJKLMN','OPQRSTU','VWXYZ','0123456789','abcdefghijklm','nopqrstuvwxyz','ⴳⵃⵄⵅⵇⵉⵊⵍⵎⵏⵓⵔ','ⵕⵖⵙⵚⵛⵜⵟⵡⵢⵣⵥ'],1390)

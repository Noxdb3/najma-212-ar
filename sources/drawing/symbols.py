"""Signs, shapes and currency added in 1.1. Straight strokes and pentagons, the same points at every weight.
Units as in the letters: 0 = cap line, 100 = baseline, y grows down."""
from draw import *
from shapely.geometry import Polygon,MultiPolygon,box
from shapely.ops import unary_union
import arabic as ar
T={300:11.4,400:17.4,700:20.6}      # signs are a little lighter than capitals; key 400 is the SemiBold drawing
NEW='₫₦₵№₿₹₺₽√∂∑∏∫∆Ωπ◊↔↕✓✕■□▲▼▶◀♥✦۞٭﴾﴿′″'
def symbols(g,w):
    import align
    t=T[w];h=t/2;fit=align.fity
    P=lambda *q:Polygon(q);M=lambda *q:MultiPolygon([z for s in q for z in get_parts(s)])
    N=g['N'];r=N.bounds[2]+9
    g['№']=M(N,ar.ring(r,10,50,t*.72),box(r+3,74,r+47,74+t*.62))
    B=g['B'];l=B.bounds[0]+15;u=t*.66
    g['₿']=M(B,*[box(l+k,y,l+k+u,y+18) for k in(0,24) for y in(-13,95)])
    # naira and cedi: N with two bars, C with an upright one
    b=t*.5;l,_,q,_=N.bounds;g['₦']=M(N,box(l-10,36-b/2,q+10,36+b/2),box(l-10,64-b/2,q+10,64+b/2))
    q=scale(MultiPolygon([z for y in get_parts(g['đ']) for z in get_parts(y.buffer({300:.5,400:1.1,700:2.}[w],join_style=2,mitre_limit=20))]),.8,.8);q=mv(q,-q.bounds[0],-6-q.bounds[1]);g['₫']=M(q,box(2,100-t*.62,q.bounds[2]-2,100))      # dong: a raised đ on a line
    C=g['C'];x=54-u/2;g['₵']=M(C,box(x,-13,x+u,113))
    g['₽']=M(g['P'],box(g['P'].bounds[0]-12,71,g['P'].bounds[0]+44,71+t*.72))
    q=t*.8;g['₹']=fit(M(ar.st([(6,q/2),(40,q/2),(57,32),(40,62),(8,62),(58,106)],q,ar.PLUMB,ar.FLAT),box(2,32-q*.4,80,32+q*.4),box(36,0,80,q)),0,100)
    g['₺']=fit(M(ar.st([(24,0),(24,100-h),(50,100-h),(74,60)],t,ar.FLAT,ar.FLAT),ar.st([(0,50),(56,24)],t*.72,ar.PLUMB,ar.PLUMB),ar.st([(0,72),(56,46)],t*.72,ar.PLUMB,ar.PLUMB)),0,100)
    g['√']=fit(ar.st([(0,60),(17,52),(38,96),(68,h),(104,h)],t*.94,None,ar.PLUMB),-4,100)
    ring=lambda x,y,s,k,q:ar.loop([(x+a*s/100,y+b*k/100) for a,b in ar.PENT],q)
    g['∂']=M(ring(0,36,72,64,t*.94),ar.st([(63,72),(50,h),(12,h)],t*.94,ar.FLAT,(5,-12)))
    g['∑']=fit(ar.st([(82,h),(14,h),(47,50),(14,100-h),(82,100-h)],t,ar.PLUMB,ar.PLUMB),0,100)
    g['∏']=M(box(-10,0,86,t),box(4,h,4+t,100),box(72-t,h,72,100))
    g['∫']=ar.st([(62,9),(46,-6),(32,8),(32,100),(18,114),(2,99)],t*.94,ar.PLUMB,ar.PLUMB)
    g['∆']=ar.loop([(47,0),(94,100),(0,100)],t*.92)
    g['Ω']=M(ar.st([(34,100-h),(8,44),(31,h),(75,h),(98,44),(72,100-h)],t,ar.FLAT,ar.FLAT),box(0,100-t*.9,34+t*.3,100),box(72-t*.3,100-t*.9,106,100))
    g['π']=M(box(-4,28,82,28+t*.94),box(12,36,12+t*.94,100),box(66-t*.94,36,66,100))
    g['◊']=ar.loop([(33,0),(66,50),(33,100),(0,50)],t*.84)
    a=g['→'];b=g['←'];a=mv(a,-a.bounds[0]+{300:34,400:46,700:60}[w]);b=mv(b,-b.bounds[0])
    g['↔']=M(b,a);q=af.rotate(g['↔'],90,origin=(65,52));g['↕']=fit(scale(mv(q,-q.bounds[0],-q.bounds[1]),.94,.94),-10,110)
    g['✓']=fit(ar.st([(0,58),(29,90),(82,12)],t*1.1,None,None),6,96)
    c=g['×'];g['✕']=fit(scale(c,1.36,1.36),8,92)
    g['■']=box(0,12,80,92);g['□']=ar.loop([(0,12),(80,12),(80,92),(0,92)],t*.9)
    g['▲']=P((46,10),(92,92),(0,92));g['▼']=P((0,12),(92,12),(46,94));g['▶']=P((0,6),(82,52),(0,98));g['◀']=P((82,6),(82,98),(0,52))
    g['♥']=P((46,98),(0,47),(9,14),(32,8),(46,25),(60,8),(83,14),(92,47))
    g['✦']=Polygon([(50+(50 if k%2==0 else 15)*math.sin(k*math.pi/4),52-(50 if k%2==0 else 15)*math.cos(k*math.pi/4)) for k in range(8)])
    R=54;ri=R*math.cos(math.pi/4)/math.cos(math.pi/8);star=lambda R,ri:[(R0:=(R if k%2==0 else ri),(54+R0*math.sin(k*math.pi/8),52-R0*math.cos(k*math.pi/8)))[1] for k in range(16)]
    e=t*.62/math.cos(math.pi/4);f=(R-e)/R;g['۞']=MultiPolygon([Polygon(star(R,ri),[star(R*f,ri*f)]),pent(54,53,27+t*.25)])
    g['٭']=Polygon([(26+(27 if j%2==0 else 11.4)*math.sin(j*math.pi/5),44-(27 if j%2==0 else 11.4)*math.cos(j*math.pi/5)) for j in range(10)])
    k=t*.7
    g['﴾']=M(ar.st([(50,-4),(26,22),(12,53),(26,84),(50,110)],k,ar.FLAT,ar.FLAT),P((48,33),(60,53),(48,73),(36,53)))
    g['﴿']=mirror(g['﴾'])
    v=t*.95;g['′']=P((v*.55,0),(v*1.55,0),(v*.85,36),(0,36));g['″']=M(g['′'],mv(g['′'],v*1.55+8))
    for c in NEW:g[c]=orient_polygons(g[c])
    return g

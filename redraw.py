"""Letters redrawn after the letter-by-letter review. w: 300, 400 (the SemiBold drawing) or 700. Every shape keeps its points at each weight."""
from draw import *
from shapely.geometry import Polygon,MultiPolygon,LineString
import arabic as ar
from weight import draw_offset,valid
MP=lambda *q:MultiPolygon([z for s in q for z in get_parts(s)])
HALF=(21,-10.5)      # the slanted cut of every upright
def up(x,t,b,w):return Polygon([(x,t+.5*w),(x+w,t),(x+w,b-.5*w),(x,b)])
def redraw(g,w,S,s):
    i={300:0,400:1,700:2}[w];B=S*.94
    # U: two uprights and a flat, bevelled foot, so it never reads as V
    g['U']=ar.st([(S/2,S/4),(S/2,81-S*.12),(S/2+17,100-S/2),(88-S/2-17,100-S/2),(88-S/2,81-S*.12),(88-S/2,S/4)],S,HALF,HALF)
    # P and R stand upright like B D E
    bowl=[(0,0),(62,0),(81,44),(50,69),(0,69)];h=ar.inset(bowl,B);h[0]=(S,h[0][1]);h[4]=(S,h[4][1])
    g['P']=Polygon([(0,0),(62,0),(81,44),(47,71),(S,71),(S,100-.5*S),(0,100)],[ar.inset([(0,0),(62,0),(81,44),(47,71),(0,71)],B)[:0] or [(S,B),*ar.inset([(0,0),(62,0),(81,44),(47,71),(0,71)],B)[1:4],(S,71-B)]])
    f=S*1.25;k=.82;y0=(83+1.24*44+0-(90-100*k))/(k+1.24)      # where the leg leaves the bowl
    d=(81-50)/(69-44);y0=(81+d*44-(90-100*k))/(k+d);x0=90-k*(100-y0)
    g['R']=Polygon([(0,0),(62,0),(81,44),(x0,y0),(90,100),(90-f,100),(90-f-k*31,69),(S,69),(S,100-.5*S),(0,100)],[[(S,B),h[1],h[2],h[3],(S,69-B)]])
    # 7: the diagonal carries the weight of the bar
    f=S*1.1;m=.5125;X=lambda y:85-m*(y-20)
    g['7']=Polygon([(0,0),(91,0),(85,20),(X(100),100),(X(100)-f,100),(X(B)-f,B),(.62*B,B)])
    # r: stem and arm like n
    g['r']=MP(up(0,28,100,s),ar.st([(s*.55,(53,53,57.4)[i]),(s*.55+(31,31,36.5)[i],28)],s*(.93,.93,.88)[i],None,ar.FLAT))
    # signs
    t=(9.3,11.6,11.5)[i];c=g['C'];v=min(c.exterior.coords,key=lambda p:p[0])[1];g['€']=MP(c,box(-9,v-t-19.2,56,v-19.2),box(-9,v-t,50,v))
    t=(8,9.8,11)[i];r=g['Y'].bounds;q=(r[0]+r[2])/2;g['¥']=MP(g['Y'],box(q-34,62-t/2,q+34,62+t/2),box(q-34,81-t/2,q+34,81+t/2))
    q=max(get_parts(g['c'])[0].exterior.coords,key=lambda p:p[1])[0];t=(8,11,13.5)[i];g['¢']=MP(g['c'],box(q-t/2,15,q+t/2,31),box(q-t/2,91,q+t/2,112))
    t=(10,13.5,16)[i];r=g['S'].bounds;q=(r[0]+r[2])/2;g['$']=MP(g['S'],box(q-t/2,-13,q+t/2,5),box(q-t/2,95,q+t/2,113))
    for c,o in(('%',(1.7,1.9,.4)[i]),('‰',(1.7,1.9,.4)[i])):
        z=draw_offset(g[c],o);g[c]=z if valid(z,g[c]) else g[c]
    # level what should be level
    v=[list(p) for p in get_parts(g['ɛ'])[0].exterior.coords[:-1]]
    for j in range(len(v)):
        if abs(v[j-1][1]-v[j][1])<.6:v[j-1][1]=v[j][1]=(v[j-1][1]+v[j][1])/2
    g['ɛ']=Polygon(v)
    if w==700:
        z=draw_offset(g['§'],-1.3);g['§']=z if valid(z,g['§']) else g['§']
        for o in(-1.8,-1.4,-1.):
            z=draw_offset(g['☆'],o)
            if valid(z,g['☆']):g['☆']=z;break
    # đ, ð
    r=g['d'].bounds[2];t=(7.5,9.5,11)[i];g['đ']=MP(g['d'],box(r-s-13,8,r+11,8+t))
    t=(6.5,8.6,8.6)[i];g['ð']=MP(g['o'],ar.st([(19,-12),(48,35)],s*(.88,.84,.74)[i],ar.FLAT,None),ar.st([(13,14),(57,-5)],t,ar.PLUMB,ar.PLUMB))
    # gamma for Amazigh in Latin letters: one ribbon, crossed over a pentagon loop
    def gamma(W,t,H,b,st_,R0,th):
        f=st_*1.07;c=W/2;yw=b-(R0*.8);hw=st_*.5;k=(c-hw)/(yw-t);L=lambda y:k*(y-t)
        ap=b-R0;P=[(c+(x-50)*R0*1.04/100,b-y*R0/100) for x,y in ar.PENT]      # P: bl, br, right, top, left
        def hit(p,q):
            u=ar.unit((0,t),(L(yw),yw));return ar.meet((0,t),u,p,ar.unit(p,q))
        a=hit(P[4],P[3]);n=ar.inset(P,th);vy=t+(c-f)/k
        return Polygon([(0,t),(f,t),(c,vy),(W-f,t),(W,t),(W-a[0],a[1]),P[2],P[1],P[0],P[4],a],[n])
    g['Ɣ']=gamma(84,0,0,100,S,52,min(S*.8,16.5));g['ɣ']=gamma(72,28,0,134,s,46,min(s*.8,14))
    # Tifinagh yaz: arms leave the stem well above and below the middle, so the bar of ⵥ stays free
    for c,a,ww in(('ⵣ',36,(11.5,16.5,19)[i]),('ⵥ',30,(10,13.8,15.2)[i])):
        ch=lambda v:ar.st([v((7,0)),v((15,a-14)),v((50,a)),v((85,a-14)),v((93,0))],ww,ar.FLAT,ar.FLAT);S1=S*(.95 if c=='ⵣ' else .84)
        q=[ch(lambda p:p),ch(lambda p:(p[0],100-p[1])),box(50-S1/2,0,50+S1/2,100)]
        if c=='ⵥ':t=(9,12,12.6)[i];q.append(box(2,50-t/2,98,50+t/2))
        g[c]=MP(*q)
    return g

"""Letters for Hausa, Fulah, Bambara, Dyula, Akan and Yoruba, built on the finished Latin ones.
w: 300, 400 (the SemiBold drawing) or 700. Every shape keeps its points at each weight."""
from draw import *
from shapely.geometry import Polygon,MultiPolygon
import align,arabic as ar
HALF=(21,-10.5)      # the slanted cut of every upright
MP=lambda *q:MultiPolygon([z for s in q for z in get_parts(s)])
def african(g,w):
    i={300:0,400:1,700:2}[w];S,s=align.STEM[w],align.LOW[w]
    ring=lambda c:align.rings(g[c])
    # ɓ ɗ ƙ: the ascender bends over like the top of f
    T=(10.3,16,18.8)[i]
    def bend(l,r,L=46):return[[l,2],[l+16,-10],[l+L,-10],[l+L-.75*T,T-10],[r+3,T-10],[r,T-7]]
    for c,b,k in(('ɓ','b',1),('ɗ','d',5),('ƙ','k',0)):
        R=ring(b);v=R[0][0];p,q=v[k],v[k+1];v[k:k+2]=bend(min(p[0],q[0]),max(p[0],q[0]),46 if c!='ɗ' else 48);g[c]=align.back(R)
    # Ɓ Ɗ Ƙ Ƴ ƴ: a short arm that turns down
    def hook(x,y,d,t,a,b,drop):return ar.st([(x,y+t/2),(x+d*a,y+t/2),(x+d*(a+b),y+drop)],t,ar.PLUMB,HALF)
    t=S*.84
    for c,b in(('Ɓ','B'),('Ɗ','D')):x=g[b].bounds[0]+4;g[c]=MP(g[b],hook(x,0,-1,t,24+t*.35,8,34))
    for c,b in(('Ƙ','K'),('Ƴ','Y')):x=g[b].bounds[2] if c=='Ƴ' else max(p[0] for p in ring('K')[0][0] if p[1]<1);x-=S*.75;g[c]=MP(g[b],hook(x,0,1,t,S*.75+6+t*.35,8,34))
    t=s*.84;x=g['y'].bounds[2]-s*.75;g['ƴ']=MP(g['y'],hook(x,28,1,t,s*.75+4+t*.35,6,27))
    # Ɲ ɲ: the left stem runs down into the tail of ŋ, turned to the left
    for c,b,k,m in(('Ɲ','N',9,S/s),('ɲ','n',10,1)):
        R=ring(b);v=R[0][0];X=v[k][0];tip=((-7.3,-8.7),(-11,-13),(-12.8,-14.9))[i]
        v[k:k+1]=[[X,112],[X-30,134],[X-30+tip[0]*m,134+tip[1]*m]];j=0 if b=='N' else k+3;v[j][1]=100-(S-s)*.6*(b=='N');g[c]=align.back(R)
    # ɔ is c turned round
    g['Ɔ'],g['ɔ']=mirror(g['C']),mirror(g['c']);g['ʼ']=g['’']
    return g

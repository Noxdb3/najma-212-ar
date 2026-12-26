"""One rule for every letter: uprights end in a slanted cut whose tip touches the line, diagonals are cut flat on the line.
Capitals, digits and Tifinagh stand between 0 and 100. Small letters: 28 (x height), -10 (ascender), 134 (descender)."""
from draw import *
from shapely.geometry import Polygon,MultiPolygon,LineString
import arabic as ar
from weight import draw_offset
STEM={300:13.4,400:21.,700:24.8};LOW={300:12.,400:18.,700:21.}      # key 400 is the SemiBold drawing
def rings(s):return [[[list(p) for p in r.coords[:-1]] for r in(q.exterior,*q.interiors)] for q in get_parts(s)]
def back(R):
    o=[Polygon(z[0],z[1:]) for z in R];return o[0] if len(o)==1 else MultiPolygon(o)
def aty(a,b,y):return[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]),y]
def atx(a,b,x):return[x,a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])]
def feet(s,y,far=.6,para=()):
    """spikes past the line y become flat ends; both sides of the stroke keep their own direction"""
    R=rings(s)
    for z in R:
        v=z[0];n=len(v);sg=1 if y>50 else -1
        for i in range(n):
            if (v[i][1]-y)*sg>far:
                a,b=(i-1)%n,(i+1)%n;k,o=(a,b) if (v[a][1]-v[b][1])*sg>0 else (b,a)      # k = knee, o = far end of the outer side
                kk=(k-1)%n if k==a else (k+1)%n;t=aty(v[o],v[i],y)
                if para:p=v[kk];q=[p[0]+(v[i][0]-v[o][0])*(y-p[1])/(v[i][1]-v[o][1]),y]
                else:q=aty(v[kk],v[k],y)
                v[i]=t;v[k]=q
    return back(R)
def drop(s,y):
    """a faceted point at y becomes one flat end"""
    R=rings(s);v=R[0][0];i=min(range(len(v)),key=lambda j:abs(v[j][1]-y));n=len(v);a,b=(i-1)%n,(i+1)%n
    v[a],v[b]=aty(v[a-1],v[a],y),aty(v[(b+1)%n],v[b],y);del v[i];return back(R)
def snap(s,lines,tol=2.7,reach=13):
    R=rings(s)
    for z in R:
        for v in z:
            n=len(v);done=set()
            for i in range(n):
                a,b=v[i-1],v[i];p,q=v[i-2],v[(i+1)%n];dx=abs(a[0]-b[0]);dy=abs(a[1]-b[1])
                if 6<dx<34 and .4<dy/dx<1.1 and abs(p[0]-a[0])<.3 and abs(q[0]-b[0])<.3:   # slanted cut between two uprights
                    up=(p[1]>a[1]);t,o=(a,b) if (a[1]<b[1])==up else (b,a);L=min(lines,key=lambda l:abs(l-t[1]))
                    if abs(L-t[1])<reach:t[1]=L;o[1]=L+(.5*dx if up else -.5*dx);done|={(i-1)%n,i}
            for i in range(n):
                if i in done:continue
                L=min(lines,key=lambda l:abs(l-v[i][1]))
                if abs(L-v[i][1])<tol:v[i][1]=L
    return back(R)
def fity(s,t,b):
    l,T,r,B=s.bounds;return mv(scale(s,1,(b-t)/(B-T)),0,t-T*(b-t)/(B-T))
def zig(w,foot,half,top,bot,k=.76):
    """M: two legs and a valley, all one stroke. The peaks touch the top line."""
    y=top+w
    for _ in range(30):
        s=ar.st([(-foot,bot),(-half,y),(0,y+k*half),(half,y),(foot,bot)],w,ar.FLAT,ar.FLAT);y-=s.bounds[1]-top
    return s
def openend(s,x):
    """C: the lower arm ends in an upright cut instead of a beak"""
    R=rings(s);v=R[0][0];n=len(v);i=max(range(n),key=lambda j:v[j][0]);a,b=(i-1)%n,(i+1)%n
    k,o=(a,b) if v[a][1]<v[b][1] else (b,a);kk=(k-1)%n if k==a else (k+1)%n
    v[k],v[i]=atx(v[kk],v[k],x),atx(v[o],v[i],x);return back(R)
CAPS=string.ascii_uppercase+string.digits+'ÆŒØĐŁÞẞŊ'
def align(g,w):
    S,s=STEM[w],LOW[w]
    for c in 'APR7':g[c]=feet(g[c],100)
    g['K']=feet(snap(g['K'],(0,100)),100,para=(1,));g['k']=feet(snap(g['k'],(-10,28,100)),100)
    for c,t in(('V',0),('v',28)):g[c]=drop(feet(g[c],t),100)
    g['ⴷ']=upside(g['V'])
    g['y']=feet(snap(g['y'],(28,)),134,far=.3) if g['y'].bounds[3]>134.4 else g['y']
    g['M']=mv(zig(S*.96,50,31,0,100));g['W']=upside(g['M']);g['w']=upside(zig(s*.96,39,24.5,0,72));g['w']=mv(g['w'],0,28-g['w'].bounds[1])
    beak=g['C']   # the MOROCCO ligature still joins its Cs with it
    x=[p for p in rings(g['C'])[0][0]];g['C']=openend(g['C'],{300:83.,400:79.5,700:77.}[w]);g['c']=openend(g['c'],{300:62.,400:60.5,700:59.}[w])
    g['€']=openend(g['€'],max(p[0] for p in rings(g['€'])[0][0])-15) if len(get_parts(g['€']))==1 else g['€']
    R=rings(g['f'])
    for v in R[0]:
        for p in v:
            if p[1]<20:p[1]-=9
    g['f']=back(R)
    for c in CAPS:
        if c in g:g[c]=snap(g[c],(0,100))
    g['C.beak']=snap(beak,(0,100))
    g['t']=snap(g['t'],(0,28,100))
    g['f']=snap(g['f'],(28,),tol=4.6);g['t']=snap(g['t'],(28,),tol=4.6)
    for c in 'abcdefghijklmnopqrsuvwxyzıȷßþđħłøæœŋĸſ':
        if c in g:g[c]=snap(g[c],(-10,28,100,134))
    R=rings(g['!'])
    for z in R:
        for v in z:
            i=min(range(len(v)),key=lambda j:v[j][1])
            if v[i][1]<0:
                n=len(v);k=min(((i-1)%n,(i+1)%n),key=lambda j:v[j][1]);v[i][1]=0;v[k][1]=.5*abs(v[i][0]-v[k][0])
    g['!']=back(R)
    if w==700:   # the bold 4 gets the full stem
        from shapely.geometry import LineString
        l=g['4'].intersection(LineString([(-20,90),(200,90)])).bounds;R=rings(g['4'])
        for v in R[0]:
            for p in v:
                if abs(p[0]-l[2])<.6:p[0]+=S-(l[2]-l[0])
        g['4']=back(R)
    e=draw_offset(mirror(scale(g['3'],.76,.72)),(s-S*.74)/2*.8);g['ɛ']=fity(e,28,100)
    import redraw;redraw.redraw(g,w,S,s);g['g']=snap(g['g'],(28,100,134),tol=4.6)
    # small letters inside signs follow the new drawings
    R=rings(g['k'])
    for v in R[0]:
        for p in v:
            if p[1]<20:p[1]+=38
    g['ĸ']=back(R);g['ß']=snap(g['ß'],(0,100),tol=4.5)
    for c,q in(('®','R'),('℗','P'),('©','C')):
        pp=sorted(get_parts(g['©'] if c=='®' else g[c]),key=lambda z:-Polygon(z.exterior).area);b=pp[0].bounds;H=b[3]-b[1];z=scale(g[q],H*.0046,H*.0046);z=draw_offset(z,H*.0085)
        zb=z.bounds;g[c]=MultiPolygon([pp[0],*get_parts(mv(z,(b[0]+b[2])/2-(zb[0]+zb[2])/2+H*.01,(b[1]+b[3])/2-(zb[1]+zb[3])/2))])
    T,M=(draw_offset(scale(g[q],.36,.36),1.6) for q in 'TM');M=mv(M,T.bounds[2]+5-M.bounds[0],T.bounds[1]-M.bounds[1]);T=mv(T,0,-T.bounds[1]);M=mv(M,0,-M.bounds[1]);g['™']=MultiPolygon([*get_parts(T),*get_parts(M)])
    g['µ']=snap(g['µ'],(28,100,134),tol=7,reach=16)
    # Amazigh in Latin letters
    g['Ɛ']=mirror(g['3'])
    q=scale(g['w'],.6,.6);g['ʷ']=mv(draw_offset(q,s*.13),0,-q.bounds[1])
    g['◌']=MultiPolygon([pent(43+33*math.cos(math.pi*k/5),60+33*math.sin(math.pi*k/5),9) for k in range(10)])
    # Tifinagh
    for c in 'ⵅⵍⵏⵄⵜⵎⴳⴹⵃⵇⵊⴼⵖⵡⴽ':g[c]=snap(g[c],(0,100),tol=5.4)
    def ends(s,x,flat=None):
        R=rings(s);v=R[0][0];n=len(v)
        for i in range(n):
            a,b=v[i-1],v[i];p,q=v[i-2],v[(i+1)%n]
            if min(a[0],b[0])>60 and abs(math.hypot(a[0]-b[0],a[1]-b[1])-S)<S*.45 and abs(a[1]-b[1])>abs(a[0]-b[0])*2 and not 30<(a[1]+b[1])/2<70:
                v[i-1],v[i]=atx(p,a,x),atx(q,b,x)
            elif flat and a[1]>84 and b[1]>84:v[i-1],v[i]=aty(p,a,flat),aty(q,b,flat)
        return fity(back(R),0,100)
    g['ⵉ']=ends(g['ⵉ'],70);g['ⵢ']=ends(g['ⵢ'],73,103)
    return g

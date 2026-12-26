"""Najma 212 Arabic. Straight strokes at the star's angles, pentagon bowls and dots.
Every glyph is a list of closed contours with the same points at every weight, so the variable font can blend them.
Units: hundredths of a cap, y grows down, baseline at y=100. x=0 is the left join, x=adv the right join."""
import math
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from shapely import affinity as af,get_parts
W={300:11.6,400:15.6,600:20.,700:25.2}          # stroke
DOT={300:17.5,400:20.5,600:23.5,700:27.}
CUT=(21,-16);STEEP=(6.6,-21.3);BACK=(-12,21);FLAT=(1,0);PLUMB=(0,1)
SB={300:6.5,400:7.7,600:9.,700:10.}       # open side bearing, grows with the stem
# ---------------------------------------------------------------- pen
def unit(a,b):
    L=math.dist(a,b);return((b[0]-a[0])/L,(b[1]-a[1])/L)
def meet(p,u,q,v):
    d=u[0]*v[1]-u[1]*v[0];t=((q[0]-p[0])*v[1]-(q[1]-p[1])*v[0])/d;return(p[0]+u[0]*t,p[1]+u[1]*t)
def st(P,w,a=None,b=None):
    """mitred stroke along P. a, b: direction of the cut at each end, square when None. Always 2n points."""
    P=[tuple(map(float,q)) for q in P];U=[unit(p,q) for p,q in zip(P,P[1:])];side=[]
    for s in(1,-1):
        o=lambda p,u:(p[0]-u[1]*s*w/2,p[1]+u[0]*s*w/2);r=[]
        for e,u,c in((P[0],U[0],a),(P[-1],U[-1],b)):
            c=c or(-u[1],u[0]);r.append(meet(o(e,u),u,e,c))
        side.append([r[0]]+[meet(o(P[i],U[i-1]),U[i-1],o(P[i],U[i]),U[i]) for i in range(1,len(P)-1)]+[r[1]])
    return Polygon(side[0]+side[1][::-1])
def inset(ring,t):
    n=len(ring);c=Polygon(ring).centroid;out=[]
    for i in range(n):
        a,b,d=ring[i-1],ring[i],ring[(i+1)%n];u,v=unit(a,b),unit(b,d)
        def off(p,u):
            m=(-u[1],u[0]);k=1 if (c.x-p[0])*m[0]+(c.y-p[1])*m[1]>0 else -1;return(p[0]+m[0]*t*k,p[1]+m[1]*t*k)
        out.append(meet(off(b,u),u,off(b,v),v))
    return out
def loop(pts,t):return Polygon(pts,[inset(pts,t)])
PENT=((19.098,0),(80.902,0),(100,61.803),(50,100),(0,61.803))
def pent(x,y,s,up=False):return Polygon([(x+(a-50)*s/100,y+((100-b if up else b)-50)*s/100) for a,b in PENT])
def ring(x,y,s,t,up=False):return loop([(x+a*s/100,y+(100-b if up else b)*s/100) for a,b in PENT],t)
def bar(x0,x1,w):return Polygon([(x0,100-w),(x1,100-w),(x1,100),(x0,100)])
# ---------------------------------------------------------------- dots
def dots(kind,x,y,w):
    """kind: 1 2 3, y = centre of the row nearest to the letter; k=-1 stacks upward"""
    s=DOT[w];g=s*.6+1.4
    if kind==0:return[]
    if kind==9:return tta(x,y+s*.5,w)
    if kind==1:return[pent(x,y,s)]
    if kind==2:return[pent(x-g,y,s),pent(x+g,y,s)]
    if kind==3:return[pent(x-g,y,s),pent(x+g,y,s),pent(x,y-s*.98,s)]
    if kind==-3:return[pent(x-g,y,s),pent(x+g,y,s),pent(x,y+s*.98,s)]
def tta(x,y,m,k=1):
    """the small tah of ٹ ڈ ڑ, standing on y"""
    i={300:0,400:1,600:2,700:3}[m];s=(5.4,6.8,8.2,9.4)[i]*k;q=(4.6,5.6,6.4,7.)[i]*k;l=x-19*k
    return[loop([(l,y),(l+33*k,y),(l+40*k,y-22*k),(l+24*k,y-22*k)],q),st([(l+s/2,y-36*k),(l+s/2,y)],s,CUT,FLAT)]
def che(x,y,m):
    s=DOT[m]*.72;return[pent(x-s*.62,y,s),pent(x+s*.62,y,s),pent(x,y+s,s)]
def hz(x,y,k,t):   # hamza, top centre at x,y
    return st([(x+9*k,y),(x-3*k,y),(x-6.4*k,y+11*k),(x+7*k,y+21*k),(x-13*k,y+36*k)],t,None,STEEP)
tip=lambda w:.381*w      # centre of a slanted cut whose tip touches the line
TOP=44           # tooth
Dn=126           # dot row under the line
class G:
    """one glyph: parts, dots, left join, right join (None = open side)"""
    def __init__(s,parts,dts=(),L=False,R=None,sb=(None,None),top=None,bot=None):
        s.parts,s.dots,s.L,s.R,s.sb,s.top,s.bot=list(parts),list(dts),L,R,sb,top,bot
def cup(w,x=0,top=46,e=0):
    k=(90-top)/3.236;v=100-w/2;return st([(x+92+2*e-k,top),(x+92+2*e,v),(x+50+e,v+32),(x+8,v),(x+8+k,top)],w,CUT,CUT)
def fy(q):
    a,t,c,b=q.bounds;return af.translate(af.scale(q,1,100/(b-t),origin=(0,0)),0,-t*100/(b-t))
def heavy(w):return max(0,(w-20)/5.2)      # 0 up to SemiBold, 1 at Bold
def quad(*p):return Polygon(p)
def flat(q,i,y):
    """cut the sharp corner i of a stroke off at height y"""
    v=list(q.exterior.coords)[:-1];a,b=v[i];r=[(a+(e-a)*(b-y)/(b-f),y) for e,f in(v[i-1],v[(i+1)%len(v)])];return Polygon(v[:i]+r+v[i+1:])
def tooth(x,w,top=TOP):return st([(x,top),(x,100)],w,CUT,FLAT)
# ---- each function: (weight) -> {form: G}. d = dot kind, up = dots above
def beh(m,d,up=True):
    w=W[m];b=100-w/2;y=50 if up else Dn;yt=11 if up else Dn;a=70 if abs(d)>1 else 56
    D=lambda x,yy:dots(d,x,yy,m)
    return{'isol':G([st([(136,TOP),(136,72),(113,b),(33,b),(10,72),(10,TOP)],w,CUT,CUT)],D(73,y)),
     'fina':G([st([(127,b),(33,b),(10,72),(10,TOP)],w,None,CUT)],D(70,y),R=126),
     'init':G([st([(a-14,TOP),(a-14,b),(-1,b)],w,CUT)],D(a-18 if abs(d)<2 else a-30,yt),L=True),
     'medi':G([bar(-1,a+3,w),tooth(a/2+1,w)],D(a/2+1,yt),L=True,R=a+2)}
def hah(m,d,up=True):
    w=W[m];b=100-w/2
    iy=(-.5,8) if up else 0
    head=[(12,34),(42,34),(42+(b-34)/.766,b)];X=head[2][0]
    e={300:0,400:3.3,600:7,700:13}[m] if d==1 and not up else {300:3,400:9.7,600:17,700:25}[m] if d==-3 else 0      # a longer join keeps the dots of a letter before it apart
    lift={300:0,400:0,600:1.5,700:5.5}[m];top=lambda x,y:dots(d,x,y-lift,m)
    return{'isol':G([st([(4,40),(94,40),(30,89),(94,138)],w,BACK,STEEP)],top(56,9) if up else dots(d,88,89,m) if d!=-3 else che(108,81,m)),
     'fina':G([st([(16,36),(44,36),(44+(b-36)/.766,b),(56,137),(104,173.8)] if 0 else [(16,38),(44,38),(44+(b-38)/.766,b),(62,b+38.3),(106,b+72)],w,BACK,STEEP),bar(44+(b-38-w/2)/.766,133+e,w)],top(50,8) if up else dots(d,115+4*heavy(w),b+37,m) if d!=-3 else che(131.5,b+27.6,m),R=132+e),
     'init':G([st([*head,(-1,b)],w,BACK)],top(48,3) if up else dots(d,56,Dn,m),L=True),
     'medi':G([st([head[0],head[1],(42+66/.766,100)],w,BACK,FLAT),bar(-1,X+27,w)],top(48,3) if up else dots(d,58,Dn,m),L=True,R=X+26)}
def dal(m,d):
    w=W[m];b=100-w/2;s=st([(18,32),(62,65.6),(62-(b-65.6)*.309,b),(0,b)],w,FLAT,CUT)
    return{'isol':G([s],dots(d,36,4,m)),'fina':G([s,bar(46,85,w)],dots(d,36,4,m),R=84)}
def reh(m,d):
    w=W[m];b=100-w/2
    return{'isol':G([st([(48,46),(61,88),(4,131.5)],w,CUT,STEEP)],dots(d,44,16 if d==1 else 20,m),sb=(3,None)),
     'fina':G([st([(85,b),(58,b),(2,b+42.8)],w,None,STEEP)],dots(d,54,52,m),R=84,sb=(3,None))}
def seen(m,d):
    w=W[m];b=100-w/2;s=37;D=lambda x,y=17:dots(d,x,y,m)
    return{'isol':G([cup(w),st([(92+2*s,TOP),(92+2*s,b),(90,b)],w,CUT),tooth(92+s,w)],D(128)),
     'fina':G([cup(w),bar(88,198,w),tooth(92+s,w),tooth(92+2*s,w)],D(128),R=197),
     'init':G([st([(2*s+18,TOP),(2*s+18,b),(-1,b)],w,CUT),tooth(18+s,w),tooth(18,w)],D(18+s),L=True),
     'medi':G([bar(-1,2*s+38,w),tooth(18+s,w),tooth(18,w),tooth(18+2*s,w)],D(18+s),L=True,R=2*s+37)}
def sadl(x,m):return loop([(x,100),(x+104,100),(x+126,30),(x+88,30)],min(W[m],18.6))
def sad(m,d):
    w=W[m];D=lambda x:dots(d,x,7,m)
    return{'isol':G([cup(w),sadl(86,m),bar(122,188,w)],D(178)),'fina':G([cup(w),sadl(86,m),bar(122,217,w)],D(178),R=216),
     'init':G([bar(-1,126,w),tooth(19,w),sadl(24,m)],D(116),L=True),
     'medi':G([bar(-1,153,w),tooth(19,w),sadl(24,m)],D(116),L=True,R=152)}
def tah(m,d):
    w=W[m]
    def tl(x,sx):   # the counter starts at the stem
        q=sadl(x,m);A,B,C,D=list(q.interiors[0].coords)[:4];s=max(A[0]+1.6,sx)
        return Polygon(q.exterior,[[(s,A[1]),B,C,D,(s,A[1]+(D[1]-A[1])*(s-A[0])/(D[0]-A[0]))]])
    X={300:29.,400:36.5,600:43.,700:43.}[m];stem=lambda x:st([(x,tip(w)),(x,96)],w,CUT,FLAT);D=lambda x:dots(d,x,8,m)
    return{'isol':G([tl(0,X),stem(X),bar(X-5,102,w)],D(92)),'fina':G([tl(0,X),stem(X),bar(X-5,131,w)],D(92),R=130),
     'init':G([bar(-1,108,w),tl(6,X+6),stem(X+6)],D(98),L=True),'medi':G([bar(-1,137,w),tl(6,X+6),stem(X+6)],D(98),L=True,R=136)}
def ain(m,d):
    w=W[m];b=100-w/2;lift={300:0,400:0,600:1.5,700:6.2}[m];D=lambda x,y:dots(d,x,y-lift,m)
    tri=lambda x:loop([(x,24),(x+86,24),(x+61,100),(x+31,100)],min(w,19.5))
    return{'isol':G([st([(78,32),(35,32),(27,58),(62,84.7),(16,119.8),(72,162.6)],w,BACK,STEEP)],D(54,2)),
     'fina':G([tri(16),bar(52,107,w),st([(107,b),(60,b),(22,b+29),(74,b+68.8)],w,None,STEEP)],D(57,2),R=106),
     'init':G([st([(74,36),(34,36),(26,62),(26+(b-62)/.766,b),(-1,b)],w,BACK)],D(50,6),L=True),
     'medi':G([tri(6),bar(-1,95,w)],D(47,2),L=True,R=94)}
def feh(m,d,up=True,q=False):
    w=W[m];h=1.05*heavy(w);b=100-w/2;t=min(w*.88,19);D=lambda x,y:dots(d,x,y,m)
    r={'init':G([quad((-1,100-w),(40,100-w),(49,100),(-1,100)),ring(15+h,32+2*h,68-2*h,t)],D(49,8),L=True),'medi':G([bar(-1,89,w),ring(10,24,68,t)],D(44,0),L=True,R=88)}
    if q:   # the bowl carries on the eye's lower right side
        S=72;R=(60+S,20+.61803*S);u=unit(R,(60+S*.5,20+S));n=(u[1],-u[0]);n=n if n[1]<0 else(-n[0],-n[1])
        o=(R[0]+u[0]*S*.6+n[0]*w/2,R[1]+u[1]*S*.6+n[1]*w/2);vy=o[1]+(o[0]-52)*u[1]/-u[0]
        bowl=st([o,(52,vy),(8,vy-33.7),(8+(vy-33.7-44)*.309,44)],w,None,CUT)
        r['isol']=G([bowl,ring(60,20,S,t)],D(96,-4));r['fina']=G([bowl,ring(60,20,S,t),quad((100,100-w),(139,100-w),(139,100),(85.5,100))],D(96,-4),R=138)
    else:
        bw=lambda x,c:st([(x,b),(33,b),(10,72),(10,TOP)],w,c,CUT)
        r['isol']=G([bw(141.5,(9,w)),ring(112+h,32+2*h,68-2*h,t)],D(146,8));r['fina']=G([bw(146,None),ring(112,24,68,t),bar(140,191,w)],D(146,0),R=190)
    return r
def kaf(m,d=0,gaf=False,fa=False):
    """isolated and final: the upright kaf with its small mark. fa: the slanted Persian and Kufic one"""
    w=W[m];b=100-w/2;k=b/1.532;P=lambda x:[(x,b),(x-k,k*.766),(x,0)];h=-7.4-w*.4
    D=lambda x,y=h:dots(d,x,y,m) if d else []
    ex=lambda x:[st([(x-24,-2.4-w*.2),(x+8,-26.9-w*.2)],w*.62,FLAT,FLAT)] if gaf else []
    r={'init':G([st([(-1,b),*P(88)],w,None,FLAT)],D(44)+ex(58),L=True),'medi':G([st([(-1,b),*P(88)],w,None,FLAT),bar(84,121,w)],D(44)+ex(58),L=True,R=120)}
    if fa:
        base=[st([(10,50),(10,72),(33,b),*P(136)],w,CUT,FLAT)];r['isol']=G(base,ex(106)+D(92));r['fina']=G(base+[bar(132,167,w)],ex(106)+D(92),R=166)
    else:
        up=[st([(116,tip(w)),(116,b),(33,b),(10,72),(10,TOP)],w,CUT,CUT)];mk=[hz(64,25,.94,w*.42+1.2)];r['isol']=G(up,mk+D(56,-4));r['fina']=G(up+[bar(110,143,w)],mk+D(56,-4),R=142)
    return r
def lam(m):
    w=W[m];b=100-w/2;s=st([(88,tip(w)),(88,92),(48,122.5),(8,92),(22,46)],w,CUT,CUT)
    return{'isol':G([s]),'fina':G([s,bar(86,115,w)],R=114),'init':G([st([(36,tip(w)),(36,b),(-1,b)],w,CUT)],L=True),'medi':G([bar(-1,51,w),st([(25,tip(w)),(25,96)],w,CUT,FLAT)],L=True,R=50)}
def meem(m):
    w=W[m];t=min(w*.9,20);s=74;j=.654*w+.2;y=100-w/2-.618*s
    def tail(x,y,s,q):   # outer edge = the ring's upper left edge, carried on down
        A=(x+.19098*s,y);u=unit(A,(x,y+.61803*s));n=(-u[1],u[0]);n=n if n[0]>0 else(-n[0],-n[1]);a=(A[0]+u[0]*s*.62,A[1]+u[1]*s*.62)
        c=(a[0]+n[0]*w/2,a[1]+n[1]*w/2);return st([c,(c[0]+u[0]*q,c[1]+u[1]*q)],w,None,(21,-13))
    return{'isol':G([ring(24,24,80,t),tail(24,24,80,76)]),'fina':G([ring(20,y,s,t),tail(20,y,s,62),bar(20+s-j,121,w)],R=120),
     'init':G([ring(17,y,s,t),bar(-1,17+j,w)],L=True),'medi':G([ring(14,y,s,t),bar(-1,14+j,w),bar(14+s-j,103,w)],L=True,R=102)}
def noon(m,d):
    w=W[m];e=4*heavy(w);y=(55 if d==1 else 50)+7*heavy(w);b={'isol':G([cup(w,e=e)],dots(d,50+e,y,m)),'fina':G([cup(w,e=e),bar(88+2*e,119+2*e,w)],dots(d,50+e,y,m),R=118+2*e)};c=beh(m,d);b['init'],b['medi']=c['init'],c['medi'];return b
def heh(m,d=0):
    w=W[m];t=w*.9;b=100-w/2;D=lambda x,y:dots(d,x,y,m)
    r={'isol':G([ring(0,14,86,t)],D(43,-12)),'fina':G([ring(0,14,86,t),bar(43,105,w)],D(43,-12),R=104)}
    if not d:
        r['init']=G([loop([(20,14),(80,14),(122,46),(105,100),(0,100)] if 0 else [(32,6),(98,6),(136,52),(120,100),(4,100)],min(t,18.5)),st([(60,10),(87,96)],min(w*.8,15.5),FLAT,FLAT),bar(-1,16,w)],L=True)
        r['medi']=G([ring(14,14,76,min(t,19)),ring(20,100-w,64,min(t,17)),bar(-1,105,w)],L=True,R=104)
    return r
def waw(m,top=()):
    w=W[m];t=min(w*.88,20);s=74;x,y=26,28+1.4*heavy(w);b=100-w/2
    R=(x+s,y+.61803*s);u=unit(R,(x+s*.5,y+s));n=(u[1],-u[0]);n=n if n[1]<0 else(-n[0],-n[1])
    def tl(q):   # outer edge = the ring's lower right edge, carried on to the left
        a=(R[0]+u[0]*s*.6,R[1]+u[1]*s*.6);c=(a[0]+n[0]*w/2,a[1]+n[1]*w/2);return st([c,(c[0]+u[0]*q,c[1]+u[1]*q)],w,None,STEEP)
    return{'isol':G([ring(x,y,s,t),tl(56)],top,sb=(3,None)),'fina':G([ring(x,y,s,t),tl(56),quad((70,100-w),(125,100-w),(125,100),(64,100))],top,R=124,sb=(3,None))}
def yeh(m,d,hm=False):
    w=W[m];b=100-w/2;a=[(97,30),(58,60),(102,93.7),(55,129.7),(8,93.7),(10.5,84)]
    z=max(0,(w-18)/7.2);f=[(70-w/1.532,b-w/2),(100,b+23),(58,b+55.2),(5-7*z,b+14.5+4*z),(8.5-7*z,b+2+5*z)]
    h=[hz(66,-14,1,w*.46)] if hm else []
    r={'isol':G([st(a,w,FLAT,CUT)],dots(d,55,129.7+w*.63+3.5+DOT[m]/2,m)+h),'fina':G([st(f,w,FLAT,CUT),quad((70,100-w),(133,100-w),(133,100),(70-w/1.532+(30+w/1.532)*w/(b+23-100+w),100))],dots(d,58,b+55.2+w*.63+3.5+DOT[m]/2,m)+([hz(90,30-(w-15)*.75,1,w*.46)] if hm else []),R=132)}
    c=beh(m,d,False)
    for k in('init','medi'):
        r[k]=c[k]
        if hm:g=c[k];X=.5*(g.parts[-1].bounds[0]+g.parts[-1].bounds[2]) if k=='medi' else g.parts[0].bounds[2]-w/2;g.dots=[hz(X-2,-12,1,w*.46)]
    return r
def alef(m,kind=''):
    w=W[m];b=100-w/2;t=24 if kind in('a','m') else tip(w);x=26 if kind else 10+0
    ex=[hz(x,-29,1,w*.46)] if kind=='a' else [hz(x,117,1,w*.46)] if kind=='i' else [st([(x+20,-5),(x+7,5),(x-7,-5),(x-20,5)],w*.46,PLUMB,PLUMB)] if kind=='m' else []
    return{'isol':G([st([(x,t),(x,100-tip(w))],w,CUT,CUT)],ex),'fina':G([st([(x,t),(x,b),(x+33,b)],w,CUT)],ex,R=x+32)}
def lamalef(m,kind=''):
    w=W[m];b=100-w/2;t=22 if kind in('a','m') else tip(w);l=(12,t);v=(12+(b-t)*.309,b);R=96;x=12
    ex=[hz(x,-31,1,w*.46)] if kind=='a' else [hz(56,115,1,w*.46)] if kind=='i' else [st([(x+20,-8),(x+7,2),(x-7,-8),(x-20,2)],w*.46,PLUMB,PLUMB)] if kind=='m' else []
    return{'isol':G([st([l,v,(R,b),(R,tip(w))],w,CUT,CUT)],ex),'fina':G([st([l,v,(R+27,b)],w,CUT),st([(R,tip(w)),(R,96)],w,CUT,FLAT)],ex,R=R+26)}
def heh2(m):
    """ھ, the heh with two eyes: the first form of ه, on its own and in every position"""
    w=W[m];r=heh(m)['init'];p=r.parts[:2];j=bar(116,151,w)
    return{'isol':G(p),'fina':G(p+[j],R=150),'init':r,'medi':G([*r.parts,j],L=True,R=150)}
def hehgoal(m,ex=()):
    """ہ, the Urdu heh: a ring at the end, a tooth with a small hook under it when it joins on"""
    w=W[m];a=heh(m);b=beh(m,0);t=w*.5+1;hk=lambda x:[st([(x-10,113+t/2),(x+8,113+t/2),(x-5,138)],t,PLUMB,FLAT)]
    r={'isol':a['isol'],'fina':a['fina'],'init':b['init'],'medi':b['medi']};r['init'].dots=hk(41-w/2);r['medi'].dots=hk(29)
    return r
def barree(m,hm=False):
    """ے, the yeh with a long flat tail that runs back to the right"""
    w=W[m];b=100-w/2;h=lambda x,y:[hz(x,y,1,w*.46)] if hm else []
    return{'isol':G([st([(100,46),(62,46),(15,b+38),(106,b+38)],w,BACK,STEEP)],h(80,-1-w*.4)),
     'fina':G([st([(107,b),(56,b),(13,b+38),(106,b+38)],w,None,STEEP)],h(66,41-w*.4),R=106)}
def hamza(m):return{'isol':G([hz(26,38,1.75,W[m]*.86)])}
# ---------------------------------------------------------------- the set
def letters(m):
    A={'ا':alef(m),'أ':alef(m,'a'),'إ':alef(m,'i'),'آ':alef(m,'m'),'ب':beh(m,1,False),'پ':beh(m,-3,False),'ت':beh(m,2),'ث':beh(m,3),
    'ج':hah(m,1,False),'چ':hah(m,-3,False),'ح':hah(m,0),'خ':hah(m,1),'د':dal(m,0),'ذ':dal(m,1),'ر':reh(m,0),'ز':reh(m,1),'ژ':reh(m,3),'س':seen(m,0),'ش':seen(m,3),
    'ص':sad(m,0),'ض':sad(m,1),'ط':tah(m,0),'ظ':tah(m,1),'ع':ain(m,0),'غ':ain(m,1),'ف':feh(m,1),'ڤ':feh(m,3),'ق':feh(m,2,q=True),'ك':kaf(m),'ڭ':kaf(m,3),'گ':kaf(m,0,True,True),
    'ل':lam(m),'م':meem(m),'ن':noon(m,1),'ه':heh(m),'ة':heh(m,2),'و':waw(m),'ؤ':waw(m,[hz(64,-12-W[m]*.52,1,W[m]*.46)]),'ي':yeh(m,2),'ى':yeh(m,0),'ئ':yeh(m,0,True),'ء':hamza(m)}
    z=beh(m,0);A['ى']['init'],A['ى']['medi']=z['init'],z['medi'];A['ک']=kaf(m,fa=True);A['ڨ']=feh(m,3,q=True);A['ی']={'isol':A['ى']['isol'],'fina':A['ى']['fina'],'init':A['ي']['init'],'medi':A['ي']['medi']}
    A['لا']=lamalef(m);A['لأ']=lamalef(m,'a');A['لإ']=lamalef(m,'i');A['لآ']=lamalef(m,'m')
    # Jawi (Malay in Arabic letters): nga, gaf, va, nya and the high hamza
    A['ڠ']=ain(m,3);A['ݢ']=kaf(m,1,fa=True);A['ۏ']=waw(m,dots(1,64,4,m))
    A['ڽ']=noon(m,3);h=4*heavy(W[m])
    for f in('isol','fina'):A['ڽ'][f].dots=dots(3,50+h,{300:20,400:17,600:12.5,700:9}[m],m)      # above the bowl, clear of its two ends
    z=beh(m,-3,False);A['ڽ']['init'],A['ڽ']['medi']=z['init'],z['medi']      # the dots drop below when it joins to the left
    A['ٴ']={'isol':G([hz(26,W[m]*.43,1.75,W[m]*.86)])}      # as large as the hamza on the line, only higher
    # Urdu, and the dotless letters
    A['ٹ']=beh(m,9);A['ڈ']=dal(m,9);A['ڑ']=reh(m,9);A['ں']=noon(m,0);A['ھ']=heh2(m);A['ہ']=hehgoal(m);A['ۃ']={f:heh(m,2)[f] for f in('isol','fina')}
    A['ۂ']=hehgoal(m)
    for f,x,y in(('isol',45,-30),('fina',45,-30),('init',41-W[m]/2,-2),('medi',29,-2)):A['ۂ'][f].dots=[*A['ۂ'][f].dots,hz(x,y,1,W[m]*.46)]
    A['ے']=barree(m);A['ۓ']=barree(m,True);A['ٮ']=beh(m,0);A['ڡ']=feh(m,0);A['ٯ']=feh(m,0,q=True);A['ݣ']=kaf(m,3,fa=True)
    w=W[m];A['ـ']={'isol':G([bar(-1,41,w)],L=True,R=40)}
    q=DOT[m]*.92;cm=lambda y:Polygon([(0,y),(q*.86,y),(q,y-q*.55),(q+8,y-39),(q*.5,y-25),(0,y-q*.62)])   # a comma turned half way round
    A['،']={'isol':G([cm(100)],sb=(9,9))};A['؛']={'isol':G([cm(66),pent(q*.45,100-DOT[m]*.47,DOT[m]*.95)],sb=(9,9))}
    A['؟']={'isol':G([st([(4,40),(18,8),(58,8),(70,34),(32,60),(32,72)][::-1][:0] or [(4,34),(14,10),(54,10),(64,34),(30,56),(30,74)][::-1][::-1] if 0 else [(66,34),(56,9),(18,9),(6,34),(40,56),(40,min(68,90-DOT[m]))],w*.95,CUT,FLAT),pent(40,100-DOT[m]/2,DOT[m])],sb=(8,8))}
    A['ٱ']={k:G(v.parts,[loop([(12,5),(29,-21),(47,-21),(41,5)],2.2+w*.21),Polygon([(2,2.8-w*.21),(24,2.8-w*.21),(24,5),(2,5)])],v.L,v.R) for k,v in alef(m,'a').items()}
    V7=st([(6,tip(w)),(40,92),(74,tip(w))],w,CUT,CUT);V8=st([(6,100),(40,8),(74,100)],w,FLAT,FLAT);vi=lambda q,s:max(range(6),key=lambda i:s*q.exterior.coords[i][1])
    F=lambda *p,**k:{'isol':G(p,sb=(9,9))}
    A['٠']=F(pent(16,62,DOT[m]*1.2));A['١']=F(st([(8,tip(w)),(20,100)],w,CUT,FLAT));A['٢']=F(st([(8,tip(w)),(20,100)],w,CUT,FLAT),st([(52+4*heavy(w),tip(w*.85)),(45+4*heavy(w),36),(12,36)],w*(.92-.1*heavy(w)),CUT,None))
    A['٣']=F(st([(8,tip(w)),(20,100)],w,CUT,FLAT),st([(80+10*heavy(w),tip(w*.85)),(73+10*heavy(w),36),(12,36)],w*(.92-.1*heavy(w)),CUT,None),st([(46.5+5*heavy(w),tip(w*.8)),(43+5*heavy(w),36)],w*(.88-.14*heavy(w)),CUT,FLAT));A['٤']=F(fy(st([(52,10),(16,30),(42,50),(12,72),(52,96)],w*.95,PLUMB,PLUMB)))
    A['٥']=F(ring(0,24,76,w*.95));A['٦']=F(st([(2,w/2),(50,w/2),(50,100-tip(w))],w,BACK,CUT));A['٧']=F(flat(V7,vi(V7,1),100));A['٨']=F(flat(V8,vi(V8,-1),0));A['٩']=F(ring(0,2,66,min(w*.9,19)),quad((66,42.8),(70,100),(70-w,100),(66-w,42.8)))
    A['٪']=F(st([(18,100),(70,2)],w*.9,FLAT,FLAT),pent(18,28,DOT[m]*1.05),pent(70,76,DOT[m]*1.05))
    A['؉']=F(st([(18,100),(70,2)],w*.9,FLAT,FLAT),pent(18,28,DOT[m]*1.05),pent(70,76,DOT[m]*1.05),pent(70+DOT[m]*1.35,76,DOT[m]*1.05))
    A['؍']=F(st([(10,104),(44,50)],w*.8,FLAT,FLAT));A['۔']=F(Polygon([(0,100-w*.85),(34,100-w*.85),(34,100),(0,100)]))
    # Persian and Urdu digits: 4, 5 and 6 have their own shapes
    for a,b in zip('٠١٢٣٧٨٩','۰۱۲۳۷۸۹'):A[b]=A[a]
    v=w*.86;A['۴']=F(st([(8,tip(w)),(20,100)],w,CUT,FLAT),st([(64,tip(v)+1),(34,tip(v)+1),(18,26),(30,48),(66,48)],v,PLUMB,PLUMB))
    A['۵']=F(loop([(42,2),(84,60),(68,100),(42,80),(16,100),(0,60)],w*.86));A['۶']=F(st([(60,w/2),(26,w/2),(12,30),(26,54-w*.2),(62,54-w*.2),(20,100)],w*.92,PLUMB,FLAT))
    A['٫']=F(st([(19,96),(6,120)],w*.8,FLAT,FLAT));A['٬']={'isol':G([cm(28)],sb=(9,9))}
    return A
DIGITS='٠١٢٣٤٥٦٧٨٩٪٫٬۰۱۲۳۴۵۶۷۸۹؉؍۔'
def name(c,f='isol'):
    n='lamalef'+{'لا':'','لأ':'.hamza','لإ':'.hamzabelow','لآ':'.madda'}[c] if len(c)>1 else 'uni%04X'%ord(c)
    return n+('' if f=='isol' else '.'+f)
def marks(m):
    t=W[m]*.5+1.2;s=lambda y:st([(16,y-8),(-14,y+8)],t,PLUMB,PLUMB);d=t+4.6
    h={300:4.4,400:4.8,600:5.2,700:5.6}[m]          # rings stay open at every weight
    def dm(x,k=26):   # the tail carries on the ring's lower right edge
        R=(x+k*.5,-k*.102);u=unit(R,(x,k*.28));n=(-u[1],u[0]);c=(R[0]+u[0]*k*.3+n[0]*h/2,R[1]+u[1]*k*.3+n[1]*h/2)
        return[ring(x-k*.5,-k*.72,k,h),st([c,(c[0]+u[0]*k*.95,c[1]+u[1]*k*.95)],h,None,PLUMB)]
    sh=lambda y:[st([(-17,y-9),(-17,y+3),(-8,y+9),(0,y+3),(0,y-6),(0,y+3),(8,y+9),(17,y+3),(17,y-12)] if 0 else [(-17,y-9),(-9,y+8),(0,y-6),(9,y+8),(17,y-12)],t*(.92-.14*heavy(W[m])),CUT,CUT)]
    return{'fatha':('ً'and'َ',[s(0)]),'kasra':('ِ',[s(0)]),'damma':('ُ',dm(0)),'fathatan':('ً',[s(-d*.75),s(d*.75)]),'kasratan':('ٍ',[s(-d*.75),s(d*.75)]),
     'dammatan':('ٌ',dm(-14,24)+dm(14,24)),'shadda':('ّ',sh(0)),'sukun':('ْ',[ring(-14,-14,28,h,True)]),'supalef':('ٰ',[st([(0,-13),(0,13)],t,CUT,CUT)]),'subalef':('ٖ',[st([(0,-13),(0,13)],t,CUT,CUT)]),'dammainv':('ٗ',[af.rotate(q,180,origin=(0,0)) for q in dm(0)]),
     'smalltah':('ؕ',tta(0,14,m,.8)),'ghunnamark':('٘',[st([(-15,-9),(0,8),(15,-9)],t*.8,PLUMB,PLUMB)]),'threedots':('ۛ',dots(3,0,8,m)),
     'hamzaup':('ٔ',[hz(2,-18,1,W[m]*.46)]),'hamzalow':('ٕ',[hz(2,-18,1,W[m]*.46)]),'maddaup':('ٓ',[st([(20,-5),(7,5),(-7,-5),(-20,5)],W[m]*.46,PLUMB,PLUMB)])}
BELOW=('kasra','kasratan','hamzalow','subalef')
def place(m):
    """-> {glyph: (contour parts, advance, letter, form)}; x shifted so the advance box starts at 0"""
    out={}
    for c,forms in letters(m).items():
        for f,g in forms.items():
            al=g.parts+g.dots;l=min(q.bounds[0] for q in al);r=max(q.bounds[2] for q in al)
            bl=min(q.bounds[0] for q in g.parts);br=max(q.bounds[2] for q in g.parts)
            S=[SB[m] if v is None else v for v in g.sb];dx=0 if g.L else S[0]-min(bl,l+3)
            adv=(g.R if g.R is not None else max(br,r-3)+S[1])+dx
            out[name(c,f)]=([af.translate(q,dx) for q in al],adv,c,f,len(g.parts))
    return out
if __name__=='__main__':
    for m in W:
        for n,(ps,a,c,f,k) in place(m).items():
            for q in ps:
                if not q.is_valid or min(Polygon(r).area for r in[q.exterior,*q.interiors])<20:print(m,n,c,f,'bad part',ps.index(q))
    a,b,c=(place(m) for m in(300,600,700));sig=lambda ps:[[len(r.coords) for r in(q.exterior,*q.interiors)] for q in ps]
    print(len(b),'glyphs; blendable:',all(sig(a[n][0])==sig(b[n][0])==sig(c[n][0]) for n in b))

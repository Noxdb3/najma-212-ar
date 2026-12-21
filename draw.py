"""Najma 212. Design coordinates are in hundredths of a cap, y grows down."""
import math, string, unicodedata
from math import sqrt,cos,sin,pi
from shapely.geometry import Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity as af, orient_polygons, get_parts
from collections import OrderedDict
from functools import lru_cache

def pts(*a):
    if len(a)==1 and isinstance(a[0],str):
        a=[float(n) for n in a[0].replace(',',' ').split()]
    assert len(a)%2==0
    return list(zip(a[::2],a[1::2]))
def p(*a):
    poly=Polygon(pts(*a))
    if not poly.is_valid: raise ValueError(a)
    return poly
def combine(*a): return unary_union(a)
def mv(g,x=0,y=0): return af.translate(g,x,y)
def scale(g,k,ky=None):return af.scale(g,k,k if ky==None else ky,origin=(0,0))
def mirror(g):return mv(scale(g,-1,1),g.bounds[0]+g.bounds[2])
def upside(g):return mv(scale(g,1,-1),0,g.bounds[1]+g.bounds[3])
def reset(g):return mv(g,-g.bounds[0])
def centered(g,x,y):
    l,t,r,b=g.bounds
    return mv(g,x-(l+r)/2,y-(t+b)/2)
def path(w,*a):
    return LineString(pts(*a)).buffer(w/2,cap_style='flat',join_style='mitre')
def pent(x,y,w=20,h=None,up=False):
    h=h if h!=None else w
    shp=p(19.098,0,80.902,0,100,61.803,50,100,0,61.803)
    if up:shp=upside(shp)
    return mv(scale(shp,w/100,h/100),x-w/2,y-h/2)
def diamond(x,y,w,h):
    return p(x-w/2,y,x,y-h/2,x+w/2,y,x,y+h/2)
def node(x,y,r,N=8):return Polygon([(x+r*cos((2*i+1)*pi/N),y+r*sin((2*i+1)*pi/N)) for i in range(N)])

def ix(seg1,seg2):
    (x1,y1),(x2,y2)=seg1
    (x3,y3),(x4,y4)=seg2
    a=x1*y2-y1*x2
    b=x3*y4-y3*x4
    den=(x1-x2)*(y3-y4)-(y1-y2)*(x3-x4)
    return ((a*(x3-x4)-(x1-x2)*b)/den,(a*(y3-y4)-(y1-y2)*b)/den)

def reference(t=21.3):
    # Intersections of the five strips of a slightly tall pentagram.
    a=(sqrt(5)-1)/4
    slope=(1-2*a)*2
    x=100*a
    h=100+2*x
    o=[(50-x,0),(50+x,0),(100,2*x),(50,100),(0,2*x)]
    f=1-t/45.05
    i=[(50+(xx-50)*f,45.05+(yy-45.05)*f) for xx,yy in o]
    out=[(50,-100),(100+h/2,0),(100+x,h),(-x,h),(-h/2,0)]
    # O, C, and the crossing diagonals share the same anchors.
    L=(o[0],o[4]); Li=(i[0],i[4]); R=(o[1],o[2]); Ri=(i[1],i[2])
    D=(o[3],o[4]); Di=(i[3],i[4]); U=(o[2],o[3]); Ui=(i[2],i[3])
    O=Polygon(o,[i])
    C=Polygon(o[:2]+[i[1],i[0],i[4],i[3],i[2]]+o[2:])
    M=Polygon([out[3],ix(L,Di),i[3],ix(R,Ui),out[2],ix(Ri,D),ix(Ri,U),o[3],ix(Li,D),ix(Li,U)])
    M=mv(M,0,-ix(L,Di)[1])
    r=Polygon([ix(L,Ui),o[0],o[1],o[2],ix(U,Di),ix(R,Di),out[2],ix(D,Ui),i[2],i[1],i[0],ix(Li,Ui)])
    star=Polygon([out[0],o[1],out[1],o[2],out[2],o[3],out[3],o[4],out[4],o[0]], [i,[ix(Li,Ri),ix(Li,(i[0],i[1])),ix(Ri,(i[0],i[1]))], [ix(Ui,(i[0],i[1])),ix(R,(i[0],i[1])),ix(R,Ui)], [ix(Ri,Di),ix(Ri,U),ix(Di,U)],[ix(Li,Ui),ix(Li,D),ix(Ui,D)],[ix(Di,(i[0],i[1])),ix(L,(i[0],i[1])),ix(L,Di)]])
    # The upper aperture starts at the outer crossbar.
    star=Polygon(star.exterior,[i,[ix(Li,Ri),ix(Li,(o[0],o[1])),ix(Ri,(o[0],o[1]))],*list(star.interiors)[2:]])
    return {'M':M, 'O':O, 'R':r, 'C':C,'☆':star},ix(L,Di)[1]

def addcaps(g):
    g.update(reference()[0])
    # A crossed bar and two flared feet
    g['A']=p("0 110 34 0 66 0 100 110 73 90 68 74 32 74 27 90")-p("38 55 50 16 62 55")
    g['B']=p("0 100 0 0 63 0 82 28 68 47 88 62 77 100")-p("20 19 52 19 59 30 51 40 20 40")-p("20 59 52 59 65 69 61 81 20 81")
    g['D']=p("0 0 61 0 92 24 92 65 46 100 0 100")-p("21 21 54 21 71 34 71 55 39 79 21 79")
    g['E']=p("0 0 83 0 68 21 21 21 21 40 65 40 52 59 21 59 21 79 68 79 83 100 0 100")
    g['F']=p("0 0 83 0 68 21 21 21 21 42 66 42 52 62 21 62 21 89 0 105")
    g['G']=p("19.098 0 84 0 69 21.3 33.7 21.3 23.7 54 50 74 75 55 48 55 60 38 94 38 99 62 50 100 0 61.8")
    g['H']=p("0 10 21 -6 21 40 65 40 65 10 86 -6 86 90 65 106 65 60 21 60 21 90 0 106")
    g['I']=p("0 10 21 -6 21 90 0 106")
    g['J']=p("14 0 85 0 66 62 16 100 0 87 48 50 57 21 0 21")
    g['K']=p("0 10 21 -6 21 43 59 0 86 0 47 45 91 111 53 83 33 60 21 73 21 90 0 106")
    g['L']=p("0 10 21 -6 21 79 62 79 77 100 0 100")
    g['N']=p("0 106 0 0 20 0 65 63 65 10 86 -6 86 100 66 100 21 37 21 90")
    g['P']=p("0 110 34 0 84 0 99 48 62 76 30 76 26 90")-p("36 56 47 20 69 20 75 40 54 56")
    g['Q']=g['O'].union(p("40 49 67 49 110 114 72 94"))
    g['S']=p("14 0 89 0 74 21 29 21 26 30 78 47 89 81 64 100 0 100 15 79 57 79 65 73 62 63 9 46 3 34")
    g['T']=p("0 0 98 0 83 21 58 21 58 90 37 106 37 21 15 21")
    g['U']=p("0 10 21 -6 21 53 46 72 71 53 71 10 92 -6 92 65 46 100 0 65")
    g['V']=p("0 -7 27 13 50 76 73 13 100 -7 65 89 50 100 35 89")
    g['W']=upside(g['M'])
    g['W']=mv(g['W'],0,100-g['W'].bounds[3])
    g['X']=p("0 0 26 0 49 32 72 0 98 0 62 50 98 100 72 100 49 68 26 100 0 100 36 50")
    g['Y']=p("0 0 26 0 49 33 72 0 98 0 59.5 55 59.5 90 38.5 106 38.5 55")
    g['Z']=p("0 0 88 0 82 20 34 79 73 79 88 100 0 100 6 80 54 21 15 21")
def addfigs(g):
    g['0']=p("17 0 68 0 85 50 68 100 17 100 0 50")-p("32 20 53 20 63 50 53 80 32 80 22 50")
    g['1']=p("0 24 31 0 48 0 48 79 63 79 77 100 0 100 14 79 27 79 27 30 7 46")
    g['2']=p("0 21 15 0 72 0 84 38 31 79 72 79 87 100 0 100 0 77 60 31 57 21")
    g['3']=p("0 0 87 0 81 19 53 40 75 40 86 76 55 100 0 100 15 79 48 79 62 68 59 59 20 59 20 41 46 21 15 21")
    g['4']=p("0 53 34 0 58 0 23 55 51 55 51 36 72 20 72 55 91 55 84 75 72 75 72 90 51 106 51 75 0 75")
    g['5']=p("13 0 88 0 73 21 28 21 24 35 74 35 86 74 52 100 0 100 15 79 45 79 62 66 59 55 0 55")
    g['6']=p("0 42 43 0 73 0 32 40 78 40 87 70 48 100 11 83")-p("25 59 62 59 64 65 45 79 29 72")
    g['7']=p("0 0 91 0 84 22 49 83 17 107 66 21 15 21")
    g['8']=p("13 0 72 0 83 34 65 48 86 64 75 100 11 100 0 64 21 48 2 34")-p("28 18 57 18 60 28 43 41 25 28")-p("43 57 63 72 60 82 26 82 23 72")
    g['9']=mirror(upside(g['6']))
def addlower(g):
    # The lower case follows a 72-unit x height. 
    g['o']=mv(scale(g['O'],.742,.72),0,28)
    g['c']=mv(scale(g['C'],.742,.72),0,28)
    g['a']=p("0 72 14 28 73 28 73 100 56 100 56 88 37 102")-p("19 66 26 44 55 44 55 68 37 82")
    g['b']=p("0 4 18 -10 18 28 60 28 74 72 37 100 0 84")-p("18 44 47 44 55 66 35 81 18 74")
    g['d']=mirror(g['b'])
    g['e']=p("0 72 14 28 60 28 70 59 32 71 41 79 68 70 72 85 37 100")-p("25 44 47 44 49 50 20 59")
    g['f']=p("0 28 13 28 13 11 29 -1 62 -1 50 15 34 15 31 18 31 28 57 28 45 44 31 44 31 91 13 105 13 44 0 44")
    g['g']=p("0 72 14 28 73 28 73 110 44 132 4 132 16 116 38 116 55 103 55 87 37 100")-p("19 66 26 44 55 44 55 67 37 80")
    g['h']=p("0 4 18 -10 18 41 36 27 67 50 67 91 49 105 49 58 36 48 18 62 18 91 0 105")
    g['i']=combine(p("0 39 18 25 18 91 0 105"),pent(9,7,21,20))
    g['j']=combine(p("23 39 41 25 41 112 11 135 0 121 23 103"),pent(32,7,21,20))
    g['k']=p("0 4 18 -10 18 59 45 28 68 28 41 59 72 104 42 90 29 72 18 84 18 91 0 105")
    g['l']=p("0 4 18 -10 18 91 0 105")
    g['m']=p("0 39 18 25 18 40 36 27 57 43 78 27 105 48 105 91 87 105 87 56 78 49 63 60 63 91 45 105 45 56 36 49 18 62 18 91 0 105")
    g['n']=p("0 39 18 25 18 41 36 27 67 50 67 91 49 105 49 58 36 48 18 62 18 91 0 105")
    g['p']=p("0 28 59 28 73 72 37 100 18 86 18 122 0 136")-p("18 44 46 44 54 66 37 79 18 65")
    g['q']=mirror(g['p'])
    g['r']=p("0 39 18 25 18 42 36 28 58 28 46 45 41 45 18 63 18 91 0 105")
    g['s']=mv(scale(g['S'],.75,.72),0,28)
    g['t']=p("0 28 14 28 14 12 32 -2 32 28 57 28 45 44 32 44 32 74 43 83 57 83 45 100 38 100 14 82 14 44 0 44")
    g['u']=p("0 39 18 25 18 69 34 81 50 69 50 39 68 25 68 100 50 100 50 89 34 101 0 76")
    g['v']=mv(scale(g['V'],.75,.72),0,28)
    g['w']=mv(scale(g['W'],.705,.65),0,35)
    g['x']=mv(scale(g['X'],.76,.72),0,28)
    g['y']=p("0 28 19 28 38 68 54 28 73 28 39 112 9 135 28 89")
    g['z']=mv(scale(g['Z'],.75,.72),0,28)
def design():
    g=OrderedDict()
    addcaps(g);addfigs(g);addlower(g)
    return g
if __name__=='__main__':
    g=design()
    for s,shape in g.items():
        if not shape.is_valid:print('invalid',s)
    for s in 'MORC':
        print(s,list(g[s].exterior.coords))
    print('star',g['☆'].area,reference()[1])

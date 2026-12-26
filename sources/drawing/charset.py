from weight import *
# Keys are combining accent characters
acute=p("0 17 15 0 39 0 16 17")
caron=p("0 0 16 0 24 7 32 0 48 0 32 17 16 17")
tilde=p("0 8 16 0 37 6 50 0 50 12 35 20 14 14 0 20")
import arabic as _a
CED=_a.st([(17,0),(17,11),(27,17),(18,27.5),(4,27.5)],8.6,_a.FLAT,_a.PLUMB)
HORN='\u031b'
hook=lambda t:_a.st([(0,t/2),(15,t/2),(18.5,13),(9,18.5),(9,26)],t,_a.PLUMB,_a.FLAT)      # the hook above ả ẻ ỏ
marks={
'\u0300':mirror(acute),'\u0301':acute,'\u0302':upside(caron),'\u0303':tilde,
'\u0304':box(0,0,44,11),'\u0306':p("0 0 13 0 18 6 29 6 34 0 47 0 37 17 10 17"),
'\u0307':pent(0,0,17),'\u0308':combine(pent(0,0,17),pent(25,0,17)),
'\u030a':pent(0,0,30,27)-pent(0,0,12,10),
'\u030b':combine(scale(acute,.72,1),mv(scale(acute,.72,1),22)),
'\u030c':caron,
'\u0327':CED,
'\u0328':p("16 0 30 0 16 12 19 17 34 17 34 27 10 27 2 10"),
'\u0326':p("6 0 25 0 19 15 0 24"),'\u0323':pent(0,0,15),
'\u0331':box(0,0,44,11),'\u0329':box(0,0,11,21),
'\u0309':hook(9),HORN:_a.st([(0,16),(13,16),(17,2)],8.6,_a.PLUMB,_a.FLAT)}
bottom=set('\u0327\u0328\u0326\u0323\u0331\u0329')
spacing=dict(zip("`´ˆ˜¯˘˙¨˚˝ˇ¸˛","\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030a\u030b\u030c\u0327\u0328"))
mapping={}
for i in list(range(0xc0,0x180))+list(range(0x218,0x21c))+list(range(0x1e00,0x1f00))+[0x1e6,0x1e7,0x1f8,0x1f9,0x1a0,0x1a1,0x1af,0x1b0,0x1cd,0x1ce,0x1cf,0x1d0,0x1d1,0x1d2,0x1d3,0x1d4]:
    c=chr(i)
    s=unicodedata.normalize('NFD',c)
    if len(s)==2 and s[1] in marks and s[0] in string.ascii_letters and c not in 'ťľďĽ':
        mapping[c]=s
TWO={}      # Vietnamese letters with two accents: letter -> (the one with its first accent, second accent)
for i in range(0x1ea0,0x1efa):
    a=unicodedata.decomposition(chr(i)).split()
    if len(a)==2 and len(unicodedata.normalize('NFD',chr(i)))==3:TWO[chr(i)]=mapping[chr(i)]=(chr(int(a[0],16)),chr(int(a[1],16)))
def horn(c,s,w):
    """the horn of ơ and ư: a short arm from the upper right corner that turns up"""
    import align
    S=align.STEM[w] if c in 'OU' else align.LOW[w];k=1 if c in 'OU' else .84;t=S*.78;l,T,r,_=s.bounds
    x,y=(l+(r-l)*.809,T+t/2) if c in 'Oo' else (r,T+t/2+S*.14)
    return _a.st([(x-S*.45,y),(x+13*k+t*.4,y),(x+17*k+t*.4,T-11*k)],t,_a.PLUMB,(21,-10.5))
ALT={'uni030C.alt','uni0326.alt','uni0328.alt'}      # as parts: the caron of ď ľ ť Ľ, the turned comma of ģ, the narrower ogonek of į
def getmark(mark,weight):
    if mark=='\u0309':return hook({300:5.8,400:9,700:10.4}[weight])
    m=marks[mark]
    if weight==300:m=draw_offset(m,-1.61)
    if weight==700:m=draw_offset(m,.9)
    return orient_polygons(m)
def anchor(c,s,lower=False):
    l,t,r,b=s.bounds
    x=(l+r)/2
    y=t-7 if not lower else b+7
    if not lower:
        if c in 'CDFEGJLOPTZŁ':x+=4
        if c in 'J':x+=5
        if c in 'R':x=43
        if c in 'Ww':y+=2
        if c in 'Aa':x=x+5 if c=='a' else x
        if c in 'jȷ':x=r-9
        if c in 'hlb':x=l+9
        if c in 'rd':x=r-11
        if c in 'ķk':x=l+10
    else:
        if c=='P':x=l+13
        if c in 'MLAl':y=107
    return x,y
def marked(c,s,mark,weight):
    m=getmark(mark,weight)
    x,y=anchor(c,s,mark in bottom)
    cy=y-(m.bounds[3]-m.bounds[1])/2
    if mark in bottom:cy=y+(m.bounds[3]-m.bounds[1])/2
    if mark in '\u0327\u0328':
        cy-=6.1
        if c in 'nNrkKHhLl':cy=s.bounds[3]+15
    return centered(m,x,cy)
def fitm(s,o):
    import align
    return align.fity(draw_offset(s,o),0,100) if o else s
def fullversions():
    vv=masters()
    for w,g in vv.items():
        # v1.1: the compact R, M, W are the everyday letters; the long ones move to .long (ss01)
        for q in 'RMW':g[q+'.long']=g[q];g[q]=g.pop(q+'.short')
        soft={300:.6,400:1,700:1}[w]
        for q,o in (('M',1.35),('W',1.35),('V',1.1),('v',1.5),('c',1.05),('s',1.05),('x',1.),('z',1.),('w',1.35),('o',.65),('ⵢ',1.),('ⵉ',1.)):   # these were lighter than their neighbours
            for k in (1,.75,.5,.25):
                z=draw_offset(g[q],o*soft*k)
                if valid(z,g[q]):g[q]=z;break
        import align;g=align.align(g,w);vv[w]=g
        def level(s):   # flat tops and feet sit on the lines in every weight
            o=[]
            for q in get_parts(s):
                rr=[]
                for r in(q.exterior,*q.interiors):
                    v=[list(p) for p in r.coords[:-1]];n=len(v)
                    for j in range(n):
                        if abs(v[j-1][1]-v[j][1])<.05:
                            for t in(0,100):
                                if abs(v[j][1]-t)<4.5:v[j-1][1]=v[j][1]=t
                    rr.append(v)
                o.append(Polygon(rr[0],rr[1:]))
            return o[0] if len(o)==1 else MultiPolygon(o)
        for q in 'NKⵍⴽ':g[q]=level(g[q])
        # Tifinagh: small rings get their own stroke, the crossed rings share the outline of ⵔ
        i={300:0,400:1,700:2}[w];R=reference((12.4,21.3,26.1)[i])[0]['O'];pt=((19.098,0),(80.902,0),(100,61.803),(50,100),(0,61.803))
        import arabic as ar
        def rg(x,y,s,h,t):
            return ar.loop([(x+a*s/100,y+b*h/100) for a,b in pt],t)
        h=(9.6,14,13.6)[i]/2;y=(26,28.6,29.6)[i];g['ⵟ']=MultiPolygon([*get_parts(g['ⵎ']),box(6,50-h,75,50+h),box(51-h,y,51+h,100-y)])
        q=fitm(g['ⵎ'],(0,-.8,-1.7)[i]);g['ⵟ']=MultiPolygon([*get_parts(q),box(6,50-h,75,50+h),box(51-h,y,51+h,100-y)])
        tz=(12.5,19,21)[i]      # the bar of ⵚ crosses the upper right side and stops on the line
        g['ⵚ']=MultiPolygon([rg(4,14,92,86,(12.4,19.5,22)[i]),ar.st([((50,49,52)[i],(52,53,50)[i]),(97,0)],(11.5,16.5,17.5)[i],None,ar.FLAT)])
        for q in '«»':
            z=sorted(get_parts(g[q]),key=lambda s:s.bounds[0]);assert len(z)==2;g[q]=MultiPolygon([z[0],mv(z[1],(0,4,7)[i])])
        h0=(14,22,16)[i];hw=(17,24,25)[i];x1=91.3+hw/2;tw_=(16.5,24,25)[i];tail=(lambda y0,x0:Polygon([(x0-tw_/2,y0),(x0+tw_/2,y0),(88+tw_/2,100),(88-tw_/2,100)]))(*((53,56.),(53,54.5),(50,58))[i])
        g['Q']=g['ⵕ']=MultiPolygon([R,tail])
        g['ⴰ']=rg(0,41,60,59,(10,15.4,16.6)[i]);t=(9.4,13.2,14.8)[i];g['ⵓ']=MultiPolygon([rg(0,0,52,47,t),rg(0,53,52,47,t)])
        t=(8,10.8,12)[i];h=(8.5,13.5,15.5)[i];g['ⴻ']=MultiPolygon([rg(0,0,48,37.5,t),rg(0,62.5,48,37.5,t),box(-10,50-h/2,58,50+h/2)])
        t=(8,12.6,14.5)[i];g['ⵯ']=Polygon([(0,0),(t,0),(t,33-t),(42-t,33-t),(42-t,0),(42,0),(42,33),(0,33)])
        t=(8,11.6,12.6)[i];tw=(12.4,20.2,25.6)[i];c=ar.inset(ar.PENT,tw/2);end=ar.meet(c[3],ar.unit(c[3],c[2]),(69+.608*t*.5,85.5-.794*t*.5),(.794,.608));C=ar.st([(58.5,tw/2),c[0],c[4],c[3],end],tw,ar.PLUMB,(.794,.608));t=(7,8.2,8.2)[i];g['ⵛ']=(lambda k:MultiPolygon([C,Polygon([(49,70.2),(49-.309*k,70.2+k),(67.5,84)]),rg(49,0,40,40,t),rg(49,45.5,40,40,t)]))(max(.8,(30.56-1.258*tw)/.764+1.5))
        h=(5.4,6.9,6.7)[i];R2=reference((12.4,19.2,21.2)[i])[0]['O'];g['ⴱ']=(lambda yv:MultiPolygon([R2,box(10,yv-2*h,90,yv)]))(max(R2.interiors[0].coords,key=lambda p:p[0])[1]);g['ⵀ']=MultiPolygon([R2,box(50-h,8,50+h,88)]);g['ⵙ']=MultiPolygon([R,pent(50,46,(17,21,18.5)[i])])
        for c,(root,mk) in mapping.items():
            if mk==HORN:g[c]=MultiPolygon([*get_parts(g[root]),*get_parts(horn(root,g[root],w))]);continue
            if c in TWO:
                L=unicodedata.normalize('NFD',c)[0];m=marked(L,g[L],mk,w)
                if root in 'ÂÊÔĂâêôă':      # the second accent stands on the first
                    f=max(get_parts(g[root]),key=lambda q:-q.bounds[3]).bounds;b=m.bounds;m=mv(m,(f[0]+f[2]-b[0]-b[2])/2,f[1]-4-b[3])
                if root in 'ƠƯơư' and mk not in bottom:      # keep clear of the horn
                    h=get_parts(g[root])[-1]
                    while m.distance(h)<5:m=mv(m,-.5)
                g[c]=MultiPolygon([*get_parts(g[root]),*get_parts(m)]);continue
            base={'i':'ı','j':'ȷ'}.get(root,root) if mk not in bottom else root
            s=g[base]
            if mk=='\u0327' and root in 'GKLNRklnr':mk='\u0326'      # these letters take a comma
            m=marked(base,s,mk,w)
            if c=='ģ':q=scale(g['‘'],.8,.8);m=centered(q,s.bounds[0]+(s.bounds[2]-s.bounds[0])*.55,s.bounds[1]-6-(q.bounds[3]-q.bounds[1])/2);mk='x'
            if mk in '\u0327\u0328':      # the ogonek and the cedilla grow out of the foot
                b=s.bounds;iv=s.intersection(align.LineString([(b[0]-9,b[3]-5),(b[2]+9,b[3]-5)]));iv=max(get_parts(iv),key=lambda q:q.bounds[2]).bounds;q=getmark(mk,w)
                tx=[p[0] for z in get_parts(q) for p in z.exterior.coords if p[1]<q.bounds[1]+1.5];m=mv(q,max((iv[0]+iv[2])/2-(min(tx)+max(tx))/2,iv[0]+.4-min(tx))+({300:3.2 if c=='Į' else 2.3,400:1,700:0}[w] if c in 'Įį' else {300:2,400:.6,700:.4}[w] if c=='ţ' else 0),b[3]-(12 if c in 'ĮįŢ' else 6)-q.bounds[1])
            if c=='į' and w==300:
                m=mv(scale(mv(m,-3.2,0),.94,1),3.2,0)
            if c=='į':g['uni0328.alt']=centered(m,0,111)
            if mk not in '\u0327\u0328' and s.intersects(m):
                m=mv(m,0,s.bounds[3]-m.bounds[1]+1.1)
            g[c]=MultiPolygon(list(get_parts(s))+list(get_parts(m)))
        for c,mk in spacing.items():g[c]=centered(getmark(mk,w),0,10 if mk not in bottom else 115)
        for c,mk in marks.items():g[c]=centered(getmark(c,w),0,-10 if c not in bottom else 111)
        g['uni030C.alt']=centered(scale(g['’'],.69,.72),0,3);g['uni0326.alt']=centered(scale(g['‘'],.8,.8),0,-10)
        for c in 'ďľťĽ':
            base={'ď':'d','ľ':'l','ť':'t','Ľ':'L'}[c]
            s=g[base];xx=s.bounds[2]+16 if c in 'ľď' else 49 if c=='ť' else 38
            m=centered(scale(g['’'],.69,.72),xx,3)
            g[c]=MultiPolygon([*get_parts(s),*get_parts(m)])
        # Additional European Latin forms
        for c,base in [('Ŋ','N'),('ŋ','n')]:
            s=g[base]
            g[c]=s
        g['Ŋ']=p("0 106 0 0 20 0 65 63 65 0 86 0 86 109 56 132 43 116 65 99 21 37 21 90")
        g['ŋ']=p("0 39 18 25 18 41 36 27 67 50 67 112 37 135 26 121 49 103 49 58 36 48 18 62 18 91 0 105")
        g['Ŧ']=combine(g['T'],box(19,40,76,56))
        g['ŧ']=combine(g['t'],box(3,54,49,66))
        g['Ħ']=combine(g['H'],box(-10,17,96,17+(9,11.5,12.5)[i]))
        g['ħ']=combine(g['h'],box(-9,6,40,6+(8,10,11)[i]))
        g['Ĳ']=combine(g['I'],mv(g['J'],42))
        g['ĳ']=MultiPolygon([*get_parts(g['i']),*get_parts(mv(g['j'],26))])
        g['Ŀ']=combine(g['L'],mv(pent(46,45,20)))
        g['ŀ']=combine(g['l'],mv(pent(40,49,18)))
        g['ŉ']=combine(g['’'],mv(g['n'],29))
        g['ſ']=p("0 11 17 -2 48 -2 36 14 22 14 18 17 18 91 0 105")
        for c in 'Ŋŋſ':
            if w!=400:g[c]=draw_offset(g[c],-3.6 if w==300 else 2)
            g[c]=align.snap(g[c],{'Ŋ':(0,100,134),'ŋ':(28,100,134),'ſ':(-10,100)}[c],tol=7)
        import african;african.african(g,w)
        R=align.rings(g['Ŋ']);v=R[0][0];n=len(v);i=min((j for j in range(n) if v[j][0]<12 and v[j][1]>90),key=lambda j:v[j][0]);k=max(((i-1)%n,(i+1)%n),key=lambda j:v[j][1]);v[i][1]=100;v[k][1]=100-.5*abs(v[k][0]-v[i][0]);g['Ŋ']=align.back(R)
        # The tight reference word is a discretionary ligature.
        end=g['M.long'].intersection(LineString([(50,61.80339887498949),(160,61.80339887498949)])).bounds[2]
        g['MOROCCO.logo']=MultiPolygon([mv(g[{'M':'M.long','R':'R.long','C':'C.beak'}.get(c,c)],i*100-(end-100) if i==0 else i*100+.001*i) for i,c in enumerate('MOROCCO')])
        del g['C.beak']
        import symbols;symbols.symbols(g,w)
        for c in g:g[c]=orient_polygons(g[c])
        for n in '0123456789':
            g[n+'.tab']=g[n]
        g['0.slashtab']=g['0.slash']
    # v1.1 weights: the old Regular is the SemiBold, the new Regular sits between it and Light
    L,M=vv[300],vv[400];return {300:L,400:OrderedDict((c,orient_polygons(blend(L[c],M[c],.47))) for c in M),600:M,700:vv[700]}
if __name__=='__main__':
    from proof import sheet
    v=fullversions()
    d=v[400]
    print(len(d),'total glyphs',len(mapping),'accented')
    print('gaps',' '.join(hex(i) for i in range(0x21,0x180) if chr(i) not in d))
    print('MOROCCO',d['MOROCCO.logo'].is_valid)
    for w,g in v.items():
        print(w,'invalid',[(c,sh.is_valid_reason(s)) for c,s in g.items() if not s.is_valid])
        print(w,'compat', [c for c in d if countpts(g[c])!=countpts(d[c])])
    sheet(d,'acc',['ÉÀÇÆÜÈÔÑÁŌ','éèàôùöâòñïÿċ','ĞİŁßŚŠžŵŸļř','ḌḤṢṬẒḍḥṣṭẓ','ĦŦŊĸĲĳťďľŀ','ÂÊÎÔÛÝŴÅØÜ'],1270)

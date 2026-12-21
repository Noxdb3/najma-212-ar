from weight import *
# Keys are combining accent characters
acute=p("0 17 15 0 39 0 16 17")
caron=p("0 0 16 0 24 7 32 0 48 0 32 17 16 17")
tilde=p("0 8 16 0 37 6 50 0 50 12 35 20 14 14 0 20")
marks={
'\u0300':mirror(acute),'\u0301':acute,'\u0302':upside(caron),'\u0303':tilde,
'\u0304':box(0,0,44,11),'\u0306':p("0 0 13 0 18 6 29 6 34 0 47 0 37 17 10 17"),
'\u0307':pent(0,0,17),'\u0308':combine(pent(0,0,17),pent(25,0,17)),
'\u030a':pent(0,0,30,27)-pent(0,0,12,10),
'\u030b':combine(scale(acute,.72,1),mv(scale(acute,.72,1),22)),
'\u030c':caron,
'\u0327':p("11 0 24 0 21 7 29 7 33 20 22 28 0 28 0 19 17 19 20 16 7 16"),
'\u0328':p("16 0 30 0 16 12 19 17 34 17 34 27 10 27 2 10"),
'\u0326':p("6 0 25 0 19 15 0 24"),'\u0323':pent(0,0,15),
'\u0331':box(0,0,44,11)}
bottom=set('\u0327\u0328\u0326\u0323\u0331')
spacing=dict(zip("`´ˆ˜¯˘˙¨˚˝ˇ¸˛","\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030a\u030b\u030c\u0327\u0328"))
mapping={}
for i in list(range(0xc0,0x180))+list(range(0x218,0x21c))+list(range(0x1e00,0x1f00))+[0x1cd,0x1ce,0x1cf,0x1d0,0x1d1,0x1d2,0x1d3,0x1d4]:
    c=chr(i)
    s=unicodedata.normalize('NFD',c)
    if len(s)==2 and s[1] in marks and s[0] in string.ascii_letters and c not in 'ťľďĽ':
        mapping[c]=s
def getmark(mark,weight):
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
        if c in 'R':x=50
        if c in 'Ww':y+=2
        if c in 'Aa':x=x+5 if c=='a' else x
        if c in 'jȷ':x=r-9
        if c in 'hlb':x=l+9
        if c in 'rd':x=r-11
        if c in 'ķk':x=l+10
    else:
        if c=='R':x=30;y=117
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
        if c in 'AEaeuiU' and mark=='\u0328':
            x=s.bounds[2]-13
            cy=s.bounds[3]+14.4
        if c in 'nNrkKHhLl':cy=s.bounds[3]+15
        if c=='R':x=28;cy=128
    return centered(m,x,cy)
def fullversions():
    vv=masters()
    for w,g in vv.items():
        for c,(root,mk) in mapping.items():
            base={'i':'ı','j':'ȷ'}.get(root,root) if mk not in bottom else root
            s=g[base]
            m=marked(base,s,mk,w)
            if s.intersects(m):
                m=mv(m,0,s.bounds[3]-m.bounds[1]+1.1)
            g[c]=MultiPolygon(list(get_parts(s))+list(get_parts(m)))
        for c,mk in spacing.items():g[c]=centered(getmark(mk,w),0,10 if mk not in bottom else 115)
        for c,mk in marks.items():g[c]=centered(getmark(c,w),0,-10 if c not in bottom else 111)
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
        g['Ħ']=combine(g['H'],box(-10,14,96,29))
        g['ħ']=combine(g['h'],box(-9,7,40,20))
        g['ĸ']=p("0 39 18 25 18 59 45 28 68 28 41 59 72 104 42 90 29 72 18 84 18 91 0 105")
        g['Ĳ']=combine(g['I'],mv(g['J'],42))
        g['ĳ']=MultiPolygon([*get_parts(g['i']),*get_parts(mv(g['j'],26))])
        g['Ŀ']=combine(g['L'],mv(pent(46,45,20)))
        g['ŀ']=combine(g['l'],mv(pent(40,49,18)))
        g['ŉ']=combine(g['’'],mv(g['n'],29))
        g['ſ']=p("0 11 17 -2 48 -2 36 14 22 14 18 17 18 91 0 105")
        for c in 'Ŋŋĸſ':
            if w!=400:g[c]=draw_offset(g[c],-3.6 if w==300 else 2)
        # The tight reference word is a discretionary ligature.
        end=g['M'].intersection(LineString([(50,61.80339887498949),(160,61.80339887498949)])).bounds[2]
        g['MOROCCO.logo']=MultiPolygon([mv(g[c],i*100-(end-100) if i==0 else i*100+.001*i) for i,c in enumerate('MOROCCO')])
        for c in g:g[c]=orient_polygons(g[c])
        for n in '0123456789':
            g[n+'.tab']=g[n]
        g['0.slashtab']=g['0.slash']
    return vv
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

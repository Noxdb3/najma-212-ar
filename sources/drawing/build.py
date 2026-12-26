"""Draw Najma 212 and write the editable sources: one UFO per weight and the designspace."""
from fit import *
from collections import defaultdict
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
import ufoLib2
import info
import shapely as sh
dst=Path(__file__).resolve().parents[1]      # the UFOs and the designspace go to sources/
import arabic as ar
family='Najma 212'
stem='Najma212'
sty={300:'Light',400:'Regular',600:'SemiBold',700:'Bold'}
space={'space':430,'uni00A0':430,'enspace':850,'emspace':1700,'thinspace':260,'nbthinspace':260,'figurespace':1020,'hairspace':120,'zerowidthspace':0,'zwnj':0,'zwj':0,'lrm':0,'rlm':0,'uni2028':0,'uni2029':0}
extraMap={32:'space',160:'uni00A0',173:'hyphen',0x2002:'enspace',0x2003:'emspace',0x2007:'figurespace',0x2009:'thinspace',0x200a:'hairspace',0x200b:'zerowidthspace',0x202f:'nbthinspace',0x2010:'hyphen',0x2011:'hyphen',0x200c:'zwnj',0x200d:'zwj',0x200e:'lrm',0x200f:'rlm',0x2028:'uni2028',0x2029:'uni2029'}
def blank(s=None):
    pen=TTGlyphPen(None)
    if s is not None:
        for piece in outlines(s):
            for ring in piece:
                xy=[(round(10*x),round(1000-10*y)) for x,y in ring]
                pen.moveTo(xy[0])
                for v in xy[1:]:pen.lineTo(v)
                pen.closePath()
    return pen.glyph()
def kernfeature(k):
    R,L={},{}
    code=[]
    for axis,tf,label in ((0,R,'R'),(1,L,'L')):
        rules=defaultdict(list)
        for ab,y in k.items():rules[ab[axis]].append((ab[1-axis],y))
        group=defaultdict(list)
        for c,v in rules.items():group[tuple(v)].append(c)
        for i,gl in enumerate(group.values()):
            nm='@'+label+str(i)
            code.append(nm+' = ['+' '.join(nam(c) for c in gl)+'];')
            for c in gl:tf[c]=nm
    done=set()
    pairs=defaultdict(list)
    for (a,b),v in k.items():
        pair=(R[a],L[b])
        if pair not in done:
            pairs[pair[0]].append((pair[1],v));done.add(pair)
    code.append('feature kern { lookupflag IgnoreMarks;')
    for i,(a,items) in enumerate(pairs.items()):
        if i and i%45==0:code.append('subtable;')
        for b,v in items:code.append(f'pos {a} {b} {v};')
    code.append('} kern;')
    return '\n'.join(code)
def arblank(parts,merge):
    """contours: outer clockwise, counters the other way. merge=True removes the overlaps (static fonts)."""
    from shapely.ops import unary_union
    if merge:parts=[q for q in get_parts(unary_union(parts).buffer(0)) if q.area>.5]
    pen=TTGlyphPen(None)
    for q in parts:
        q=orient_polygons(q)
        for ring in (q.exterior,*q.interiors):
            xy=[(round(10*x),round(1000-10*y)) for x,y in list(ring.coords)[:-1]]
            pen.moveTo(xy[0])
            for v in xy[1:]:pen.lineTo(v)
            pen.closePath()
    return pen.glyph()
def edge(parts,up,x0,adv):
    """anchor for a vowel: middle of the part of the letter that is nearest to the vowel"""
    from shapely.ops import unary_union
    s=unary_union(parts);l,t,r,b=s.bounds
    z=s.intersection(box(-400,t,900,t+16) if up else box(-400,b-16,900,b)).bounds
    return (z[0]+z[2])/2,(t if up else b)
DOTTED=(0,0,0)      # middle, top and foot of the dotted circle
def arfeat(w,pl):
    forms=defaultdict(dict)
    for n,(ps,a,c,f,k) in pl.items():forms[c][f]=n
    L=['lookup arinit {','lookup armedi {','lookup arfina {']
    code=[]
    for f in ('init','medi','fina'):
        code.append(f'feature {f} {{ script arab;')
        for c,z in forms.items():
            if len(c)==1 and f in z and 'isol' in z and c!='ـ':code.append(f"  sub {z['isol']} by {z[f]};")
        code.append(f'}} {f};')
    code.append('feature rlig { script arab; lookupflag IgnoreMarks;')
    for lig,a in (('لا','ا'),('لأ','أ'),('لإ','إ'),('لآ','آ')):
        code.append(f"  sub {forms['ل']['init']} {forms[a]['fina']} by {forms[lig]['isol']};")
        code.append(f"  sub {forms['ل']['medi']} {forms[a]['fina']} by {forms[lig]['fina']};")
    code.append('} rlig;')
    mk=ar.marks(w)
    from shapely.ops import unary_union
    for n,(ch,ps) in mk.items():
        l,t,r,b=unary_union(ps).bounds;low=n in ar.BELOW
        code.append(f"markClass uni{ord(ch):04X} <anchor 0 {round(-10*(t-6) if low else -10*(b+6))}> @{'arlow' if low else 'arup'};")
    code.append('feature mark { script arab;')
    for n,(ps,a,c,f,k) in pl.items():
        if c in '،؛؟'+ar.DIGITS:continue
        x,y=edge(ps[:1] if len(c)==2 else ps,True,0,a)
        if len(c)==2:x=min(p[0] for p in ps[0].exterior.coords)+ar.W[w]*.5
        if len(ps)>k:y=min(y,edge(ps,True,0,a)[1])
        u,v=edge(ps,False,0,a)
        if c in 'بپتثٹ' and f in('fina','isol'):x=(min(q.bounds[0] for q in ps[k:])+max(q.bounds[2] for q in ps[k:]))/2      # over the middle of the bowl, where the dots are
        if len(c)==2:      # lam-alef: the lam (right stroke) and the alef (left stroke) each carry their own marks
            q=ps[0] if f=='isol' else ps[1];lx=q.bounds[2]-ar.W[w]*.5;ly=unary_union(ps[:k]).intersection(box(lx-9,-200,lx+9,60)).bounds[1]
            au=lambda x,y,s:f'<anchor {round(10*x)} {round(1000-10*y)}> mark @{s}'
            code.append(f"pos ligature {n} {au(lx,ly,'arup')} {au(lx,100,'arlow')} ligComponent {au(x,y,'arup')} {au(u,v,'arlow')};");continue
        code.append(f'pos base {n} <anchor {round(10*x)} {round(1000-10*y)}> mark @arup <anchor {round(10*u)} {round(1000-10*v)}> mark @arlow;')
    code.append(f'pos base {nam("◌")} <anchor {DOTTED[0]} {DOTTED[1]}> mark @arup <anchor {DOTTED[0]} {DOTTED[2]}> mark @arlow;')
    code.append('} mark;\nfeature mkmk { script arab;')
    for low in (False,True):      # any mark can stand on the one before it, so two never share a place
        for n,(ch,ps) in mk.items():
            if (n in ar.BELOW)!=low:continue
            l,t,r,b=unary_union(ps).bounds
            code.append(f"pos mark uni{ord(ch):04X} <anchor 0 {round(-10*(b if low else t))}> mark @{'arlow' if low else 'arup'};")
    code.append('} mkmk;')
    # the dotted circle also carries Arabic marks in text that is not tagged as Arabic
    code.append(f'feature mark {{ lookup circle {{ pos base {nam("◌")} <anchor {DOTTED[0]} {DOTTED[1]}> mark @arup <anchor {DOTTED[0]} {DOTTED[2]}> mark @arlow; }} circle; }} mark;')
    return '\n'.join(code)
def arkern(pls):
    """space between letters that do not join. a sits left of b on the page, b is typed first."""
    from shapely.geometry import MultiPolygon
    data={w:({n:MultiPolygon([Polygon(p.exterior) for p in v[0]]) for n,v in pl.items()},{n:v[1]*10 for n,v in pl.items()},None) for w,pl in pls.items()}
    base=pls[400];skip='ـ'+ar.DIGITS
    ks=[n for n,v in base.items() if v[2] not in skip]
    left=[n for n in ks if base[n][3] in('isol','init')];right=[n for n in ks if base[n][3] in('isol','fina')]
    km=kernmatrix(data,ks,13);k={}
    for a in left:
        for b in right:
            x=max(-25,km[ks.index(a),ks.index(b)])
            if base[a][2] in '،؛؟' or base[b][2] in '،؛؟':x=max(-8,x)
            if base[a][2]=='ء' and base[b][2] in 'يىئ':x+=7      # room between the hamza and the bowl
            x=round(x)
            if abs(x)>=3:k[b,a]=int(x*10)
    rows=defaultdict(list)
    for (b,a),v in k.items():rows[b].append((a,v))
    code=[];n=0;rg=defaultdict(list)
    for b,r in rows.items():rg[tuple(r)].append(b)
    for r,bs in rg.items():
        byv=defaultdict(list)
        for a,v in r:byv[v].append(a)
        for v,aa in byv.items():code.append(f"  enum pos [{' '.join(bs)}] [{' '.join(aa)}] <{v} 0 {v} 0>;")
    # أُكِّد أُلِّف: a damma on an alef needs room before a shadda
    al=' '.join(n for n in right if base[n][2] in 'اأإآٱ' or len(base[n][2])==2);nx=' '.join(left)
    return 'feature kern { script arab; lookupflag RightToLeft IgnoreMarks;\n  pos space <0 0 110 0>;\n'+'\n'.join(code)+f'\n  lookup uzz {{ lookupflag RightToLeft; pos [{al}]\' <70 0 70 0> [uni064C uni064F] [{nx}] uni0651; }} uzz;\n}} kern;',len(k)
DOTLESS={'iogonek.dotless':'į','uni1ECB.dotless':'ị'}
def dotless(data):
    """į and ị without their dot, for a second accent"""
    g,adv,ofs=data
    for n,c in DOTLESS.items():
        q=sorted(get_parts(g[c]),key=lambda z:z.bounds[3])      # the dot of the i is the part that ends highest
        g[n]=MultiPolygon(q[1:]);adv[n]=adv[c];ofs[n]=ofs[c]
    return data
def feat(data,kern):
    g,adv,ofs=data
    lines=['languagesystem DFLT dflt;','languagesystem latn dflt;','languagesystem tfng dflt;','languagesystem arab dflt;']
    lines+=['''feature dlig {
  sub M O R O C C O by MOROCCO.logo;
  sub M o r o c c o by MOROCCO.logo;
  sub m o r o c c o by MOROCCO.logo;
} dlig;
feature ss02 {
  featureNames {name "Long-leg capitals";};
  sub R by R.long;
  sub M by M.long;
  sub W by W.long;
} ss02;
feature zero {
  sub zero by zero.slash;
  sub zero.tab by zero.slashtab;
} zero;
feature tnum {
  sub zero.slash by zero.slashtab;
''']
    for c in string.digits:lines.append(f'sub {nam(c)} by {nam(c+".tab")};')
    lines+=['} tnum;']
    acc=[m for m in marks if m!=HORN];a=g[HORN].bounds;lines.append(f'markClass {nam(HORN)} <anchor {round(10*a[0])} {round(1000-10*a[3])}> @horn;')
    for m in acc:
        a=g[m].bounds
        center=round((a[0]+a[2])*5)
        y=round(1000-10*(a[1] if m in bottom else a[3]))
        cls='below' if m in bottom else 'above'
        lines.append(f'markClass {nam(m)} <anchor {center} {y}> @{cls};')
    lines.append('feature mark {')
    for c in string.ascii_letters+'ẞØıȷŁłÆæœŒ◌ɛƐɔƆŋŊɲƝɓƁɗƊƙƘƴƳɣƔ':
        x1,y1=anchor(c,g[c]);x2,y2=anchor(c,g[c],True)
        lines.append(f'pos base {nam(c)} <anchor {round(10*x1)} {round(1000-10*y1)}> mark @above <anchor {round(10*x2)} {round(1000-10*y2)}> mark @below;')
    for c,(root,mk) in mapping.items():      # a second accent on a letter that already has one: ẹ́ ą̃ ū́
        dx=ofs[c]-ofs[root];b=g[c].bounds
        x1,y1=anchor(root,g[root]);x2,y2=anchor(root,g[root],True)
        if mk!=HORN:y1=min(y1,b[1]-7)
        y2=max(y2,b[3]+7) if mk in bottom else y2
        lines.append(f'pos base {nam(c)} <anchor {round(10*(x1+dx))} {round(1000-10*y1)}> mark @above <anchor {round(10*(x2+dx))} {round(1000-10*y2)}> mark @below;')
    for c,h in zip('OUou','ƠƯơư'):q=get_parts(g[h])[-1].bounds;lines.append(f'pos base {nam(c)} <anchor {round(10*(q[0]-ofs[h]+ofs[c]))} {round(1000-10*q[3])}> mark @horn;')
    for n,c in DOTLESS.items():
        x1,y1=anchor('ı',g['ı']);x2,y2=anchor('ı',g['ı'],True);dx=g[n].bounds[0]-g['ı'].bounds[0] if c=='ị' else ofs[c]-ofs['ı']
        lines.append(f'pos base {n} <anchor {round(10*(x1+dx))} {round(1000-10*y1)}> mark @above <anchor {round(10*(x2+dx))} {round(1000-10*(g[n].bounds[3]+7))}> mark @below;')
    lines.append('} mark;\nfeature mkmk {')
    for m in acc:      # accents stack away from the letter
        a=g[m].bounds;low=m in bottom
        lines.append(f"pos mark {nam(m)} <anchor {round((a[0]+a[2])*5)} {round(1000-10*(a[3]+7 if low else a[1]-7))}> mark @{'below' if low else 'above'};")
    lines.append('} mkmk;')
    # i and j lose their dot under another accent
    up=' '.join(nam(m) for m in acc if m not in bottom);lo=' '.join(nam(m) for m in acc if m in bottom)
    lines.append(f'''lookup dotless {{ sub i by dotlessi; sub j by {nam('ȷ')}; }} dotless;
lookup dotlessbelow {{ sub {nam('į')} by iogonek.dotless; sub {nam('ị')} by uni1ECB.dotless; }} dotlessbelow;
feature ccmp {{
  sub [i j]' lookup dotless [{up}];
  sub [i j]' lookup dotless [{lo}] [{up}];
  sub [{nam('į')} {nam('ị')}]' lookup dotlessbelow [{up}];
}} ccmp;''')
    lines.append(kern)
    return '\n'.join(lines)
def overlaps(gl):
    """do two filled contours of this glyph share ink?"""
    v,ends=list(gl.coordinates),list(gl.endPtsOfContours) if gl.numberOfContours>0 else []
    q=[Polygon(v[i:j+1]) for i,j in zip([0]+[e+1 for e in ends],ends)]
    ink=[z for z in q if not z.exterior.is_ccw]
    return any(not z.is_valid for z in q) or any(a.intersection(b).area>0 for i,a in enumerate(ink) for b in ink[:i]) if len(ink)>1 else False
def writeufo(w,data,kern,pl,akern):
    """one weight as a UFO: outlines, metrics, characters and OpenType features"""
    g,adv,ofs=data
    style=sty[w]
    glyphs={'.notdef':blank(g['.notdef']),**{n:blank() for n in space}}
    met={'.notdef':adv['.notdef'],**space}
    cm=defaultdict(list)
    for u,n in extraMap.items():cm[n].append(u)
    for c,s in g.items():
        n=nam(c);glyphs[n]=blank(s);met[n]=adv[c]
        if len(c)==1:cm[n].append(ord(c))
    for n,(ps,a,c,f,k) in pl.items():
        glyphs[n]=arblank(ps,False);met[n]=round(a*10)
        if f=='isol' and len(c)==1:cm[n].append(ord(c))
    zero=[nam(m) for m in marks]
    for n,(ch,ps) in ar.marks(w).items():
        u='uni%04X'%ord(ch);glyphs[u]=arblank([mv(q,0,100) for q in ps],False);met[u]=0;cm[u].append(ord(ch));zero.append(u)
    ufo=ufoLib2.Font()
    for n,gl in glyphs.items():
        q=ufo.newGlyph(n);q.width=met[n];q.unicodes=sorted(cm.get(n,[]))
        gl.draw(ReverseContourPen(q.getPen()),None)      # UFO outlines run the other way round
        if overlaps(gl):q.lib['public.truetype.overlap']=True      # variable fonts keep crossing strokes apart
        if n.startswith('lamalef'):q.appendAnchor(dict(name='caret_1',x=round(met[n]/2),y=0))
        if n=='MOROCCO.logo':
            for k in range(1,7):q.appendAnchor(dict(name=f'caret_{k}',x=round(met[n]-10*(7-k)*100),y=0))
    for k,v in info.INFO.items():setattr(ufo.info,k,v)
    ufo.info.styleName=style;ufo.info.openTypeOS2WeightClass=w
    ufo.info.styleMapFamilyName=family if w in(400,700) else family+' '+style
    ufo.info.styleMapStyleName='bold' if w==700 else 'regular'
    ufo.info.postscriptFontName=stem+'-'+style
    ufo.lib['public.glyphOrder']=list(glyphs)
    ufo.lib['public.openTypeCategories']={**{n:'mark' for n in zero},**{n:'ligature' for n in glyphs if n=='MOROCCO.logo' or n.startswith('lamalef')}}
    global DOTTED;l,t,r,b=g['◌'].bounds;DOTTED=(round(5*(l+r)),round(1000-10*t),round(1000-10*b))
    ufo.features.text=feat(data,kern)+'\n'+arfeat(w,pl)+'\n'+akern+'\n'
    return ufo
def build():
    data={w:place(g) for w,g in fullversions().items()}
    kf=kernfeature(kerning(data))
    for d in data.values():dotless(d)
    pls={w:ar.place(w) for w in data};akern,nk=arkern(pls)
    ufos={w:writeufo(w,d,kf,pls[w],akern) for w,d in data.items()}
    # every weight must have the same points and the same overlap flag, or the variable font drops the glyph's weights without a word
    key='public.truetype.overlap'
    for n in ufos[400].keys():
        z=[u[n] for u in ufos.values()];assert len({str([len(c) for c in q]) for q in z})==1,f'{n} does not blend between weights'
        if any(key in q.lib for q in z):
            for q in z:q.lib[key]=True
    ds=DesignSpaceDocument()
    ax=AxisDescriptor()
    ax.name='Weight';ax.tag='wght';ax.minimum=300;ax.default=400;ax.maximum=700
    ds.addAxis(ax)
    for w,d in data.items():
        path=dst/f'{stem}-{sty[w]}.ufo'
        ufos[w].save(path,overwrite=True)
        sd=SourceDescriptor()
        sd.path=str(path);sd.familyName=family;sd.styleName=sty[w];sd.name=stem+'-'+sty[w];sd.location={'Weight':w}
        if w==400:sd.copyInfo=sd.copyLib=sd.copyGroups=sd.copyFeatures=True
        ds.addSource(sd)
        print('Wrote',path.name,flush=True)
    for w,style in [(300,'Light'),(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold')]:
        i=InstanceDescriptor();i.location={'Weight':w}
        i.familyName=family;i.styleName=style;i.name=family+' '+style;i.postScriptFontName=stem+'-'+style;i.filename=f'instance_ufos/{stem}-{style}.ufo'
        i.styleMapFamilyName=family if w in(400,700) else family+' '+style;i.styleMapStyleName='bold' if w==700 else 'regular'
        ds.addInstance(i)
    ds.write(dst/'Najma212.designspace')
if __name__=='__main__':build()

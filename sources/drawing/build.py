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
import parts,groups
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
def kind(c):
    """letters of one script, digits and signs are kerned in groups of their own"""
    return 'tifinagh' if c[0] in TIF+'ⵯ' else 'letter' if c[0].isalpha() and c!='ʼ' else 'digit' if c[0].isdigit() else 'sign'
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
GAP=60      # room between an Arabic letter and its vowel
def arfeat(w,pl,anc):
    """Arabic joining, and the anchors of the letters and vowel marks (added to anc)"""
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
        u=f'uni{ord(ch):04X}'      # any mark can stand on the one before it, so two never share a place
        anc[u]+=[('_bottom',0,-10*t),('bottom',0,-10*b-GAP)] if low else [('_top',0,-10*b),('top',0,-10*t+GAP)]
    for n,(ps,a,c,f,k) in pl.items():
        if c in '،؛؟'+ar.DIGITS:continue
        x,y=edge(ps[:1] if len(c)==2 else ps,True,0,a)
        if len(c)==2:x=min(p[0] for p in ps[0].exterior.coords)+ar.W[w]*.5
        if len(ps)>k:y=min(y,edge(ps,True,0,a)[1])
        u,v=edge(ps,False,0,a)
        if c in 'بپتثٹ' and f in('fina','isol'):x=(min(q.bounds[0] for q in ps[k:])+max(q.bounds[2] for q in ps[k:]))/2      # over the middle of the bowl, where the dots are
        if len(c)==2:      # lam-alef: the lam (right stroke) and the alef (left stroke) each carry their own marks
            q=ps[0] if f=='isol' else ps[1];lx=q.bounds[2]-ar.W[w]*.5;ly=unary_union(ps[:k]).intersection(box(lx-9,-200,lx+9,60)).bounds[1]
            anc[n]+=[('top_1',10*lx,1000-10*ly+GAP),('bottom_1',10*lx,-GAP),('top_2',10*x,1000-10*y+GAP),('bottom_2',10*u,1000-10*v-GAP)];continue
        anc[n]+=[('top',10*x,1000-10*y+GAP),('bottom',10*u,1000-10*v-GAP)]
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
    # أُكِّد أُلِّف: a damma on an alef needs room before a shadda
    al=' '.join(n for n in right if base[n][2] in 'اأإآٱ' or len(base[n][2])==2);nx=' '.join(left)
    return 'feature kern { script arab; lookupflag RightToLeft IgnoreMarks;\n  pos space <0 0 110 0>;\n'+f'  lookup uzz {{ lookupflag RightToLeft; pos [{al}]\' <70 0 70 0> [uni064C uni064F] [{nx}] uni0651; }} uzz;\n}} kern;',k
DOTLESS={'iogonek.dotless':'į','uni1ECB.dotless':'ị'}
def dotless(data):
    """į and ị without their dot, for a second accent"""
    g,adv,ofs=data
    for n,c in DOTLESS.items():
        q=sorted(get_parts(g[c]),key=lambda z:z.bounds[3])      # the dot of the i is the part that ends highest
        g[n]=MultiPolygon(q[1:]);adv[n]=adv[c];ofs[n]=ofs[c]
    return data
def feat(data,anc):
    """Latin features, and the anchors of the letters and accents (added to anc)"""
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
    acc=[m for m in marks if m!=HORN];a=g[HORN].bounds;anc[nam(HORN)].append(('_horn',10*a[0],1000-10*a[3]))
    for m in acc:
        a=g[m].bounds
        x=(a[0]+a[2])*5      # accents stack away from the letter
        anc[nam(m)]+=[('_bottom',x,1000-10*a[1]),('bottom',x,1000-10*(a[3]+7))] if m in bottom else [('_top',x,1000-10*a[3]),('top',x,1000-10*(a[1]-7))]
    def put(n,x1,y1,x2,y2):anc[n]+=[('top',10*x1,1000-10*y1),('bottom',10*x2,1000-10*y2)]
    for c in string.ascii_letters+'ẞØıȷŁłÆæœŒ◌ɛƐɔƆŋŊɲƝɓƁɗƊƙƘƴƳɣƔ':
        x1,y1=anchor(c,g[c]);x2,y2=anchor(c,g[c],True)
        put(nam(c),x1,y1,x2,y2)
    for c,(root,mk) in mapping.items():      # a second accent on a letter that already has one: ẹ́ ą̃ ū́
        dx=ofs[c]-ofs[root];b=g[c].bounds
        x1,y1=anchor(root,g[root]);x2,y2=anchor(root,g[root],True)
        if mk!=HORN:y1=min(y1,b[1]-7)
        y2=max(y2,b[3]+7) if mk in bottom else y2
        put(nam(c),x1+dx,y1,x2+dx,y2)
    for c,h in zip('OUou','ƠƯơư'):q=get_parts(g[h])[-1].bounds;anc[nam(c)].append(('horn',10*(q[0]-ofs[h]+ofs[c]),1000-10*q[3]))
    b=g['◌'].bounds;anc[nam('◌')].append(('horn',10*b[2]-60,1000-10*b[1]-100))
    for n,c in DOTLESS.items():
        x1,y1=anchor('ı',g['ı']);x2,y2=anchor('ı',g['ı'],True);dx=g[n].bounds[0]-g['ı'].bounds[0] if c=='ị' else ofs[c]-ofs['ı']
        put(n,x1+dx,y1,x2+dx,g[n].bounds[3]+7)
    # i and j lose their dot under another accent
    up=' '.join(nam(m) for m in acc if m not in bottom);lo=' '.join(nam(m) for m in acc if m in bottom)
    lines.append(f'''lookup dotless {{ sub i by dotlessi; sub j by {nam('ȷ')}; }} dotless;
lookup dotlessbelow {{ sub {nam('į')} by iogonek.dotless; sub {nam('ị')} by uni1ECB.dotless; }} dotlessbelow;
feature ccmp {{
  sub [i j]' lookup dotless [{up}];
  sub [i j]' lookup dotless [{lo}] [{up}];
  sub [{nam('į')} {nam('ị')}]' lookup dotlessbelow [{up}];
}} ccmp;''')
    return '\n'.join(lines)
def glyphset(w,data,pl):
    """everything one weight draws: contours, widths, characters and the names of the marks"""
    g,adv,ofs=data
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
    zero=[nam(m) for m in (*marks,*sorted(ALT))]
    for n,(ch,ps) in ar.marks(w).items():
        u='uni%04X'%ord(ch);glyphs[u]=arblank([mv(q,0,100) for q in ps],False);met[u]=0;cm[u].append(ord(ch));zero.append(u)
    return {n:parts.rings(q) for n,q in glyphs.items()},met,cm,zero
DOTS={'أ.isol':'hamza','آ.isol':'madda','ب.isol':'dot','ب.init':'dot.init','پ.isol':'threedotsdown','پ.init':'threedotsdown.init','ت.isol':'twodots','ت.init':'twodots.init','ث.isol':'threedots','ث.init':'threedots.init','چ.isol':'threedotsdown.jeem','خ.isol':'dot.hah','ك.isol':'kafsign','ڭ.isol':'kafsign.threedots','گ.init':'gafbar','ڠ.isol':'threedots.hah','ٹ.isol':'smalltah','ٱ.isol':'wasla','ہ.init':'hehgoalhook','ۂ.init':'hehgoalhook.hamza'}
def composites(G,pl):
    """which glyphs are built from parts: {glyph: (parts and offsets, contours left as they are)}, names of the parts that exist only for this"""
    made={};todo={}
    for c,(root,mk) in mapping.items():
        base={'i':'ı','j':'ȷ'}.get(root,root) if mk not in bottom else root
        m={'ģ':'uni0326.alt','į':'uni0328.alt'}[c] if c in 'ģį' else '\u0326' if mk=='\u0327' and root in 'GKLNRklnr' else mk
        todo[nam(c)]=[nam(base)] if mk==HORN else [nam(base),nam(m)]
    for c,b in zip('ďľťĽ','dltL'):todo[nam(c)]=[nam(b),'uni030C.alt']
    for n,c in DOTLESS.items():todo[n]=['dotlessi',todo[nam(c)][1]]
    for c,m in spacing.items():todo[nam(c)]=[nam(m)]
    for c in string.digits:todo[nam(c+'.tab')]=[nam(c)]
    todo['zero.slashtab']=['zero.slash'];todo[nam('Ĳ')]=['I','J'];todo[nam('ĳ')]=['i','j']
    for n,names in todo.items():
        z=parts.split(G,n,names);keep=len(names)==1 and n in map(nam,'ƠơƯư')
        assert z and (keep or not z[1]),f'{n} is not made of {names}'
        made[n]=z
    names={}
    for n,(ps,a,c,f,k) in pl.items():
        if c+'.'+f in DOTS:names[n]='part.'+DOTS[c+'.'+f]
    m,new=parts.arabic(G,pl,names);made.update(m)
    return made,new
def writeufo(w,data,kern,pl,akern,drawn,made,new,cross):
    """one weight as a UFO: parts, outlines, anchors, metrics, kerning and OpenType features"""
    C,met,cm,zero=drawn
    style=sty[w];anc=defaultdict(list)
    code=feat(data,anc)+'\n'+arfeat(w,pl,anc)+'\nfeature kern {\n    # Automatic Code\n} kern;\n'+akern+'\n'
    ufo=ufoLib2.Font()
    for n,rs in C.items():
        q=ufo.newGlyph(n);q.width=met.get(n,0);q.unicodes=sorted(cm.get(n,[]))
        ps,left=made.get(n,([],len(rs)))
        for r in rs[len(rs)-left:]:      # UFO outlines run the other way round
            pen=ReverseContourPen(q.getPen());pen.moveTo(r[0])
            for v in r[1:]:pen.lineTo(v)
            pen.closePath()
        for p,o in ps:q.getPen().addComponent(p,(1,0,0,1,*o[w]))
        if n in cross:q.lib['public.truetype.overlap']=True      # variable fonts keep crossing strokes apart
        for a,x,y in anc.get(n,[]):q.appendAnchor(dict(name=a,x=round(x),y=round(y)))
        if n.startswith('lamalef'):q.appendAnchor(dict(name='caret_1',x=round(met[n]/2),y=0))
        if n=='MOROCCO.logo':
            for k in range(1,7):q.appendAnchor(dict(name=f'caret_{k}',x=round(met[n]-10*(7-k)*100),y=0))
    for k,v in info.INFO.items():setattr(ufo.info,k,v)
    ufo.info.styleName=style;ufo.info.openTypeOS2WeightClass=w
    ufo.info.styleMapFamilyName=family if w in(400,700) else family+' '+style
    ufo.info.styleMapStyleName='bold' if w==700 else 'regular'
    ufo.info.postscriptFontName=stem+'-'+style
    ufo.lib['public.glyphOrder']=list(C)
    ufo.lib['public.skipExportGlyphs']=new+sorted(ALT)
    lig={n for n in C if n=='MOROCCO.logo' or n.startswith('lamalef')}
    ufo.lib['public.openTypeCategories']={n:'mark' if n in zero else 'ligature' if n in lig else 'base' for n in C if n in zero or n in lig or n in anc}
    # parts that run into the letter (ç ą) become one outline in the static fonts
    ufo.lib['com.github.googlei18n.ufo2ft.filters']=[dict(name='decomposeComponents',pre=True,include=sorted(n for n in cross if n in made))]
    # one kerning table for Latin, Tifinagh and signs, so apps that do not split a line by script still kern all of it
    ufo.lib['com.github.googlei18n.ufo2ft.featureWriters']=[dict(module='ufo2ft.featureWriters.kernFeatureWriter2',**{'class':'KernFeatureWriter'}),*(dict(**{'class':c}) for c in('MarkFeatureWriter','GdefFeatureWriter'))]
    ufo.groups.update(kern[0]);ufo.kerning.update(kern[1])
    ufo.features.text=code
    return ufo
def crossing(rs):
    """do two filled contours of this glyph share ink?"""
    q=[Polygon(r) for r in rs]
    ink=[z for z in q if not z.exterior.is_ccw]
    return any(not z.is_valid for z in q) or any(a.intersection(b).area>0 for i,a in enumerate(ink) for b in ink[:i]) if len(ink)>1 else False
def build():
    data={w:place(g) for w,g in fullversions().items()}
    k=kerning(data)
    for d in data.values():dotless(d)
    pls={w:ar.place(w) for w in data};akern,ak=arkern(pls)
    base=pls[400]
    kern=[{**a,**b} for a,b in zip(groups.group(k,nam,kind),groups.group(ak,str,lambda n:'letter' if base[n][2][0].isalpha() else 'sign'))]
    drawn={w:glyphset(w,d,pls[w]) for w,d in data.items()};G={w:z[0] for w,z in drawn.items()}
    # every weight must have the same points and the same overlap flag, or the variable font drops the glyph's weights without a word
    for n in G[400]:assert len({str([len(r) for r in g[n]]) for g in G.values()})==1,f'{n} does not blend between weights'
    made,new=composites(G,pls[400])
    cross={n for g in G.values() for n,r in g.items() if crossing(r)}
    print(len(G[400]),'glyphs,',len(made),'built from parts;',len(kern[0]),'kerning groups,',len(kern[1]),'pairs')
    ufos={w:writeufo(w,d,kern,pls[w],akern,drawn[w],made,new,cross) for w,d in data.items()}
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

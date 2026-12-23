from fit import *
from collections import defaultdict
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools import varLib
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple
import os,sys
import shapely as sh
dst=Path('release')
import arabic as ar
family='Najma 212'
stem='Najma212'
sty={300:'Light',400:'Regular',600:'SemiBold',700:'Bold'}
space={'space':430,'nbspace':430,'enspace':850,'emspace':1700,'thinspace':260,'nbthinspace':260,'figurespace':1020,'hairspace':120,'zerowidthspace':0,'zwnj':0,'zwj':0,'lrm':0,'rlm':0}
extraMap={32:'space',160:'nbspace',173:'hyphen',0x2002:'enspace',0x2003:'emspace',0x2007:'figurespace',0x2009:'thinspace',0x200a:'hairspace',0x200b:'zerowidthspace',0x202f:'nbthinspace',0x2010:'hyphen',0x2011:'hyphen',0x200c:'zwnj',0x200d:'zwj',0x200e:'lrm',0x200f:'rlm'}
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
        if c in 'بپتث' and f in('fina','isol'):x=(min(q.bounds[0] for q in ps[k:])+max(q.bounds[2] for q in ps[k:]))/2      # over the middle of the bowl, where the dots are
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
    for m in marks:
        a=g[m].bounds
        center=round((a[0]+a[2])*5)
        y=round(1000-10*(a[1] if m in bottom else a[3]))
        cls='below' if m in bottom else 'above'
        lines.append(f'markClass {nam(m)} <anchor {center} {y}> @{cls};')
    lines.append('feature mark {')
    for c in string.ascii_letters+'ẞØıȷŁłÆæœŒ◌':
        x1,y1=anchor(c,g[c]);x2,y2=anchor(c,g[c],True)
        lines.append(f'pos base {nam(c)} <anchor {round(10*x1)} {round(1000-10*y1)}> mark @above <anchor {round(10*x2)} {round(1000-10*y2)}> mark @below;')
    lines.append('} mark;')
    lines.append(kern)
    return '\n'.join(lines)
def compileface(w,data,kern,pl,akern,merge=False):
    g,adv,ofs=data
    style=sty[w]
    glyphs={'.notdef':blank(g['.notdef']),**{n:blank() for n in space}}
    met={n:(a,0) for n,a in space.items()}
    cm=dict(extraMap)
    for c,s in g.items():
        n=nam(c)
        gl=blank(sh.unary_union(get_parts(s)) if merge and not s.is_valid else s)
        glyphs[n]=gl
        met[n]=(adv[c],round(s.bounds[0]*10))
        if len(c)==1:cm[ord(c)]=n
    for n,(ps,a,c,f,k) in pl.items():
        gl=arblank(ps,merge);glyphs[n]=gl;met[n]=(round(a*10),min(x for x,y in gl.coordinates))
        if f=='isol' and len(c)==1:cm[ord(c)]=n
    for n,(ch,ps) in ar.marks(w).items():
        gl=arblank([mv(q,0,100) for q in ps],merge);u='uni%04X'%ord(ch);glyphs[u]=gl;met[u]=(0,min(x for x,y in gl.coordinates));cm[ord(ch)]=u
    fb=FontBuilder(1700,isTTF=True)
    fb.setupGlyphOrder(list(glyphs.keys()))
    fb.setupCharacterMap(cm)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(met)
    fb.setupHorizontalHeader(ascent=1510,descent=-800,lineGap=0)
    names={'familyName':family if w in(400,700) else family+' '+style,'styleName':style if w in(400,700) else 'Regular','uniqueFontIdentifier':f'1.100;N212;{stem}-{style}','fullName':family+' '+style,'psName':stem+'-'+style,'version':'Version 1.100','typographicFamily':family,'typographicSubfamily':style,'description':'A geometric display typeface built around the four distinct letters in the supplied Morocco wordmark. Latin, Moroccan Tifinagh and Arabic (beta).'}
    names.update({13: 'Free for personal and commercial use, including logos. No attribution required. Font file resale, redistribution and modification are restricted. See the Najma 212 Free Use License.', 14: 'https://github.com/artpumpkin/najma-212/blob/main/LICENSE.txt'})
    fb.setupNameTable(names)
    fb.setupOS2(version=4,sTypoAscender=1510,sTypoDescender=-800,sTypoLineGap=0,usWinAscent=2000,usWinDescent=1420,usWeightClass=w,usWidthClass=5,fsSelection=(0x80 | (32 if w==700 else 64)),sCapHeight=1000,sxHeight=720,achVendID='N212',fsType=0,usDefaultChar=0,usBreakChar=32,yStrikeoutPosition=460,yStrikeoutSize=94)
    fb.setupPost(underlinePosition=-220,underlineThickness=92)
    fb.setupMaxp()
    font=fb.font
    font['head'].fontRevision=1.1
    font['head'].macStyle=int(w==700)
    font['head'].lowestRecPPEM=8
    font['OS/2'].recalcUnicodeRanges(font)
    font['OS/2'].recalcCodePageRanges(font)
    global DOTTED;l,t,r,b=g['◌'].bounds;DOTTED=(round(5*(l+r)),round(1000-10*t),round(1000-10*b))
    addOpenTypeFeaturesFromString(font,feat(data,kern)+'\n'+arfeat(w,pl)+'\n'+akern)
    return font
def storefont(f,outname):
    f.flavor=None
    f.save(dst/(outname+'.ttf'))
    f.flavor='woff2'
    f.save(dst/(outname+'.woff2'))
    f.flavor=None
def build():
    dst.mkdir(exist_ok=True)
    data={w:place(g) for w,g in fullversions().items()}
    k=kerning(data)
    kf=kernfeature(k)
    print('Generated',len(k),'adjustments',flush=True)
    pls={w:ar.place(w) for w in data};akern,nk=arkern(pls);print('Arabic pairs',nk,flush=True)
    ds=DesignSpaceDocument();mdir=Path('masters');mdir.mkdir(exist_ok=True)
    ax=AxisDescriptor()
    ax.name='Weight';ax.tag='wght';ax.minimum=300;ax.default=400;ax.maximum=700
    ds.addAxis(ax)
    for w,d in data.items():
        name=stem+'-'+sty[w]
        storefont(compileface(w,d,kf,pls[w],akern,True),name)
        font=compileface(w,d,kf,pls[w],akern);font.save(mdir/(name+'.ttf'))
        print('Compiled',name,flush=True)
        sd=SourceDescriptor()
        sd.path=str((mdir/(name+'.ttf')).resolve())
        sd.familyName=family;sd.styleName=sty[w];sd.name=name;sd.location={'Weight':w}
        if w==400:sd.copyInfo=sd.copyLib=sd.copyGroups=sd.copyFeatures=True
        ds.addSource(sd)
    for w,style in [(300,'Light'),(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold')]:
        idsc=InstanceDescriptor();idsc.location={'Weight':w}
        idsc.familyName=family;idsc.styleName=style;idsc.name=family+' '+style;idsc.postScriptFontName=stem+'-'+style
        ds.addInstance(idsc)
    ds.write('Najma212.designspace')
    var,_,_=varLib.build(ds,optimize=True)
    for n in var.getGlyphOrder():
        gl=var['glyf'][n]
        if gl.numberOfContours>1:gl.flags[0]|=flagOverlapSimple
    buildStatTable(var,[dict(tag='wght',name='Weight',ordering=0,values=[dict(value=300,name='Light'),dict(value=400,name='Regular',flags=2,linkedValue=700),dict(value=500,name='Medium'),dict(value=600,name='SemiBold'),dict(value=700,name='Bold')])])
    for record in var['name'].names:
        if record.nameID in (1,16,3,4,6,25):
            label={1:'Najma 212 Variable',16:'Najma 212 Variable',3:'1.100;N212;Najma212Variable-Regular',4:'Najma 212 Variable',6:'Najma212Variable-Regular',25:'Najma212Variable'}[record.nameID]
            record.string=label.encode(record.getEncoding())
    for inst in var['fvar'].instances:
        iid=inst.postscriptNameID
        if iid!=0xffff:
            name=var['name'].getDebugName(inst.subfamilyNameID)
            for rec in var['name'].names:
                if rec.nameID==iid:rec.string=('Najma212Variable-'+name).encode(rec.getEncoding())
    storefont(var,stem+'-Variable')
    print('variable done',len(var.getGlyphOrder()),len(var.getBestCmap()),flush=True)
if __name__=='__main__':build()

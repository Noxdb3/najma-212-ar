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
dst=Path('release')
family='Najma 212'
stem='Najma212'
sty={300:'Light',400:'Regular',700:'Bold'}
space={'space':520,'nbspace':520,'enspace':850,'emspace':1700,'thinspace':260,'nbthinspace':260,'figurespace':1020,'hairspace':120,'zerowidthspace':0}
extraMap={32:'space',160:'nbspace',173:'hyphen',0x2002:'enspace',0x2003:'emspace',0x2007:'figurespace',0x2009:'thinspace',0x200a:'hairspace',0x200b:'zerowidthspace',0x202f:'nbthinspace',0x2010:'hyphen',0x2011:'hyphen'}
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
def feat(data,kern):
    g,adv,ofs=data
    lines=['languagesystem DFLT dflt;','languagesystem latn dflt;','languagesystem tfng dflt;']
    lines+=['''feature dlig {
  sub M O R O C C O by MOROCCO.logo;
  sub M o r o c c o by MOROCCO.logo;
  sub m o r o c c o by MOROCCO.logo;
} dlig;
feature ss01 {
  featureNames {name "Compact capitals";};
  sub R by R.short;
  sub M by M.short;
  sub W by W.short;
} ss01;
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
    for c in string.ascii_letters+'ẞØıȷŁłÆæœŒ':
        x1,y1=anchor(c,g[c]);x2,y2=anchor(c,g[c],True)
        lines.append(f'pos base {nam(c)} <anchor {round(10*x1)} {round(1000-10*y1)}> mark @above <anchor {round(10*x2)} {round(1000-10*y2)}> mark @below;')
    lines.append('} mark;')
    lines.append(kern)
    return '\n'.join(lines)
def compileface(w,data,kern):
    g,adv,ofs=data
    style=sty[w]
    glyphs={'.notdef':blank(g['.notdef']),**{n:blank() for n in space}}
    met={n:(a,0) for n,a in space.items()}
    cm=dict(extraMap)
    for c,s in g.items():
        n=nam(c)
        gl=blank(s)
        glyphs[n]=gl
        met[n]=(adv[c],round(s.bounds[0]*10))
        if len(c)==1:cm[ord(c)]=n
    fb=FontBuilder(1700,isTTF=True)
    fb.setupGlyphOrder(list(glyphs.keys()))
    fb.setupCharacterMap(cm)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(met)
    fb.setupHorizontalHeader(ascent=1510,descent=-675,lineGap=0)
    names={'familyName':family if w!=300 else family+' Light','styleName':style if w!=300 else 'Regular','uniqueFontIdentifier':f'1.000;N212;{stem}-{style}','fullName':family+' '+style,'psName':stem+'-'+style,'version':'Version 1.000','typographicFamily':family,'typographicSubfamily':style,'description':'A geometric display typeface built around the four distinct letters in the supplied Morocco wordmark. Latin and Moroccan Tifinagh.'}
    names.update({13: 'Free for personal and commercial use, including logos. No attribution required. Font file resale, redistribution and modification are restricted. See the Najma 212 Free Use License.', 14: 'https://github.com/artpumpkin/najma-212/blob/main/LICENSE.txt'})
    fb.setupNameTable(names)
    fb.setupOS2(version=4,sTypoAscender=1510,sTypoDescender=-675,sTypoLineGap=0,usWinAscent=1510,usWinDescent=675,usWeightClass=w,usWidthClass=5,fsSelection=(0x80 | (32 if w==700 else 64)),sCapHeight=1000,sxHeight=720,achVendID='N212',fsType=0,usDefaultChar=0,usBreakChar=32,yStrikeoutPosition=460,yStrikeoutSize=94)
    fb.setupPost(underlinePosition=-220,underlineThickness=92)
    fb.setupMaxp()
    font=fb.font
    font['head'].fontRevision=1.0
    font['head'].macStyle=int(w==700)
    font['head'].lowestRecPPEM=8
    font['OS/2'].recalcUnicodeRanges(font)
    font['OS/2'].recalcCodePageRanges(font)
    addOpenTypeFeaturesFromString(font,feat(data,kern))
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
    ds=DesignSpaceDocument()
    ax=AxisDescriptor()
    ax.name='Weight';ax.tag='wght';ax.minimum=300;ax.default=400;ax.maximum=700
    ds.addAxis(ax)
    for w,d in data.items():
        font=compileface(w,d,kf)
        name=stem+'-'+sty[w]
        storefont(font,name)
        print('Compiled',name,flush=True)
        sd=SourceDescriptor()
        sd.path=str((dst/(name+'.ttf')).resolve())
        sd.familyName=family;sd.styleName=sty[w];sd.name=name;sd.location={'Weight':w}
        if w==400:sd.copyInfo=sd.copyLib=sd.copyGroups=sd.copyFeatures=True
        ds.addSource(sd)
    for w,style in [(300,'Light'),(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold')]:
        idsc=InstanceDescriptor();idsc.location={'Weight':w}
        idsc.familyName=family;idsc.styleName=style;idsc.name=family+' '+style;idsc.postScriptFontName=stem+'-'+style
        ds.addInstance(idsc)
    ds.write('Najma212.designspace')
    var,_,_=varLib.build(ds,optimize=True)
    buildStatTable(var,[dict(tag='wght',name='Weight',ordering=0,values=[dict(value=300,name='Light'),dict(value=400,name='Regular',flags=2,linkedValue=700),dict(value=500,name='Medium'),dict(value=600,name='SemiBold'),dict(value=700,name='Bold')])])
    for record in var['name'].names:
        if record.nameID in (1,16,3,4,6,25):
            label={1:'Najma 212 Variable',16:'Najma 212 Variable',3:'1.000;N212;Najma212Variable-Regular',4:'Najma 212 Variable',6:'Najma212Variable-Regular',25:'Najma212Variable'}[record.nameID]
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

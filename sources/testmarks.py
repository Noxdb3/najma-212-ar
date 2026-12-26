"""Shape every Arabic letter with every vowel mark (HarfBuzz) and look for ink that touches. testmarks.py [weight ...]"""
import json,subprocess,sys,tempfile
from collections import Counter,defaultdict
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity as af
F='fonts/variable/Najma212[wght].ttf'
L=[chr(c) for c in(*range(0x621,0x63b),*range(0x641,0x64b),0x671,0x67e,0x686,0x698,0x6a4,0x6a8,0x6a9,0x6ad,0x6af,0x6cc,0x6a0,0x762,0x6cf,0x6bd,0x679,0x688,0x691,0x6ba,0x6be,0x6c1,0x6c2,0x6c3,0x6d2,0x6d3)]+['لا','لأ','لإ','لآ']
ONE='ًٌٍَُِّْٰٕٖٓٔٗ';STACK=['ّ'+m for m in 'ًٌٍَُِٰ']+['َٰ','ِٰ','ُٰ']
def main(w):
    f=instantiateVariableFont(TTFont(F),{'wght':w});gs=f.getGlyphSet();mk={'uni%04X'%ord(c) for c in ONE};cache={}
    def ink(n):
        if n not in cache:
            p=DecomposingRecordingPen(gs);gs[n].draw(p);rs=[];r=[]
            for op,a in p.value:
                if op=='moveTo':r=[a[0]]
                elif op=='lineTo':r.append(a[0])
                elif op=='qCurveTo':r+=list(a)
                elif op=='closePath':rs.append(r)
            pos=[Polygon(r) for r in rs if len(r)>2 and sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))<0];neg=[Polygon(r) for r in rs if len(r)>2 and sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))>=0]
            s=unary_union([q.buffer(0) for q in pos]);cache[n]=s.difference(unary_union([q.buffer(0) for q in neg])) if neg and n in mk or neg else s
        return cache[n]
    T=[];
    for l in L:
        for m in list(ONE)+STACK:
            for a,b in(('',''),('ـ',''),('','ـ'),('ـ','ـ')):T.append(('single',a+l+m+b))
    for m1,m2 in(('َ','َ'),('ُ','ّٰ'),('ِ','ِ'),('ًّ','ٌ')):
        for a in L:
            for b in L:T.append(('pair',a+m1+b+m2))
    with tempfile.NamedTemporaryFile('w',suffix='.txt') as t:
        t.write('\n'.join(x for _,x in T));t.flush()
        o=subprocess.run(['hb-shape',F,'--text-file='+t.name,f'--variations=wght={w}','--output-format=json','--direction=rtl','--script=arab'],capture_output=True,text=True,check=True).stdout.splitlines()
    assert len(o)==len(T);bad=defaultdict(list)
    for (kind,s),line in zip(T,o):
        x=0;G=[]
        for g in json.loads(line):
            n=g['g'];
            if n in('.notdef','uni25CC'):bad['missing glyph'].append(s)
            G.append((n,af.translate(ink(n),x+g['dx'],g['dy'])));x+=g['ax']
        for i,(n,q) in enumerate(G):
            if n not in mk:continue
            for j,(k,r) in enumerate(G):
                if j==i or k in mk and j<i:continue
                if q.distance(r)<4 and q.buffer(-1).intersects(r.buffer(3)):bad[kind+(' mark on mark' if k in mk else ' mark on letter')].append((s,n,k))
    print('weight',w,len(T),'strings',{k:len(v) for k,v in bad.items()} or 'no touching ink')
    for k,v in bad.items():print('  ',k,Counter((n[1:] if isinstance(n,tuple) else n) for n in v).most_common(14))
    if bad.get('missing glyph'):raise SystemExit('Arabic shaping produced missing glyphs')
for w in(map(int,sys.argv[1:]) if len(sys.argv)>1 else(300,400,700)):main(w)

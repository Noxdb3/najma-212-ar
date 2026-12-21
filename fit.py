from charset import *
from fontTools.agl import UV2AGL
from pathlib import Path
import json
def nam(c):
    if c=='.notdef':return c
    if '.' in c and len(c)>1 and c[0].isnumeric():return UV2AGL[ord(c[0])]+c[1:]
    if len(c)>1:return c
    return UV2AGL.get(ord(c),'uni%04X'%ord(c))
def spacing_glyph(c):
    if c in mapping:
        o,m=mapping[c]
        if o in 'ij' and m not in bottom:o='ı' if o=='i' else 'ȷ'
        return o
    return c
def place(g):
    placed=OrderedDict()
    adv={}
    offsets={}
    for c,s in g.items():
        base=spacing_glyph(c)
        shp=g[base]
        l,t,r,b=shp.bounds
        ls=rs=5.5
        if base in 'HIUBDEFKLNbilhkmnprtuı' or c in ('R.short',):ls=7
        if base in 'HINUlhiıdtuqnmb':rs=7
        if base in 'ACOQSGVMRWXPFJTZY0123456789acsvwxyzog' or c in ('W.short','M.short','0.slash'):ls=rs=4
        if base in 'MPRA':ls=0
        if base in 'MR':rs=0
        if base in 'TVWY':ls=rs=2.5
        if c in '.:,;!?' and len(c)==1:ls=rs=8
        if base=='ı':ls=rs=8.5
        if c=='ⵯ':ls=0
        if c in 'ⴰⵓⴻⵏ':ls=rs=7
        if c.endswith('tab'):ls=rs=(102-(r-l))/2
        of=ls-l
        wid=(r-l)+ls+rs
        if c in marks:
            of=0;wid=0
        if c in mapping:
            # Safeguard wide diacritics on the narrower letters.
            left=s.bounds[0]+of
            right=wid-(s.bounds[2]+of)
            if left<2:of+=2-left;wid+=2-left
            if right<2:wid+=2-right
        offsets[c]=of
        adv[c]=round(wid*10)
        placed[c]=mv(s,of)
    return placed,adv,offsets
Y=np.arange(-50,174,.5)
def profile(shp):
    lo=np.full(len(Y),1.e4)
    hi=-lo
    for pa in get_parts(shp):
        z=pa.exterior.coords
        for (x,y),(u,v) in zip(z,z[1:]):
            if v<y:x,y,u,v=u,v,x,y
            a=max(0,math.floor((y+50)*2))
            b=min(len(Y),math.ceil((v+50)*2)+1)
            xx=x+(u-x)*np.clip((Y[a:b]-y)/max(.0001,v-y),0,1)
            if y==v:
                lo[a:b]=np.minimum(lo[a:b],min(x,u));hi[a:b]=np.maximum(hi[a:b],max(x,u))
            else:
                lo[a:b]=np.minimum(lo[a:b],xx);hi[a:b]=np.maximum(hi[a:b],xx)
    return lo,hi
def kernmatrix(data,ks,gap=5.25,vert=1):
    # Horizontal displacements derived from two expanded profiles, in cap units.
    profiles={c:[] for c in ks}
    for gp,ad,ofs in data.values():
        for c in ks:
            lo,hi=profile(gp[c])
            profiles[c].append(np.stack([lo,hi-ad[c]/10]))
    L=np.stack([np.min(np.stack(profiles[c])[:,0],0) for c in ks])
    R=np.stack([np.max(np.stack(profiles[c])[:,1],0) for c in ks])
    def glow(A,r):
        B=A+r
        for j in range(1,int(2*r/vert)+1):
            dx=math.sqrt(r*r-(j*vert*.5)**2)
            B[:,j:]=np.maximum(B[:,j:],A[:,:-j]+dx)
            B[:,:-j]=np.maximum(B[:,:-j],A[:,j:]+dx)
        return B
    out=np.full((len(ks),len(ks)),-1.e4,dtype=np.float32)
    a=glow(R,gap/2).T.copy().astype(np.float32)
    b=glow(-L,gap/2).T.copy().astype(np.float32)
    for xx,yy in zip(a,b):np.maximum(out,xx[:,None]+yy[None,:],out=out)
    return out
def kerning(data):
    d=data[400][0]
    ks=[c for c in d if (c in mapping or c in string.ascii_letters+string.digits+'-.!?,«»“”‘’–:;—ØøıŁłÆæœŒŊŋßĲŸĳþđÐŁĐÞç' or c in ('M.short','W.short','R.short','0.slash') or c in 'ⴰⴱⴳⴷⴹⴻⴼⴽⵀⵃⵄⵅⵇⵉⵊⵍⵎⵏⵓⵔⵕⵖⵙⵚⵛⵜⵟⵡⵢⵣⵥⵯ')]
    km=kernmatrix(data,ks,6.5)
    k={}
    for ia,a in enumerate(ks):
        for ib,b in enumerate(ks):
            u=spacing_glyph(a);v=spacing_glyph(b)
            if (a in 'ⴰⴱⴳⴷⴹⴻⴼⴽⵀⵃⵄⵅⵇⵉⵊⵍⵎⵏⵓⵔⵕⵖⵙⵚⵛⵜⵟⵡⵢⵣⵥⵯ')!=(b in 'ⴰⴱⴳⴷⴹⴻⴼⴽⵀⵃⵄⵅⵇⵉⵊⵍⵎⵏⵓⵔⵕⵖⵙⵚⵛⵜⵟⵡⵢⵣⵥⵯ'):continue
            gap=km[ia,ib]
            x=gap
            if u in 'HINinluhmaı' and v in 'BIHKLNDEFhilkmnpbı':x+=7.35
            elif u in 'HINinluhmaı' or v in 'BIHKLNDEFhilkmnpbı':x+=3.5
            elif u in 'TUWVXYOAEMGRQP' or v in 'ATMVWOYQCGP':x+=.3
            else:x+=1.5
            if u=='.' or v=='.' or u in ',:“”‘’!«»–—;' or v in ',:“”‘’!«»–—;':x+=3
            if v in 'ⵯ' and u in 'ⴽⴳ':x=gap-.8
            if v in '«»“”‘’.,;:!?' and u in '«»“”‘’.,;:!?':x=0
            # Retain enough optical space for open forms.
            maxmove=16
            if u in ('R','M','W') or v in ('M','R','W'):maxmove=38
            if u in 'TFVLWY' or v in 'VTWY':maxmove=max(maxmove,26)
            if u=='R' and v in 'A':maxmove=27
            if u=='ⵯ' or v=='ⵯ':maxmove=6
            if u in '.,:!;' or v in '.,:!;':maxmove=17
            x=max(-maxmove,x)
            if abs(x)<2.1:continue
            x=round(x)
            if x:k[a,b]=int(x*10)
    return k
if __name__=='__main__':
    data={w:place(g) for w,g in fullversions().items()}
    k=kerning(data)
    print(len(k),'pairs')
    for s in ['MOROCCO','RABAT','NAJMA','MARRAKECH','TANGER','ATLAS','MAROC','Maroc','Marrakech','AFRICA','1.25','FOOTBALL']:
        print(s,[k.get((a,b),0)/10 for a,b in zip(s,s[1:])])
    print('kern extremes',min(k.values()),max(k.values()))

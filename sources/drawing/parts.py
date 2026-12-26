"""Accented and dotted letters are built from shared parts, so a change to one letter reaches every version of it.

G below is {weight: {glyph name: contours}}, a contour being a list of whole font units."""
from itertools import permutations
low=lambda C:(min(x for r in C for x,y in r),min(y for r in C for x,y in r))
def rings(gl):
    v,ends=list(gl.coordinates),list(gl.endPtsOfContours) if gl.numberOfContours>0 else []
    return [v[i:j+1] for i,j in zip([0]+[e+1 for e in ends],ends)]
def off(A,B):
    """how far part A has to move to lie on B, or None when B is another shape; and the largest difference left"""
    if [len(r) for r in A]!=[len(r) for r in B]:return None
    (a,b),(c,d)=low(A),low(B);x,y=c-a,d-b
    far=lambda r,s:max(max(abs(p+x-u),abs(q+y-v)) for (p,q),(u,v) in zip(r,s))
    return x,y,max(min(far(r[i:]+r[:i],s) for i in range(len(r))) for r,s in zip(A,B))      # a contour may start at any of its points
def split(G,n,names,tol=1):
    """[(part, {weight: (dx,dy)})], number of contours left over; None if the glyph is not made of these parts"""
    for order in permutations(names):
        out=[];ok=True;at=0
        for p in order:
            k=len(next(iter(G.values()))[p]);z={w:off(g[p],g[n][at:at+k]) for w,g in G.items()};at+=k
            if any(v is None or v[2]>tol for v in z.values()):ok=False;break
            out.append((p,{w:v[:2] for w,v in z.items()}))
        if ok:return sorted(out,key=lambda q:names.index(q[0])),len(next(iter(G.values()))[n])-at
def arabic(G,pl,names):
    """dotted Arabic letters: body + dots. Adds the shared parts to G and returns {glyph: (parts, 0)}, new part names"""
    cut={}
    for n,(ps,a,c,f,k) in pl.items():
        if len(ps)>k:cut[n]=sum(1+len(q.interiors) for q in ps[:k])
    plain=[n for n in pl if n not in cut];made={};new=[]
    def find(n,piece,known,label):
        for p in known:
            z={w:off(g[p],piece(g[n])) for w,g in G.items()}
            if all(v and v[2]<=1 for v in z.values()):return p,{w:v[:2] for w,v in z.items()}
        p=label;assert p not in pl and p not in new;new.append(p);known.append(p)
        for g in G.values():g[p]=[list(r) for r in piece(g[n])]
        return p,{w:(0,0) for w in G}
    bodies=list(plain);dots=[]
    for n,k in cut.items():
        d=find(n,lambda r:r[k:],dots,names.get(n,'dots.'+n));b=find(n,lambda r:r[:k],bodies,'body.'+n)
        made[n]=([b,d],0)
    return made,new

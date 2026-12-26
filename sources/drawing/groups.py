"""Kerning in groups: letters that need the same space on one side share a group, the few pairs that differ are exceptions."""
import numpy as np
NEAR=10      # font units: smaller differences are not worth a group or an exception
def cluster(M,kinds,share=.25):
    """rows into groups. Two groups become one when the cells that then need an exception are fewer than a share of the cells saved"""
    n=len(M);cells=(M!=0).sum(1)
    S=np.array([(np.abs(M-r)>NEAR).sum(1) for r in M],float)-np.minimum.outer(cells,cells)*share
    S[np.array(kinds)[:,None]!=np.array(kinds)[None]]=1e9;np.fill_diagonal(S,1e9)
    out={i:[i] for i in range(n)}
    while True:
        i,j=np.unravel_index(np.argmin(S),S.shape)
        if S[i,j]>=0:return list(out.values())
        out[i]+=out.pop(j);S[i]=np.maximum(S[i],S[j]);S[:,i]=S[i];S[j]=S[:,j]=1e9;S[i,i]=1e9
def group(k,name,kind):
    """{(first, second): value} -> UFO groups and kerning. kind(c) keeps letters, digits and scripts in groups of their own"""
    L,R=(list(dict.fromkeys(ab[s] for ab in k)) for s in(0,1))
    at=[{c:i for i,c in enumerate(z)} for z in(L,R)];M=np.zeros((len(L),len(R)),int)
    for (a,b),v in k.items():M[at[0][a],at[1][b]]=v
    A=cluster(M[:,np.unique(M,axis=1,return_index=True)[1]],[kind(c) for c in L]);B=cluster(M[np.unique(M,axis=0,return_index=True)[1]].T,[kind(c) for c in R])
    groups={};kern={}
    def label(side,z,names):
        q=f'public.kern{side}.{name(names[min(z)])}';groups[q]=[name(names[i]) for i in sorted(z)];return q
    la=[label(1,x,L) for x in A];lb=[label(2,y,R) for y in B]
    for x,ga in zip(A,la):
        for y,gb in zip(B,lb):
            z=M[np.ix_(x,y)];v=int(max(np.unique(z),key=lambda q:((np.abs(z-q)<=NEAR).sum(),(z==q).sum(),q)))
            if v:kern[ga,gb]=v
            E=np.abs(z-v)>NEAR
            for i in range(len(x)):      # a whole row or column that differs in the same way is one line
                if E[i].all() and np.ptp(z[i])<=NEAR:kern[name(L[x[i]]),gb]=int(np.median(z[i]));E[i]=False
            for j in range(len(y)):
                if E[:,j].all() and np.ptp(z[:,j])<=NEAR:kern[ga,name(R[y[j]])]=int(np.median(z[:,j]));E[:,j]=False
            for i,j in np.argwhere(E):kern[name(L[x[i]]),name(R[y[j]])]=int(z[i,j])
    # read it back the way a font does: pair, letter + group, group + letter, group + group
    g1={i:q for x,q in zip(A,la) for i in x};g2={j:q for y,q in zip(B,lb) for j in y};far=0
    for i,a in enumerate(L):
        for j,b in enumerate(R):
            a_,b_=name(a),name(b);v=next((kern[p] for p in((a_,b_),(a_,g2[j]),(g1[i],b_),(g1[i],g2[j])) if p in kern),0);far=max(far,abs(v-M[i,j]))
    assert far<=NEAR,f'a pair is {far} units off'
    return groups,kern

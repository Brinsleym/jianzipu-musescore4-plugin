'''Letters keep the box of the approved layout. Where a brush end would now come nearer to the letter beside it than the old letters
were, and nearer than 10 units, the smallest step that clears it is taken off a side of a box. Writes nudge.json'''
import json,sys,time
from build import *
import bot,jz
HOLD=('勹','厂','乇','𠃌','𠃌.z','丁','丁.z','尸','乚','木','口.open')
def poly_(A): p=skia.Path(); p.addPoly([skia.Point(float(x),float(y)) for x,y in A],True); return p
def was(ch,b,t,f,k): 
    k={a:v for a,v in k.items() if a!='clip'}; return jz.fit(ch,b[0],(b[1]+b[3])/2,b[2],None,t,**k) if f else jz.fit(ch,*b,t,**k)
def gap(A,p,B,q):
    'free distance; below nothing where they cross'
    if any(q.contains(float(x),float(y)) for x,y in A[::2]) or any(p.contains(float(x),float(y)) for x,y in B[::2]): return -1.
    return float(cKDTree(A).query(B)[0].min())
def solve(n):
    P=plain(n); X=drawing(n); D=[dots(x) for x in X]; O=[was(*a) for a in LAY[n]]; E=[dots(x) for x in O]; m=len(P); out={}; kind=lambda i:P[i][0].split('.')[0] if P[i][0][0]=='勹' else P[i][0]
    want={}
    for i in range(m):
        for j in range(i): g=gap(E[i],O[i],E[j],O[j]); want[i,j]=want[j,i]=min(10,g) if g>2 else None
    lack=lambda i,A,p: [j for j in range(m) if j!=i and want[i,j] is not None and gap(A,p,D[j],X[j])<want[i,j]-.6]
    for i in sorted(range(m),key=lambda i:i):
        if kind(i) in HOLD: continue
        B=lack(i,D[i],X[i]); half=(-1,)
        if not B: continue
        b0=P[i][1]; best=None; w,h=b0[2]-b0[0],b0[3]-b0[1]; flat=P[i][3]
        for s in (3,6,9,12,16,20,25,30,36):
            T=[(s,0,0,0),(0,0,-s,0),(s/2,0,s/2,0),(-s/2,0,-s/2,0)]+([(0,s/2,0,s/2),(0,-s/2,0,-s/2)] if flat else [(0,s,0,0),(0,0,0,-s),(0,s/2,0,s/2),(0,-s/2,0,-s/2),(s*.7,0,0,-s*.7),(s*.7,s*.7,0,0),(0,s*.7,-s*.7,0),(0,0,-s*.7,-s*.7)])
            for q in T:
                if w+q[2]-q[0]<.85*w or not flat and h+q[3]-q[1]<.85*h: continue
                c=(b0[0]+q[0],b0[1]+q[1]); k=((w+q[2]-q[0])/w,1 if flat else (h+q[3]-q[1])/h); M=skia.Matrix().setAll(k[0],0,c[0]-b0[0]*k[0],0,k[1],c[1]-b0[1]*k[1],0,0,1)
                z=skia.Path(X[i]); z.transform(M); A=D[i]*k+(c[0]-b0[0]*k[0],c[1]-b0[1]*k[1]); r=len(lack(i,A,z))
                if r<len(B) and (best is None or r<best[0]): best=(r,q,A,z)
                if s<=16 and (g:=min(gap(A,z,D[j],X[j]) for j in B))>half[0]: half=(g,q,A,z)
                if best and not best[0]: break
            if best and not best[0]: break
        if not best and len(half)>1: best=(9,)+half[1:]      # half the way; the other letter does the rest
        if best: out[i]=best[1]; D[i],X[i]=best[2:]
    left=[(P[i][0],P[j][0],round(gap(D[i],X[i],D[j],X[j]),1),round(want[i,j],1),n) for i in range(m) for j in range(i) if want[i,j] is not None and gap(D[i],X[i],D[j],X[j])<want[i,j]-.6]
    return n,[(i,*q) for i,q in out.items()],left,[(P[i][0],P[j][0],want[i,j] is None) for i in range(m) for j in range(i) if want[i,j] is None]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=time.time(); N=list(LAY); import layout; layout.MOVE.clear(); K=sorted({size(*p) for n in N for p in plain(n)})
    with ProcessPoolExecutor(7) as ex: D=dict(ex.map(one,K,chunksize=16))
    pickle.dump(D,open('letters.pickle','wb')); print(len(K),'letters',round(time.time()-T),'s',flush=True)
    with ProcessPoolExecutor(7,initializer=clear,initargs=(D,)) as ex: R=list(ex.map(solve,N,chunksize=24))
    M={r[0]:r[1] for r in R if r[1]}; json.dump(M,open('nudge.json','w'),ensure_ascii=False,separators=(',',':')); S=[max(map(abs,q[1:])) for v in M.values() for q in v]
    from collections import Counter; print(round(time.time()-T),'s; boxes moved',len(S),'of',sum(len(LAY[n]) for n in LAY),'steps',sorted(Counter(S).items())); L=[x for r in R for x in r[2]]; print('still nearer than before',len(L),Counter((x[0],x[1]) for x in L).most_common(25)); print(sorted(L,key=lambda q:q[2])[:14])
    print('touched already in the old font',Counter(x[:2] for r in R for x in r[3]).most_common(12))

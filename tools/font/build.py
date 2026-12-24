'all drawings, each as one clean outline, in drawings.pickle; and how near the letters inside a drawing come to each other'
import sys,time,pickle,os
from layout import *
from jz import union,tidy,split,area,bounds
from left import mask
for n in LAY: parts(n)      # names every form of 勹
from scipy.spatial import cKDTree
def dots(p,step=4):
    m=skia.PathMeasure(p,False); o=[]
    while True:
        l=m.getLength()
        for i in range(max(8,int(l/step))): r=m.getPosTan(l*i/max(8,int(l/step))); q=r[0] if isinstance(r,(tuple,list)) else r; o.append((q.fX,q.fY))
        if not m.nextContour(): return np.array(o)
def clean(cs):
    'whole numbers, and no specks of ink or paper'
    out=[]
    for c in cs:
        if abs(area([q[:2] for q in c]))<160: continue
        out.append([(round(x),round(y),on) for x,y,on in c])
    return out
def work(n):
    P=drawing(n); p=union(*P); q=tidy(p); a,b=mask(p),mask(q); bad=int((a!=b).sum()); D=[dots(x) for x in P]; B=[x.computeTightBounds() for x in P]; near=[]
    for i in range(len(D)):
        for j in range(i):
            d=cKDTree(D[i]).query(D[j])[0].min(); near.append((round(float(d),1),bool(skia.Op(P[i],P[j],skia.PathOp.kIntersect_PathOp).computeTightBounds().isEmpty()),parts(n)[i][0],parts(n)[j][0]))
    want=[(max(-9e9,b[0]),b[1],b[2],b[3],f) for _,b,_,f in parts(n)]; off=max(max(abs(r.fLeft-w[0]),abs(r.fRight-w[2]),0 if w[4] else max(abs(r.fTop-w[1]),abs(r.fBottom-w[3]))) for r,w in zip(B,want))
    return n,clean(split(q)),bad,None,near,off,round(max(b[2] for _,b,_,_ in plain(n)))
def one(k): return k,lay(*k)
def know(d): DONE.update(d)
def clear(d): import layout; layout.MOVE.clear(); know(d)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=time.time(); N=list(LAY)
    K=sorted({size(*p) for n in N for p in parts(n)})
    for n in N: parts(n)
    with ProcessPoolExecutor(6) as ex: D=pickle.load(open('letters.pickle','rb')); D.update(ex.map(one,[k for k in K if k not in D],chunksize=8))      # letters.pickle comes from nudge.py
    print(len(K),'letters',round(time.time()-T),'s',flush=True)
    with ProcessPoolExecutor(6,initializer=know,initargs=(D,)) as ex: R=list(ex.map(work,N,chunksize=24))
    pickle.dump(R,open('drawings.pickle','wb')); print(len(R),'drawings',round(time.time()-T),'s; points',sum(len(c) for r in R for c in r[1]),'; changed by tidying',sorted(((r[2],r[0]) for r in R),reverse=True)[:6],'; box off by at most',max(r[5] for r in R))
    X=[(d,e,a,b,r[0]) for r in R for d,e,a,b in r[4]]; T=[x for x in X if not x[1]]; print('letters in a drawing that touch',len(T),'under 8',sum(x[0]<8 and x[1] for x in X))
    from collections import Counter; print(Counter((x[2],x[3],'.'.join([x[4].split('.')[0],*x[4].split('.')[3:]])) for x in T).most_common(40)); print(Counter((x[2],x[3]) for x in X if x[1] and x[0]<8).most_common(40))

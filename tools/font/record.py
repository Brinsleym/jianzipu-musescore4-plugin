# freezes the layout that shapes.py works out: every part of every drawing with its box and weight, in layout.json
import shapes, jz, sys
from jz import skia, split, bounds
LOG=[]
def sig(p): return [(len(c),round(c[0][0],2),round(c[0][1],2),round(c[-1][0],2),round(c[-1][1],2)) for c in split(p)]
_fit=jz.fit; _move=jz.move
import full,left,bot
_clip=full.clip
def key(o): return repr(sorted((k,v) for k,v in o.items() if v))
def fit(ch,x0,y0,x1,y1,t,**k):
    p=_fit(ch,x0,y0,x1,y1,t,**k); LOG.append((p,ch,t,y1 is None,{a:b for a,b in k.items() if a!='flat'},None)); return p
def move(p,dx,dy):
    q=_move(p,dx,dy); s=sig(p)
    for e in LOG[::-1]:
        if e[0] is p or sig(e[0])==s: LOG.append((q,)+e[1:]); break
    else: raise ValueError('move of unknown')
    return q
def clip(p,y):
    q=_clip(p,y)
    for e in LOG[::-1]:
        if e[0] is p: LOG.append((q,e[1],e[2],e[3],{**e[4],'clip':1},bounds(p))); break
    return q
for m in (jz,full,left,bot,shapes):
    for n,f in (('fit',fit),('move',move),('clip',clip)):
        if hasattr(m,n) and not (m is jz and n=='move'): setattr(m,n,f)
def rec(name):
    LOG.clear(); jz.fit=fit
    P=shapes.shape(name); fin=sig(shapes.union(*P)); left_=list(fin); out=[]
    for e in LOG[::-1]:
        s=sig(e[0])
        if s and all(c in left_ for c in s):
            for c in s: left_.remove(c)
            b=bounds(e[0]); b=(e[5][0],b[1],e[5][2],b[3]) if e[5] else b; out.append((e[1],[round(v,1) for v in b],round(float(e[2]),1),e[3],e[4]))
    return name,out[::-1],len(left_)
if __name__=='__main__':
    import time,json; from concurrent.futures import ProcessPoolExecutor; T=time.time(); N=shapes.names()
    if len(sys.argv)>1: N=N[::int(sys.argv[1])]
    with ProcessPoolExecutor(8) as ex: R=list(ex.map(rec,N,chunksize=12))
    json.dump({n:o for n,o,_ in R},open('layout.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,separators=(',',':')); print(len(R),'left over',sum(1 for r in R if r[2]),[r[0] for r in R if r[2]][:10],round(time.time()-T))
    from collections import Counter,defaultdict
    C=Counter(); W=defaultdict(list)
    for n,o,_ in R:
        for ch,b,t,fl,k in o: C[ch,fl,key(k)]+=1; W[ch,fl,key(k)].append((b[2]-b[0],b[3]-b[1],t))
    for k,v in C.most_common(): w=W[k]; print(*k,v,'w',round(min(a[0] for a in w)),round(max(a[0] for a in w)),'h',round(min(a[1] for a in w)),round(max(a[1] for a in w)),'t',min(a[2] for a in w),max(a[2] for a in w))

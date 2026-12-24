'''Compares a new font with the one before it, and looks at its outlines.   check.py old.ttf new.ttf'''
import sys,numpy as np
from collections import Counter
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.validation import explain_validity
def contours(gs,n):
    p=DecomposingRecordingPen(gs); gs[n].draw(p); out=[]
    for v,a in p.value:
        if v=='moveTo': c=[a[0]]; out.append(c)
        elif v=='lineTo': c.append(a[0])
        elif v=='qCurveTo':
            off=list(a[:-1]); end=a[-1]
            if end is None: end=((off[-1][0]+off[0][0])/2,(off[-1][1]+off[0][1])/2); c=[end]; out.append(c)
            s=c[-1]
            for i,o in enumerate(off):
                e=end if i==len(off)-1 else ((o[0]+off[i+1][0])/2,(o[1]+off[i+1][1])/2)
                c+= [((1-t)**2*s[0]+2*t*(1-t)*o[0]+t*t*e[0],(1-t)**2*s[1]+2*t*(1-t)*o[1]+t*t*e[1]) for t in(.25,.5,.75,1)]; s=e
    return out
area=lambda c: sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))/2
def job(a):
    path,names=a; f=TTFont(path); gs=f.getGlyphSet(); out=[]
    for n in names:
        C=contours(gs,n); bad=[]; polys=[]
        for c in C:
            q=Polygon(c)
            if len(c)<4 or not q.is_valid: bad.append(explain_validity(q)); q=q.buffer(0)
            polys.append(q)
        for i,(c,q) in enumerate(zip(C,polys)):
            depth=sum(1 for j,r in enumerate(polys) if j!=i and r.area>q.area and r.contains(q.representative_point())); 
            if (area(c)<0)!=(depth%2==0): bad.append('direction')
            for j in range(i):
                if q.boundary.crosses(polys[j].boundary): bad.append('contours cross')
        out.append((n,bad,sum(len(c) for c in C),min((abs(area(c)) for c in C),default=0)))
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    a,b=(TTFont(p) for p in sys.argv[1:3]); A,B=a.getGlyphOrder(),b.getGlyphOrder(); print('same glyphs in the same order:',A==B)
    print('same advances:',all(a['hmtx'][x][0]==b['hmtx'][y][0] for x,y in zip(A,B)),'; same rules:',a.getTableData('GSUB')==b.getTableData('GSUB'),'; same characters:',a.getBestCmap()==b.getBestCmap())
    X=[]; ga,gb=a['glyf'],b['glyf']; name=open('names.txt').read().split() if len(sys.argv)>3 else A
    for x,y in zip(A,B):
        p,q=ga[x],gb[y]
        if getattr(p,'numberOfContours',0)==0: continue
        X.append((max(abs(getattr(p,k)-getattr(q,k)) for k in('xMin','yMin','xMax','yMax')),x))
    d=np.array([v for v,_ in X]); print('ink box: glyphs',len(d),'; largest difference on any side: median',np.median(d),', 99%',np.percentile(d,99),', most',d.max(),'; over 5:',int((d>5).sum()),'; over 10:',int((d>10).sum())); print('worst',sorted(X,reverse=True)[:12])
    simple=[n for n in B if gb[n].numberOfContours>0]; k=8
    with ProcessPoolExecutor(6) as ex: R=[r for o in ex.map(job,[(sys.argv[2],simple[i::k*3]) for i in range(k*3)]) for r in o]
    bad=[r for r in R if r[1]]; print('outlines looked at',len(R),'; faulty',len(bad),Counter(x.split('[')[0] for r in bad for x in r[1]).most_common(),[ (r[0],r[1]) for r in bad][:10]); print('smallest contour',min(r[3] for r in R if r[3]))

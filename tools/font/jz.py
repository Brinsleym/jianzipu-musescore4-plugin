# Shapes: a letter of the source font fitted to a box, with strokes of a chosen thickness
import math, functools, skia, pathops
from draw import Font
SRC=[(Font(f'src/LXGWWenKai-{w}.ttf'),v,h) for w,v,h in (('Medium',84,76),('Regular',71,64),('Light',61,54))]
H=.92     # horizontal strokes are this much thinner than vertical ones, as in the source
def bounds(p):
    b=p.computeTightBounds(); return (b.fLeft,b.fTop,b.fRight,b.fBottom)
def union(*ps):
    o=skia.Path()
    for p in ps: o.addPath(p)
    return o
def tidy(p,odd=False):
    'one outline without overlaps, wound the way TrueType wants it'
    q=pathops.Path(fillType=pathops.FillType.EVEN_ODD if odd else pathops.FillType.WINDING); pen=q.getPen()
    for c in split(p):
        k=next(i for i,z in enumerate(c) if z[2]); c=c[k:]+c[:k]; pen.moveTo(c[0][:2]); i=1; c=c+[c[0]]
        while i<len(c):
            if c[i][2]:
                if i<len(c)-1: pen.lineTo(c[i][:2])
                i+=1
            else: pen.qCurveTo(c[i][:2],c[i+1][:2]); i+=2
        pen.closePath()
    q.simplify(fix_winding=True,keep_starting_points=False,clockwise=True); o=skia.Path()
    for v,pt in q.segments:
        if v=='moveTo': o.moveTo(*pt[0]); last=pt[0]
        elif v=='lineTo': o.lineTo(*pt[0]); last=pt[0]
        elif v=='qCurveTo':
            off=pt[:-1]
            if pt[-1] is None: last=tuple((a+b)/2 for a,b in zip(off[0],off[-1])); pt=(*off,last); o.moveTo(*last)      # a circle has no corner to start from
            for a,b in zip(off,off[1:]): m=((a[0]+b[0])/2,(a[1]+b[1])/2); o.quadTo(*a,*m)
            o.quadTo(*off[-1],*pt[-1]); last=pt[-1]
        elif v=='curveTo': raise ValueError('cubic')
        elif v in('closePath','endPath'): o.close()
    return o
def move(p,dx,dy): q=skia.Path(p); q.transform(skia.Matrix.Translate(dx,dy)); return q
def affine(p,sx,sy,dx,dy): q=skia.Path(p); q.transform(skia.Matrix().setAll(sx,0,dx,0,sy,dy,0,0,1)); return q
def split(p):
    'contours as lists of (x,y,on-curve)'
    out=[]
    for v,pt in p:
        if v==skia.Path.kMove_Verb: out.append([(pt[0].fX,pt[0].fY,1)])
        elif v==skia.Path.kLine_Verb: out[-1].append((pt[1].fX,pt[1].fY,1))
        elif v==skia.Path.kQuad_Verb: out[-1]+=[(pt[1].fX,pt[1].fY,0),(pt[2].fX,pt[2].fY,1)]
        elif v in(skia.Path.kCubic_Verb,skia.Path.kConic_Verb): raise ValueError('curve type')
    for c in out:
        if len(c)>1 and math.hypot(c[0][0]-c[-1][0],c[0][1]-c[-1][1])<.05: c.pop()
    return out
def join(cs):
    p=skia.Path()
    for c in cs:
        k=next(i for i,q in enumerate(c) if q[2]); c=c[k:]+c[:k]; p.moveTo(c[0][0],c[0][1]); i=1; c=c+[c[0]]
        while i<len(c):
            if c[i][2]: 
                if i<len(c)-1: p.lineTo(c[i][0],c[i][1])
                i+=1
            else: p.quadTo(c[i][0],c[i][1],c[i+1][0],c[i+1][1]); i+=2
        p.close()
    return p
def area(c): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(c,c[1:]+c[:1]))/2
def grow(p,dx,dy):
    'thicken by moving every point outwards, dx sideways and dy up or down'
    if abs(dx)<.3 and abs(dy)<.3: return p
    cs=split(p); big=max(cs,key=lambda c:abs(area(c))); sg=1 if area(big)<0 else -1        # outside is on the left when clockwise
    out=[]
    for c in cs:
        n=len(c); q=[]
        for i,(x,y,on) in enumerate(c):
            j=i-1
            while j>i-n and math.hypot(x-c[j][0],y-c[j][1])<1: j-=1
            k=i+1
            while k<i+n and math.hypot(c[k%n][0]-x,c[k%n][1]-y)<1: k+=1
            k%=n; a=(x-c[j][0],y-c[j][1]); b=(c[k][0]-x,c[k][1]-y); la=math.hypot(*a); lb=math.hypot(*b)
            if not la or not lb: q.append((x,y,on)); continue
            a=(a[0]/la,a[1]/la); b=(b[0]/lb,b[1]/lb); d=1+a[0]*b[0]+a[1]*b[1]; d=max(d,.55)
            nx,ny=-(a[1]+b[1])/d*sg,(a[0]+b[0])/d*sg; q.append((x+nx*dx,y+ny*dy,on))
        out.append(q)
    return join(out)
def warp(p,xs=None,ys=None):
    'piecewise linear: xs, ys are lists of (from,to)'
    def f(v,m):
        if not m: return v
        if v<=m[0][0]: return v+m[0][1]-m[0][0]
        for (a,b),(c,d) in zip(m,m[1:]):
            if v<=c: return b+(v-a)*(d-b)/(c-a)
        return v+m[-1][1]-m[-1][0]
    o=skia.Path(); g=lambda q:(f(q.fX,xs),f(q.fY,ys))
    for v,pt in p:
        if v==skia.Path.kMove_Verb: o.moveTo(*g(pt[0]))
        elif v==skia.Path.kLine_Verb: o.lineTo(*g(pt[1]))
        elif v==skia.Path.kQuad_Verb: o.quadTo(*g(pt[1]),*g(pt[2]))
        elif v==skia.Path.kCubic_Verb: o.cubicTo(*g(pt[1]),*g(pt[2]),*g(pt[3]))
        elif v==skia.Path.kClose_Verb: o.close()
    return o
@functools.lru_cache(None)
def raw(ch,i=0,keep=None,xs=None,ys=None):
    'the outline in the source; keep: only these contours'
    p=SRC[i][0].path(ch)[0]
    if keep is not None:
        box=lambda c:(min(q[0] for q in c),min(q[1] for q in c),max(q[0] for q in c),max(q[1] for q in c))
        first=[box(c) for c in split(SRC[0][0].path(ch)[0])]; cs=split(p)                 # the weights list their contours in another order
        p=join([min(cs,key=lambda c:sum(abs(u-v) for u,v in zip(box(c),first[k]))) for k in keep])
    return warp(p,xs,ys) if xs or ys else p
@functools.lru_cache(None)
def fit(ch,x0,y0,x1,y1,t,keep=None,xs=None,ys=None,flat=False):
    '''ch filling the box exactly, vertical strokes t wide. xs, ys: stretch the source first.
    y1 None: a flat stroke, centred on y0'''
    tv,th=t,t*H
    if y1 is None:
        b=bounds(raw(ch)); w=(x1-x0-(tv-84)*.6); s=w/(b[2]-b[0]); sy=th/76*(.75+.25*s)
        p=affine(raw(ch),s,sy,0,0); b=bounds(p); return move(p,(x0+x1)/2-(b[0]+b[2])/2,y0-(b[1]+b[3])/2)
    for i,(f,sv,sh) in enumerate(SRC):
        p=raw(ch,i,keep,xs,ys); b=bounds(p)
        sx=(x1-x0-tv)/(b[2]-b[0]-sv); sy=(y1-y0-th)/(b[3]-b[1]-sh)
        dx=(tv-sv*sx)/2; dy=(th-sh*sy)/2
        if dx>-3 and dy>-3: break
    p=grow(affine(p,sx,sy,0,0),dx,dy); b=bounds(p)
    return affine(p,(x1-x0)/(b[2]-b[0]),(y1-y0)/(b[3]-b[1]),x0-b[0]*(x1-x0)/(b[2]-b[0]),y0-b[1]*(y1-y0)/(b[3]-b[1]))
DIG=' 一二三四五六七八九十'
class Box:
    def __init__(s,x0,y0,x1,y1): s.x0,s.y0,s.x1,s.y1=x0,y0,x1,y1; s.w=x1-x0; s.h=y1-y0
    def at(s,a,b,c,d): return (s.x0+a*s.w,s.y0+b*s.h,s.x0+c*s.w,s.y0+d*s.h)
    def sub(s,a,b,c,d): return Box(*s.at(a,b,c,d))
BARS={3:3,4:3,5:3.1,6:2.1,7:1.7,8:1.5,9:2,10:1.4}     # horizontal strokes to fit in the height
def digit(n,b,t,area=(0,0,1,1),low=32):
    'number n in part of a box; low numbers do not fill the height, crowded ones get thinner strokes'
    x0,y0,x1,y1=b.at(*area); w=x1-x0; h=y1-y0
    if n==1: return fit('一',x0,y0+h*.5,x1,None,t)
    if n==2: p=.12*h; return fit('二',x0,y0+p,x1,y1-p,t)
    t=max(low,min(t,0.56*h/BARS[n]/H,w/5.2)); return fit(DIG[n],x0,y0,x1,y1,round(t,1))

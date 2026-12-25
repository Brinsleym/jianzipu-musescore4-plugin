'''Brush strokes fitted to a box.

Stretching an outline would flatten its brush ends. So only the centre lines are stretched; the brush mark around them,
with its entry, shoulder, hook and taper, is scaled to the wished weight and turned with the line, and stays as it was drawn.'''
import json,math,functools,os,numpy as np,skia
from scipy.interpolate import PchipInterpolator
from tracing import curves,direction,N
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=json.load(open(os.path.join(HERE,'strokes.json'),encoding='utf8'))
def natural(d):
    'natural weight of a stroke by its direction, as a part of an upright one'
    a=np.degrees(np.arctan2(d[:,1],d[:,0]))%180; a=np.minimum(a,180-a); return .72+.28*np.minimum(1,a/55)
def poly(p): x,y=p.T; return float((x*np.roll(y,-1)-np.roll(x,-1)*y).sum()/2)
U=np.linspace(0,1,N)
def at(u,v): return np.stack([np.interp(u,U,v[:,i]) for i in range(v.shape[1])],1)
FLAT=.5       # how much a single level stroke still rises, so that it keeps to its place
SOFT=9         # over how many points of the outline (3 units each) the stretching is spread, so that corners and brush ends keep their form
class Stroke:
    def __init__(s,d,*m):
        m,f=(m[:4] or (1,1,0,0)),(m[4] if len(m)>4 else 1); q=np.array(d['points'],float); q[:,:2]=q[:,2:4]+f*(q[:,:2]-q[:,2:4]); s.u=q[:,4]; s.p=q[:,:2]; g=np.exp(-2*(np.pi*np.fft.rfftfreq(len(q))*SOFT)**2); s.soft=lambda d: np.stack([np.fft.irfft(np.fft.rfft(d[:,i])*g,len(q)) for i in(0,1)],1); C=np.array(d['centre'],float); t=at(s.u,direction(C,3)); t/=np.hypot(*t.T)[:,None]; n=t[:,::-1]*(-1,1); o=q[:,:2]-q[:,2:4]
        v=(o*n).sum(1); a=abs(v); mid=(s.u>.25)&(s.u<.75); r=s.half=float(np.median(a[mid])); c=np.where(a<r,a,r+(a-r)*0)
        wide=lambda x,y: np.median(a[(s.u>x)&(s.u<y)]) if ((s.u>x)&(s.u<y)).any() else r
        if wide(.72,.84)<.86*wide(.42,.58) and wide(.9,.97)<.6*r:      # a stroke that runs out thin gets a finer tip than the blunt one of the source
            z=np.clip((s.u-.6)/.4,0,1); v=v*(1-.42*z*z*(3-2*z)); a=abs(v); c=np.minimum(a,r)
        z=np.clip(1-np.minimum(s.u,1-s.u)/.16,0,1); s.end=z*z*(3-2*z)
        s.t,s.n=t,n; s.along=(o*t).sum(1); s.body=np.sign(v)*c; s.flare=v-s.body             # along the line; across it: the stem, and what the ends of the stroke add
        d_=np.diff(C,axis=0); s.area=abs(poly(q[:,:2])); s.len=float((np.hypot(*d_.T)*natural(d_)).sum())*(abs(m[0])+abs(m[1]))/2
        s.a=q[:,2:4]*m[:2]+m[2:]; s.c=C*m[:2]+m[2:]; s.at=d['at']; s.open=d['open']; s.hide=0*s.u; s.dir=direction(C,3)
def dig(c): return c[4:-4]
RECIPE={}      # letters put together from strokes of others, and letters that use only some of their strokes
BEND={}        # new centre lines for the strokes of a letter, in a unit square, one or None for each stroke
@functools.lru_cache(None)
def letter(name):
    'the strokes, and their centre lines in the unit square: for the points of the outline, and for the line itself'
    L=[Stroke(DATA[ch][k],*m) for ch,k,*m in RECIPE[name]] if name in RECIPE else [Stroke(d) for d in DATA[name]]
    A=[(s.a,s.c) for s in L]; B=BEND.get(name)
    if B:
        p=np.vstack([s.c for s in L]); lo,span=p.min(0),p.max(0)-p.min(0)
        for i,b in enumerate(B):
            if b is None: continue
            s=L[i]; b=[b[0]]+[None]*(len(s.at)-2)+[b[1]] if len(b)==2 else b; z=np.array([q or (np.nan,np.nan) for q in b],float)*span+lo; ok=~np.isnan(z[:,0]); f=PchipInterpolator(U[s.at][ok],(z-s.c[s.at])[ok]); A[i]=(s.a+f(s.u),s.c+f(U))
    for i,s in enumerate(L):                       # an end hidden in another stroke reaches to the middle of that stroke, so that no size opens a gap
        for end in (0,1):
            if not s.open[end]: continue
            q=A[i][1]; q=q[-30]-q[-1] if end else q[29]-q[0]
            if abs(q[1])>.8*abs(q[0]) and not end: continue                    # an upright stroke shows its shoulder under the level one
            if abs(q[1])<=.8*abs(q[0]): z=np.clip(1-(1-s.u if end else s.u)/.2,0,1); s.hide=np.maximum(s.hide,z*z*(3-2*z))
            e=A[i][1][-end]; o=np.vstack([dig(c) for j,(a,c) in enumerate(A) if j!=i] or [e[None]+999]); d=np.hypot(*(o-e).T); k=int(d.argmin())
            if d[k]<90: g=lambda u,v=o[k]-e: (np.clip((u if end else 1-u)/.35-1/.35+1,0,1)**1.5)[:,None]*v; A[i]=(A[i][0]+g(s.u),A[i][1]+g(U))
    p=np.vstack([c for a,c in A]); lo,span=p.min(0),np.maximum(p.max(0)-p.min(0),1); return L,[((a-lo)/span,(c-lo)/span) for a,c in A],span
WEIGHT=.92     # mean weight of an upright stroke as a part of the wished weight t
SMALL=lambda t: 1+.10*min(1,max(0,(75-t)/25))      # small print needs more ink
RAISE=1.16     # level strokes get a little more than the source gives them: they carry small print
FILL=.62       # the most that strokes side by side may take of the room
ENDS=.75       # how much the brush ends shrink where strokes are heavy for their length
TURN=.75       # how far a brush mark turns with its line
PLUS={'丨':1.9}; FLARE={'丨':.2,'巛':.75}      # single letters that need more weight, and smaller brush ends
BARS={'二':(2,0),'三':(3,0),'四':(2.8,3.8),'五':(3,2),'六':(1.8,0),'七':(1.3,2),'八':(1.3,2),'九':(1.6,2.6),'十':(1.0,1.2),'半':(2,1.2),'外':(2,3),'反':(3.4,2.4),'再':(4.6,3.2),'豆':(4.2,2.4),'曰':(3.2,2.2),'日':(3.2,2.2),'弗':(3.2,2.6),'厶':(1.7,1.5),'镸':(3.9,1.6),'巛':(1.5,3.6),'刍':(4.3,1.6),'⻊':(4.6,2.5)}      # level and upright strokes that share the height and the width
FAIR=.05      # radius for evening out the outline, as a part of t
CALM=(.45,.045)  # long shallow waves go too: radius, and the height of wave that counts as one, as parts of t
def fair(p,t):
    'even out what stretching did to an outline, and leave its corners and brush ends alone'
    q=np.vstack([p,p[:1]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=max(40,int(d[-1]/1.5)); u=np.linspace(0,d[-1],n,endpoint=False); q=np.stack([np.interp(u,d,q[:,i]) for i in(0,1)],1)
    f=np.fft.rfftfreq(n,d[-1]/n)
    def low(v,r,twice=True): g=np.exp(-2*(np.pi*f*r)**2); g=g*(2-g) if twice else g; return np.stack([np.fft.irfft(np.fft.rfft(v[:,i])*g,n) for i in range(v.shape[1])],1)          # a second pass gives back what the first one shrank
    a=low(q,t*FAIR); b=low(q,t*CALM[0]); e=np.hypot(*(a-b).T)/(t*CALM[1]); e=low(np.minimum(e,4)[:,None]**2,t*CALM[0]*.6,False); w=np.exp(-np.maximum(e,0)); return (a+(b-a)*w)[::2]
def ring(w,h,t):
    'the small circle, a little heavier at the lower right, where the brush turns'
    a=np.linspace(0,2*np.pi,48,endpoint=False); on=np.arange(48)%2==0; r=np.where(on,1,1/math.cos(2*np.pi/48)); u=np.stack([np.cos(a),np.sin(a)],1)*r[:,None]
    return [(u*(w/2,h/2)+(w/2,h/2),on),((u*(w/2-t,h/2-t)+(w/2-.08*t,h/2+.08*t))[::-1],on[::-1])]
@functools.lru_cache(None)
def lay(name,w,h,t,flat=False):
    'the strokes of a letter, filling a box w by h exactly, from its lower left corner'
    if name=='。': return ring(w,h,t),np.ones(2)
    L,A,span=letter(name); k=t*WEIGHT*SMALL(t)/(sum(s.area for s in L)/sum(s.len for s in L))*PLUS.get(name,1); kx,ky=k,k*RAISE
    if not flat:
        r,c=BARS.get(name[0],(0,0))
        if r: ky=min(ky,FILL*h/(r*48))
        if c: kx=min(kx,FILL*w/(c*66))
        kx=min(kx,ky*1.6); ky=min(ky,kx*1.25)
    m=w/span[0] if flat else math.sqrt(w/span[0]*h/span[1]); e=min(1,m/math.sqrt(kx*ky))**ENDS*FLARE.get(name,1)
    M=[((s.along*(1-(1-e)*s.end)*(1-.6*s.hide))[:,None],(s.body+s.flare*e*(1-.9*s.hide))[:,None]) for s in L]       # no brush end shows where a level stroke runs into another
    def draw(sx,sy):
        out=[]
        for s,(al,ac),(a,c) in zip(L,M,A):
            d=direction(c*(sx,sy),3); g=np.arctan2(s.dir[:,0]*d[:,1]-s.dir[:,1]*d[:,0],(s.dir*d).sum(1))*TURN; g=np.interp(s.u,U,g); co,si=np.cos(g)[:,None],np.sin(g)[:,None]
            tt=s.t*co+s.n*si; nn=s.n*co-s.t*si; b=s.p*(kx,ky); out.append(b+s.soft((tt*al+nn*ac)*(kx,ky)+a*(sx,sy)-b))
        return out
    def box(P): return np.min([p.min(0) for p in P],0),np.max([p.max(0) for p in P],0)
    sx,sy=w*.85,span[1]*(w/span[0])*FLAT if flat else h*.8
    for _ in range(25):
        lo,hi=box(draw(sx,sy)); d=w-(hi-lo)[0]; sx=max(.1*w,sx+d); g=0
        if not flat: g=h-(hi-lo)[1]; sy=max(.02*h,sy+g)
        if abs(d)<.05 and abs(g)<.05: break
    P=[fair(p,t) for p in draw(sx,sy)]; lo,hi=box(P); q=hi-lo; c=np.array([w/q[0],1 if flat else h/q[1]]); org=np.array([lo[0],(lo[1]+hi[1])/2 if flat else lo[1]]); out=[]
    for p in P: z=np.array(curves((p-org)*c)); out.append((z[:,:2],z[:,2]>0))
    return out,c
def path(S,dx=0,dy=0):
    o=skia.Path()
    for p,on in S:
        p=p+(dx,dy); n=len(p); i0=int(np.nonzero(on)[0][0]); o.moveTo(*map(float,p[i0])); i=i0+1
        while i<=i0+n:
            j=i%n
            if on[j]:
                if i<i0+n: o.lineTo(*map(float,p[j]))
                i+=1
            else: e=(i+1)%n; o.quadTo(*map(float,p[j]),*map(float,p[e])); i+=2
        o.close()
    return o
DONE={}        # letters that are laid out already
def size(name,box,t,flat=False): x0,y0,x1,y1=box; return name,round(x1-x0,1),round(y1-y0,1),t,flat
def put(name,box,t,flat=False):
    x0,y0,x1,y1=box; k=size(name,box,t,flat); S=(DONE.get(k) or lay(*k))[0]; return path(S,x0,(y0+y1)/2 if flat else y0)

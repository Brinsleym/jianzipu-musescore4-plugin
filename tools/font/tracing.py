'Turns the dense outlines of strokes.py into curves with few points, each tied to the centre line. Writes strokes.json'
import json,numpy as np
from strokes import LINES,extract,dense
from fontTools.cu2qu import curve_to_quadratic
def bez(c,t): t=t[:,None]; return (1-t)**3*c[0]+3*t*(1-t)**2*c[1]+3*t*t*(1-t)*c[2]+t**3*c[3]
def fit(P,ta,tb,tol):
    'cubic curves through P (Schneider)'
    n=len(P)
    if n==2: d=(P[1]-P[0])/3; return [np.array([P[0],P[0]+d,P[1]-d,P[1]])]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=s[-1]; t=s/L
    for it in range(8):
        b0,b1,b2,b3=(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3
        A1=b1[:,None]*ta; A2=b2[:,None]*tb; R=P-(b0+b1)[:,None]*P[0]-(b2+b3)[:,None]*P[-1]
        a,b,c=(A1*A1).sum(),(A1*A2).sum(),(A2*A2).sum(); x,y=(A1*R).sum(),(A2*R).sum(); D=a*c-b*b
        al,be=((x*c-y*b)/D,(a*y-b*x)/D) if abs(D)>1e-9 else (L/3,L/3)
        if not(L*.02<al<L*1.2 and L*.02<be<L*1.2): al=be=L/3
        C=np.array([P[0],P[0]+al*ta,P[-1]+be*tb,P[-1]]); Q=bez(C,t); e=np.hypot(*(Q-P).T); i=int(e.argmax())
        if e[i]<tol: return [C]
        if e[i]>8*tol or it and e[i]>.9*last: break          # too far off, or no longer getting better: cut in two
        last=e[i]
        d1=3*((1-t)**2)[:,None]*(C[1]-C[0])+6*(t*(1-t))[:,None]*(C[2]-C[1])+3*(t*t)[:,None]*(C[3]-C[2]); d2=6*(1-t)[:,None]*(C[2]-2*C[1]+C[0])+6*t[:,None]*(C[3]-2*C[2]+C[1])
        num=((Q-P)*d1).sum(1); den=(d1*d1).sum(1)+((Q-P)*d2).sum(1); t=np.clip(np.where(abs(den)>1e-9,t-num/np.where(den==0,1,den),t),0,1); t[0],t[-1]=0,1
        if (np.diff(t)<0).any(): t=s/L
    i=min(max(i,1),n-2); a,b=max(0,i-4),min(n-1,i+4); m=P[b]-P[a]; m/=np.hypot(*m)
    return fit(P[:i+1],ta,-m,tol)+fit(P[i:],m,tb,tol)
def curves(P,tol=.6,deg=48):
    'closed dense outline -> [x,y,on]; the round tips of the brush stay round, only sharp turns become corners'
    keep=np.hypot(*(P-np.roll(P,1,0)).T)>.25; P=P[keep]; n=len(P)
    a1=P-np.roll(P,1,0); b1=np.roll(P,-1,0)-P; t1=abs(np.degrees(np.arctan2(a1[:,0]*b1[:,1]-a1[:,1]*b1[:,0],(a1*b1).sum(1))))
    C=[i for i in range(n) if t1[i]>deg and t1[i]==max(t1[(i+k)%n] for k in range(-2,3))]
    smooth=not C
    if smooth: C=[int(P[:,0].argmin())]
    out=[]
    for u,v in zip(C,C[1:]+[C[0]+n]):
        Q=P[np.arange(u,v+1)%n]
        if len(Q)<2: continue
        if smooth: ta=P[(u+1)%n]-P[u-1]; ta/=np.hypot(*ta); tb=-ta
        else: j=min(2,len(Q)-1); ta=Q[j]-Q[0]; ta/=np.hypot(*ta); tb=Q[-1-j]-Q[-1]; tb/=np.hypot(*tb)
        for c in fit(Q,ta,tb,tol):
            q=curve_to_quadratic([tuple(z) for z in c],.6); out.append((q[0][0],q[0][1],1)); off=q[1:-1]
            for k,z in enumerate(off):
                out.append((z[0],z[1],0))
                if k<len(off)-1: w=off[k+1]; out.append(((z[0]+w[0])/2,(z[1]+w[1])/2,1))
    return out
def blur(v,r):
    'smooth along a line; the ends keep their place'
    r=max(1,int(round(r))); g=np.exp(-np.linspace(-2.5,2.5,2*r+1)**2/2); g/=g.sum(); p=np.vstack([2*v[0]-v[r:0:-1],v,2*v[-1]-v[-2:-r-2:-1]]); return np.stack([np.convolve(p[:,k],g,'valid') for k in range(v.shape[1])],1)
def direction(M,r=4): t=np.gradient(blur(M,r),axis=0); return t/np.maximum(np.hypot(*t.T),1e-9)[:,None]
N=121          # points on a centre line
def centre(Q,line):
    'the line half way between the two sides of a stroke, starting from a rough one; also where the corners of the rough one lie on it'
    M,s=dense(line,1); u=np.linspace(0,s[-1],N); M=np.stack([np.interp(u,s,M[:,k]) for k in(0,1)],1)
    at=[int(np.hypot(*(M-np.array(q)).T).argmin()) for q in line]; at[0],at[-1]=0,N-1
    L=s[-1]; r=max(2,N*26/L)
    for it in range(6):
        T=direction(M,r/2); D=((Q[:,None]-M[None])**2).sum(2); k=D.argmin(1); d=Q-M[k]; v=d[:,1]*T[k,0]-d[:,0]*T[k,1]; al=abs((d*T[k]).sum(1)); lo,hi=np.full(N,np.nan),np.full(N,np.nan)
        for i in range(N):
            near=(abs(k-i)<=max(1,N*5/L))&(al<7); a=v[near]
            if (a>0).any() and (a<0).any(): hi[i]=np.median(a[a>0]); lo[i]=np.median(a[a<0])
        c=(hi+lo)/2; ok=~np.isnan(c)&(np.arange(N)>N*.04)&(np.arange(N)<N*.97)
        if ok.sum()<5: break
        c=np.interp(np.arange(N),np.nonzero(ok)[0],np.clip(c[ok],-16,16)); M=blur(M+blur((c[:,None]*np.stack([-T[:,1],T[:,0]],1))*.8,r*.6),r*.35)
    return M,at
def anchor(Q,M,sigma):
    'the place on the centre line that a point belongs to, blended so that neighbours stay together, as a position 0..1 and as a point'
    D=((Q[:,None]-M[None])**2).sum(2); W=np.exp(-(D-D.min(1)[:,None])/(2*sigma**2)); w=W.sum(1); return (W@M)/w[:,None],(W@np.linspace(0,1,N))/w
def even(P,step=3):
    'closed outline with even steps and the jitter of the source taken out; sharp corners stay'
    P=P[np.hypot(*(P-np.roll(P,1,0)).T)>.3]; Q=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; n=int(d[-1]/step); u=np.linspace(0,d[-1],n,endpoint=False); return np.stack([np.interp(u,d,Q[:,0]),np.interp(u,d,Q[:,1])],1)
if __name__=='__main__':
    O={}; n=0
    for ch,L in LINES.items():
        r,_,cuts=extract(ch); O[ch]=[]
        for P,l,cut in zip(r,[l for l in L if l],cuts):
            Q=even(P); M,at=centre(Q,l); A,u=anchor(Q,M,24); n+=len(Q)
            k=[int(np.hypot(*(M-np.array(z)).T).argmin())/(N-1) for z in cut]      # ends that lie hidden in another stroke
            O[ch].append({'at':at,'open':[int(any(z<.07 for z in k)),int(any(z>.93 for z in k))],'centre':[[round(float(z),1) for z in m] for m in M],'points':[[round(float(z),1) for z in (*q,*a)]+[round(float(w),4)] for q,a,w in zip(Q,A,u)]})
    json.dump(O,open('strokes.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); print(len(O),'letters',sum(map(len,O.values())),'strokes',n,'points')

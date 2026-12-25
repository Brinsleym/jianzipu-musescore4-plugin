from bot import *
SURF=skia.Surface(NX,NY)
def mask(p):
    S=skia.Surface(NX,NY); c=S.getCanvas(); c.clear(skia.ColorWHITE); c.scale(1/RES,1/RES); c.translate(-X0,-Y0); c.drawPath(p,skia.Paint()); return S.toarray()[:,:,0]<128
def vgap(a,b,side=5):
    'free height between a (above) and b (below), looking a little to the sides too'
    A,B=mask(a),mask(b); lo=np.where(A.any(0),A.argmax(0),9999); hi=np.where(B.any(0),NY-1-B[::-1].argmax(0),-9999)
    hi=np.max([np.roll(hi,k) for k in range(-side,side+1)],0); return float((lo-hi).min()*RES)
# heights that numbers ask for when they share a column
NEED={1:.3,2:.62,3:.95,4:1,5:1.08,6:1.0,7:.92,8:.72,9:.95,10:.9,'b':1.0,'w':1.15}
def pieces(n): return {11:[10,1],12:[10,2],13:[10,3]}.get(n,[n])
def one(n,x0,y0,x1,y1,t):
    if n=='b': 
        w=(x1-x0)*.04; return fit('半',x0+w,y0,x1-w,y1,min(t,(x1-x0)/5.4),keep=HALF)
    if n=='w': return fit('外',x0,y0,x1,y1,min(t,(x1-x0)/6.2,(y1-y0)/6))
    if n==1: return fit('一',x0,(y0+y1)/2,x1,None,t)
    if n==2: return fit('二',x0,y0,x1,y1,t)
    if isinstance(n,str): return fit(n,x0,y0,x1,y1,t)
    w=x1-x0; k={3:.02,4:.05,10:.04}.get(n,0)*w; return digit(n,Box(x0+k,y0,x1-k,y1),t)
FLAT=(1,2,3)
def stack(L,box,t,gap,need=NEED,most=None):
    'signs of L one above the other, evenly spaced, together filling the box; most: tallest that a sign of need 1 may get'
    x0,y0,x1,y1=box; th=t*H; most=most or 1.12*(x1-x0)
    gaps=[gap*(2.1 if a in FLAT and b in FLAT else 1.3 if a in FLAT and b in(4,5) or a in(4,5) and b in FLAT else 1) for a,b in zip(L,L[1:])]
    nd=np.array([need.get(n,1.) for n in L]); hs=nd*min(most,(y1-y0-sum(gaps))/nd.sum())
    for it in range(5):
        P=[]; y=y1
        for i,(n,h) in enumerate(zip(L,hs)):
            h=max(h,th+4); p=one(n,x0,y-h,x1,y,t)
            if P: p=move(p,0,vgap(P[-1],p)-gaps[i-1])
            P.append(p); y=bounds(p)[1]-(gaps[i] if i<len(gaps) else 0)
        free=bounds(P[-1])[1]-y0
        if abs(free)<4: break
        flex=np.array([0. if n==1 else h for n,h in zip(L,hs)]); 
        if not flex.sum(): break
        new=hs+free*flex/flex.sum(); hs=np.minimum(new,nd*most) if free>0 else new
    if abs(free)>=4: P=[move(p,0,-free*(k+.5)/len(P)) for k,p in enumerate(P)]
    return P
def contours(ch):
    p=SRC[0][0].path(ch)[0]; m=[];c=None
    for v,pt in p:
        if v==skia.Path.kMove_Verb: c=skia.Path(); c.moveTo(pt[0])
        elif v==skia.Path.kLine_Verb: c.lineTo(pt[1])
        elif v==skia.Path.kQuad_Verb: c.quadTo(pt[1],pt[2])
        elif v==skia.Path.kClose_Verb: c.close(); m.append(bounds(c))
    return m
_c=contours('半'); HALF=tuple(i for i,b in enumerate(_c) if b[3]-b[1]>500)
FING={'da':('大',(0,0,.54,1)),'sh':('亻',(0,0,.37,1)),'zh':('中',(.03,.0,.46,1)),'mi':('夕',(0,0,.53,1)),'gui':('⻊',(.02,0,.42,1))}
HUIX={'da':.555,'sh':.42,'zh':.52,'mi':.555,'gui':.455,'':.18}
def left(f,h,n,b,t,g=None):
    'left-hand block: finger, hui, tenths past the hui'
    g=g or t*.42
    if f=='s': return [fit('艹',*b.at(.03,0,.97,1),t,xs=((65,65),(290,225),(420,355),(560,620),(700,760),(924,924)),ys=((215,130),(400,400),(617,617)))]
    if f=='jiu': return [fit('尤',*b.at(.12,0,.88,1),t*1.05)]
    P=[]
    if f and not h and not n:
        ch,a=FING[f]; w=(a[2]-a[0])*1.25; return [fit(ch,*b.at(.5-w/2,0,.5+w/2,1),t*1.05)]
    if f: ch,a=FING[f]; P.append(fit(ch,*b.at(*a),t))
    L=(pieces(h) if h else [])+([n] if n else [])
    x=HUIX[f]; r=1 if f else .82
    if len(L)==1:
        a={1:(0,.3,1,.7),2:(0,.12,1,.84),3:(0,.06,1,.93),4:(.02,.1,.98,.92),5:(0,.06,1,.96),6:(0,.02,1,1),7:(0,.03,1,.99),8:(0,.05,1,.95),9:(0,.0,1,1),10:(.02,.02,.98,.98),'b':(.05,0,.95,1),'w':(0,0,1,1)}[L[0]]
        box=b.at(x+a[0]*(r-x),a[1],x+a[2]*(r-x),a[3]); draw=lambda *q:one(L[0],*q,t*.96)
        if P: P.append(place(draw,box,field(P[0]),g,cost=(1,1.2,3,1.2)))
        else: P.append(draw(*box))
    else:
        tt=t*(.86 if len(L)==2 else .78); box=b.at(x+.01,0,r,1)
        draw=lambda *q:union(*stack(L,q,tt,tt*.5))
        P.append(place(draw,box,field(P[0]),g,cost=(1,2,3,2)) if P else draw(*box))
    return P
W=840
PB=Box(0,-60,W,900); LB=Box(0,410,W,900); SB=Box(122,664,718,900)      # plain character, left-hand block, open string
TOPS={'g':389,'i':384,'m':389,'b':382,'d':382,'u':389,'z':387,'mt':389,'mg':389,'gi':384,'dz':386,'t':389}
def low(st,s,t=69):
    y=TOPS.get(st) or (408 if s in(6,7) else 386)
    return bottom(st,s,Box(0,-300,W,y),t,deep=.6)
def opened(st,s,t=76):
    y={'g':712,'m':690,'t':672,'mt':684,'mg':684,'u':640}.get(st) or 622
    return bottom(st,s,Box(0,-210,W,y),t,deep=.6)
def plain(st,s,t=82): return bottom(st,s,PB,t)
if __name__=='__main__':
    import time; T=time.time()
    Lh=[('da',7,6),('mi',9,0),('zh',9,0),('sh',7,0),('da',6,4),('mi',7,9),('da',5,6),('da',9,'b'),('mi',10,8),('da',11,0),('zh',12,0),('da',13,1),('mi','w',0),('da',0,0),('',7,6),('',9,0),('jiu',0,0),('mi',13,'b')]
    lp=[left(*l,LB,62) for l in Lh]; print('left',time.time()-T)
    Bt=[('g',4),('t',7),('m',6),('i',5),('b',5),('u',7),('d',3),('z',1),('mt',4),('mg',2),('gi',4),('',5)]
    bp=[low(*q) for q in Bt]; print('all',time.time()-T)
    show([[l+bp[(i+j)%len(bp)] for i,l in enumerate(lp[:9])] for j in range(3)]+[[l+bp[(i+j)%len(bp)] for i,l in enumerate(lp[9:])] for j in range(3)],'left.png',cell=(165,215),size=.16,base=950); print(MISS)

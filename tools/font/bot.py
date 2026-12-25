from jz import *
def remap(p,g):
    o=skia.Path(); g2=lambda q:g(q.fX,q.fY)
    for v,pt in p:
        if v==skia.Path.kMove_Verb: o.moveTo(*g2(pt[0]))
        elif v==skia.Path.kLine_Verb: o.lineTo(*g2(pt[1]))
        elif v==skia.Path.kQuad_Verb: o.quadTo(*g2(pt[1]),*g2(pt[2]))
        elif v==skia.Path.kClose_Verb: o.close()
    return o
def tuck(xh,yh,k):
    'shorten a hook at the lower left: points left of xh and below yh move towards xh'
    def g(x,y):
        if x<xh and y<yh: x+=(xh-x)*(1-k)*min(1,(yh-y)/(.35*(yh+110)))
        return x,y
    return g
def dip(xl,y0,k):
    'shorten a hook at the lower right: points right of xl and above y0 move down'
    return lambda x,y: (x,y0+(y-y0)*k) if x>xl and y0<y<320 else (x,y)
def raise_bar(x,y):
    '乇: the bar higher and the hook shorter, so that a number fits under it'
    if x>700 and 20<y<320 : return x,20+(y-20)*.5
    if x<=400 and y<520: return x,y+118
    return x,np.interp(y,(-60,200,300,480,771),(-60,200,422,592,771))
import numpy as np
import jz
_raw=jz.raw
EDIT={'勹':tuck(735,130,.62),'𠃌':tuck(740,140,.6),'丁':tuck(470,120,.6),'乇':raise_bar,'乚':dip(700,20,.8)}
@functools.lru_cache(None)
def raw(ch,i=0,keep=None,xs=None,ys=None):
    p=_raw(ch,i,keep)
    if ch in EDIT: p=remap(p,EDIT[ch])
    return warp(p,xs,ys) if xs or ys else p
jz.raw=raw
# --- finding room: the number takes the wished box, moved and shrunk just enough to keep its distance
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
RES=5; X0,Y0,NX,NY=-300,-500,400,400        # raster: 5 units a pixel
def field(p):
    'distance from every pixel to the shape'
    S=skia.Surface(NX,NY); c=S.getCanvas(); c.clear(skia.ColorWHITE); c.scale(1/RES,1/RES); c.translate(-X0,-Y0); c.drawPath(p,skia.Paint())
    return edt(S.toarray()[:,:,0]>=128)*RES
def outline(p,n=260):
    m=skia.PathMeasure(p,False); L=[]; tot=0
    while True:
        l=m.getLength(); L.append(l); tot+=l
        if not m.nextContour(): break
    m=skia.PathMeasure(p,False); P=[]
    for l in L:
        k=max(8,int(n*l/tot))
        for i in range(k): 
            r=m.getPosTan(l*i/k); q=r[0] if isinstance(r,(tuple,list)) else r; P.append((q.fX,q.fY))
        m.nextContour()
    return np.array(P)
G=np.array(np.meshgrid(*[np.arange(0,9)]*4,indexing='ij')).reshape(4,-1).T
G=G[np.argsort((G**1.4).sum(1),kind='stable')]
def place(draw,box,F,g,step=None,cost=(1,1,1,1)):
    'draw(x0,y0,x1,y1) inside the wished box so that it stays g away from what F was made of'
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0; p=draw(*box); P=outline(p)
    d=lambda P:F[np.clip(((P[...,1]-Y0)/RES).astype(int),0,NY-1),np.clip(((P[...,0]-X0)/RES).astype(int),0,NX-1)]
    if d(P).min()>=g: return p
    st=np.array(step or (.03*w,.03*h,.03*w,.03*h)); C=G*st           # how far each edge comes in: left, bottom, right, top
    U=np.stack([(P[:,0]-x0)/w,(P[:,1]-y0)/h],1); best=None
    order=np.argsort(((G*np.array(cost))**1.4).sum(1),kind='stable')
    for k in range(0,len(order),256):
        c=C[order[k:k+256]]; xx=x0+c[:,0:1]+U[None,:,0]*(w-c[:,0:1]-c[:,2:3]); yy=y0+c[:,1:2]+U[None,:,1]*(h-c[:,1:2]-c[:,3:4])
        m=d(np.stack([xx,yy],-1)).min(1); ok=np.nonzero(m>=g)[0]
        if len(ok): c=c[ok[0]]; return draw(x0+c[0],y0+c[1],x1-c[2],y1-c[3])
        i=m.argmax()
        if best is None or m[i]>best[0]+3: best=(m[i],c[i])
    c=best[1]; MISS.append(round(best[0])); return draw(x0+c[0],y0+c[1],x1-c[2],y1-c[3])
MISS=[]
def clip(p,y): 
    r=skia.Path(); r.addRect(skia.Rect.MakeLTRB(-3000,y,3000,3000)); return tidy(skia.Op(p,r,skia.PathOp.kIntersect_PathOp),odd=True)
def gou(top=806,flat=610,foot=400):
    'warp of 勹: heights of the start of its slant, of its horizontal and of the foot of the slant'
    return ((-97,-97),(100,100),(282,foot),(560,flat-40),(650,flat+50),(806,top))
HEAVY=((86,86),(765,741),(877,877))
# where the string number goes inside each stroke
IN={
 '':{1:(0,.2,1,.8),2:(0,.1,1,.9),3:(.02,.1,.98,.92),4:(.04,.12,.96,.9),5:(0,.06,1,.94),6:(0,.02,1,.98),7:(0,.04,1,.98)},
 'g':{1:(.0,.22,.74,.50),2:(.0,.17,.76,.63),3:(.0,.155,.77,.66),4:(.03,.12,.77,.63),5:(-.01,.13,.77,.68),6:(.0,.07,.77,.71),7:(.0,.105,.77,.70)},
 't':{1:(.21,.4,.93,.8),2:(.21,.26,.9,.9),3:(.21,.25,.9,.96),4:(.23,.23,.89,.94),5:(.18,.22,.88,1),6:(.2,.2,.93,1),7:(.17,.19,.87,1)},
 'm':{1:(.04,.08,.96,.30),2:(.08,.0,.92,.37),3:(.06,0,.94,.37),4:(.12,0,.88,.37),5:(.03,0,.97,.385),6:(.08,0,.92,.395),7:(.08,0,.94,.395)},
 'i':{1:(.02,.16,.74,.42),2:(.02,.12,.76,.51),3:(.02,.12,.75,.55),4:(.04,.10,.755,.54),5:(-.01,.11,.755,.56),6:(.02,.06,.755,.57),7:(.02,.09,.755,.57)},
 'b':{1:(.30,.12,1,.40),2:(.30,.02,1,.48),3:(.29,.0,1,.5),4:(.33,0,.98,.47),5:(.27,0,1.02,.51),6:(.28,0,1.02,.52),7:(.26,0,1.02,.52)},
 'u':{1:(.33,.24,.92,.50),2:(.32,.18,.92,.64),3:(.32,.16,.92,.67),4:(.33,.15,.89,.65),5:(.30,.15,.92,.67),6:(.30,.14,.92,.69),7:(.30,.14,.92,.69)},
 'd':{1:(.0,.32,.6,.62),2:(.0,.24,.6,.72),3:(.0,.22,.6,.76),4:(.02,.22,.6,.70),5:(-.02,.22,.60,.76),6:(-.02,.18,.60,.80),7:(-.02,.21,.60,.78)},
 'z':{1:(.02,.18,.72,.46),2:(.03,.14,.74,.5),3:(.02,.12,.75,.52),4:(.06,.10,.76,.51),5:(.0,.11,.76,.53),6:(.02,.06,.76,.54),7:(.02,.09,.76,.54)},
 'dz':{1:(.02,.17,.57,.43),2:(.03,.12,.585,.47),3:(.02,.10,.59,.49),4:(.045,.095,.60,.49),5:(.0,.135,.58,.51),6:(.02,.07,.585,.515),7:(.02,.125,.585,.52)},
 'mt':{1:(.255,.25,.86,.53),2:(.22,.20,.86,.58),3:(.22,.175,.86,.59),4:(.22,.165,.87,.595),5:(.2,.165,.86,.60),6:(.22,.15,.88,.605),7:(.2,.14,.86,.60)},
 'mg':{1:(.02,.16,.74,.40),2:(.02,.13,.76,.43),3:(.02,.11,.75,.45),4:(.05,.055,.70,.465),5:(.0,.11,.755,.455),6:(.02,.115,.725,.475),7:(.02,.105,.74,.47)},
 'gi':{1:(.02,.14,.74,.36),2:(.02,.10,.76,.43),3:(.01,.08,.75,.45),4:(.05,.08,.755,.44),5:(-.01,.08,.755,.46),6:(.02,.04,.755,.47),7:(.02,.06,.755,.47)}}
# 抹 and 挑: heights under a left hand (l), under 散 (o) and alone (p), with the box they were set in; how wide each number is, and how much of the height it takes
MO={'l':((-300,389),(190,42,650,385),(-300,-2)),'o':((-210,690),(180,215,660,605),(-212,165)),'p':((-60,900),(165,400,675,900),(-60,345))}
TIAO={'l':((-300,389),(-140,300)),'o':((-210,634),(-45,470)),'p':((-60,900),(110,650))}
WIDE={'m':{1:(190,650),2:(185,655),3:(185,655),4:(215,630),5:(175,665),6:(180,660),7:(180,665)},'t':{1:(200,690),2:(195,690),3:(195,690),4:(222,668),5:(180,700),6:(185,705),7:(180,700)}}
TALL={'m':{1:1,2:.62,3:.88,4:.86,5:.97,6:1,7:1},'t':{1:1,2:.62,3:.86,4:.8,5:.95,6:1,7:.97}}
def room(st,s,stage):
    'where the number goes, as parts of the box; for 抹 also the place of 木'
    q=MO[stage] if st=='m' else TIAO[stage]; (a,z),(lo,hi)=q[0],q[-1]
    if st=='t' and stage=='o' and s in(1,2,6,7): z=672
    f=lambda y:(y-a)/(z-a); h=(hi-lo)*TALL[st][s]; c=(lo+hi)/2+(10 if st=='t' and s in(2,3) else 0); x0,x1=WIDE[st][s]
    return (x0/840,f(c-h/2),x1/840,f(c+h/2)),(st=='m' and (q[1][0]/840,f(q[1][1]),q[1][2]/840,f(q[1][3])))
LIGHT={'i':.93,'z':.94,'b':.98,'u':.95,'m':.98,'mt':.88,'mg':.84,'gi':.84,'dz':.80}
DEEP={'i':.08,'z':.04,'mt':.08,'mg':.14,'gi':.14,'dz':.14,'csuo':.06,'jsuo':.06}           # crowded characters reach further down
NEAR=((-78,-78),(60,-42),(838,838))          # 木 with a short stem, so that the number below it gets the height
FOOT=(0,.12,.24,.33,.34,.35,.35,.33)           # height of a number under 弗
def heap(st,s,b,t,aside=0):
    'signs that stand on their number: 拂, 蠲 with one string or two, 长锁 and 急锁 with a string or without; aside: weight of a 绰 beside 弗 or 厶'
    F=lambda ch,area,k: fit(ch,*b.at(*area),t*k); N=lambda n,area,k: digit(n,b,t*k,area)
    if st=='f': h=FOOT[s]; return [F('弗',(0,h+.03 if s else 0,.82 if aside else 1,1),.86)]+([fit('⺊',*b.at(.78,.735,1,1),aside)] if aside else [])+([N(s,(.04,0,.96,h) if s>3 else (0,0,1,h),.86)] if s else [])
    if st=='j':
        if aside:
            two=s>7; P=[F('厶',(.03,.62,.67,1) if two else (.0,.46,.80,1) if s else (0,.10,.86,.92),.88 if two else 1),fit('⺊',*b.at(*(.70,.69,.93,1) if two else (.74,.74,.98,1)),aside)]
            return P+([N(s//10,(.08,.335,.92,.59),.8),N(s%10,(.02,0,.98,.29),.8)] if two else [N(s,(.02,0,.98,.43),.95)] if s else [])
        if not s: return [F('厶',(.03,.14,.97,.86),1)]
        if s<8: return [F('厶',(.07,.46,.93,1),1),N(s,(.02,0,.98,.43),.95)]
        return [F('厶',(.17,.62,.83,1),.88),N(s//10,(.08,.335,.92,.59),.8),N(s%10,(.02,0,.98,.29),.8)]
    ch,x,(p,q,h)=('刍',.14,(.58,.24,.215)) if st=='jsuo' else ('镸',.10,(.645,.275,.25))
    if not s: y=.51 if st=='jsuo' else .54; return [F(ch,(x-.02,y,1.02-x,1),.9),F('巛',(.24,0,.76,y-.04),.86)]
    d={1:.09,2:.05,6:-.025}.get(s,0); return [F(ch,(x,p-d*.6,1-x,1),.78),F('巛',(.285,q-d,.715,p-d*.6-.03),.76),N(s,(.03,0,.97,h-d),.8)]
def bottom(st,s,b,t,n=None,g=None,deep=1,low=False):
    'pieces of the bottom block: the stroke, then the number'
    b=Box(b.x0,b.y0-DEEP.get(st,0)*deep*b.h,b.x1,b.y1); t*=LIGHT.get(st,1); n=(n or t*({'m':.80,'t':.89}.get(st,.94) if s else .94)); P=[]
    if st in('f','j','csuo','jsuo'): return heap(st,s,b,t)
    at,wood=room(st,s,'l' if low else 'p' if deep in(0,1) else 'o') if s and st in('m','t') else (s and IN.get(st,IN['']).get(s),None)
    F=lambda ch,area,k=1,**a: P.append(fit(ch,*b.at(*area),t*k,**a))
    if st in('g','mg'):
        if st=='g': F('勹',(0,0,1,1),xs=HEAVY,ys=gou(flat=640 if low else 612,foot=478 if low else 448))
        else: F('木',(.02,.685,.98,1),ys=NEAR); F('勹',(0,0,1,.665),xs=((86,86),(340,230),(420,320),(765,750),(877,877)),ys=gou(806,650,500))
    if st in('t','mt'):
        if st=='t': F('乚',(0,0,1,.8))
        else: F('木',(.02,.65,.98,1),ys=NEAR); F('乚',(.02,0,.98,.605))
    if st=='m': F('木',(0,0,1,1)) if not s else F('木',wood,.80)
    if st in('i','gi'):
        top,mid=(1,.655 if deep<1 else .63) if st=='i' else (.86,.55)
        F('勹',(0,0,1,top-.09),xs=((86,86),(340,385),(420,480),(765,750),(877,877)),ys=gou(806,(mid/(top-.09))*903-97,((mid-.17)/(top-.09))*903-97))
        q=fit('口',*b.at(.23,mid-.12,.77,top),t*.95); P.append(clip(q,b.at(0,mid,1,1)[1]))
        if st=='gi': F('冖',(.03,.84,.97,1))
    if st=='b': F('尸',(0,0,.96,1),ys=((-91,-91),(420,400),(758,758)))
    if st=='u': F('乇',(0,0,1,1),xs=((44,44),(150,110),(420,235),(500,315),(959,959)))
    if st=='d': F('丁',(0,0,1,1),xs=((93,93),(480,640),(570,730),(930,930)))
    if st=='z': F('亠',(.08,.8,.92,1),.92); F('丷',(.27,.64,.73,.83),.88); F('𠃌',(0,0,1,.65),xs=((114,114),(765,750),(863,863)))
    if st=='dz': F('丁',(0,.065,1,1),xs=((93,93),(300,640),(480,775),(570,865),(930,930))); F('亠',(.05,.735,.735,.87),.92); F('丷',(.21,.615,.575,.75),.88); F('𠃌',(0,0,.785,.615),xs=((114,114),(500,530),(765,750),(863,863)))      # 摘 inside the bar and hook of 打
    stroke=union(*P) if P else skia.Path()
    if not s: return [stroke,skia.Path()]
    if not st: return [stroke,digit(s,b,n,IN[st][s])]
    return [stroke,place(lambda *a:digit(s,Box(*a),n),b.at(*at),field(stroke),g or t*(.33 if st in DEEP else .36),step=[k*(b.w if i%2==0 else b.h)*.02 for i,k in enumerate((1,1,1,1))],cost=(1,1.5,1,1.3) if s in(3,4,5) else (1.2,1,1.2,1))]
ST=['','g','t','m','i','b','u','d','z','mt','mg','gi','dz','f','j']      # all with tones, and in a pinch
def gap(a,b,top=60):
    'smallest distance between two shapes, up to top; 0 when they touch'
    if a.isEmpty() or b.isEmpty(): return top
    F=field(a); P=outline(b,900); return min(top,round(float(F[np.clip(((P[:,1]-Y0)/RES).astype(int),0,NY-1),np.clip(((P[:,0]-X0)/RES).astype(int),0,NX-1)].min())))
def show(cells,out,cell=(150,170),size=.13,base=1000):
    'cells: rows of paths, drawn from their own origin'
    W=max(len(r) for r in cells)*cell[0]; HH=len(cells)*cell[1]; S=skia.Surface(W,HH); c=S.getCanvas(); c.clear(skia.ColorWHITE); P=skia.Paint(AntiAlias=True)
    for j,r in enumerate(cells):
        for i,p in enumerate(r):
            if p is None: continue
            c.save(); c.translate(i*cell[0]+18,j*cell[1]+base*size); c.scale(size,-size)
            for q in (p if isinstance(p,(list,tuple)) else [p]): c.drawPath(q,P)
            c.restore()
    S.makeImageSnapshot().save(out,skia.kPNG)
if __name__=='__main__':
    import time; T=time.time()
    B=Box(0,-80,900,900); R=[[bottom(st,s,B,84) if st or s else None for s in range(8)] for st in ST]
    show(R,'bot.png'); 
    print({(st or '-')+str(s):gap(*R[i][s]) for i,st in enumerate(ST) for s in range(1,8) if gap(*R[i][s])<26},time.time()-T)

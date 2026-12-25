from left import *
# ---- tones: 注 beside the stroke, 绰 on its shoulder, 泛 above -----------------
def toned(b,st,s,t,tone,deep,roof=None,n=None,low=False):
    'bottom block in box b with a tone; roof: how high 绰 may reach'
    if not tone: return bottom(st,s,b,t,n,deep=deep,low=low)
    if tone=='zhu':
        P=bottom(st,s,Box(b.x0+(.235 if st!='m' or not s else .07)*b.w,b.y0,b.x1+.03*b.w,b.y1),t*.95,n,deep=deep,low=low); y=P[0] if st else P[1]
        h=b.h; w=fit('氵',b.x0-.03*b.w,b.y0+.04*h,b.x0+.17*b.w,min(b.y1-.02*h,b.y0+.93*h),t*.88)
        return P+[w]
    if tone=='ch' and st in('f','j'): return heap(st,s,b,t*LIGHT.get(st,1),aside=t*.84)
    if tone=='ch':
        roof=roof or b.y1; k=min(.17*b.h+25,150); c=Box(b.x0,b.y0,b.x1,b.y1-k*{'g':.62,'m':.8,'mt':.8,'mg':.8,'z':.85,'dz':.85}.get(st,1.02))
        P=bottom(st,s,c,t*.96,n,deep=deep,low=low); F=field(union(*P)); tt=min(t*.84,.42*k)
        # as low as it can go, with its top at the roof
        x0,x1=(b.x0+.56*b.w,b.x0+.80*b.w) if st!='u' else (b.x0+.12*b.w,b.x0+.36*b.w)
        best=None
        for dx in (0,.05,-.05,.1,-.1,-.15):
            p=place(lambda *q:fit('⺊',*q,tt),(x0+dx*b.w,roof-k*1.5,x1+dx*b.w,roof),F,t*.34,cost=(3,.25,3,9),step=(.02*b.w,.06*k*1.5,.02*b.w,.03*k))
            B=bounds(p); h=B[3]-B[1]
            if best is None or h>best[0]*1.12: best=(h,p)
        return P+[best[1]]
FA=lambda x0,y0,x1,y1,t: fit('爫',x0,y0,x1,y1,t,keep=(1,3),xs=((121,121),(412,470),(556,614),(815,815)))
# ---- 历 with its two strings -------------------------------------------------------
def li(a,z,b,t):
    k=Box(b.x0,b.y0,b.x1,b.y1); chang=fit('厂',k.x0,k.y0,k.x1,k.y1,t); L=[n for n in(a,z) if n]
    if not L: return [chang]
    y1=k.y0+.83*k.h; x0,x1=k.x0+.235*k.w,k.x0+.985*k.w
    if len(L)==1: return [chang,digit(L[0],Box(x0,k.y0+.1*k.h,x1,y1),t*.9)]
    return [chang]+stack(L,(x0,k.y0-.0*k.h,x1,y1),t*.84,t*.44)
# ---- small signs --------------------------------------------------------------------
def column(L,w,t,unit=262,top=900,gap=30,x0=0,need=NEED):
    h=sum(max(.42,need.get(n,1)) for n in L)*unit+gap*(len(L)-1); return stack(L,(x0,top-h,x0+w,top),t,gap,need)
SNEED={**NEED,'上':1.02,'下':1.02,'艹':.62,'女':1.0,1:.3,2:.6}
def slide(d,h,n,w=290,t=45):
    L=([{'s':'上','x':'下'}[d]] if d else [])+(pieces(h) if h else [])+([n] if n else [])
    return column(L,w,t,unit=264,need=SNEED)
def sr1(n): 
    L=['艹']+([n] if n else [])+['女',1]; P=column(L,370,54,unit=325,gap=34,need=SNEED); return [fit('艹',42,705,328,900,40)]+P[1:]
T1=48
def one_sign(v):
    f=lambda ch,w,h,t=T1,**k: [fit(ch,0,900-h,w,900,t,**k)]
    qi=lambda w,y0,y1,t=T1,x=0: fit('巳',x,y0,x+w,y1,t,xs=((189,189),(280,280),(700,760),(948,948)))
    if v=='yin': return f('ラ',360,400,50)
    if v=='nao': return f('犭',270,480,50)
    if v=='zhu': return f('立',400,410)
    if v=='dou': return f('豆',390,430,46)
    if v=='jin': return f('隹',420,450,46)
    if v=='tui': return f('艮',430,450,46)
    if v=='fu': return [fit('𠂉',0,690,420,900,T1),*[fit('日',95,440,365,700-22,44)]]
    if v=='tan': return f('尚',400,470,44)
    if v=='tuo': return f('㐌',440,470,46)
    if v=='fan': return [fit('爫',10,745,390,900,T1,keep=(1,3)),move(qi(430,390,722),0,0)]
    if v=='fanz': return [fit('爫',40,790,370,900,T1,keep=(3,)),fit('止',0,410,430,800,T1)]
    if v=='dai': return [fit('带',0,672,440,900,42,keep=(0,1)),qi(440,350,642,46)]
    if v=='qia': return [fit('爫',10,700,420,900,44),qi(440,350,672,46)]
    if v=='zhua': return [fit('爪',0,590,440,900,42),qi(372,350,640,45,68)]
    if v=='qia.l': return [fit('爫',165,185,645,389,54),fit('巳',50,-300,810,152,65,xs=((189,189),(280,280),(700,760),(948,948)))]
    if v=='tc3s':
        W3=1000; P=[fit('爫',250,742,750,910,50),fit('曰',310,520,690,722,46),fit('一',0,470,W3,None,64)]
        P+=[fit('丨',470,-290,530,480,62) if 0 else fit('丄',0,0,1,1,1) if 0 else bar(500,-300,470,62)]
        P+=[fit('声',10,-270,440,395,56,keep=(1,2,3)),fit('三',560,-190,985,340,58)]; return P
def bar(x,y0,y1,t):
    'the stem of a pinch, from the vertical stroke of 十'
    p=skia.Op(raw('十',0),rect(440,-200,580,900),skia.PathOp.kIntersect_PathOp) if 0 else None
    q=fit('丨',x-t*.62,y0,x+t*.62,y1,t) if has('丨') else None
    return q
def has(ch): return ord(ch) in SRC[0][0].tt.getBestCmap()
# ---- pinches ------------------------------------------------------------------------
PW=1000; HW=430; FY=560          # width of a pinch, of a half; height of its bar
def frame(rev=False,t=58):
    m=PW/2; P=[fit('一',0,FY,PW,None,t*1.05),bar(m,-320,FY,t)]
    if rev: P+=[fit('反',m-235,770,m+235,1010,48),fit('曰',m-180,FY+42,m+180,752,42)]
    else: P+=[fit('曰',m-205,FY+50,m+205,900,54)]
    return P
if __name__=='__main__':
    import time; T=time.time(); t=lambda *a,**k:toned(*a,**k)
    R=[]
    for tone in ('zhu','ch'):
        R.append([toned(PB,st,s,82,tone,1) for st,s in (('g',4),('t',7),('m',6),('i',5),('b',5),('u',7),('d',3),('z',1),('mt',4),('mg',2),('gi',4),('',5))])
        l=[left('da',7,6,LB,62),left('mi',9,0,LB,62)]
        R.append([l[i%2]+toned(Box(0,-300,W,TOPS.get(st,386)),st,s,69,tone,.6,roof=(400 if i%2 else 392)) for i,(st,s) in enumerate((('g',4),('t',7),('m',6),('i',5),('b',5),('u',7),('d',3),('z',1),('mt',4),('mg',2),('gi',4),('',5)))])
    R.append([left('s',0,0,SB,76)+opened(st,s) for st,s in (('g',4),('t',7),('m',6),('i',5),('b',5),('u',7),('d',3),('z',1),('mt',4),('mg',2),('gi',4),('',5))])
    R.append([li(*q,PB,82) for q in ((0,0),(7,6),(6,5),(5,4),(4,3),(3,2),(2,1),(0,3),(7,1))]+[left('sh',7,0,LB,62)+li(4,3,Box(0,-300,W,376),69),left('s',0,0,SB,76)+li(7,6,Box(0,-250,W,655),74)])
    show(R,'full1.png',cell=(165,225),size=.16,base=950)
    R=[[one_sign(v) for v in ('yin','nao','zhu','dou','jin','tui','fu','tan','tuo','fan','fanz','dai','qia')],[slide('s',7,6),slide('x',9,0),slide('s',10,8),slide('s',11,0),slide('x',13,5),slide('s',8,'b'),slide('x','w',0),slide('s',0,0),slide('x',12,9),sr1(0),sr1(1),sr1(3),sr1(4),sr1(7)],[frame(),frame(True),one_sign('tc3s')]]
    show(R[:2],'full2.png',cell=(150,215),size=.16,base=950); show(R[2:],'full3.png',cell=(250,225),size=.16,base=990); print(time.time()-T,MISS)

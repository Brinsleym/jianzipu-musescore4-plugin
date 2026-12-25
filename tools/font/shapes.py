# Every drawing of the font by name. Name: list of outlines, drawn from the left edge of the character
from full import *
STAGES=('p','o','l')          # string and stroke alone, under 散, under a left hand
def roomy(s,b):
    'a bare number in a tall narrow box keeps its proportions'
    h=min(b.h,b.w*1.22); m=(b.y0+b.y1)/2; return Box(b.x0,m-h/2,b.x1,m+h/2)
def small(st):
    '长锁 and 急锁 alone are small signs'
    return [fit('刍',20,678,400,900,40),fit('巛',90,440,330,655,40)] if st=='jsuo' else [fit('镸',0,690,400,900,42),fit('巛',80,440,320,668,40)]
def until(n):
    '至, and the string where a run ends'
    return [fit('一',0,882,300,None,44),fit('厶',20,640,280,838,40)]+([digit(n,Box(0,370,300,600),44)] if n else [])
def main(st,s,stage,tone):
    if stage=='p' and st in('csuo','jsuo') and not s: return small(st)
    if stage=='p': return toned(PB,st,s,82 if st not in('mt','mg','gi','dz') else 80,tone,1)
    if stage=='o':
        y={'g':664,'m':690,'t':672 if s in(1,2,6,7) else 634,'mt':684,'mg':684,'u':636,'f':650,'j':655,'csuo':640,'jsuo':640}.get(st) or 622
        if tone: y=min(y,630)
        return toned(Box(0,-210,W,y),st,s,75,tone,.6,roof=632)
    y=TOPS.get(st) or (389 if s in(6,7) else 385)
    return toned(Box(0,-300-(50 if tone=='ch' and st in('i','gi','mg','mt','z','dz') else 0),W,y),st,s,69,tone,.6,roof=389,low=True)
HTOP={k:136 for k in('g','m','t','mt','mg','u','z')}
def about(s,x0,y0,x1,y1):
    'the box in which number s fills these bounds'
    a,b,c,d=IN[''][s]; w,h=(x1-x0)/(c-a),(y1-y0)/(d-b); return Box(x0-a*w,y0-b*h,x0-a*w+w,y0-b*h+h)
OPEN={1:(-115,85),2:(-150,120),3:(-190,165),4:(-205,165),5:(-215,185),6:(-215,185),7:(-215,185)}
BARE={'l':lambda s:Box(40,-293,390,103),'o':lambda s:about(s,45,OPEN[s][0],385,OPEN[s][1])}      # a number alone in a half, under a left hand and under 散
def half(st,s,stage,tone):
    if stage=='p': b=Box(0,-300,HW,515)
    elif stage=='o': b=Box(0,-300,HW,min({'g':232,'m':242,'t':230 if s in(1,2,6,7) else 214,'mt':242,'mg':242,'u':216}.get(st) or 212,214 if tone else 999))
    else: b=Box(0,-300,HW,HTOP.get(st) or (136 if s in(6,7) else 132))
    if not st: b=roomy(s,b) if stage=='p' else BARE[stage](s)
    roof={'p':b.y1,'o':216,'l':136}[stage]
    if st=='dz': b=Box(b.x0,b.y0-30,b.x1,b.y1)
    if st=='m' and s: b=Box(-.12*HW,b.y0,1.12*HW,b.y1)      # 木 keeps the proportions that it has in a whole character
    if tone=='fa': 
        P=bottom(st,s,Box(b.x0,b.y0,b.x1,b.y1-85),54,deep=0); y=field(union(*P))
        return P+[place(lambda *q:FA(*q,44),(100,30,330,roof),y,16,cost=(3,.2,3,9),step=(14,14,14,5))]
    return toned(b,st,s,(56 if stage!='l' else 54) if st or stage=='p' else 50,tone,0,roof=roof,low=stage=='l')
HL=Box(8,150,423,450); HS=Box(45,235,385,405)      # clear of the bar of a pinch
# Marks beside a character: a repeat starts, a repeat ends (从「再作, with 乍 for 作), a phrase ends
MARKS={'start':lambda: [fit('「',0,500,330,900,62)],'stop':lambda: [fit('。',0,-290,215,-75,34)],
 'end':lambda: [fit(ch,*b,41) for ch,b in (('从',(0,632,330,900)),('「',(92,455,247,590)),('再',(8,88,322,405)),('乍',(20,-300,296,45)))]}
def shape(name):
    k=name.split('.')
    if k[0]=='b': return main(k[1],int(k[2]),k[3],k[4] if len(k)>4 else '')
    if k[0]=='h': return half(k[1],int(k[2]),k[3],k[4] if len(k)>4 else '')
    if k[0]=='li': 
        b,t={'p':(PB,82),'o':(Box(0,-250,W,622),74),'l':(Box(0,-300,W,384),69)}[k[3]]; return li(int(k[1]),int(k[2]),b,t)
    if k[0] in('l','lh'):
        f,h,n=k[1:4]; h=int(h) if h.isdigit() else h; n=int(n) if n.isdigit() else n
        if k[0]=='l': return left(f,h,n,SB if f=='s' else LB,50 if f=='s' else 62)
        return left(f,h,n,HS if f=='s' else HL,38 if f=='s' else 43.7)
    if k[0]=='sl':
        d,h,n=k[1:]; h=int(h) if h.isdigit() else h; n=int(n) if n.isdigit() else n; return slide(d,h,n)
    if k[0]=='sr': return sr1(int(k[1]))
    if k[0]=='zhi': return until(int(k[1]))
    if k[0]=='sg': return one_sign('.'.join(k[1:]))
    if k[0]=='m': return MARKS[k[1]]()
    if name=='cuo': return frame()
    if name=='fcuo': return frame(True)
    if name=='fa.top': return [FA(210,712,630,900,66)]
    if name=='fa.up': return [FA(230,935,610,1090,56)]
    if name=='fa.half': return [FA(100,317,330,445,44)]
    if name=='t.ch': return [fit('⺊',500,640,700,900,66)]
    if name=='t.zhu': return [fit('氵',-160,20,20,760,70)]
FGS=('','da','sh','zh','mi','gui'); HUI=[0]+list(range(1,14)); TEN=[0]+list(range(1,10))+['b']
def lefts():
    for f in FGS:
        for h in HUI:
            for n in TEN:
                if h or not n: 
                    if f or h: yield f,h,n
        yield f,'w',0
        if f: yield f,0,'b'
    yield '',0,'b'; yield 's',0,0; yield 'jiu',0,0
def names():
    N=[]
    for st in ST:
        for s in range(8):
            if not st and not s: continue
            for g in STAGES:
                N+=[f'b.{st}.{s}.{g}']+[f'b.{st}.{s}.{g}.{t}' for t in('ch','zhu')]+[f'h.{st}.{s}.{g}']+[f'h.{st}.{s}.{g}.{t}' for t in('ch','zhu')]
            N.append(f'h.{st}.{s}.l.fa')
    N+=[f'li.{a}.{z}.{g}' for a in range(8) for z in range(8) for g in STAGES]
    for f,h,n in lefts(): N+=[f'l.{f}.{h}.{n}',f'lh.{f}.{h}.{n}']
    for d in('','s','x'):
        for h in HUI+['w']:
            for n in(TEN if h!='w' else [0]):
                if d or h or n: N.append(f'sl.{d}.{h}.{n}')
    for a in range(1,8):
        for z in range(1,8): N+=[f'b.j.{a}{z}.{g}{t}' for g in STAGES for t in('','.ch','.zhu')]
    N+=[f'b.{st}.{s}.{g}' for st in('csuo','jsuo') for s in range(8) for g in STAGES]+[f'zhi.{n}' for n in range(8)]
    N+=[f'sr.{n}' for n in range(8)]+['sg.'+v for v in('yin','nao','zhu','dou','jin','tui','fu','tan','tuo','fan','fanz','dai','qia','tc3s','zhua','qia.l')]
    return N+['cuo','fcuo','fa.top','fa.up','fa.half','t.ch','t.zhu']+['m.'+v for v in MARKS]
def work(name):
    'outline as plain numbers, so that it can travel between processes'
    MISS.clear(); P=shape(name); p=union(*P); q=tidy(p)
    a,b=mask(p),mask(q); bad=int((a!=b).sum())
    return name,[[(round(x),round(y),on) for x,y,on in c] for c in split(q)],bad,min(MISS) if MISS else None
def build():
    from concurrent.futures import ProcessPoolExecutor
    N=names()
    with ProcessPoolExecutor() as ex: R=list(ex.map(work,N,chunksize=12))
    return R
if __name__=='__main__':
    import time,pickle; T=time.time(); R=build(); pickle.dump(R,open('shapes.pickle','wb'))
    print(len(R),'drawings',round(time.time()-T),'s; points',sum(len(c) for r in R for c in r[1]),'changed by tidying',[(r[0],r[2]) for r in R if r[2]>40][:20],'crowded',len([r for r in R if r[3] is not None]))

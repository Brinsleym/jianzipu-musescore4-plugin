'draws the review sheets: review.py original.otf old.ttf new.ttf folder'
import sys,skia
from draw import Font
F=[Font(p) for p in sys.argv[1:4]]; OUT=sys.argv[4]; TF=skia.Typeface('Segoe UI')
SPEC=[r'\6g/da^7/6',r'\7t/da^7/6',r'\4m/mi^10/8',r'\5i/s',r'\6t/da^7/6/zhu',r'\3g/da^9/ch',r'\4mt/da^6/4',r'\5t/fa',r'\6g',r'\7t',r'\3m',r'\4i',r'\5b',r'\7u',r'\2d',r'\6z',r'\3mt',r'\5mg',r'\7gi',r'\6gi/da^7/9',r'\li-z6-5/sh^7',r'\li-z7-6/s',r'\1g/mi/wai',r'\7t/da^7/6-s-z7-6',r'\7/da^7/6||\6/s',r'\5/s|f\3',r'\7/da^7/zhu||\6/mi^10/8',r'\sr1-z4',r'\4/jiu',r'\2z/sh^7']
NEW=[r'\zhua',r'\qia',r'\dai',r'\qia/mi^10',r'\qia/da^7/6']      # not in the fonts before
MARKED=[r'[\3g/s',r'\6t/da^7',r'\zhua.',r'[\6m/da^7',r'\6/da^7||\3/s.]']      # with the signs of a repeat and of a phrase
SIGNS=[[r'\1f',r'\1f/s-zhi-3',r'\4f/da^9',r'\6f/s/ch',r'\2f/s||\5f/da^9',r'\zhi-3'],[r'\3j',r'\2j-3/s',r'\4j/da^9',r'\6j-7/da^7/6',r'\5j/zhu',r'\j'],
 [r'\csuo',r'\5csuo',r'\4csuo/s',r'\3csuo/da^9',r'\6csuo/mi^10/8',r'\csuo/da^9'],[r'\jsuo',r'\5jsuo',r'\4jsuo/s',r'\3jsuo/da^9',r'\6jsuo/mi^10/8',r'\1jsuo/da^9-s-z7']]      # 拂, 蠲, 长锁, 急锁, with 至
FOUR=[r'\4mt',r'\4mt/s',r'\4mt/da^7/6',r'\4mt/da^9||\4mt/s',r'\4mg',r'\4mg/s',r'\4mg/da^7/6',r'\4mg/da^9||\4mg/s']      # 四 under 抹挑 and 抹勾
DZ=[[f'\\{n}dz' for n in range(1,8)],[r'\1dz/mi^10',r'\4dz/mi^10',r'\5dz/mi^10',r'\6dz/mi^10',r'\7dz/mi^10',r'\5dz/gui^5/6',r'\7dz/da^7/6'],[r'\3dz/s',r'\4dz/s',r'\6dz/da^7/6',r'\5dz/mi^10/fa',r'\5dz/mi^10/ch',r'\6dz/mi^10/zhu',r'\3dz/da^9-s-z7'],[r'\5dz/mi^10||\4dz/da^7/6',r'\5d',r'\5dz',r'\5z',r'\5d/mi^10',r'\5dz/mi^10',r'\5z/mi^10']]      # 打摘, beside 打 and 摘
GUI=[[r'\3g/gui^5/6',r'\7t/gui^6/4',r'\2m/gui^10',r'\6g/gui^13',r'\5mg/gui^5/b',r'\qia/gui^5/6',r'\3g/gui^6/4/ch-s-z5-9'],[r'\6/gui^5/6||\3/s',r'\6/da^7||\2/gui^5/6',r'\6/gui^10/8||\4/gui^13',r'\3g/gui',r'\3g/da',r'\3g/zh',r'\3g/mi'],
 [r'\s-z7-9',r'\s-z10',r'\s-z7',r'\x-z7',r'\s',r'\x',r'\s-w'],[r'\s/ch-z5-9',r'\s/ch-z7',r'\x/ch-z10-8',r'\s/ch-z13-5',r'\s/ch',r'[\s-z7-9.',r'\s/ch-z7-9.]']]      # 跪, and slides on their own
CHANGED=[[r'\%d%s'%(n,x) for n in range(1,8)] for x in ('t','m')]+[[r'\%d%s/%s'%(n,x,h) for n in range(1,8)] for x in ('t','m') for h in ('da^7','da^7/6','s')]
CHANGED+=[[r'\5'+x+'/s' for x in ('g','i','b','u','d','z','f')],[r'\5'+x+'/s' for x in ('j','csuo','jsuo','mt','mg','gi','dz')],[r'\6/da^7/6||\3/s',r'\5/mi^10/8||\2/s',r'\7/zh^9||\5/s',r'\6/gui^5/6||\3/s',r'\6t/da^7||\3g/s',r'\4/da^5/6||\6/s',r'\5m/da^9||\4m/s']]      # 散, 抹, 挑 and 撮, against the font in OLD
OLD=sys.argv[5] if len(sys.argv)>5 else sys.argv[2]
def pt18(c,f,t,x,y): k=18/72*300/1000; p,a=f.path(t); c.save(); c.translate(x-a*k/2,y); c.scale(k,-k); c.drawPath(p,skia.Paint(AntiAlias=True)); c.restore()
def ink(f,t): p,a=f.path(t); return p,a,p.computeTightBounds()
def sheet(w,h): S=skia.Surface(w,h); c=S.getCanvas(); c.clear(skia.ColorWHITE); return S,c
def text(c,s,x,y,z=22,col=0xFF666666): c.drawString(s,x,y,skia.Font(TF,z),skia.Paint(AntiAlias=True,Color=col))
def draw(c,f,t,x,y,k): p,a,b=ink(f,t); k*=1000/f.upm; c.save(); c.translate(x-(b.fLeft+b.fRight)/2*k,y); c.scale(k,-k); c.drawPath(p,skia.Paint(AntiAlias=True)); c.restore()
def save(S,n): S.makeImageSnapshot().save(f'{OUT}/{n}',skia.kPNG)
BA=[r'\7t/da^7/6',r'\5i/s',r'\4mg/mi^10/8',r'\6gi',r'\3z/sh^9',r'\7/da^7/6||\6/s']
if __name__=='__main__':
    Z=440; S,c=sheet(190+len(BA)*Z,3*560)
    for r,(f,n) in enumerate(zip(F,('First font','Before','Now'))):
        text(c,n,24,r*560+290,30,0xFF333333)
        for i,t in enumerate(BA):
            try: p,a,b=ink(f,t); u=1000/f.upm; h=b.height()*u; k=min(.375,Z*.9/b.width()/u,470/h); draw(c,f,t,190+i*Z+Z/2,r*560+(400 if h*k<480 and r else 270+(b.fTop+b.fBottom)/2*u*k),k)
            except Exception as e: print(n,t,e)
    save(S,'before-and-after.png')
    Z=440; S,c=sheet(6*Z,4*720)      # each sign large, and below it at 18 pt, 300 dots per inch
    for j,r in enumerate(SIGNS):
        for i,t in enumerate(r): p,a,b=ink(F[2],t); draw(c,F[2],t,i*Z+Z/2,j*720+430,min(.42,Z*.88/b.width())); pt18(c,F[2],t,i*Z+Z/2,j*720+655); text(c,t,i*Z+Z/2-len(t)*5.5,j*720+712)
    save(S,'new-signs.png')
    S,c=sheet(130+4*Z,4*720)
    for j in range(4):
        text(c,('Before','Now')[j%2],24,j*720+290,26,0xFF333333)
        for i,t in enumerate(FOUR[j//2*4:][:4]): p,a,b=ink(F[1+j%2],t); draw(c,F[1+j%2],t,130+i*Z+Z/2,j*720+430,min(.42,Z*.88/b.width())); pt18(c,F[1+j%2],t,130+i*Z+Z/2,j*720+655); text(c,t,130+i*Z+Z/2-len(t)*5.5,j*720+712)
    save(S,'four-under-mo.png')
    for name,rows in (('gui-and-slides',GUI),('da-zhai',DZ)):
      Z=440; S,c=sheet(7*Z,4*720)
      for j,r in enumerate(rows):
        for i,t in enumerate(r): p,a,b=ink(F[2],t); draw(c,F[2],t,i*Z+Z/2,j*720+440,min(.38,Z*.88/b.width())); pt18(c,F[2],t,i*Z+Z/2,j*720+650); text(c,t,i*Z+Z/2-len(t)*5.5,j*720+712)
      save(S,name+'.png')
    f=Font(OLD); Z=380; S,c=sheet(120+7*Z,2*len(CHANGED)*560)
    for j in range(2*len(CHANGED)):
        text(c,('Before','Now')[j%2],20,j*560+230,26,0xFF333333)
        for i,t in enumerate(CHANGED[j//2]): g=(f,F[2])[j%2]; p,a,b=ink(g,t); draw(c,g,t,120+i*Z+Z/2,j*560+330,min(.32,Z*.88/b.width())); pt18(c,g,t,120+i*Z+Z/2,j*560+500); text(c,t,120+i*Z+Z/2-len(t)*5,j*560+552,18)
    save(S,'four-changes.png')
    Z=440; S,c=sheet(5*Z,8*600)
    for i,t in enumerate(SPEC+NEW+MARKED):
        p,a,b=ink(F[2],t); k=min(.42,Z*.92/b.width()); x=i%5*Z; y=i//5*600; draw(c,F[2],t,x+Z/2,y+415,k); text(c,t,x+Z/2-len(t)*5.5,y+584)
    save(S,'specimen.png')
    # 20 pt, as the plugin writes them, at 300 dots per inch
    PX=20/72*300; k=PX/1000; S,c=sheet(1180,1540); y=30
    for f,n in ((F[1],'Before'),(F[2],'Now')):
        text(c,n+', 20 pt at 300 dpi',20,y+20); y+=110
        for r in range(5+2*(n=='Now')):
            x=20
            for t in (SPEC+SPEC[::-1])[r*12:r*12+12] if r<5 else MARKED+[r'\3g/s',r'\6m/mi^10',r'\6/mi^10||\3/s.]'] if r==6 else [r'\3g/s',r'\6t/da^9',r'\zhua',r'\5mg/mi^10',r'\li-z7-6/da^9']+NEW: p,a=f.path(t); c.save(); c.translate(x,y); c.scale(k,-k); c.drawPath(p,skia.Paint(AntiAlias=True)); c.restore(); x+=a*k+14
            y+=118
        y-=60
    save(S,'score-size.png')

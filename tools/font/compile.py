# The font file from the drawings: glyphs, and the rules that turn a spelling into them
import pickle,re,sys,time,pathops
from shapely.geometry import Polygon
from shapely.validation import explain_validity
from fontTools.pens.recordingPen import RecordingPen
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont,newTable
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
W,PW,HW=840,1000,430; LSB=45; ADV,PADV,HALF_R=W+2*LSB,PW+2*LSB,PW-HW      # advances; start of the right half
NAME='Jianzipu Kai'; VERSION='1.100'
def slim(c,tol=.8):
    'leave out points that do not change the outline'
    c=[tuple(q) for q in c]; out=[]
    n=len(c)
    for i,q in enumerate(c):
        a,b=c[i-1],c[(i+1)%n]
        if q[2] and a[2] and b[2]:
            L=((b[0]-a[0])**2+(b[1]-a[1])**2)**.5
            if L and abs((b[0]-a[0])*(a[1]-q[1])-(a[0]-q[0])*(b[1]-a[1]))/L<tol: continue
        if q[2] and not a[2] and not b[2] and abs(q[0]-(a[0]+b[0])/2)<=1 and abs(q[1]-(a[1]+b[1])/2)<=1: continue     # implied by its neighbours
        if out and out[-1][:2]==q[:2]: continue
        out.append(q)
    return out
def trace(c):
    'the outline as many short lines, to look for faults'
    k=next((i for i,q in enumerate(c) if q[2]),None)
    if k is None: k=0; c=[((c[-1][0]+c[0][0])/2,(c[-1][1]+c[0][1])/2,True)]+c
    c=c[k:]+c[:k]; full=[c[0]]
    for q in c[1:]+c[:1]:
        if not q[2] and not full[-1][2]: a=full[-1]; full.append(((a[0]+q[0])/2,(a[1]+q[1])/2,True))
        full.append(q)
    out=[full[0][:2]]; i=1
    while i<len(full):
        q=full[i]
        if q[2]: out.append(q[:2]); i+=1
        else:
            s,e=full[i-1],full[i+1]; out+=[((1-t)**2*s[0]+2*t*(1-t)*q[0]+t*t*e[0],(1-t)**2*s[1]+2*t*(1-t)*q[1]+t*t*e[1]) for t in(.25,.5,.75,1)]; i+=2
    return out[:-1]
def sound(cs):
    P=[Polygon(trace(c)) for c in cs]
    return all(p.is_valid for p in P) and not any(p.boundary.crosses(q.boundary) for i,p in enumerate(P) for q in P[:i])
def outline(cs):
    'rounding to whole units can make a line cross itself: resolve that, and round again'
    cs=[c for c in map(slim,cs) if len(c)>2]
    for k in range(8):
        if sound(cs): return cs
        if k>1:      # rounding brings it back: leave out the point beside the crossing
            for i,c in enumerate(cs):
                P=Polygon(trace(c))
                if not P.is_valid and len(c)>4:
                    x,y=map(float,re.search(r'\[(\S+) (\S+?)\]',explain_validity(P)).groups()); j=min(range(len(c)),key=lambda j:(c[j][0]-x)**2+(c[j][1]-y)**2); cs[i]=c[:j]+c[j+1:]
            if sound(cs): return cs
        p=pathops.Path(); pen=p.getPen()
        for c in cs:
            i=next((i for i,q in enumerate(c) if q[2]),None)
            if i is None: pen.qCurveTo(*[q[:2] for q in c],None); pen.closePath(); continue
            c=c[i:]+c[:i]; pen.moveTo(c[0][:2]); off=[]
            for q in c[1:]+c[:1]:
                if q[2]: (pen.qCurveTo(*off,q[:2]) if off else pen.lineTo(q[:2])); off=[]
                else: off.append(q[:2])
            pen.closePath()
        p.simplify(fix_winding=True,keep_starting_points=False,clockwise=True); r=RecordingPen(); p.draw(r); new=[]
        for v,a in r.value:
            if v=='moveTo': c=[(*a[0],True)]; new.append(c)
            elif v=='lineTo': c.append((*a[0],True))
            elif v=='qCurveTo' and a[-1] is None: c=[(*q,False) for q in a[:-1]]; new.append(c)
            elif v=='qCurveTo': c+=[(*q,False) for q in a[:-1]]+[(*a[-1],True)]
        cs=[]
        for c in new:
            c=[(round(x),round(y),on) for x,y,on in c]
            if len(c)>1 and c[-1]==c[0]: c.pop()
            c=slim(c,.8 if k<4 else 1.5)
            if len(c)>2 and Polygon(trace(c)).buffer(0).area>60: cs.append(c)
    LEFT.append(len(cs)); return cs
LEFT=[]
def glyph(cs,dx=0):
    pen=TTGlyphPen(None)
    for c in outline(cs):
        k=next((i for i,q in enumerate(c) if q[2]),None)
        if k is None: k=0; c=[(round((c[-1][0]+c[0][0])/2),round((c[-1][1]+c[0][1])/2),True)]+c      # only curve points: start between two of them
        c=c[k:]+c[:k]; pen.moveTo((c[0][0]+dx,c[0][1])); off=[]
        for x,y,on in c[1:]+[c[0]]:
            if on:
                (pen.qCurveTo(*off,(x+dx,y)) if off else pen.lineTo((x+dx,y))); off=[]
            else: off.append((x+dx,y))
        pen.closePath()
    return pen.glyph()
def part(*at):
    'made of other letters: name, dx, dy; name, dx, dy ...'
    if len(at)==2: at+=(0,)
    B=[at[i:i+3] for i in range(0,len(at),3)]; pen=TTGlyphPen({b[0]:None for b in B}); [pen.addComponent(b,(1,0,0,1,x,y)) for b,x,y in B]; return pen.glyph()
STS=['','g','t','m','i','b','u','d','z','mt','mg','gi','dz','f','j','csuo','jsuo']; TONES=('ch','zhu')
SINGLE=['yin','nao','zhu','dou','jin','tui','fu','tan','tuo','fan','fanz','dai','qia','zhua','tc3s']
MARK={'[':('m.start',LSB-20,35),'.':('m.stop',LSB+20,LSB),']':('m.end',LSB+15,LSB)}      # the marks beside a character: their letter, and the room before and after them
def g(n): return n.replace('..','._.').replace('..','._.') .rstrip('.') if False else 'x'+n.replace('.','_')
def build(R,out):
    D={r[0]:r[1] for r in R}; EDGE={r[0]:r[6] for r in R}; G={}; A={}
    def add(name,gl,adv): G[name]=gl; A[name]=adv
    add('.notdef',TTGlyphPen(None).glyph(),500); add('none',TTGlyphPen(None).glyph(),0)
    # plain letters, for a spelling that is not complete
    src=TTFont('src/LXGWWenKai-Regular.ttf'); cm=src.getBestCmap(); gs=src.getGlyphSet(); cmap={}
    for u in list(range(32,127)):
        n=f'uni{u:04X}'; pen=TTGlyphPen(None); gs[cm[u]].draw(pen); add(n,pen.glyph(),src['hmtx'][cm[u]][0]); cmap[u]=n
    # these two start every character: as tall as the tallest one, because MuseScore measures the spelling
    for u,(x0,x1) in ((92,(60,340)),(124,(170,170))):
        pen=TTGlyphPen(None); t=24; pen.moveTo((x0-t,900)); pen.lineTo((x0+t,900)); pen.lineTo((x1+t,-300)); pen.lineTo((x1-t,-300)); pen.closePath(); add(f'uni{u:04X}',pen.glyph(),400 if u==92 else 340)
    for c,(n,a,b) in MARK.items(): add(cmap[ord(c)],glyph(D[n],a),a+EDGE[n]+b)      # whole letters, so they never need a rule
    S={k:[] for k in('b','l','sl')}
    for n,cs in D.items():
        k=n.split('.'); N=g(n)
        if k[0]=='m': continue
        if n in('b.csuo.0.p','b.jsuo.0.p') or k[0]=='zhi': add(N,glyph(cs,LSB),EDGE[n]+2*LSB)      # small signs
        elif k[0] in('b','li'): add(N,glyph(cs,LSB),ADV)
        elif k[0]=='l' or n in('fa.top','fa.up','t.ch','t.zhu'): add(N,glyph(cs,LSB-ADV),0)
        elif k[0] in('h','lh','fa'): add(N,glyph(cs,LSB),0); add('r'+N,part(N,HALF_R-PADV),0)
        elif k[0]=='sl': add(N,glyph(cs,0),290+120)
        elif k[0]=='sr': add(N,glyph(cs,LSB),370+2*LSB)
        elif n=='sg.qia.l': add(N,glyph(cs,LSB),ADV)
        elif k[0]=='sg': add(N,glyph(cs,LSB),EDGE[n]+2*LSB)
        else: add(N,glyph(cs,LSB),PADV)
    # ---- rules
    U=lambda s:' '.join(f'uni{ord(c):04X}' for c in s)
    lig={}
    for st in STS:
        for s in range(8):
            if st or s: lig['\\'+(str(s) if s else '')+st]=f'b.{st}.{s}.p'
    for a in range(1,8):
        for z in range(1,8): lig[f'\\{a}j-{z}']=f'b.j.{a}{z}.p'
        lig[f'\\zhi-{a}']=f'zhi.{a}'; lig[f'-zhi-{a}']=f'to.{a}'
    lig['\\zhi']='zhi.0'
    for a in range(8):
        for z in range(8): lig['\\li'+(f'-z{a}' if a else '')+(f'-{z}' if z else '')]=f'li.{a}.{z}.p'
    for v in range(8): lig['\\sr1'+(f'-z{v}' if v else '')]=f'sr.{v}'
    for v in SINGLE: lig['\\'+v]='sg.'+v
    lig['\\tao']='sg.qia'
    for n in D:
        k=n.split('.')
        if k[0]=='l':
            f,h,t=k[1:]; h='' if h=='0' else h; t='' if t=='0' else t
            if f in('s','jiu'): lig['/'+f]=n; continue
            s=('/'+f if f else '')
            lig[s+('/wai' if h=='w' else '^'+h if h else '')+('/'+t if t else '')]=n
            if h and h!='w' and not t and int(h)<10: lig[s+'/'+h]=n          # one number may be written either way
        if k[0]=='sl':
            d,h,t=k[1:]; h='' if h=='0' else h; t='' if t=='0' else t
            lig[('-'+d if d else '')+('-w' if h=='w' else '-z'+h if h else '')+('-'+t if t else '')]=n
            if not d and h and h!='w' and not t and int(h)<10: lig['-'+h]=n
            if d:                                        # 上 and 下 on their own, also with 绰 above
                for c in('','/ch'):
                    m=f'so{c[1:]}.{d}.{k[2]}.{k[3]}'; e=('-w' if h=='w' else '-z'+h if h else '')+('-'+t if t else ''); lig[f'\\{d}{c}{e}']=m
                    if h and h!='w' and not t and int(h)<10: lig[f'\\{d}{c}-{h}']=m
    lig['||']='cuo'; lig['|f']='fcuo'; lig['\\|f']='fcuo'; lig['/fa']='fa.top'; lig['/ch']='t.ch'; lig['/zhu']='t.zhu'
    fea=['languagesystem DFLT dflt;','languagesystem latn dflt;','languagesystem hani dflt;','lookup make useExtension {']
    for s,n in sorted(lig.items(),key=lambda e:(e[0][0],-len(e[0]),e[0])): fea.append(f'  sub {U(s)} by {g(n)};')
    fea.append('} make;')
    ALL=[n for n in D if n.split('.')[0]=='b' and n.endswith('.p')]; B=[n for n in ALL if 'h'+n[1:] in D]      # with a narrow drawing for a pinch
    BT=[n for n in ALL if n[:-2]+'.p.ch' in D]; REST=[n for n in ALL if n not in BT]; LI=REST+[n for n in D if n.startswith('li.') and n.endswith('.p')]
    L=[n for n in D if n.startswith('l.') and n!='l.s.0.0']; SL=[n for n in D if n.startswith('sl.')]
    cl=lambda name,L: fea.append(f'@{name}=[{" ".join(L)}];')
    cl('B',[g(n) for n in B]); cl('BT',[g(n) for n in BT]); cl('BLI',[g(n) for n in BT+LI]); cl('L',[g(n) for n in L]); cl('OPEN',['xl_s_0_0']); cl('SL',[g(n) for n in SL]); cl('P',['xcuo','xfcuo'])
    def single(name,pairs):
        fea.append(f'lookup {name} useExtension {{'); fea.extend(f'  sub {a} by {b};' for a,b in pairs); fea.append(f'}} {name};')
    root=lambda n:n[:-2]
    T={'':'','ch':"xt_ch",'zhu':"xt_zhu"}; V={}
    for stage in 'pol':
        for t in ('','ch','zhu'):
            tail=stage+('.'+t if t else '')
            if tail!='p': single(f'b_{stage}{t}',[(g(n),g(root(n)+'.'+tail)) for n in BT]+([(g(n),g(root(n)+'.'+stage)) for n in LI] if stage!='p' else []))
            for side,pre in (('l',''),('r','r')): single(f'{side}_{stage}{t}',[(g(n),pre+g('h'+root(n)[1:]+'.'+tail)) for n in B])
    for side,pre in (('l',''),('r','r')): single(f'{side}_lfa',[(g(n),pre+g('h'+root(n)[1:]+'.l.fa')) for n in B])
    single('qia_l',[('xsg_qia','xsg_qia_l')])          # 掐起 under the finger that holds the position
    # which drawing a string and its stroke take depends on what follows, and on a pinch beside them
    fea.append('lookup choose useExtension {')
    fea.append("  sub xsg_qia' lookup qia_l @L;")
    hand={'l':'@L ','o':'@OPEN ','p':''}
    for side in 'lrb':
        for stage in 'lop':
            for t in ('zhu','ch','fa',''):
                tone={'zhu':'xt_zhu ','ch':'xt_ch ','fa':'xfa_top ','':''}[t]
                if t=='fa': look={'l':f'{side}_lfa' if side!='b' else 'b_l','o':f'{side}_o','p':f'{side}_o'}[stage]
                else: look=f'{side}_{stage}{t}'
                if side=='b':
                    if look!='b_p': fea.append(f"  sub @BLI' lookup {look} {hand[stage]}{tone};" if t in('','fa') else f"  sub @BT' lookup {look} {hand[stage]}{tone};")
                elif side=='l':
                    fea.append(f"  sub @B' lookup {look} {hand[stage]}{tone}@P;"); fea.append(f"  sub @B' lookup {look} {hand[stage]}{tone}@SL @P;")
                else: fea.append(f"  sub @P @B' lookup {look} {hand[stage]}{tone};")
    fea.append('} choose;')
    # the left hand and the tones follow the string they belong to
    HB=[n for n in D if n.startswith('h.')]; ALLL=[n for n in D if n.startswith('l.')]
    cl('HL',[g(n) for n in HB]); cl('HR',['r'+g(n) for n in HB]); cl('HANDL',[g('lh'+n[1:]) for n in ALLL]); cl('HANDR',['r'+g('lh'+n[1:]) for n in ALLL]); cl('ALLL',[g(n) for n in ALLL])
    cl('HFAL',[g(n) for n in HB if '.o' in n]); cl('HFAR',['r'+g(n) for n in HB if '.o' in n])
    cl('DONE',[g(n) for n in D if n.split('.')[0] in('b',) and n.split('.')[-1] in TONES])
    single('hand_l',[(g(n),g('lh'+n[1:])) for n in ALLL]); single('hand_r',[(g(n),'r'+g('lh'+n[1:])) for n in ALLL])
    single('gone',[(a,'none') for a in('xt_ch','xt_zhu','xfa_top')]); single('fa_l',[('xfa_top','xfa_half')]); single('fa_r',[('xfa_top','rxfa_half')]); single('fa_up',[('xfa_top','xfa_up')])
    fea+=["lookup follow useExtension {","  sub @HL @ALLL' lookup hand_l;","  sub @HR @ALLL' lookup hand_r;",
      "  sub [@HANDL @HANDR] [xt_ch xt_zhu xfa_top]' lookup gone;","  sub @HL [xt_ch xt_zhu]' lookup gone;","  sub @HR [xt_ch xt_zhu]' lookup gone;",
      "  sub @DONE [xt_ch xt_zhu]' lookup gone;","  sub @DONE @ALLL [xt_ch xt_zhu]' lookup gone;","  sub @HFAL xfa_top' lookup fa_l;","  sub @HFAR xfa_top' lookup fa_r;","  sub @ALLL xfa_top' lookup fa_up;","} follow;"]
    for a in range(1,8): add(g(f'to.{a}'),part(g(f'zhi.{a}'),-LSB),300+120)      # beside 拂, where a slide stands
    # a slide on its own is the same column; 绰 above it moves it down, and rises itself where the column is long
    x0,x1=min(q[0] for c in D['t.ch'] for q in c),max(q[0] for c in D['t.ch'] for q in c); k=.72; w=(x1-x0)*k; up=[[(k*(x-x0),900+k*(y-900),on) for x,y,on in c] for c in D['t.ch']]; add('up',glyph(up),0)
    tall=900-min(q[1] for c in up for q in c)+24
    for n in SL:
        if n.startswith('sl..'): continue
        low=min(q[1] for c in D[n] for q in c); dy=round(min(tall,max(0,low+300))); add(g('so'+n[2:]),part(g(n),LSB),EDGE[n]+2*LSB)
        add(g('soch'+n[2:]),part('up',LSB+round((EDGE[n]-w)/2),round(tall)-dy,g(n),LSB,-dy),EDGE[n]+2*LSB)
    # a slide on the left string goes to the left of the pinch
    single('sl_l',[(g(n),'n'+g(n)) for n in SL]); fea+=["lookup slides useExtension {","  sub @SL' lookup sl_l @P;","} slides;"]
    for n in SL: add('n'+g(n),part(g(n),-330),0)
    # a repeat that starts there has to stand clear of that slide
    n=cmap[ord('[')]; add('far',glyph(D['m.start'],LSB-20),A[n]+330); single('far_l',[(n,'far')]); cl('NSL',['n'+g(n) for n in SL]); fea.append('@BETWEEN=[@HANDL none xfa_half];')
    fea+=["lookup clear useExtension {"]+[f"  sub {n}' lookup far_l @HL {'@BETWEEN '*k}@NSL @P;" for k in range(3)]+["} clear;"]
    fea+=['feature liga {','  lookup make;','  lookup choose;','  lookup follow;','  lookup slides;','  lookup clear;','} liga;']
    order=list(G); fb=FontBuilder(1000,isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(G)
    gl=fb.font['glyf']; fb.setupHorizontalMetrics({n:(A[n],getattr(gl[n],'xMin',0) or 0) for n in order})
    fb.setupHorizontalHeader(ascent=930,descent=-330); fb.setupOS2(sTypoAscender=930,sTypoDescender=-330,sTypoLineGap=0,usWinAscent=1100,usWinDescent=420,achVendID='NONE',fsType=0,usWeightClass=500,version=4,fsSelection=0x40|0x80,sxHeight=500,sCapHeight=700)
    fb.setupNameTable({'copyright':'Copyright 2026 The Jianzipu Kai Project Authors (https://github.com/Brinsleym/jianzipu-musescore4-plugin); Copyright 2025 Ministry of Digital Affairs, Taiwan (TW-Kai); Copyright 2021-2026 LXGW (https://github.com/lxgw/LxgwWenKai), with Reserved Font Name "霞鹜", "霞鶩", "落霞孤鹜", "落霞孤鶩" and "LXGW"; Copyright 2020 The Klee Project Authors (https://github.com/fontworks-fonts/Klee)',
      'familyName':NAME,'styleName':'Regular','uniqueFontIdentifier':f'{VERSION};JianzipuKai-Regular','fullName':NAME,'version':f'Version {VERSION}','psName':'JianzipuKai-Regular',
      'description':'Guqin tablature (jianzipu). A spelling such as \\7t/da^7/6 becomes one character. Drawn from brush strokes of TW-Kai, changed, under the SIL Open Font License.',
      'licenseDescription':'This Font Software is licensed under the SIL Open Font License, Version 1.1.','licenseInfoURL':'https://openfontlicense.org'},mac=False)
    fb.setupPost(keepGlyphNames=False); ga=newTable('gasp'); ga.version=1; ga.gaspRange={0xFFFF:0x000A}; fb.font['gasp']=ga
    addOpenTypeFeaturesFromString(fb.font,'\n'.join(fea)); fb.font['head'].flags|=8; fb.font['head'].fontRevision=float(VERSION)
    fb.font.recalcTimestamp=False; fb.font['head'].created=fb.font['head'].modified=3870000000; fb.save(out)
    open('rules.fea','w').write('\n'.join(fea)); return lig,order
if __name__=='__main__':
    T=time.time(); R=pickle.load(open('drawings.pickle','rb')); lig,o=build(R,'JianzipuKai.ttf'); import os; print('outlines still faulty',len(LEFT)); print(len(lig),'spellings',len(o),'glyphs',os.path.getsize('JianzipuKai.ttf')//1024,'KB',round(time.time()-T),'s')

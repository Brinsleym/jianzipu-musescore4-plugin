# source outlines of TW-Kai: dense contours, junction corners
import math,functools,numpy as np
from draw import Font
from jz import split
F=Font('src/TW-Kai-98_1.ttf'); X=Font('src/TW-Kai-Ext-B-98_1.ttf')
def contours(ch):
    if ch=='⻊': return [c for c in contours('跪') if max(q[0] for q in c)<460]      # as it is written beside another part: the letter ⻊ itself has printed strokes
    f=F if ord(ch) in F.tt.getBestCmap() else X; return split(f.glyph(f.tt.getBestCmap()[ord(ch)]))
def flat(c,step=4):
    'evenly spaced points along a contour'
    k=next(i for i,q in enumerate(c) if q[2]); c=c[k:]+c[:k]; c=c+[c[0]]; P=[np.array(c[0][:2],float)]; i=1
    while i<len(c):
        if c[i][2]: P.append(np.array(c[i][:2],float)); i+=1
        else:
            a=P[-1];b=np.array(c[i][:2]);d=np.array(c[i+1][:2])
            for t in np.linspace(0,1,9)[1:]: P.append((1-t)**2*a+2*t*(1-t)*b+t*t*d)
            i+=2
    P=np.array(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; keep=np.r_[True,np.diff(d)>1e-6]; P=P[keep]; d=d[keep]
    n=max(12,int(d[-1]/step)); s=np.linspace(0,d[-1],n,endpoint=False); return np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1)
def corners(P,w=6,deg=38):
    'concave corners: index, turn. Ink lies on the right when a contour runs clockwise; holes run the other way'
    a=P-np.roll(P,w,0); b=np.roll(P,-w,0)-P; t=np.degrees(np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1)))
    out=[]
    for i in range(len(P)):
        if t[i]>deg and t[i]==max(t[(i+k)%len(P)] for k in range(-w,w+1)): out.append((i,round(float(t[i]))))
    return out

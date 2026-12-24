# Draws spellings with a font the way HarfBuzz lays them out
import uharfbuzz as hb, skia
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
class SkPen(BasePen):
    def __init__(s,gs): super().__init__(gs); s.path=skia.Path()
    def _moveTo(s,p): s.path.moveTo(*p)
    def _lineTo(s,p): s.path.lineTo(*p)
    def _curveToOne(s,a,b,c): s.path.cubicTo(*a,*b,*c)
    def _qCurveToOne(s,a,b): s.path.quadTo(*a,*b)
    def _closePath(s): s.path.close()
class Font:
    def __init__(s,f):
        s.tt=TTFont(f); s.gs=s.tt.getGlyphSet(); s.order=s.tt.getGlyphOrder(); s.upm=s.tt['head'].unitsPerEm
        s.hb=hb.Font(hb.Face(hb.Blob.from_file_path(f))); s.cache={}
    def glyph(s,n):
        if n not in s.cache:
            p=SkPen(s.gs); s.gs[n].draw(p); s.cache[n]=p.path
        return s.cache[n]
    def shape(s,t):
        b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(s.hb,b); return [(s.order[i.codepoint],p.x_offset,p.y_offset,p.x_advance) for i,p in zip(b.glyph_infos,b.glyph_positions)]
    def path(s,t):
        x=0; out=skia.Path()
        for n,dx,dy,a in s.shape(t):
            out.addPath(s.glyph(n),skia.Matrix.Translate(x+dx,dy)); x+=a
        return out,x
def sheet(font,rows,out,size=90,cell=(130,170),base=0.62,labels=True,extra=None):
    W=max(len(r) for r in rows)*cell[0]; H=len(rows)*cell[1]
    S=skia.Surface(W,H); c=S.getCanvas(); c.clear(skia.ColorWHITE); P=skia.Paint(AntiAlias=True,Color=skia.ColorBLACK); L=skia.Paint(AntiAlias=True,Color=0xFF3366CC); lf=skia.Font(skia.Typeface('Consolas'),11)
    k=size/font.upm
    for j,r in enumerate(rows):
        for i,t in enumerate(r):
            if not t: continue
            p,a=font.path(t); c.save(); c.translate(i*cell[0]+cell[0]/2-a*k/2,j*cell[1]+cell[1]*base); c.scale(k,-k); c.drawPath(p,P); c.restore()
            if labels: c.drawString(t,i*cell[0]+3,(j+1)*cell[1]-4,lf,L)
    S.makeImageSnapshot().save(out,skia.kPNG)

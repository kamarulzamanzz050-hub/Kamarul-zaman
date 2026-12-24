import sys, math; sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..'))
import skia
from mesin.rig import *
from mesin.rig import _anggota,_mata,_mulut
from mesin.teks import tulis
W,H=1800,2620
S=skia.Surface(W,H); c=S.getCanvas(); c.clear(warna('#EFE6D4'))
def P(*cmds):
    q=skia.Path()
    for k,*a in cmds: getattr(q,k)(*a)
    return q
def tetes(x,y,s=1):
    q=P(('moveTo',x,y-26*s),('quadTo',x+20*s,y+6*s,x,y+10*s),('quadTo',x-20*s,y+6*s,x,y-26*s)); bentuk(c,q,'#8CC3DA',5)
def urat(x,y):
    for an in (0,90,180,270):
        c.save(); c.translate(x,y); c.rotate(an); c.drawPath(P(('moveTo',6,24),('quadTo',8,8,24,6)),garis(8,'#B3261E')); c.restore()
def kaki(xs,y0,w,col,sep=None):
    for x in xs:
        _anggota(c,x,y0,x*1.15,-14,0,w,col); bentuk(c,oval(x*1.15+(8 if x>0 else -8),-10,w*1.05,w*.52),sep or col,8)
def lengan(x0,y0,x1,y1,b,w,col,tg=None):
    _anggota(c,x0,y0,x1,y1,b,w,col); bentuk(c,oval(x1,y1,w*.8,w*.8),tg or col,8)
def bay(rx=130): c.drawPath(oval(0,4,rx,16),isi(skia.Color(30,20,25,40)))
def titik(x,y,r=13): c.drawPath(oval(x,y,r,r*1.15),isi(GARIS))

# ---- A: orang pil putih (doodle) ----
def pil(kode,m):
    h,a={'sarung':(430,120),'peci':(520,92),'bocah':(320,112)}[kode]; bay(a+20)
    kaki((-38,38),-60,20,'#FFFDF6')
    col='#FFFDF6'; b=P(('moveTo',-a,-h+a),('cubicTo',-a,-h-a*.35,a,-h-a*.35,a,-h+a),('lineTo',a*1.06,-86),('quadTo',a*1.04,-46,a*.7,-46),('lineTo',-a*.7,-46),('quadTo',-a*1.04,-46,-a*1.06,-86),('close',))
    bentuk(c,b,col,10)
    c.save(); c.clipPath(b,True)
    if kode=='sarung':
        c.drawRect(skia.Rect.MakeLTRB(-200,-200,200,0),isi('#6E8FA8'))
        for x in range(-160,200,56): c.drawLine(x,-200,x,0,garis(9,'#D9E2E4'))
        for y in (-160,-104): c.drawLine(-200,y,200,y,garis(9,'#D9E2E4'))
        c.drawLine(-200,-200,200,-200,garis(9))
    if kode=='bocah': c.drawRect(skia.Rect.MakeLTRB(-200,-130,200,0),isi('#C8583F')); c.drawLine(-200,-130,200,-130,garis(9))
    c.restore(); c.drawPath(b,garis(10))
    y=-h+a*.95
    if kode=='peci': 
        bentuk(c,P(('moveTo',-80,-h+34),('lineTo',-66,-h-60),('quadTo',0,-h-84,66,-h-60),('lineTo',80,-h+34),('quadTo',0,-h+8,-80,-h+34),('close',)),'#33343F',9)
    if kode=='bocah':
        for i in (-1,0,1): c.drawPath(P(('moveTo',i*10,-h+4),('quadTo',i*20,-h-26,i*34,-h-44)),garis(9))
    if kode=='sarung': bentuk(c,P(('moveTo',-60,-h+20),('cubicTo',-90,-h-50,-20,-h-70,0,-h-30),('cubicTo',30,-h-80,90,-h-40,62,-h+22),('quadTo',0,-h-4,-60,-h+20),('close',)),'#33292B',8)
    j=a*.36
    if m==0:
        titik(-j,y); titik(j,y); c.drawPath(P(('moveTo',-20,y+36),('quadTo',0,y+50,20,y+36)),garis(9))
        lengan(-a,-h*.5,-a-34,-h*.5+110,-10,16,col); lengan(a,-h*.5,a+34,-h*.5+110,10,16,col)
    else:
        for s in (-1,1): bentuk(c,oval(s*j*1.15,y-14,36,46),'#FFFFFF',8); titik(s*j*1.15,y-10,7)
        q=P(('moveTo',-34,y+58),('quadTo',0,y+36,34,y+58),('cubicTo',42,y+140,-42,y+140,-34,y+58),('close',)); bentuk(c,q,'#5B1F27',9)
        lengan(-a,-h*.5,-a-60,-h*.5-150,-26,16,col); lengan(a,-h*.5,a+60,-h*.5-150,26,16,col); tetes(a+6,-h+30)

# ---- B: hewan kampung ----
def hewan(k,m):
    bay()
    if k=='oren':
        o,b='#DE8B3C','#F6E3C4'
        q=P(('moveTo',60,-80),('cubicTo',190,-60,210,-230,150,-260)); c.drawPath(q,garis(48)); c.drawPath(q,garis(30,o))
        kaki((-46,46),-70,34,o); bentuk(c,P(('moveTo',-70,-250),('cubicTo',-150,-60,-90,-40,0,-40),('cubicTo',90,-40,150,-60,70,-250),('close',)),o); 
        c.drawPath(oval(0,-110,66,62),isi(b)); y=-330
        for s in (-1,1): bentuk(c,P(('moveTo',s*128,y-20),('lineTo',s*122,y-158),('lineTo',s*28,y-100),('close',)),o)
        bentuk(c,oval(0,y,150,112),o)
        for x in (-34,0,34): c.drawLine(x,y-106,x*.8,y-66,garis(12,'#A85F22'))
        c.drawPath(oval(0,y+46,62,42),isi(b))
        for s in (-1,1):
            for d in (-10,14): c.drawLine(s*110,y+36+d,s*176,y+30+d*2,garis(6))
        nose=lambda: bentuk(c,P(('moveTo',-14,y+18),('lineTo',14,y+18),('lineTo',0,y+34),('close',)),'#C46A62',6); ey,j=y-14,62; my=y+48; col=o; sh=-220; sx=78
    elif k=='ayam':
        o='#F3ECDD'; r='#C23F31'
        for i,(dx,dy) in enumerate(((150,-300),(180,-240),(170,-180))):
            q=P(('moveTo',60,-150),('quadTo',dx-20,-140-i*8,dx,dy)); c.drawPath(q,garis(46)); c.drawPath(q,garis(28,('#3F5C58','#8E3B2C','#3F5C58')[i]))
        for x in (-34,34):
            c.drawLine(x,-80,x,-10,garis(24)); c.drawLine(x,-80,x,-10,garis(10,'#E0A73A'))
            for d in (-26,0,26): c.drawLine(x,-12,x+d,2,garis(12,'#2A2224'))
        y=-400
        for x,h in ((-44,40),(0,56),(44,40)): bentuk(c,oval(x,y-96-h*.3,30,h),r)
        bentuk(c,P(('moveTo',-74,y),('cubicTo',-80,y-140,80,y-140,74,y),('cubicTo',74,y+110,140,y+200,120,y+260),('cubicTo',90,-50,-90,-50,-120,y+260),('cubicTo',-140,y+200,-74,y+110,-74,y),('close',)),o)
        for s in (-1,1): bentuk(c,oval(s*20,y+92,17,34),r,8)
        nose=lambda: None; ey,j=y-26,36; my=y+30; col='#E3D3B6'; sh=-230; sx=100
    else:
        o,b='#CFC6B8','#8B7A6B'
        kaki((-50,50),-80,32,o,'#4A4048'); bentuk(c,rrect(-104,-270,104,-52,80),o); y=-370
        for s in (-1,1):
            bentuk(c,P(('moveTo',s*30,y-90),('cubicTo',s*40,y-190,s*120,y-200,s*130,y-150),('cubicTo',s*100,y-160,s*84,y-120,s*76,y-76),('close',)),'#8B7A6B')
            bentuk(c,P(('moveTo',s*84,y-40),('cubicTo',s*180,y-60,s*200,y+30,s*170,y+44),('cubicTo',s*130,y+30,s*110,y+10,s*84,y),('close',)),b)
        bentuk(c,P(('moveTo',-36,y+100),('lineTo',0,y+180),('lineTo',36,y+100),('close',)),'#F3ECDD')
        bentuk(c,P(('moveTo',-96,y-60),('cubicTo',-80,y-130,80,y-130,96,y-60),('cubicTo',104,y+20,80,y+124,0,y+126),('cubicTo',-80,y+124,-104,y+20,-96,y-60),('close',)),o)
        nose=lambda:[c.drawPath(oval(s*16,y+44,7,9),isi(GARIS)) for s in (-1,1)]; ey,j=y-34,56; my=y+72; col=o; sh=-220; sx=90
    e=eksp({'oren':('malas','syok_berat'),'ayam':('datar','marah'),'kambing':('bingung','ngakak')}[k][m]); 
    for s in (-1,1): _mata(c,e,0,s*j,ey,38 if k!='ayam' else 34,col if k!='ayam' else '#E3D3B6')
    for s in (-1,1):
        yy=ey-52-(24 if e['eh']>1.2 else 0); d=e['ba']*24; c.drawLine(s*j-24,yy+d*s,s*j+24,yy-d*s,garis(11))
    if k=='ayam':
        op=44 if m else 0
        bentuk(c,P(('moveTo',-34,my),('lineTo',34,my),('lineTo',0,my+34+op),('close',)),'#C88A22',8); bentuk(c,P(('moveTo',-40,my+4),('quadTo',0,my-46,40,my+4),('quadTo',0,my+26,-40,my+4),('close',)),'#E9B141',8)
    else: _mulut(c,e,0,my,0,.85)
    nose()
    if m: lengan(-sx,sh,-sx-80,sh-150,-26,28,col); lengan(sx,sh,sx+80,sh-150,26,28,col)
    else: lengan(-sx,sh,-sx-20,sh+110,-16,28,col); lengan(sx,sh,sx+20,sh+110,16,28,col)
    if k=='oren' and m: tetes(158,-420)
    if k=='ayam' and m: urat(104,-500)

# ---- C: karikatur warga: hidung besar, mata titik, badan ekstrem ----
def warga(k,m):
    bay()
    ku,hj={'pakde':('#D59A6C','#5E7C6B'),'gembel':('#E3AE82','#33343F'),'tante':('#DBA177','#B5573F')}[k]
    if k=='pakde':
        kaki((-44,44),-90,26,ku,'#7A4B3A'); bentuk(c,P(('moveTo',-60,-330),('cubicTo',-210,-210,-170,-70,0,-70),('cubicTo',170,-70,210,-210,60,-330),('close',)),'#F1E9DA')
        q=P(('moveTo',-166,-150),('quadTo',0,-90,166,-150),('cubicTo',150,-60,-150,-60,-166,-150),('close',)); bentuk(c,q,hj); c.drawPath(oval(0,-172,7,9),isi(GARIS)); hx,hy,a,b=0,-400,84,96; sh,sx=-290,86
    elif k=='gembel':
        kaki((-24,24),-250,20,'#5B7791','#C8583F'); bentuk(c,rrect(-52,-430,52,-230,34),hj); tulis(c,'WFH',0,-330,40,'#F1E3C6'); hx,hy,a,b=0,-520,74,108; sh,sx=-400,48
    else:
        kaki((-40,40),-70,24,ku,'#D9A033'); bentuk(c,P(('moveTo',-50,-300),('quadTo',-90,-130,-150,-60),('quadTo',0,-30,150,-60),('quadTo',90,-130,50,-300),('close',)),hj); hx,hy,a,b=0,-370,98,94; sh,sx=-270,52
        for x,y,r in ((-80,-70,54),(80,-70,54),(0,-116,66)): bentuk(c,oval(x,hy+y,r,r),'#3A2A2C')
    if not m or k=='tante': pass
    c.save(); c.translate(hx,hy); c.rotate(6 if m else -4)
    for s in (-1,1): bentuk(c,oval(s*a,4,20,26),ku)
    bentuk(c,rrect(-a,-b,a,b,min(a,b)*.82),ku)
    if k=='pakde':
        c.drawPath(P(('moveTo',-a+6,-10),('cubicTo',-a-20,-70,-a+30,-90,-a+34,-70)),garis(18,'#8E8883')); c.drawPath(P(('moveTo',a-6,-10),('cubicTo',a+20,-70,a-30,-90,a-34,-70)),garis(18,'#8E8883'))
        for d in (-14,4,22): c.drawPath(P(('moveTo',-a+22,-b+30+d*.3),('quadTo',0,-b-20+d,a-22,-b+26+d*.3)),garis(5))
    if k=='gembel':
        bentuk(c,P(('moveTo',-a-10,-30),('cubicTo',-a-30,-b-50,a+30,-b-60,a+10,-30),('cubicTo',50,-60,30,-20,0,-52),('cubicTo',-20,-20,-50,-60,-a-10,-30),('close',)),'#33292B')
    y=-14
    if m==0:
        for s in (-1,1):
            titik(s*26,y,9); c.drawLine(s*26-20,y-26,s*26+20,y-26,garis(9))
            c.drawPath(P(('moveTo',s*26-14,y+18),('quadTo',s*26,y+26,s*26+14,y+18)),garis(4))
        c.drawPath(P(('moveTo',-26,60),('quadTo',0,54,26,62)),garis(9))
    else:
        for s in (-1,1): bentuk(c,oval(s*34,y-22,34,44),'#FFFDF6',8); titik(s*34,y-16,6); c.drawLine(s*34-22,y-84+(-8 if k!='tante' else 14)*s,s*34+22,y-84+(8 if k!='tante' else -14)*s,garis(10))
        q=P(('moveTo',-52,46),('quadTo',0,30,52,46),('cubicTo',64,150,-64,150,-52,46),('close',)); bentuk(c,q,'#5B1F27',9); c.save(); c.clipPath(q,True); c.drawPath(oval(0,130,40,30),isi('#D9727A')); c.drawRect(skia.Rect.MakeLTRB(-60,20,60,56),isi('#FFFDF6')); c.restore(); c.drawPath(q,garis(9))
    n={'pakde':(34,30),'gembel':(20,40),'tante':(28,22)}[k]; bentuk(c,oval(6,24,*n),gelap(ku,.93),8)
    if k=='pakde' and not m: c.drawPath(P(('moveTo',-36,54),('quadTo',6,40,48,54)),garis(16,'#8E8883'))
    if k=='tante':
        for s in (-1,1): bentuk(c,oval(s*a,42,11,11),'#E8C45A',6)
    c.restore()
    if m: lengan(-sx,sh,-sx-90,sh-130,-30,20,ku); lengan(sx,sh,sx+90,sh-130,30,20,ku); tetes(130,hy-60)
    else: lengan(-sx,sh,-sx-40,sh+120,-16,20,ku); lengan(sx,sh,sx+40,sh+120,16,20,ku)

rows=[('A','ORANG PIL','#DDE6DF',pil,('sarung','peci','bocah')),('B','HEWAN KAMPUNG','#E9DCC0',hewan,('oren','ayam','kambing')),('C','KARIKATUR WARGA','#DAD5E2',warga,('pakde','gembel','tante'))]
from mesin.teks import font
for r,(hu,nm,bg,fn,ks) in enumerate(rows):
    y0=r*873; c.drawRect(skia.Rect.MakeLTRB(0,y0,W,y0+861),isi(bg))
    c.drawPath(oval(74,y0+74,46,46),isi(GARIS)); tulis(c,hu,74,y0+97,66,'#FFD25A'); c.drawString(nm,140,y0+94,font(56),isi(GARIS))
    for i,k in enumerate(ks):
        for m in (0,1):
            c.save(); c.translate(165+i*600+m*285,y0+820); c.scale(.86,.86) if fn is not warga else c.scale(.84,.84); fn(k,m); c.restore()
S.makeImageSnapshot().save(sys.argv[1],skia.kPNG)

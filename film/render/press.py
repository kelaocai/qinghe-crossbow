import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
from math import *
from titles import cn, en, ser
rng=np.random.default_rng(24)
def printparts(vert):
 W,H=(1440,2560) if vert else (2560,1440)
 with open('post-'+('v' if vert else 'h')+'.bin','wb') as out:
  for j in range(12):
   ch=[Image.new('L',(W,H),0) for i in range(4)]
   dr=[ImageDraw.Draw(i) for i in ch]
   def line(k,p,w=2,fill=255):
    dr[k].line([(round(x*W),round(y*H)) for x,y in p],fill=fill,width=w)
   def rect(k,l,u,r,d,col=255):
    dr[k].rectangle((l*W,u*H,r*W,d*H),fill=col)
   def glyph(k,txt,x,y,h,w=None,align='c',ft=cn,skew=0,stroke=0,turn=0,opacity=255):
    size=1160 if h>.17 else 174
    f=ImageFont.truetype(ft,size)
    b=f.getbbox(txt,stroke_width=stroke)
    im=Image.new('L',(b[2]-b[0]+10,b[3]-b[1]+10))
    ImageDraw.Draw(im).text((5-b[0],5-b[1]),txt,font=f,fill=opacity,stroke_width=stroke)
    im=im.crop(im.getbbox())
    hh=int(H*h);ww=int(W*w) if w else round(hh*im.width/im.height)
    im=im.resize((ww,hh),Image.Resampling.LANCZOS)
    if skew:
     pad=int(abs(skew*hh))+2
     im=im.transform((ww+pad,hh),Image.Transform.AFFINE,(1,skew,-pad if skew>0 else 0,0,1,0),resample=Image.Resampling.BICUBIC)
    if turn:im=im.rotate(turn,expand=True,resample=Image.Resampling.BICUBIC)
    ch[k].paste(im,(round(x*W-{'l':0,'c':.5,'r':1}[align]*im.width),round(y*H-im.height/2)))
   syms=['起稿','起稿','起稿','线框','线框','建模','建模','组装','组装','上色','上色','成器']
   eng=['SKETCH','SKETCH','SKETCH','WIREFRAME','WIREFRAME','MODELING','MODELING','ASSEMBLY','ASSEMBLY','FINISH','FINISH','QINGHE']
   num=[1,1,1,2,2,3,3,4,4,5,5,6][j]
   big=j in [0,3,5,7,9]
   x=.052 if vert else .041
   ht=.016 if vert else .024
   y=.055 if vert else .061
   for n in [x,1-x]:
    for m in [y,1-y]:
     l=.0072 if vert else .0049
     line(0,[(n-l,m),(n+l,m)],3)
     line(0,[(n,m-l*W/H),(n,m+l*W/H)],3)
   # A small masthead and die registration line, clear of the hero silhouette.
   glyph(0,'清 河 弩',x+.024,y,ht*1.18,align='l',ft=cn)
   glyph(0,'Q I N G H E',1-x-.024,y,ht*.72,align='r',ft=en)
   glyph(0,eng[j],x+.024,1-y,ht,align='l',ft=en)
   glyph(0,'0%d  /  06'%num,1-x-.024,1-y,ht*.94,align='r',ft=en)
   if not vert:
    line(0,[(.17,y),(.82,y)],1,159)
    line(0,[(.211,1-y),(.817,1-y)],1,159)
   else:
    line(0,[(.265,y),(.718,y)],2,159)
    line(0,[(.355,1-y),(.736,1-y)],2,159)
   for i in range(3):
    a=.486+i*.011
    line(1,[(a-.003,y+ht*.50),(a+.003,y-ht*.50)],7)
   if big:
    for m,s in enumerate(syms[j]):
     if vert:glyph(2+m,s,.49+(m-.5)*.026,.293+.414*m,.39,.733,ft=cn,skew=.056,stroke=5)
     else:glyph(2+m,s,.292+.415*m,.49,.729,.392,ft=cn,skew=.063,stroke=6)
    for k in range(22):
     yy=.17+k*.031
     l=.015 if k%5==0 else .006
     line(0,[(x,yy),(x+l,yy)],2)
     line(0,[(1-x,yy),(1-x-l,yy)],2)
    # Short pencil and block print accents
    if j==0:
     p=[(.083,.945),(.295,.873),(.818,.784),(.908,.775)] if vert else [(.108,.881),(.29,.846),(.76,.767),(.909,.76)]
     p=np.asarray(p)
     for b in range(17):
      pts=[]
      for z in np.linspace(0,1,65):
       x1,y1=p.T@[(1-z)**3,3*z*(1-z)**2,3*z*z*(1-z),z**3]
       pts.append((x1+rng.normal()*.00065,y1+.00085*(b-8)*sin(pi*z)**.6+rng.normal()*.00062))
      line(1,pts,2,207)
   elif j==11:
    if vert:
     glyph(2,'成',.271,.205,.202,.36,ft=cn,skew=.058,stroke=5)
     glyph(3,'器',.710,.205,.202,.365,ft=cn,skew=.058,stroke=5)
    else:
     glyph(2,'成',.199,.298,.34,.222,ft=cn,skew=.068,stroke=5)
     glyph(3,'器',.199,.698,.34,.222,ft=cn,skew=.068,stroke=5)
   else:
    if j in [1,2]:
     # Red wax pencil circles and leaders.
     if j==1:
      cx,cy,rad=(.53,.503,.148) if vert else (.373,.432,.125)
     else:
      cx,cy,rad=(.51,.50,.326) if vert else (.47,.5,.236)
     for b in range(4):
      p=[]
      for ang in np.linspace(-.38-b*.02,6.71+.14*b,174):
       R=rad*(1+sin(ang*3+b*.22)*.038+.007*b+.002*rng.normal())
       p.append((cx+R*cos(ang),cy+(R*.82*sin(ang)-.2*R*cos(ang))*W/H))
      line(1,p,2,189)
     line(1,[(cx+rad*.72,cy-.61*rad*W/H),(.824,.169),(.933,.169)],3)
     glyph(1,'0'+str(j),.916,.151,.022 if vert else .035,align='r',ft=ser,turn=8)
     for i in range(6):
      l=rng.uniform(.04,.31)
      a=rng.uniform(.09,.81);b=rng.uniform(.15,.87)
      line(0,[(a,b),(a+l,b-.006)],1,120)
    if j==4:
     glyph(0,'线 框',.075 if vert else .069,.118 if vert else .142,.043 if vert else .063,align='l')
    if j==6:
     glyph(0,'白 模',.075 if vert else .069,.118 if vert else .142,.043 if vert else .063,align='l')
    if j==8:
     for r in range(5):
      a=.06+r*(.026 if vert else .013)
      line(1,[(a,.116),(a+.011,.093)],5)
   data=np.stack([np.asarray(a) for a in ch],axis=-1)
   out.write(data.tobytes())
if __name__=='__main__':printparts(0);printparts(1)

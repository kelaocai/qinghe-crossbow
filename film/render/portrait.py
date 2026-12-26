from pathlib import Path
import numpy as np
from math import *
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from direct import track as orig, smooth
D=Path.cwd()
def new_titles():
 from titles import en, ser
 def font(sz,face):
  return ImageFont.truetype(en if face==11 else ser,sz)
 with open(D/'titles.bin','wb') as out:
  for j in range(8):
   layer=Image.new('L',(1920,512));ctx=ImageDraw.Draw(layer)
   def caption(s,y,size,pad,face=0,col=255,x=960):
    ft=font(size,face)
    advances=[ft.getlength(ch) for ch in s];x-=(sum(advances)+pad*(len(s)-1))*.5
    for a,ch in zip(advances,s):
     b=ft.getbbox(ch)
     ctx.text((round(x),round(y-(b[1]+b[3])/2)),ch,font=ft,fill=col)
     x+=a+pad
   if j in [0,1]:
    caption('清河弩',201,312,78 if j==0 else 63)
    caption('QINGHE   CROSSBOW',430,52,17,11,222)
    for x in (300,1620):ctx.line((x-79,430,x+79,430),fill=182,width=2)
   if j==4:
    caption('一弦三矢',199,228,28)
    caption('T R I P L E    B O L T S',404,63,7,11,222)
   out.write(layer.tobytes())
def frame(t,vert,auto=True):
 f=np.array(orig(t)+[[.0,.0,.0,.0]],float)
 if not vert and not 23.5<=t<25.5:return f
 # Aim a separate camera for each orientation, with a calibrated shift on the full prop shots.
 u=f[9,3];g=f[5,2];flight=f[5,0]
 j=0;panX,panY=.0,.0
 def label(x,y,w):
  f[10,:3]=(x,y+.009*(1-f[10,3]),w*(1+.036*(1-u)))
 if 23.5<=t<25.5:
  age=t-23.5;k=smooth(.31,1.94,age)
  f[7,3]*=.52
  az=-32-46*k;el=10-17*u;roll=-13+21*u
  dist=6.08+4.56*smooth(.0,1.81,age)+(1.43*smooth(.21,1.47,age) if not vert else .19)
  center=(g+.07+.50*sin(pi*u)+.17*u,0,.279-.28*u*u+.062*sin(71*age)*exp(-age*6.2))
  lens=.319 if not vert else .216
  if vert:
   roll=-33+40*u
   lens+=.033*sin(pi*u)
   az-=7
  f[6,3]=5.9;f[9,:3]=(g+.12,0,.279);f[8,3]=3.4+1.3*u
 elif t<3:
  j=1;az=60-36*u;el=26+16*u;dist=13.3+1.6*u;roll=53+16*u;center=(.22,0,-.01);lens=.217;label(.50,.190,.965)
  f[6,0]*=1.49
 elif t<5:
  az=25-35*u;el=12+5*u;roll=25-9*u;dist=1.28+.43*u;center=(-3.57+.34*u,-.145,-.122);lens=.205
  f[6,3]=21
 elif t<7:
  az=-24+42*u;el=6+9*u;roll=-18+25*u;dist=1.24+.79*u;center=(-1.47+.052*u,-.393,-.05-.083*u);lens=.196
  f[6,3]=12
 elif t<10:
  j=2;az=-20+46*u;el=24+5*u;dist=16+4.1*f[4,3];roll=69+19*u;center=(-.1+.38*u,0,-.096+.052*sin(97*t)*exp(-abs(t-9.61)*13));lens=.19
 elif t<12.3:
  az=29+29*u;el=34-21*u;dist=3.88-1.08*u;roll=31-17*u;center=(3.56+.276*u,0,.27);lens=.185;panY=.20;label(.5,.767,.849)
 elif t<13.2:
  az=27-51*u;el=25+41*u;dist=1.69+.97*u;roll=33-31*u;center=(-1.002-.164*u,.059+.096*u,.666);lens=.235;f[6,3]=15
 elif t<16.3:
  j=3;az=17-38*u;el=42+5*u;dist=18+1.04*sin(pi*u);roll=-69-31*u;center=(.12,0,0);lens=.167
 elif t<17.2:
  az=-21+28*u;el=-10-5*u;roll=-19-6*u;dist=1.98-.49*u;center=(-1.52,-.06,-.289);lens=.166;f[6,3]=12
 elif t<19.06:
  j=4;az=-18+26*u;el=37-9*u;dist=17.42-.54*u;roll=-78+19*u;center=(.16+.92*smooth(18.13,19.05,t),0,.05+.046*sin(85*t)*exp(-abs(t-18)*8));lens=.171
 elif t<20:
  az=67-18*u;el=11+8*u;roll=-88+6*u;dist=6.25-1.63*u;center=(flight+2.59+.10*u,0,.28);lens=.185;panY=-.07-.044*u;panX=-.208*u
 elif t<21.8:
  az=49-61*u;el=19+19*u;roll=-82-15*u;dist=4.62+.78*u;center=(flight+2.69-.46*u,0,.28);lens=.185+.046*smooth(0.,.76,u);panY=-.114-.034*u;panX=-.208*(1.-smooth(.12,.81,u))
 elif t<23.5:
  az=-80.5-6*u;el=15.1-1.4*u;roll=-11+17*u;dist=4.27+2.79*u;center=(flight+3.13+u*.8,0,.28);lens=.304;panY=.075+.06*u;f[6,3]=3.66
 else:
  j=5;az=40-29*u;el=33+2*u;roll=27+28*u;dist=17.54+1.38*u;center=(.21,0,-.16);lens=.224;label(.5,.188,.986)
 az,el,roll=map(radians,(az,el,roll))
 front=np.array([-sin(az)*cos(el),cos(az)*cos(el),-sin(el)])
 right=np.array([cos(az),sin(az),.0]); up=np.cross(right,front)
 right,up=right*cos(roll)+up*sin(roll),up*cos(roll)-right*sin(roll)
 eye=center-front*dist
 f[0,:3]=eye;f[1]=[*right,lens];f[2]=[*up,9/16 if vert else 16/9];f[3]=[*front,dist]
 if j and auto:
  f[1,3],panX,panY=fit[j](t)
  if j==4:panY-=.061*smooth(18.05,18.84,t)
 f[12]=[panX,panY,0,0]
 return f
fit={}
def fit_cameras():
 data=np.fromfile('mesh.bin','f').reshape(-1,8)[::47]
 g=data[:,7].astype(int);xyz=data[:,:3].copy()
 wing=(g==9)|(g==10);fletch=(g==12);split=np.zeros_like(xyz)
 for n,sh in {1:(-1.23,0,.10),3:(0,0,.45),4:(0,0,.66),5:(0,0,1.44),6:(0,0,-.93),7:(0,-1.39,-.68),8:(.46,0,0),9:(.52,.83,-.11),10:(.52,-.83,-.11),12:(.58,0,1.28),13:(-.12,-.87,-.73),14:(-.12,-.87,-.73),15:(-.12,-.87,-.73)}.items():
  split[g==n]=sh
 split[fletch,1]=.28*np.rint(xyz[fletch,1]/.165)
 b=np.clip((abs(xyz[wing,1])-.32)/2.55,0,1);b=b*b*(3.-2*b)
 for j,(a,e,mx,my,offset) in enumerate([(0,3,.865,.572,-.218),(7,10,.834,.787,-.004),(13.2,16.3,.865,.769,.01),(17.2,19.06,.828,.709,-.026),(25.5,30,.866,.557,-.171)],1):
  times=np.linspace(a,e-.0001,60);vals=[]
  for t in times:
   f=frame(t,True,False)
   pts=xyz+f[4,3]*split
   pts[wing,0]-=.41*b*f[4,0];pts[wing,1]*=(1-.036*b*f[4,0])
   p=(pts-f[0,:3])@f[1:4,:3].T
   uv=p[:,:2]/p[:,2:]*np.array([1.,9/16])
   l=uv.min(0);r=uv.max(0)
   lens=max((r[0]-l[0])/(mx*2),(r[1]-l[1])/(my*2))
   if j==1:lens*=.84+.19*t/3.
   vals.append([lens,*(-(l+r)/2/lens+np.array([0,offset]))])
  fit[j]=CubicSpline(times,gaussian_filter1d(vals,3.,axis=0,mode='nearest'))
  print('camera',j,np.round(fit[j]([a,e-.001]),3).tolist())

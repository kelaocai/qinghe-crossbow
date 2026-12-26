from portrait import fit_cameras,frame,new_titles
from direct import smooth,clamp
import numpy as np
from math import *
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from scipy.interpolate import PchipInterpolator
def cards():
 new_titles()
 atlas=np.memmap("titles.bin",np.uint8,'r+',shape=(8,512,1920))
 from titles import cn, en
 font=ImageFont.truetype(cn,900)
 auxfont=ImageFont.truetype(en,110)
 for idx,(title,slug) in enumerate([('上弦','D R A W'),('破空','R E L E A S E')],2):
  sheet=Image.new('L',(1920,512))
  for k,g in enumerate(title):
   glyph=Image.new('L',(1200,1200))
   draw=ImageDraw.Draw(glyph)
   draw.text((600,580),g,anchor='mm',font=font,fill=255,stroke_width=3)
   glyph=glyph.crop(glyph.getbbox())
   sheet.paste(glyph.resize((936,500),Image.Resampling.LANCZOS),(960*k+12,6))
  atlas[idx]=np.asarray(sheet)
  top=Image.new('L',(1920,512))
  dr=ImageDraw.Draw(top);dr.text((960,247),slug,font=auxfont,anchor='mm',fill=245)
  dr.line([90,254,422,254],fill=231,width=6);dr.line([1920-422,254,1920-90,254],fill=231,width=6)
  atlas[idx+3]=np.asarray(top)
 atlas.flush()
# Timeline starts on the downbeat of 成器. First 15 frames use the existing poster.
cue=[0,15,20,25,30,40,50,60,70,80,95,105,120,130,140,150,160,165,175,200,210,225,240,250,260,270,280,300,309,322,330,375]
move=PchipInterpolator([70,80,95,105,120,130,140,150,160,175,180,185,193,200,206,210,225,240,250,260,270,280,290,300,309,315,322,329.99],[12.3,13.23,14.04,14.52,15.53,15.94,16.18,16.36,16.91,17.74,18,18.21,18.50,18.88,19.23,19.5,20.36,21.15,21.52,21.79,22.12,22.52,23.12,23.5,23.88,24.15,24.63,25.43])
def render(f,v,auto=True):
 ind=np.searchsorted(cue,f,side='right')-1
 lo,hi=cue[ind:ind+2]
 a=f-lo;u=a/(hi-lo);e=.60*u+.40*u*u*(3-2*u)
 if f<70:t=3+9.2*u
 elif f<330:t=float(move(f))
 else:t=25.54+3.85*e
 t=min(t,29.65)
 c=frame(t,v,auto=auto)
 c[4,3]=0.;c[7,0]=1;c[10,3]=0;c[11,3]=0.
 c[12,2]=u;c[12,3]=min(1.,max(0.,exp(-.31*a)))
 c[7,3]*=.69
 def cam(az,el,roll,dist,target,lens=.30,vlens=.202,pan=(0,0),dof=9,r=0):
  az,el,roll=map(radians,(az,el,roll+(r if v else 0)))
  front=np.array([-sin(az)*cos(el),cos(az)*cos(el),-sin(el)])
  right=np.array([cos(az),sin(az),0]);up=np.cross(right,front)
  right,up=right*cos(roll)+up*sin(roll),up*cos(roll)-right*sin(roll)
  c[0,:3]=target-front*dist
  c[1]=[*right,vlens if v else lens];c[2]=[*up,9/16 if v else 16/9];c[3]=[*front,dist]
  c[12,:2]=pan;c[6,3]=dof
  if dist<7 and t<18:c[9,:3]=target;c[8,3]=min(4.,max(1.41,dist*.8))
 if f<70:
  c[4]=(.79,0,0,0);c[6]=(.94,-3.8+u*8,1.24,10);c[7]=[1,.64,0,0];c[8]=[.21,-.55,.808,4.9]
 if lo==15:
  cam(50-6*e,29,-6-9*e,1.72-.25*e,[-3.58+.11*e,-.154,-.11],.287,.206,r=20)
  c[6,1]=-3.8+.8*e
 if lo==20:
  cam(36+20*e,26,9,1.81+.39*e,[-2.36+.34*e,-.159,.01],.30,.23,r=22)
 if lo==25:
  cam(-27+18*e,14+11*e,-14,2.86-.27*e,[-.91+e*.36,-.23,-.558],.28,.20,r=30)
  c[6,1]=-.95+1.03*e
 if lo==30:
  cam(-26+39*e,11+7*e,-16+23*e,1.79-.58*e,[-1.47,-.40,-.024],.291,.18,r=13)
  c[4,1]=smooth(.0,.88,u)*.44;c[6,1]=-2.+u
 if lo==40:
  cam(15+19*e,37+12*e,6-26*e,3.15-.61*e,[1.465+.61*e,-2.76+.16*e,-.101],.35,.228,r=38)
  c[6,1]=1.19+u*1.8
 if lo==50:
  cam(36+22*e,29-12*e,14-28*e,3.72-1.12*e,[3.50+.40*e,0,.275],.317,.20,r=20)
  c[6,1]=3.38+.87*e
 if lo in [60,165]:
  c[11,3]=2 if lo==60 else 3
 if lo==70:
  cam(38-60*e,20+45*e,21-32*e,2.23+.55*e,[-1.061,.068,.675],.314,.222,dof=17)
 if lo==80:
  c[1,3]*=1.033-.088*e
 if lo==95:
  # Return along the lit strand to the stock.
  draw=c[4,0]
  w=.33+.45*e
  pt=(1-w)*np.array([1.407-.41*draw,-2.870*(1-.036*draw),-.088])+w*np.array([1.41-1.795*draw,-.152,.273])
  cam(46+31*e,37+14*e,-6+19*e,4.95+e*1.48,pt,.31,.216,dof=8,r=42)
  c[6,1]=pt[0]
 if lo==105:
  c[1,3]*=1.045-.053*e
 if lo==120:
  cam(7-36*e,58+26*e,12+10*e,3.42-.31*e,[-1.12,-.22,.62],.299,.213,r=28)
  c[6,1]=-1.4+.64*e
 if lo==130:
  c[1,3]*=.97+.073*e
 if lo==140:
  cam(-24+9*e,7,-15+8*e,1.40-.39*e,[-1.47,-.42,-.026],.312,.198,dof=15)
  c[4,1]=.11+.39*e;c[6,1]=-1.88+.86*u
 if lo==150 or lo==160:
  c[4,1]=.50+.50*smooth(150,164,f)
  if lo==150:cam(-22+28*e,-7,-13,2.22-.58*e,[-1.545,-.08,-.282],.303,.193,dof=15)
  else:cam(-17+8*e,-13,-4,1.36-.203*e,[-1.55,-.075,-.33],.261,.193,dof=9)
  c[6,1]=-1.47
 if lo==175:
  c[1,3]*=1.013+.065*exp(-.33*a)-.056*smooth(183,200,f)
  c[7,3]+=.067*exp(-.28*abs(f-180))
 if lo==200:
  x=c[5,0]
  cam(77-16*e,11+15*e,-13+23*e,6.28-.93*e,[x+2.82+.20*e,0,.28],.295,.178,r=-74)
  c[6,1]=x+3.5;c[7,2]=2
 if lo==210:
  c[1,3]*=1.1-.086*e
 if lo==225:
  x=c[5,0]
  cam(7-24*e,27+9*e,-17+29*e,6.76-1.12*e,[x+2.54,0,.25],.32,.196,r=-88)
  c[6,1]=x+4.36-2.9*e;c[7,2]=2
 if lo==240:
  x=c[5,0]
  cam(45+24*e,-13-18*e,-15-19*e,3.6+.45*e,[x+3.63,0,.225],.354,.215,r=-54)
  c[6,1]=x+3.94
 if lo==250:
  x=c[5,0]
  cam(-22-47*e,18+6*e,12-27*e,6.79+.83*e,[x+2.21,0,.26],.378,.218,r=-55)
  c[6,1]=x+2.72
 if lo==260:
  c[1,3]*=1.06-.125*e
 if lo==270:
  # A hard cut to the red enamel centre immediately before the chase.
  cam(-69-15*e,8-7*e,23-15*e,5.43-1.74*e,[c[5,2],0,.279],.317,.207,dof=6)
  c[8,3]=2.12;c[9,:3]=[c[5,2],0,.279];c[6,1]=c[5,2]-.51+e
  c[7,3]=.14*exp(-.31*a)
 if lo==280:
  c[1,3]*=1.08-.13*e
 if lo==300:
  c[1,3]*=.93+.141*e
  c[7,3]*=.91
 if lo==309:
  g=c[5,2]
  cam(-22-23*e,8-14*e,-15+21*e,7.21+2.1*e,[g+.34,0,.24-.12*e],.313,.209,dof=5.9,r=-24)
  c[7,2]=4;c[6,1]=-6.
 if lo==322:
  c[1,3]*=1.055-.026*e
  c[7,3]+=.075*exp(-.37*a)
 if lo==330:
  c[1,3]*=1.014-.122*exp(-a*.27)
  c[10,3]=smooth(.00,.13,u)
  c[7,0]=1.-smooth(367,374.9,f);c[7,3]=.19*exp(-a*.32)
  c[6,1]=-5+12*smooth(333,365,f)
  c[10,2]*=1.+.125*exp(-a*.22)
 if lo not in [60,165,175,300,330]:
  c[7,3]+=(.055 if lo in [30,50,80,120,150,210,250] else .017)*exp(-.47*a)
 return c
def write(v):
 fmt='vertical' if v else 'wide'
 seq=[]
 for i in range(375):
  n=5 if (180<=i<193) or (300<=i<324) else 3 if (i<165 or 199<i<300) else 2
  for j in range(5):
   a=render(i+.31*(min(j,n-1)+.5)/n,v)
   a[11,1:3]=[n,j]
   seq.append(a)
 np.array(seq,'f').tofile(fmt+'-motion.bin')
 np.array([render(i,v) for i in range(375)],'f').tofile(fmt+'.bin')
if __name__=='__main__':
 cards();fit_cameras();write(0);write(1)

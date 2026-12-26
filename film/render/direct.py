from math import *
import numpy as np
from pathlib import Path
D=Path.cwd()
def norm(a):return a/np.linalg.norm(a)
def clamp(x):return max(0,min(1,x))
def smooth(a,b,x):
 u=clamp((x-a)/(b-a));return u*u*(3-2*u)
def lerp(a,b,t):return a+(b-a)*t
def cord():
 # Three fine strands on either side. Shaped in the vertex pass.
 pts=[]
 for side in [-1,1]:
  for strand in [-1,0,1]:
   for k in range(100):
    for i in range(10):
     for di,dk in [(0,0),(0,1),(1,1),(0,0),(1,1),(1,0)]:
      a=2*pi*(i+di)/10
      pts.append([(k+dk)/100,side,strand,13,cos(a),sin(a),0,11])
 np.asarray(pts,'f').tofile(D/'cord.bin')
def track(t):
 d=smooth(13.12,16.19,t)
 if t>=18:
  a=t-18; d=1-smooth(0,.285,a)-(.122*exp(-(a-.285)*5.3)*sin((a-.285)*31) if a>.285 else 0)
 if t>=25.5:d=.90
 press=smooth(16.35,17.04,t)*(1-smooth(18.08,18.44,t))
 crank=2*pi*(.355*smooth(12.24,13.51,t)+.645*smooth(12.96,16.19,t))
 split=smooth(6.96,7.95,t)*(1-smooth(8.79,9.61,t))
 flight=0
 if 18<t<25.5:
  a=t-18
  if a<2:flight=8.3*(a-.14*(1-exp(-a/.14)))
  else:flight=8.3*1.86+10.6*(a-2)
  if t>=23.50:flight=8.3*1.86+10.6*3.5+.073*(1-exp(-(t-23.5)*55))
 spread=smooth(18.17,21.6,t)
 gong=8.3*1.86+10.6*3.5+4.175
 burst=max(0,t-23.5) if t<25.5 else 0
 flash=sum(exp(-((t-x)/v)**2)*a for x,v,a in [(3,.07,.16),(7,.065,.19),(9.6,.08,.26),(13.2,.081,.22),(18.08,.076,.48),(20,.12,.18),(23.54,.075,1.19),(25.50,.12,.27)])
 T=np.array; tar=T([.0,0.,0.]); roll=0; lens=.308; fx=0; dof=4; shW=4.8; exposure=1.0; drift=0; warm=.34; rim=1; glint=-8; ty=(.5,.5,.3,0); sid=0; off=0; focus=None; phase=0
 fade=smooth(.02,.68,t)*(1-smooth(29.30,29.97,t))
 def shot(a,b):
  nonlocal phase
  phase=clamp((t-a)/(b-a));return .46*phase+.54*smooth(0,1,phase)
 def typeat(idx,x,y,width,start,end):
  nonlocal sid,ty
  sid=idx;a=smooth(start,start+.43,t)*(1-smooth(end-.35,end,t))
  ty=(x,y+.014*(1-smooth(start,start+.68,t)),width*(1+.043*(1-phase)),a)
 if t<3:
  u=shot(0,3); az=78-20*u;el=12+11*u;dist=9+3.7*u;tar=T([1.24-u*.35,.0,.06]);roll=7-7*u;dof=8;exposure=.040+.175*smooth(1.87,2.95,t);rim=2.55
  glint=-4+3.3*t;typeat(0,.5,.495,.474,.44,2.85)
 elif t<5:
  u=shot(3,5);az=44-52*u;el=14+6*u;dist=1.48+.52*u;tar=T([-3.602+.50*u,-.135,-.10]);roll=-13+6*u;dof=32;shW=1.24;glint=-3.95+1.7*u;exposure=.72
  warm=.77;focus=T([-3.55,-.175,-.125])*(1-u)+T([-3.06,-.162,-.08])*u
 elif t<7:
  u=shot(5,7);az=-34+49*u;el=9+9*u;dist=1.49+.91*u;tar=T([-1.47+.126*u,-.396,-.027+.018*u]);roll=-16+24*u;dof=23;shW=1.65;glint=-2.5+2.2*u
  press=.53*smooth(5.03,6.14,t)*(1-smooth(6.2,6.92,t))
 elif t<10:
  u=shot(7,10);az=-32+71*u;el=19+12*u;dist=15.43+4.77*split;roll=-10+16*u;tar=T([-.26+.61*u,0,-.096]);rim=1.5;glint=-6+u*13
  tar[2]+=.09*sin(110*t)*exp(-abs(t-9.61)*13)
 elif t<12.3:
  u=shot(10,12.3);az=36+34*u;el=36-24*u;dist=3.76-1.09*u;tar=T([3.41+.53*u,0,.248]);roll=8-26*u;dof=19;shW=1.8;exposure=.78;focus=T([3.66+u*.36,0,.27])
  glint=3.46+.78*u;off=.35-.04*u; typeat(4,.797,.715,.34,10.16,12.25)
 elif t<13.2:
  u=shot(12.3,13.2);az=56-63*u;el=18+34*u;dist=1.75+.88*u;tar=T([-1.035-.116*u,.028+.082*u,.648]);roll=15-25*u;glint=-.70-.77*u;dof=21;shW=1.36;rim=1.3;warm=.60
 elif t<16.3:
  u=shot(13.2,16.3);az=21-40*u;el=45+14*u;dist=17.95+1.31*sin(u*pi);tar=T([.14,0,-.154+.21*u]);roll=-8+13*u;glint=1.9-u*2.6;rim=1.4;warm=.37+.43*u
 elif t<17.2:
  u=shot(16.3,17.2);az=-22+26*u;el=-9-2*u;dist=2.06-.53*u;tar=T([-1.48,-.045,-.298]);roll=-8-4*u;dof=15;shW=1.4;warm=.87;glint=-1.96+.83*u
 elif t<19.06:
  u=shot(17.2,19.06);az=-13+30*u;el=34-11*u;dist=17.55-.35*u;tar=T([.36+smooth(18.1,19.2,t)*0.72,0,.046]);roll=8-16*u;warm=.75;rim=1.5;glint=flight+1
  if t>=18:
   tar[2]+=.078*sin(98*t)*exp(-(t-18)*6);fx=1
 elif t<20:
  u=shot(19.06,20);az=80-21*u;el=5+17*u;dist=5.7-2.3*u;tar=T([flight+3.04+.44*u,0,.279]);roll=-26+36*u;dof=12;shW=2.7;warm=.74;rim=1.78;fx=2
 elif t<21.8:
  u=shot(20,21.8);az=59-74*u;el=22+19*u;dist=3.4+2.*u;tar=T([flight+3.48-u*.67,0,.279+.013*u]);roll=10-34*u;dof=13;shW=2.8;warm=.85;rim=2;fx=2
  glint=flight+4.71-u*1.61
 elif t<23.5:
  u=shot(21.8,23.5);az=-80-6*u;el=6-1*u;dist=4.2+1.80*u;tar=T([flight+3.1+u*.8,0,.279]);lens=.50;roll=-32+42*u;dof=5;shW=4.4;warm=.68;rim=1.7;fx=3
 elif t<25.5:
  u=shot(23.5,25.5);az=-42-27*u;el=14-15*u;dist=5.65+3.96*u;tar=T([gong-.06-.28*u,0,.279]);roll=-17+24*u;dof=8;shW=3.4;warm=1;rim=1.5;fx=4
  tar[2]+=.125*sin(75*t)*exp(-(t-23.5)*7)
 else:
  u=shot(25.5,30);az=56-23*u;el=42-11*u;dist=17.54+2.20*u;tar=T([.51,0,-.16]);roll=-4+9*u;off=-1.13-.43*smooth(25.5,27.3,t)+.12*u;rim=1.37;warm=.51
  glint=-6+14*u;typeat(1,.183,.497,.419,26.12,30.85)
 az,el,roll=map(radians,(az,el,roll))
 front=T([-sin(az)*cos(el),cos(az)*cos(el),-sin(el)])
 right=T([cos(az),sin(az),.0]); up=np.cross(right,front)
 right,up=right*cos(roll)+up*sin(roll),up*cos(roll)-right*sin(roll)
 target=tar+right*off
 eye=target-front*dist
 fd=np.dot(focus-eye,front) if focus is not None else dist
 lk=T([.45*sin(1.5*t),-1.,1.58]);lk=norm(lk)
 if 21.8<=t<25.5:lk=norm(T([-1.,-.45,.91]))
 orig=tar if shW<4.6 else T([0.,0.,0.])
 if 21.8<=t<23.5:orig=T([gong,0,.279]) if t>23.2 else tar
 return [[*eye,t],[*right,lens],[*up,16/9],[*front,fd],[d,press,crank,split],[flight,spread,gong,burst],[exposure,glint,rim,dof],[fade,warm,fx,flash],[*lk,shW],[*orig,phase],ty,[sid,0,0,0]]

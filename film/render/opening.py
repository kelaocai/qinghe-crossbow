import numpy as np
from math import *
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from direct import cord,smooth,clamp
# Measured attack positions snapped to the closest thirtieth.
shots=[0,22,60,71,82,105,120,157,169,180,202,228,240,278,288,293,300,330,360]
stages=[0,1,2,2,1,3,4,4,5,6,6,7,8,9,10,10,10,11]
fit={}
def camera(k,v,auto=True):
 t=k/30
 seq=np.searchsorted(shots,k,side='right')-1
 j=stages[seq];lo=shots[seq];hi=shots[seq+1]
 b=(k-lo)/(hi-lo);u=b*.47+.53*smooth(0.,1.,b);bounce=sin((k-lo)*.66)*exp(-.29*(k-lo))
 az=35;el=28;roll=0;dist=17;tar=(0.,0.,0.);x=y=.5;wd=.82;ht=.75
 if v:roll=58
 d=.90;sp=0;sun=4.83;lens=.309
 sweep=-5+u*10;expval=1.;group=seq
 if seq==1:
  az=18+10*u;el=21+8*u;roll=(-63+8*u if v else 7-13*u);dist=20.;wd=.846;ht=.707 if v else .73
 if seq in (2,3):
  if seq==2:tar=(2.923,-.50,-.012);az=38-18*u;el=36+19*u;dist=4.63-.77*u;roll=14+14*u
  else:tar=(-1.467,-.394,-.03);az=-29+18*u;el=13;dist=2.49-.68*u;roll=-20+14*u
  lens=.274 if v else .377;sun=1.65
 if seq==4:
  az=5*u;el=82-13*u;dist=42;roll=88-5*u if v else -4*u;wd=.84;ht=.74
 if seq==6:
  az=-28+67*u;el=29+12*u;roll=58+26*u if v else -11+21*u;wd=.828;ht=.69 if v else .72;dist=15.1;y=.539
 if seq==7:
  tar=(-1.06,-.014,.621);az=37-62*u;el=23+20*u;dist=2.72+.16*u;roll=-16+37*u;sun=1.8;lens=.218 if v else .317
 if seq in [9,10]:
  p=(k-180)/48.;az=51-53*p;el=34-14*p;roll=33+49*p if v else 8-15*p
  dist=16.1+5.0*smooth(199,222,k);sp=1.11*smooth(199,222,k);wd=.859;ht=.678;y=.539
 if seq==12:
  sp=1.11*(1-smooth(240,274,k));az=-18+62*u;el=25+10*u;roll=88-39*u if v else -12+22*u;dist=15.5+5*sp;wd=.86;ht=.725;y=.506
 if seq==14:
  az=29-22*u;el=15;roll=8;tar=(-3.49,-.159,-.12);sun=1.24;dist=1.38+.25*u;lens=.22 if v else .335
 if seq==15:
  az=43-17*u;el=31;roll=-14-13*u;tar=(3.50,-.075,.234);dist=2.39+.50*u;lens=.205 if v else .334;sun=1.76
 if seq==16:
  az=52-35*u;el=26+13*u;roll=36+30*u if v else 6-9*u;wd=.853;ht=.75;dist=16.3
 if seq==17:
  az=54-14*u;el=40-9*u;dist=16.7;roll=22+20*u if v else 1+9*u
  x=.499 if v else .637;y=.621 if v else .506
  wd=.845 if v else .577;ht=.499 if v else .796
  sweep=6.-12*u
 az,el,roll=map(radians,(az,el,roll))
 front=np.array([-sin(az)*cos(el),cos(az)*cos(el),-sin(el)])
 right=np.array([cos(az),sin(az),0.]); up=np.cross(right,front)
 right,up=right*cos(roll)+up*sin(roll),up*cos(roll)-right*sin(roll)
 eye=tar-front*dist
 if auto and seq in fit:
  lens,sx,sy=fit[seq](k)
  if seq in [6,9,12,17]:lens*=1-.097*exp(-.41*(k-lo))-.013*bounce
  if seq in [1,4]:lens*=1.10-.10*u
 else:sx,sy=0.,0.
 key=np.array([sin(t*2.1)*.48,-1,1.39]);key/=np.linalg.norm(key)
 center=tar if sun<4.5 else [0.,0.,0.]
 return np.array([[*eye,t],[*right,lens],[*up,9/16 if v else 16/9],[*front,dist],[d,0.,0.,sp],[j,seq,u,b],[expval,sweep,1.22,5.],[0,0,0,0],[*key,sun],[*center,u],[x,y,wd,ht],[0,1,0,k-lo],[sx,sy,bounce,0.]],'f')
def fit_all(v):
 fit.clear()
 data=np.fromfile('mesh.bin','f').reshape(-1,8)[::50]
 g=data[:,7].astype(int);xyz=data[:,:3].copy()
 wing=(g==9)|(g==10);arr=(g==12);off=np.zeros_like(xyz)
 for n,sh in {1:(-1.23,0,.10),3:(0,0,.45),4:(0,0,.66),5:(0,0,1.44),6:(0,0,-.93),7:(0,-1.39,-.68),8:(.46,0,0),9:(.52,.83,-.11),10:(.52,-.83,-.11),12:(.58,0,1.28),13:(-.12,-.87,-.73),14:(-.12,-.87,-.73),15:(-.12,-.87,-.73)}.items():
  off[g==n]=sh
 off[arr,1]=.28*np.rint(xyz[arr,1]/.165)
 a=np.clip((abs(xyz[wing,1])-.32)/2.55,0,1);a=a*a*(3-2*a)
 xyz[wing,0]-=.41*a*.90;xyz[wing,1]*=(1-.036*a*.9)
 for seq in [1,4,6,9,10,12,16,17]:
  times=np.linspace(shots[seq],shots[seq+1]-.0001,26);vals=[]
  for k in times:
   f=camera(k,v,False)
   pts=xyz+f[4,3]*off
   p=(pts-f[0,:3])@f[1:4,:3].T
   uv=p[:,:2]/p[:,2:]*np.array([1.,f[2,3]])
   l=uv.min(0);r=uv.max(0)
   x,y,mx,my=f[10]
   lens=max((r[0]-l[0])/(mx*2),(r[1]-l[1])/(my*2))
   vals.append([lens,*(-(l+r)/2/lens+np.array([2*x-1,1-2*y]))])
  fit[seq]=CubicSpline(times,gaussian_filter1d(vals,1.8,axis=0,mode='nearest'))
def write(v):
 fit_all(v)
 name='intro-vertical' if v else 'intro-wide'
 fs=[]
 for i in range(360):
  n=3 if 180<=i<281 or 119<i<170 else 2
  for j in range(5):
   f=camera(i+.295*(j+.5)/n,v)
   f[11,1:3]=(n,j);fs.append(f)
 np.array(fs,'f').tofile(name+'-motion.bin')
 np.asarray([camera(i,v) for i in range(360)],'f').tofile(name+'.bin')
if __name__=='__main__':
 cord();write(0);write(1)

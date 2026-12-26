#include <metal_stdlib>
using namespace metal;
typedef float3 V;
typedef float2 U;
struct C {float4 eye,rt,up,fw,act,shot,studio,post,sun,look,title,typ,pan;};
struct Mesh {float4 p,n;};
struct Surf {float4 clip [[position]]; V p, n, local; float mat [[flat]];float group [[flat]]; float z;};
constant float PI=3.14159265;
constant V honey=V(1,.49,.186), frost=V(.46,.68,1.0),ivory=V(1,.86,.69);
float sq(float q){return q*q;}
float gauss(float a,float w){return exp(-sq(a/w));}
U rot(U p,float a){float s=sin(a),c=cos(a);return U(p.x*c-p.y*s,p.y*c+p.x*s);}
float hash(V p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
V rand3(float p){V v=fract(V(p)*V(.1031,.1030,.0973));v+=dot(v,v.yzx+33.33);return fract((v.xxy+v.yzz)*v.zyx);}
float noise(V p){
 V q=floor(p),u=fract(p);u=u*u*(3-2*u);
 float f=q.x+197*q.y+4423*q.z;
 V a=rand3(f),b=rand3(f+1),c=rand3(f+197),d=rand3(f+198);
 return mix(mix(mix(a.x,b.x,u.x),mix(c.x,d.x,u.x),u.y),mix(mix(rand3(f+4423).x,rand3(f+4424).x,u.x),mix(rand3(f+4620).x,rand3(f+4621).x,u.x),u.y),u.z);
}
float4 persp(V p,constant C& c){
 V rel=p-c.eye.xyz;
 float z=dot(rel,c.fw.xyz);
 return float4(dot(rel,c.rt.xyz)/c.rt.w+c.pan.x*z,dot(rel,c.up.xyz)*c.up.w/c.rt.w+c.pan.y*z,z-.03,z);
}
float4 lightClip(V p,constant C&c){
 V L=c.sun.xyz;V x=normalize(cross(L,V(0,0,1))),y=cross(L,x),v=p-c.look.xyz;
 return float4(dot(v,x)/c.sun.w,dot(v,y)/c.sun.w,.5-dot(v,L)*.047,1);
}
void turnY(thread V &p,thread V &n,V cen,float a){p.xz=rot(p.xz-cen.xz,-a)+cen.xz;n.xz=rot(n.xz,-a);}
void deform(Mesh m,constant C &c,device const float4* centers,thread V &p,thread V &n){
 p=m.p.xyz;n=m.n.xyz;int g=int(m.n.w+.5);
 float t=c.eye.w,d=c.act.x,open=c.act.w,press=c.act.y;
 if(g>=21){
   float4 cv=centers[g-21]; V h=cv.xyz; V rnd=rand3(float(g)*3.771);V rng=rand3(float(g)*7.113);
   float R=length(h.yz);U rad=h.yz/max(.001,R);
   float age=max(.0,t-23.5-.107*R-.047*rnd.x);
   V axis=normalize(rng-.5); float rotA=0.;
   V shift=0.;
   if(cv.w<.5){
     float u=age*(.386+.67*smoothstep(.0,.71,age));
     float dyn=1.32*(1.-exp(-u*1.37));
     U lateral=rot(rad,(rng.x-.5)*.73);
     float kick=.95+3.23*rnd.z+(1.22-R)*.43;
     shift.x=dyn*(.79+3.61*rnd.y+1.61*(1.-R))*(rng.z<.178?-.71:1.);
     shift.yz=lateral*dyn*kick;
     shift.z-=2.12*u*u;
     rotA=u*(2.+8.2*rnd.x)*(rnd.y<.5?1.:-1.);
   }else{
     float u=smoothstep(.0,1.3,age);
     float force=.079*smoothstep(.0,.30,age)+(.082+.15*rnd.x)*u;
     shift.x=force*(.35+rnd.y)+.16*u*sin(float(g)*3.9);
     shift.yz=rad*force;
     shift.z-=.117*age*age;
     axis=normalize(V(.19,h.z,-h.y));
     rotA=force*(.66+1.13*rnd.y)+.019*sin(26.*age)*exp(-3.*age);
   }
   V v=p-h;
   float cs=cos(rotA),sn=sin(rotA);
   p=h+shift+cs*v+sn*cross(axis,v)+(1.-cs)*dot(axis,v)*axis;
   n=cs*n+sn*cross(axis,n)+(1.-cs)*dot(axis,n)*axis;
   p+=V(c.shot.z,0,.279);
   return;
 }
 if(g==20){
   p+=V(c.shot.z,0,.279);
   if(t>=23.5)p.x+=.042*exp(-c.shot.w*6)*sin(32*c.shot.w);
   return;
 }
 if(g==5){p.xy=rot(p.xy+U(1.188,0),c.act.z)-U(1.188,0);n.xy=rot(n.xy,c.act.z);}
 if(g==14)turnY(p,n,V(-1.509,0,-.193),.715585*press);
 if(g==15)turnY(p,n,V(-1.471,-.415,-.026),1.780236*press);
 if(g==9||g==10){
   float b=smoothstep(.32,2.87,abs(p.y));
   p.x-=.41*d*b;p.y*=1-.036*b*d;
 }
 if(g==11){
   float s=m.p.y,u=m.p.x,i=m.p.z;
   V a=V(1.40678-.41*d,s*2.87008*(1-.036*d),-.0884+i*.05);
   V b=V(1.41-1.795*d+.13*i*(1-d),s*.152,.273+i*.021);
   V axis=normalize(b-a);V bi=normalize(cross(axis,V(0,0,1))); V tu=cross(bi,axis);
   n=n.x*bi+n.y*tu;
   float rad=i==0?.014:.008;
   if(u<.044||u>.953)rad*=1.48;
   p=mix(a,b,u)+n*rad;
   p.x+=sin(PI*u)*sin(u*5+t*42)*.062*exp(-max(t-18.2,0.)*4)*smoothstep(18.0,18.21,t);
 }
 if(g==12&&t>=18&&t<25.5){
   float i=round(p.y/.165),spread=c.shot.y;
   p.x+=c.shot.x-.14*abs(i)*spread*(1-smoothstep(23.29,23.5,t));
   p.y+=i*spread*.369;
   p.z+=(.14*i-.10*abs(i))*spread;
   if(t>=23.5){
    float r=c.shot.w;
    p.x+=r*(2.85+4.78*smoothstep(.0,.88,r));
    p.x+=abs(i)*.114*smoothstep(.0,.056,r);
    p.y+=.086*i*r;p.z-=.08*r*r;
   }
 }
 if(open>.0){
   V shift=0;
   if(g==1)shift=V(-1.23,0,.10);
   if(g==3)shift.z=.45;
   if(g==4)shift.z=.66;
   if(g==5)shift.z=1.44;
   if(g==6)shift.z=-.93;
   if(g==7)shift=V(0,-1.39,-.68);
   if(g==8)shift.x=.46;
   if(g==9||g==10)shift=V(.52,g==9?.83:-.83,-.11);
   if(g==11)shift.z=.61;
   if(g==12)shift=V(.58,round(m.p.y/.165)*.28,1.28);
   if(g>=13)shift=V(-.12,-.87,-.73);
   p+=shift*open;
 }
}
vertex float4 shadow_v(uint i [[vertex_id]],device const Mesh*m [[buffer(0)]],constant C&c [[buffer(1)]],device const float4*centers [[buffer(2)]]){
 V p,n;deform(m[i],c,centers,p,n);return lightClip(p,c);
}
vertex Surf model_v(uint i [[vertex_id]],device const Mesh*m [[buffer(0)]],constant C&c [[buffer(1)]],device const float4*centers [[buffer(2)]]){
 V p,n;deform(m[i],c,centers,p,n);float4 q=persp(p,c);
 return {q,p,n,m[i].p.xyz,m[i].p.w,m[i].n.w,q.w};
}
float vis(V p,V n,depth2d<float> sh,constant C& c){
 float4 proj=lightClip(p+n*.0013,c);
 U uv=proj.xy*U(.5,-.5)+.5;
 if(any(abs(proj.xy)>.997))return 1.;
 constexpr sampler s(coord::normalized,filter::linear,address::clamp_to_edge,compare_func::less_equal);
 float total=0;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)total+=sh.sample_compare(s,uv+U(i,j)*1.34/float(sh.get_width()),proj.z-.000053);
 return total/9;
}
float strip(V r,V axis,float w,float h){
 V a=normalize(axis);V y=normalize(cross(V(0,0,1),a));V x=cross(y,a);
 return saturate(dot(a,r)*3)*exp(-sq(dot(y,r)/w)-sq(dot(x,r)/h));
}
fragment float4 pbr(Surf a [[stage_in]],constant C&c [[buffer(1)]],depth2d<float> sh [[texture(0)]]){
 V p=a.p,v=normalize(c.eye.xyz-p),n=normalize(a.n);
 if(dot(n,v)<0)n=-n;
 int k=int(a.mat+.5),g=int(a.group+.5);
 float t=c.eye.w,sw=c.studio.y,hot=c.post.w;
 V q=a.local+V(4,3,2);
 float m=noise(q*9),f=noise(q*55),b=noise(q*173),micro=noise(q*395);
 float pat=.52*m+.28*f+.15*b+.05*micro;
 V albedo=V(.1);float metal=.03,rgh=.38,rough=.02;
 if(k<=4){
   V grain=q*V(1.3,21,28);
   if(k==3)grain=q*V(13,5,39);
   float warp=noise(grain*.18)*1.4;
   float s=noise(grain+warp),hi=noise(grain*V(2.8,7,6)+s*3);
   float wood=s*.4+.21*hi+.23*noise(grain*2.4+warp)+.11*noise(grain*15+warp)+.05*b;
   albedo=mix(V(.025,.006,.003),V(.46,.144,.042),smoothstep(.24,.79,wood));
   if(k==2)albedo*=.46;
   if(k==4)albedo*=V(1.16,1.29,1.24);
   rgh=.36+.2*(hi-.5);rough=.034;
   n=normalize(n+V(.0,hi-.5,s-.5)*.05);
 }else if(k<9){
   V lo=k==5?V(.018,.024,.033):k==6?V(.165,.17,.18):k==7?V(.103,.043,.012):V(.32,.13,.03);
   V hi=k==5?V(.165,.18,.21):k==6?V(.71,.72,.74):k==7?V(.59,.299,.096):V(.91,.577,.204);
   float scratches=noise(q*V(8,245,420));
   albedo=mix(lo,hi,smoothstep(.25,.79,pat));
   albedo*=.83+scratches*.3+.8*smoothstep(.835,1.,micro);
   metal=.87;rgh=k==6?.19:k==8?.235:.32;
   rgh+=.26*(pat-.47)+.11*(b-.5);rough=k==6?.012:.046;
 }else if(k==9){albedo=V(.017,.013,.011);rgh=.56;metal=.37;}
 else if(k==10||k==14){albedo=V(.48,.025,.009)*(.53+pat);rgh=k==10?.26:.57;rough=.025;}
 else if(k<=12){albedo=(k==11?V(.044,.024,.017):V(.19,.062,.029))*(.21+pat+f*.57);rgh=.61;rough=.12;}
 else{albedo=V(.73,.461,.215)*(.5+.47*sin(q.x*1468)+pat);rgh=.5;rough=.115;}
 n=normalize(n+rough*(V(f,b,micro)-.5));
 V r=reflect(-v,n);
 V L=c.sun.xyz;float light=vis(p,n,sh,c);
 float nl=saturate(dot(n,L));float nv=saturate(dot(n,v));
 float fr=pow(1-nv,4.0);
 float h=sin(t*1.77);
 float edge=c.studio.z;
 V diff=V(.093,.115,.17)*(.7+.38*n.z)
    +V(1.35,1.08,.81)*nl*(light*.92+.08)
    +V(.31,.455,.72)*saturate(dot(n,normalize(V(.21,1,.38))))
    +V(.41,.18,.086)*saturate(dot(n,normalize(V(-1,.26,.06))));
 V fres=mix(V(.046),albedo,metal);fres=mix(fres,V(1),fr*.88);
 V spec=V(.038,.049,.062)+V(.09,.117,.16)*max(0.,r.z);
 float ql=rgh*rgh;
 float scale=.65/(.14+rgh);
 spec+=V(1,.86,.67)*strip(r,L,.46+ql,.044+ql)*3.2*light;
 spec+=frost*strip(r,V(.28*h,1,.84),.73,.048+ql*.66)*2.9*edge;
 spec+=V(1,.57,.22)*strip(r,V(-1,.24,-.19+.33*h),.032+ql*.65,.61)*4.5;
 spec+=V(.94,.98,1.0)*strip(r,V(.4,-.65,2.8),.79,.033+.64*ql)*2.6;
 spec+=honey*strip(r,V(.18,.7,-.88),.76,.046+ql)*1.25;
 spec+=V(.41,.61,.81)*strip(r,V(1.,-.44,.21),.05+ql,.69)*2.;
 spec+=ivory*strip(r,V(-.44,-1.,.31),.58,.051+ql)*.84;
 float slide=gauss(p.x-sw,.087+.025*c.fw.w);
 spec+=ivory*slide*1.48*(.09+.69*abs(r.z));
 V col=diff*albedo*(1-metal*.88)*(.67+.33*light)+fres*spec*scale*.83*(.17+.83*light);
 col+=edge*fr*(frost*(.48+max(0.,n.z))+.26*honey)*.46;
 col*=c.studio.x;
 if(g==12 && k==6)col*=.42;
 if(t<3.)col+=(fr*.45+spec*fres*.27)*ivory*slide;
 if(g==11){
   col+=honey*(.055+1.21*smoothstep(13.,16.4,t)*(1-smoothstep(18.18,18.7,t)))*(.82+.2*b);
   col+=ivory*gauss(a.local.x-fract(t*1.6),.067)*.28;
   col*=1.-smoothstep(.05,.33,c.act.w);
   if(c.act.w>.26)discard_fragment();
 }
 if(g==12&&t>=18&&t<=23.6)col+=honey*(.072+.26*fr)*(.5+smoothstep(3.5,4.12,a.local.x));
 if(g>=21){
  float ageHit=t-23.50;
  float radius=length(a.local.yz);
  if(k<=4 || (abs(a.n.x)<.75&&radius<1.32)){
    float burn=exp(-2.4*max(0.,ageHit-.105*radius))*smoothstep(.02,.11,ageHit);
    col+=V(1,.188,.027)*burn*(.21+2.15*pow(saturate(pat+.11),4.));
  }
  col+=fr*honey*.24*smoothstep(.035,.24,ageHit);
 }
 col+=hot*V(1,.36,.094)*(.61+fr);
 return float4(col,a.z);
}
struct Spark {float4 pos [[position]];U coord;V color;float kind [[flat]];};
constant U corners[6]={U(-1,-1),U(1,-1),U(-1,1),U(-1,1),U(1,-1),U(1,1)};
vertex Spark spark_v(uint v [[vertex_id]],constant C&c [[buffer(1)]]){
 int id=v/6;float t=c.eye.w;U cr=corners[v%6];V u=rand3(float(id)+141.2),w=rand3(float(id)+1707.5);
 V p=0,tail=0,clr=0;float rad=.0,kind=0;
 Spark hidden={float4(0,0,-10,1),cr,V(0),0};
 if(id<2100){
  if(id>810&&c.post.z<1)return hidden;
  float angle=2*PI*w.z;
  p=(u-.5)*V(19,14,11);
  p.z+=.41*sin(t*.39+angle)+.24*sin(t*1.13+p.x);
  p.x+=.57*sin(t*.87+w.y*6)+c.shot.x;
  p.y+=.77*cos(t*.52+angle);
  rad=.0021+.005*pow(w.y,6.);
  clr=mix(frost,honey,w.x>.43?1.:0.)*(.035+.86*pow(w.z,4.))*(.56+.35*sin(t*3+angle));
  if(t>=19.06&&t<23.5){
   p=V(c.shot.x+3+fract(u.x-t*(.55+.37*w.z))*20.-10.,(u.y-.5)*9,(u.z-.5)*8);
   tail=V(-.1-.91*pow(w.x,3.),0,0);clr*=1.52;rad*=.71;
  }else if(t>=23.5&&t<25.5){p.x+=4;}
  else if(t>=3&&t<7){p=V(-2.35,-.13,0)+(p-c.shot.x)*.38;rad*=.38;clr*=.39;}
  else if(t<3)clr*=.34;
 }else if(id<5460){
  if(t<23.5||t>=25.5)return hidden;
  float age=t-23.50-.187*w.y;
  if(age<=0)return hidden;
  float ang=u.x*6.283,vel=.81+8.6*pow(u.z,3.);
  if(age>w.z*1.65+.2)return hidden;
  float f=(1-exp(-age*2.1))*.47619;
  V dir=V((w.z>.67?.97:-.78)*(.29+1.17*sq(w.x)),cos(ang),sin(ang))*vel;
  float slot=id%3-1;
  if(id%5<3)slot=0;
  p=V(c.shot.z-.049,slot*.534,.279+.14*slot-.10*abs(slot))+dir*f;
  p.z-=1.63*sq(age);tail=-.037*(dir*exp(-age*2.1)-V(0,0,3.26*age));
  rad=.0024+.0078*pow(u.y,3.);
  clr=mix(V(1,.106,.014),V(1,.81,.43),w.x*w.x)*(.56+16*pow(w.z,3.))*exp(-1.52*age);
 }else if(id<6797){
  if(t<18.||t>19.97)return hidden;
  float age=t-18.-w.z*.31;
  if(age<0)return hidden;
  float r=age*(.47+u.z*1.58);
  p=V(.05+u.x*3.+age*(3.4+w.y*5.8),cos(w.x*6.28)*r,.25+sin(w.x*6.28)*r-.57*age*age);
  rad=.002+.006*u.y;tail=V(-.31*w.z,-.02*p.y,-.02*p.z);
  clr=mix(honey,ivory,w.y)*9.*u.z*exp(-2.39*age);
 }else{
  if(t<18.05||t>=24.69)return hidden;
  float i=id-6798,spread=c.shot.y;
  p=V(c.shot.x-.31,.165*i+i*.369*spread,.279+(.14*i-.1*abs(i))*spread);
  tail=V(-min(7.,c.shot.x),0,0);rad=.031;clr=honey*4;kind=1;
  if(t>=23.5){
   float age=t-23.5;
   p.x+=age*(2.85+4.78*smoothstep(.0,.88,age));
   p.y+=.086*i*age;p.z-=.08*age*age;
   tail=V(-1.65,0,0);clr*=1.37*smoothstep(.0,.21,age)*(1.-smoothstep(.91,1.19,age));rad=.046;
  }
 }
 float4 h=persp(p,c),h2=persp(p+tail,c);if(h.w<.08||h2.w<.08)return hidden;
 U sc=U(1,c.up.w),dir=(h2.xy/h2.w-h.xy/h.w)/sc;
 float len=length(dir);dir=len<.00005?U(1,0):dir/len;
 float rr=rad/(c.rt.w*h.w);
 float def=clamp(abs(1.-c.fw.w/h.w)*c.studio.w*.00063,0.,.028);
 if(id<2100&&def>rr){clr*=pow(rr/(def+rr),1.12);rr+=def;}
 clr*=smoothstep(.04,.49,h.w);
 h.xy+=sc*h.w*(dir*(len*.5*(cr.x+1.)+cr.x*rr)+U(-dir.y,dir.x)*cr.y*rr);
 return {h,cr,clr,kind};
}
fragment float4 spark_f(Spark s [[stage_in]]){
 float d=dot(s.coord,s.coord);
 float a=s.kind==1?gauss(s.coord.y,.39)*pow(.5-.5*s.coord.x,2.):saturate(1.-d)*saturate(1.-d);
 return float4(a*s.color,0.);
}
struct FS{float4 p [[position]];U uv;};
vertex FS fs_v(uint id [[vertex_id]]){
 U uv=U((id<<1)&2,id&2);return {float4(uv*U(2,-2)+U(-1,1),0,1),uv};
}
V env(U uv,constant C&c){
 float t=c.eye.w,phase=c.look.w;
 U p=(uv-.5)*U(c.up.w,1.);
 if(c.up.w<1.)p*=1.36;
 float a=c.post.y;
 float fx=c.post.z;
 float ang=.36*sin(t*.48);
 U st=rot(p,ang-.27);
 V pt=V(st*U(2.8,3.6)+U(-t*.093,t*.059),.063*t);
 float cloud=noise(pt)*.50+noise(pt*2.37+.32)*.26+noise(pt*5.3)*.14+noise(pt*11.7)*.066+noise(pt*24.5)*.032;
 float shaft=gauss(st.x-.34*sin(.76*t)-.12,.19)+.24*gauss(st.x+.42,.12);
 float haze=pow(.08+cloud,2.);
 V col=(V(.012,.021,.038)+V(.068,.109,.17)*gauss(p.y+.18,.39)*(.51+shaft))*haze;
 col+=V(.235,.079,.022)*a*gauss(st.x-.54*cos(.64*t),.61)*gauss(st.y-.16,.31)*haze;
 if(t<3.)col*=.31+.35*phase;
 if(t>=25.5)col*=.59+.51*uv.x;
 if(fx>0){
  float blast=t>=23.5?exp(-2.27*(t-23.5)):t>=19.06?.56:exp(-1.63*(t-18));
  col+=honey*blast*haze*.39*gauss(st.y,.36);
  if(t>=19.06&&t<23.5){
    U flow=rot(p,t<21.8?-.41*sin((t-20.)*.87)+.12:0.);
    U z=t<21.8?U(flow.x-.6*t,flow.y*21):U(length(flow)-t*1.64,atan2(flow.y,flow.x)*12);
    col+=V(1,.35,.084)*.123*sq(noise(V(z,.0)))*(.23+length(p));
  }
 }
 if(t>=23.50&&t<25.5){
  float age=t-23.5;float scatter=smoothstep(.12,.79,age)*(.82+.18*sin(5*age));
  col+=mix(honey,V(1.,.35,.076),cloud)*scatter*(.045+2.8*pow(cloud,4.))*gauss(length(p),.46);
 }
 col+=V(.0017,.0021,.003);
 return col;
}
V aces(V x){
 return saturate((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14));
}
fragment float4 grade(FS a [[stage_in]],constant C& c [[buffer(1)]],texture2d<float> map [[texture(0)]],texture2d_array<float> titles [[texture(1)]],texture2d<float> accum [[texture(2)]]){
 constexpr sampler s(coord::normalized,filter::linear,mip_filter::linear,address::clamp_to_edge);
 U uv=a.uv,p=(uv-.5)*U(c.up.w,1);
 float t=c.eye.w;
 float4 base=map.sample(s,uv,level(0));
 V col=base.rgb;
 float z=base.a;
 V bg=env(uv,c);
 U px=c.up.w<1.?U(.000926,.000521):U(.000521,.000926);
 if(z>.02){
  float occl=0;
  U v=U(1.,0);
  for(int k=0;k<12;k++){
   float r=1.33+16.*sq(float(k)/11.);
   float z2=map.sample(s,uv+v*px*r,level(0)).w;
   float dz=(z-z2)/c.fw.w;
   occl+=smoothstep(.00024,.00188,dz)*(1-smoothstep(.0035,.026,dz));
   v=rot(v,2.39996);
  }
  col*=exp(-.102*occl);
  float blur=min(10.,abs(1.-c.fw.w/max(.001,z))*c.studio.w);
  if(blur>.56){
   V sum=col;float w=1;
   U v=U(1.,0);
   for(int k=1;k<16;k++){
     U pos=uv+px*v*sqrt(float(k)/15.)*blur;
     float4 sm=map.sample(s,pos,level(clamp(log2(blur*.32),0.,2.3)));
     float f=sm.a>.01?1.:0.;
     w+=f;sum+=f*sm.rgb;v=rot(v,2.399963);
   }
   col=mix(col,sum/w,smoothstep(.55,2.3,blur));
  }
  col+=.039*bg;
 }else col+=bg;
 V glow=0.;
 for(int j=0;j<4;j++){
   float m=2.72+float(j);
   V blur=map.sample(s,uv,level(m)).rgb;
   glow+=max(blur-.082,0.)*.062;
 }
 float flash=c.post.w;
 col+=glow*(1.+.42*honey);
 col+=V(1,.51,.22)*flash*(.049+gauss(p.x,.31)*(.55*gauss(p.y,.19)+.29*gauss(p.y,.016)));
 if(t>=23.50&&t<25.5){
  float age=t-23.5;
  float r=length(p*U(1.26,1))*(c.up.w<1.?1.67:1.);
  col+=honey*exp(-age*6.5)*(.46*gauss(r-sqrt(age)*.91,.015+.049*age)+1.02*gauss(r,.31));
 }
 col*=1.-.59*smoothstep(.29,1.12,length(p)*(c.up.w<1.?1.58:1.));
 V rgb=pow(aces(col*.75),V(1./2.22));
 rgb=mix(rgb,V(dot(rgb,V(.28,.57,.15))),.066);
 if(c.title.w>.001){
    float cover=gauss((uv.x-c.title.x)/c.title.z,.36)*gauss((uv.y-c.title.y)/c.title.z,.177*c.up.w);
    rgb*=1-(c.typ.x<.5?.91:.72)*cover*c.title.w;
    U v=(uv-c.title.xy)/U(c.title.z,c.title.z*c.up.w*512./1920.)+.5;
    if(all(v>=0.)&&all(v<=1.)){
      float alpha=titles.sample(s,v,uint(c.typ.x+.1),level(0)).r;
      V ink=mix(V(1.,.958,.83),V(.77,.542,.30),smoothstep(.11,.89,v.y))+.15*gauss(v.x-c.look.w*1.52+.16,.18);
      rgb=mix(rgb,ink,c.title.w*alpha);
    }
 }
 if(c.typ.w>1.5){
    bool vert=c.up.w<1.;
    bool flip=c.typ.w>2.5;
    float u=c.pan.z;
    V cream=V(.947,.906,.828),carbon=V(.052,.047,.041),red=V(.898,.120,.053);
    float grain=hash(V(floor(a.p.xy*.75),.813))-.5;
    float roller=noise(V(a.p.xy*.172,1.42))-.5;
    float field=noise(V(a.p.xy*.007,.49))-.5;
    float slashes=fract((uv.x*7.+uv.y)*6.);
    rgb=flip?red:carbon;
    rgb+=.031*field;
    for(int ch=0;ch<2;ch++){
      float dt=max(.0,10.*u-.61*float(ch));
      float z=1.+.17*exp(-dt*.97)+.034*u;
      U pt=vert?U(.5,.265+.408*float(ch)):U(.287+.428*float(ch),.478);
      U size=vert?U(.702,.369):U(.391,.697);
      U loc=(uv-pt)/(z*size);
      loc.x+=loc.y*.057;
      if(vert)loc.x+=(float(ch)*2.-1.)*.138*exp(-dt*1.26);
      else loc.y+=(float(ch)*2.-1.)*.14*exp(-dt*1.26);
      if(all(abs(loc)<.505)){
        U q=U(.5*(float(ch)+.5+loc.x),.5+loc.y);
        float letter=titles.sample(s,q,uint(c.typ.w+.1),level(0)).r;
        V ink=ch==0?cream:flip?carbon:red;
        rgb=mix(rgb,ink,letter);
      }
    }
    U q=(uv-U(.5,vert?.911:.915))/U(vert?.672:.385,vert?.086:.156)+.5;
    if(all(q>=0.)&&all(q<=1.))rgb=mix(rgb,cream,titles.sample(s,q,uint(c.typ.w+3.1),level(0)).r);
    if((uv.x<.061&&uv.x>.043)||(uv.x>.939&&uv.x<.957)){
     if(uv.y>.085&&uv.y<.884&&fract(uv.y*31.)<.063)rgb=cream*.62;
    }
    rgb+=.082*grain+.071*roller+.027*field;
 }else{
   float pulse=c.pan.w;
   rgb*=1.026+.067*pulse;
   if(t>=19.06&&t<23.5){
     float band=pow(.5+.5*sin(PI*2.*(t*2.)),2.);
     rgb+=V(.065,.013,.001)*band;
   }
 }
 float grain=hash(V(a.p.xy,round(t*30.)))-.5;
 rgb+=grain*.015;
 rgb*=c.post.x;
 if(c.typ.z>.1)rgb=mix(accum.read(uint2(a.p.xy)).rgb,rgb,1./(1.+c.typ.z));
 return float4(rgb,1);
}

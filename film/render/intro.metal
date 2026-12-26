#include <metal_stdlib>
using namespace metal;
typedef float3 V;
typedef float2 U;
struct C {float4 eye,rt,up,fw,act,shot,studio,post,sun,look,title,typ,pan;};
struct Mesh {float4 p,n;};
struct Surf {float4 clip [[position]]; V p, n, local; float mat [[flat]];float group [[flat]]; float z; V bary [[center_no_perspective]]; V weights [[flat]];};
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
 if(open>.0||int(c.shot.y+.5)==12){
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
   if(int(c.shot.y+.5)==12){
     float delay=g==1?0.:g==5?.35:g==12?.56:g==9?.29:g==10?.37:g==7?.117:g==6?.188:.19;
     float a=smoothstep(delay,delay+.342,c.shot.w);
     open=1.11*(1.-a)-.019*sin(a*3.1415);
   }
   p+=shift*open;
 }
}
vertex float4 shadow_v(uint i [[vertex_id]],device const Mesh*m [[buffer(0)]],constant C&c [[buffer(1)]],device const float4*centers [[buffer(2)]]){
 V p,n;deform(m[i],c,centers,p,n);return lightClip(p,c);
}
vertex Surf model_v(uint i [[vertex_id]],device const Mesh*m [[buffer(0)]],constant C&c [[buffer(1)]],device const float4*centers [[buffer(2)]]){
 V p,n;deform(m[i],c,centers,p,n);float4 q=persp(p,c);
 V bar=i%3==0?V(1,0,0):i%3==1?V(0,1,0):V(0,0,1);
 V weights=int(m[i].n.w+.5)==11?V(.32):centers[i/3].xyz;
 return {q,p,n,m[i].p.xyz,m[i].p.w,m[i].n.w,q.w,bar,weights};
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
 int j=int(c.shot.x+.5),seq=int(c.shot.y+.5);
 float u=c.shot.z;
 V lens=c.fw.xyz;
 float d=dot(c.sun.xyz,n);
 float rim=pow(1.-saturate(dot(n,v)),2.);
 float pc=vis(p,n,sh,c);
 float diffuse=.68+.24*d*(.4+.6*pc)+.074*n.z-(1.-pc)*.19;
 float pencilShade=saturate((1.0-abs(d))*.38+(.55-.65*d)*.63+(1.-pc)*.32);
 V edgeSize=max(fwidth(a.bary),.00001);
 V dd=a.bary/edgeSize;
 V wt=a.weights;
 float aa=c.up.w<1.?a.clip.w*0.+1.0:1.0;
 V path=(1.-smoothstep(V(.0),V(1.18),dd))*wt;
 float wire=max(path.x,max(path.y,path.z));
 V creaseVec=(1.-smoothstep(V(.0),V(1.42),dd))*smoothstep(.28,1.,wt);
 float crease=max(creaseVec.x,max(creaseVec.y,creaseVec.z));
 if(g==11){if(c.act.w>.30)discard_fragment();pencilShade=.52;wire=.4;crease=.18;}
 if(j<=2)return float4(crease,pencilShade,wire,a.z);
 if(j==4)return float4(wire,diffuse,crease,a.z);
 V clay=mix(V(.91,.88,.82),V(.49,.50,.54),.46-.36*n.z);
 clay*=diffuse+V(.078,.09,.11)*rim+.14*pc*max(d,.0);
 clay+=V(.11)*pow(saturate(dot(reflect(-v,n),c.sun.xyz)),10.);
 V clayInk=saturate(clay*(1.-.23*crease));
 if(j==6 || j==8 || (j==10 && seq==16 && p.x>u*10.-5.)){
  if(seq==9&&p.x>u*12.-5.)clayInk=mix(V(.045,.065,.086),V(.36,.66,.85),saturate(.105*diffuse+wire+.4*crease));
  if(j==8 && g!=11 && c.act.w>.04 && (g==1||g==9||g==10||g==12||g==5))
    clayInk=mix(clayInk,V(.97,.132,.048)*diffuse,smoothstep(.25,.9,c.act.w));
  return float4(clayInk,a.z);
 }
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
 col=1.05*col;
 V tonemapped=saturate((col*(2.51*col+.03))/(col*(2.43*col+.59)+.14));
 return float4(pow(tonemapped,V(.46)),a.z);
}
struct Spark {float4 pos [[position]];U coord;V color;float kind [[flat]];};
constant U corners[6]={U(-1,-1),U(1,-1),U(-1,1),U(-1,1),U(1,-1),U(1,1)};
vertex Spark spark_v(uint v [[vertex_id]],constant C&c [[buffer(1)]]){
 return Spark{float4(0,0,-10,1),U(0),V(0),0};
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
float gridlines(U p,float step,float width){
 U d=abs(fract(p/step+.5)-.5)*step;
 return 1.-smoothstep(width*.33,width,min(d.x,d.y));
}
float lined(float q,float step,float width){
 return 1.-smoothstep(.02,width,abs(fract(q/step+.5)-.5)*step);
}
float mapdepth(float ref,float a,float z){
 return saturate(abs(ref-a)/max(.00001,z*.011));
}
fragment float4 grade(FS a [[stage_in]],constant C& c [[buffer(1)]],texture2d<float> map [[texture(0)]],texture2d_array<float> titles [[texture(1)]],texture2d<float> accum [[texture(2)]]){
 constexpr sampler s(coord::normalized,filter::linear,mip_filter::linear,address::clamp_to_edge);
 constexpr sampler ss(coord::normalized,filter::nearest,address::clamp_to_edge);
 float t=c.eye.w,k=t*30,prog=c.shot.z,u=c.shot.w,f=c.typ.w;
 bool vert=c.up.w<1.;
 int j=int(c.shot.x+.5),scene=int(c.shot.y+.5);
 U uv=a.uv,sz=vert?U(1080,1920):U(1920,1080),p=(uv-.5)*sz,px=1./sz;
 V paper=V(.943,.903,.812),ink=V(.066,.064,.059),scarlet=V(.888,.133,.076),navy=V(.046,.073,.103);
 float micro=hash(V(floor(uv*sz*1.61),1.31))-.5;
 float grit=noise(V(p*.23,2.84))-.5;
 float shad=noise(V(p*.011,.5))-.5;
 float wobble=noise(V(p*.027,1.75));
 float zgrain=hash(V(a.p.xy,floor(t*30.)))-.5;
 float irregular=noise(V(p*.078,.092))-.5;
 float fleck=.053*micro+.051*grit+.047*irregular+.041*shad+.011*zgrain;
 V color=paper;
 bool card=(j==0||j==3||j==5||j==7||j==9);
 bool pencil=j==1||j==2;
 bool cad=j==4;
 bool clay=j==6||j==8;
 bool finish=j>=10;
 bool negative=j==3||j==9;
 float angle=vert?.162:-.20;
 U pnl=rot(p,angle);
 float grid=gridlines(p,21.66,.66)*.4+gridlines(p,108.3,.83);

 if(card){
   color=j==3?navy:j==7?scarlet:j==9?ink:paper;
   if(j==0&&k<10.7)color=scarlet;
   if(j==5&&f<3.85)color=ink;
   color+=((negative?.064:-.032)*grid+.024*shad);
   float x=vert?uv.y:uv.x;
   if(j==0&&k<10.7){
     color*=1.-.11*gauss(pnl.x,.62*max(sz.x,sz.y));
     float line=lined(pnl.y+28.*sin(.002*pnl.x+t*8.),13.,1.31)*smoothstep(.05,.4,x);
     color-=line*.078;
   }
   if(j==3)color+=V(.03,.082,.113)*gridlines(rot(p,t*.33),31.,.85);
   if(j==7)color*=1.-.093*lined(pnl.x,7.,1.35);
 }else{
  U jig=U(irregular+.39*(wobble-.5),grit-.86*irregular);
  U np=uv+px*jig*(pencil?1.57:0.);
  float4 m=map.sample(ss,np,level(0));
  float z=m.a;
  float inside=z>.001?1.:0.;
  float contour=0,ao=0;
  float w=pencil?1.0:.76;
  for(int r=0;r<8;r++){
    U dr=U(cos(r*.78539816),sin(r*.78539816));
    float nn=map.sample(ss,np+px*w*dr,level(0)).a;
    contour=max(contour,mapdepth(z,nn,c.fw.w));
    float far=map.sample(s,np+px*dr*4.6,level(0)).a;
    float dd=(z-far)/c.fw.w;
    ao+=smoothstep(.0002,.0024,dd)*(1.-smoothstep(.006,.034,dd));
  }
  if(pencil){
   U pen=p+jig*.82;
   float r=length(p*.95);
   float shade=m.g;
   float hatch=lined(.545*pen.x+pen.y+2.4*wobble,4.74,.956);
   float other=lined(pen.x-.41*pen.y+1.77*wobble,5.2,.99);
   float strength=inside*(.084*shade+.60*shade*hatch+.29*other*smoothstep(.38,.82,shade)+.58*m.r+.16*m.b+.028*ao);
   strength=max(strength,contour*(.60+.19*irregular+.12*micro));
   float ghost=map.sample(s,np+px*(U(3.38,-2.63)+jig),level(0)).r;
   strength+=.16*ghost;
   float direction=vert?1.-uv.y:uv.x;
   float reveal=scene==1?smoothstep(.0,.60,u):1.;
   float pass=1.-smoothstep(reveal*1.27-.17,reveal*1.27+.06,direction+.11*shad+.018*grit);
   float draw=mix(.079,1.,pass);
   if(scene==1)draw+=.27*gauss(direction-reveal,.066)*hatch;
   float guide=.038*grid+.127*gridlines(p+U(123,43)+jig*.65,382.,.91);
   float radial=lined(r,254.,1.)*.107+lined(r+3.6*wobble,257.,.75)*.077;
   float slant=gridlines(rot(p,.425+floor(k/40.)*.087)+U(0,28),448.,.98)*.091;
   float stroke=clamp(strength*draw*(1.25+.41*grit+.4*micro)+guide+radial+slant,.0,.96);
   color=mix(paper,ink,stroke);
   color-=V(.045,.054,.069)*sq(length((uv-.5)*1.35));
   float trace=lined(p.x+jig.x+13.,457.,1.)+lined(p.y+jig.y-43.,384.,1.);
   color=mix(color,scarlet,.17*trace);
   if(scene==4){
    float fade=smoothstep(.21,.97,u);
    float region=smoothstep(1.-fade*1.24,1.015-fade*1.24,vert?uv.y:uv.x);
    V blue=navy+.064*grid+inside*(.048+.48*m.b+.12*m.g)+V(.54,.72,.79)*contour;
    color=mix(color,blue,region);
   }
  }else if(cad){
   float glow=map.sample(s,np,level(3.4)).r;
   float wire=m.r;
   float dark=pow(.97*inside,.5);
   V base=navy+.055*grid+.069*gauss(length(p),717.)-.037*dark;
   float line=saturate(inside*(wire*.99+.091*m.g)+contour*.74);
   float scan=(vert?uv.y:uv.x)-(-.23+1.52*prog);
   V hue=mix(V(.73,.873,.917),V(1.,.216,.096),gauss(scan,.116));
   color=base+hue*(line+.32*glow)+gauss(scan,.0024)*scarlet*.67;
   color+=.066*gridlines(rot(p,.58),260.,.88);
  }else{
   float noiseBg=.043*shad+.031*irregular;
   if(clay){
    color=mix(V(.32,.331,.341),V(.082,.094,.12),smoothstep(0.,1130.,length(p)));
    color+=grid*.037+noiseBg*.35;
    if(j==8)color*=V(1.05,1.,.99);
   }else if(j==11){
    color=ink+V(.107,.12,.139)*gauss(length(p-U(100.,-140.)),604.);
    color+=V(.13,.021,.002)*gauss((vert?p.y:p.x)+655.,292.);
    color+=.014*grid+.041*shad;
   }else color=navy*.65+.112*gauss(length(p),603.)+.039*shad;
   if(inside>.5){
    color=m.rgb*exp(-.076*ao);
    if(clay)color*=1.-.14*contour;
   }else{
    float cast=map.sample(s,uv+px*U(-15.,-19.),level(5.6)).a;
    color*=1.-.29*saturate(cast/c.fw.w);
   }
   color+=.042*max(V(0.),map.sample(s,np,level(4.8)).rgb-.23);
  }
 }
 // Silk-screen separations are registered on independent plates.
 float4 margin=titles.sample(s,uv,j,level(0));
 V lettering=ink,second=scarlet,labels=ink,accent=scarlet;
 if(cad||clay||finish||negative||(j==0&&k<10.7)||(j==5&&f<3.85)){labels=paper;lettering=paper;}
 if(j==7){labels=ink;accent=paper;lettering=paper;second=ink;}
 if(j==0&&k<10.7){lettering=ink;accent=ink;}
 if(scene==4&&u>.74)labels=paper;
 if(card||j==11){
   U along=vert?U(0,1):U(1,0);
   float first=0,secondM=0;
   float clock2=j==0?f-10.7:f-.68;
   if(j==11)clock2=f-.42;
   for(int i=0;i<2;i++){
     float dt=(i==0?f:clock2);
     if(dt<0)continue;
     float speed=j==11?.78:1.01;
     float zoom=1.+(j==11?.05:.14)*exp(-speed*dt)+.018*sin(dt*1.55)*exp(-.26*dt)+.026*prog;
     U pos=j==11?(vert?U(.5,.23):U(.195,.5)):U(.5);
     U textUV=(uv-pos)/zoom+pos;
     if(j==0&&k<10.7)textUV-=along*.206;
     textUV+=along*(i==0?1.:-1.)*(.035*exp(-dt*.84));
     textUV+=px*(grit+.6*irregular);
     float4 elem=titles.sample(s,textUV,j,level(0));
     float mask=i==0?elem.b:elem.a;
     if(j==3&&dt<3.51){
      float4 d=titles.sample(s,textUV+px*U(2.,3.),j,level(0));
      float4 e=titles.sample(s,textUV-px*U(3.,1.),j,level(0));
      mask=abs(mask-(i==0?d.b:d.a))+.16*mask+abs(mask-(i==0?e.b:e.a));
     }
     if(i==0)first=saturate(mask);else secondM=saturate(mask);
   }
   color=mix(color,lettering,first);
   color=mix(color,second,secondM);
 }
 float mark=margin.g;
 if(pencil)mark*=smoothstep(.12,.59,u);
 if(j==0)mark*=smoothstep(9.,16.,f);
 color=mix(color,labels,margin.r);
 color=mix(color,accent,mark);
 if(j==11)color*=1.-smoothstep(.83,.995,u);
 float textureWeight=card||pencil?1.:.49;
 color+=textureWeight*fleck+.015*zgrain;
 float chip=smoothstep(.72,.96,micro+grit*.73+irregular*.25);
 if(card)color=mix(color,paper,chip*.49);
 if(c.typ.z>.1)color=mix(accum.read(uint2(a.p.xy)).rgb,color,1./(1.+c.typ.z));
 return float4(saturate(color),1.);
}

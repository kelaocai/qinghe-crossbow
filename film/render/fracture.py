"""将装饰盾切为刚体碎块，保留全体轮廓、铆钉与面饰。"""
import numpy as np
from pathlib import Path
from collections import defaultdict
D=Path.cwd()
orig=np.fromfile(D/'target.bin','<f4').reshape(-1,3,8).astype('d')
# 外层装饰由后续三角面组成。切口补面只取基体，避免饰件在内部生成重叠的截面。
base_end=np.flatnonzero((orig[:,:,:3]==np.array([.365,0,0],'f')).all(axis=-1).any(axis=-1))[-1]+1
lo=orig[:,:,1:3].min(axis=1)
hi=orig[:,:,1:3].max(axis=1)
rand=np.random.default_rng(273)
def cross(v,w):return v[...,0]*w[...,1]-v[...,1]*w[...,0]
def ring(n,rmin,rmax,jig):
    a=2*np.pi/n*(np.arange(n)+rand.uniform(-jig,jig,n))+.152
    r=rand.uniform(rmin,rmax,n)
    return np.column_stack([np.cos(a),np.sin(a)])*r[:,None]
rings=[np.array([[.01,-.006]]),ring(12,.067,.144,.27),ring(24,.192,.312,.23),
       ring(48,.384,.543,.23),ring(48,.594,.777,.209),ring(48,.82,1.196,.18),
       ring(48,1.236,1.39,.21),ring(48,1.84,1.96,.14)]
# 七束主要裂痕外延到边缘，末端保留整段外包圈。
rings[5][[2,11,15,27,39,44]]*=1.006
outer=np.repeat(np.arange(7),[8,6,5,8,8,6,7])
wedges=[]; labels={}
def face(points,label):
    key=len(labels)
    if label not in labels:labels[label]=key
    wedges.append((np.array(points),labels[label]))
for layer,(inside,outside) in enumerate(zip(rings,rings[1:])):
    m,n=len(inside),len(outside)
    for j in range(m if m>1 else n):
        i=j if m==1 else j*(n//m)
        a,b=inside[j%m],inside[(j+1)%m]
        c,d=outside[i],outside[(i+1)%n]
        if m==1:tri=[[a,c,d]]
        elif m<n:
            e=outside[(i+2)%n]
            tri=[[a,c,d],[a,d,b],[b,d,e]]
        elif rand.random()<.5:tri=[[a,c,d],[a,d,b]]
        else:tri=[[a,c,b],[b,c,d]]
        if m==n and min(cross(v-u,w-u) for u,v,w in tri)<1e-7:
            tri=[[a,c,b],[b,c,d]] if np.array_equal(tri[0][-1],d) else [[a,c,d],[a,d,b]]
        join=rand.random()<(.17 if layer<2 else .34)
        for j2,row in enumerate(tri):
            if layer>=5:k=('ring',outer[i])
            else:k=(layer,i,j2 if not join else 0)
            face(row,k)
nring=len(set(outer));count=len(labels)
zone=np.array([int(k[0]=='ring') for k in labels])
assert count<384
# 合组的共边不做内部剖切面。
adj=defaultdict(set)
def edge(a,b):return tuple(sorted((tuple(a),tuple(b))))
for w,g in wedges:
    for a,b in zip(w,np.roll(w,-1,axis=0)):adj[edge(a,b)].add(g)
areas=[cross(w[1]-w[0],w[2]-w[0])*.5 for w,g in wedges]
assert min(areas)>1e-7,min(areas)
def clip(ts,dots):
    keep=dots>=-1.e-12
    n=keep.sum(axis=1)
    result=[ts[n==3]]
    for num in [1,2]:
        ii=np.where(n==num)[0]
        if len(ii)==0: continue
        # 在独立顶点开始，保留面绕序和各顶点的着色属性。
        k=(keep[ii] if num==1 else ~keep[ii]).argmax(axis=1)
        i,j,l=k,(k+1)%3,(k+2)%3
        v=ts[ii,i]
        def cut(col):
            r=dots[ii,i]/(dots[ii,i]-dots[ii,col])
            return v+(ts[ii,col]-v)*r[:,None]
        p,q=cut(j),cut(l)
        if num==1:result.append(np.stack([v,p,q],axis=1))
        else:
            result.append(np.stack([p,ts[ii,j],ts[ii,l]],axis=1))
            result.append(np.stack([p,ts[ii,l],q],axis=1))
    return np.concatenate(result)
def surface_area(t):
    return .5*np.linalg.norm(np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]),axis=1)
def sidewalls(t,A,B,g):
    v=B-A
    ndist=cross(v,t[:,:,1:3]-A)
    side=(np.abs(ndist)<2.e-10)&(t[:,:,7]<.5)
    i,j=np.where(side&np.roll(side,-1,axis=1))
    q=t[i,j,:3];r=t[i,(j+1)%3,:3]
    n=np.array([0,v[1],-v[0]])/np.linalg.norm(v)
    # 从可见表面至厚度中线，截面包含薄铜皮、木芯，后缘也由同一中线收合。
    for a,b,m in [(0,.071,7),(.071,.102,8),(.102,1.,1)]:
        pts=np.stack([r,q,q,r,q,r],axis=1)
        pts[:,:,0]+=(.182-pts[:,:,0])*np.array([a,a,b,a,b,b])
        pts=pts.reshape(-1,3,3)
        out=np.empty((*pts.shape[:2],8))
        out[:,:,:3]=pts
        out[:,:,3]=m; out[:,:,4:7]=n;out[:,:,7]=g+21
        mask=surface_area(out)>2.e-11
        if mask.any():yield out[mask]
# 暂用第八列标记是否为基体几何。
orig[:base_end,:,7]=0
orig[base_end:,:,7]=1
walls=[];art=[]
for w,g in wedges:
    mask=(hi>=w.min(axis=0)).all(axis=1)&(lo<=w.max(axis=0)).all(axis=1)
    t=orig[mask]
    edges=list(zip(w,np.roll(w,-1,axis=0)))
    for a,b in edges:
        t=clip(t,cross(b-a,t[:,:,1:3]-a))
    t=t[surface_area(t)>2.e-11]
    for a,b in edges:
        if len(adj[edge(a,b)])>1:walls.extend(sidewalls(t,a,b,g))
    t[:,:,4:7]/=np.linalg.norm(t[:,:,4:7],axis=-1,keepdims=True)
    t[:,:,7]=g+21
    art.append(t)
art=np.concatenate(art)
assert abs(surface_area(art).sum()/surface_area(orig).sum()-1)<1e-7
wall=np.concatenate(walls)
all_faces=np.concatenate([art,wall]).astype('<f4')
all_faces=all_faces[surface_area(all_faces)>2.e-10]
piv=np.empty((count,4),dtype='<f4')
for g in range(count):
    t=art[art[:,0,7]==g+21]
    back=t[(t[:,:,0]>.36499).all(axis=1)]
    weights=surface_area(back)
    piv[g,:]=[.182,*np.average(back[:,:,1:3].mean(axis=1),axis=0,weights=weights),zone[g]]
assert np.isfinite(all_faces).all() and np.isfinite(piv).all()
assert np.allclose(np.linalg.norm(all_faces[:,:,4:7],axis=-1),1,atol=1e-5)
assert np.array_equal(np.unique(all_faces[:,:,7]),np.arange(count)+21)
print(f'{len(all_faces)} tris; {count} groups = {count-nring} inner + {nring} outer, {len(art)} skin + {len(wall)} section triangles')
print('Outer pivot points:',piv[-nring:])
print('hole radius',np.linalg.norm(rings[5],axis=1).min(),np.linalg.norm(rings[5],axis=1).max())
all_faces.tofile(D/'shards.bin');piv.tofile(D/'pivot.bin')

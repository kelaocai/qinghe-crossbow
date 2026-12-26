"""渲染用静帧三角面和逐角法线。源工程保持只读。"""
from pathlib import Path
import bpy, math, json, re
import numpy as np
ROOT=Path.cwd()
scene=bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def vec(v): return [round(float(x),7) for x in v]
def attr(seq,field,n=3,dtype=np.float32):
    a=np.empty(n*len(seq),dtype=dtype)
    seq.foreach_get(field,a)
    return a.reshape(-1,n) if n>1 else a
def index(name):
    m=re.match(r'^(\d+)\s+',name)
    return int(m.group(1)) if m else None
def root(o):
    while o.parent:o=o.parent
    return o
def group(o):
    name=root(o).name
    if name.startswith('A  扳片'):return 14
    if name.startswith('B  花盘'):return 15
    if index(name) is not None: return index(name)
    if any(index(c.name)==13 for c in o.users_collection):return 13
    return None
info={'format':'triangle list, no header. packed float32 LE x y z material nx ny nz group','frame':1,'groups':{},'materials':{},'wing_ears':[]}
mats=info['materials']; groups=info['groups']
for ob in scene.objects:
    if ob.type=='EMPTY' and group(ob) in [14,15]:
        groups[group(ob)]={'name':ob.name, 'pivot':vec(ob.matrix_world.translation),'rotationXYZ':vec(ob.matrix_world.to_euler())}
    if ob.type=='EMPTY' and group(ob) in [5]:
        groups[5]={'name':ob.name,'pivot':[-1.188,0,.725],'rotationXYZ':[0,0,0]}
    if ob.name.startswith('翼梢 · 铁耳'): info['wing_ears'].append(vec(ob.matrix_world.translation))
def matidx(m):
    i=index(m.name)
    if not i:raise ValueError(m.name)
    if i in mats:
        assert mats[i]['name']==m.name
        return i
    item={'name':m.name,'linear_base':vec(m.diffuse_color[:3]),'metallic':round(m.metallic,5),'roughness':round(m.roughness,5)}
    if m.node_tree is not None:
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        src=shader.inputs['Base Color'].links[0].from_node
        if src.type=='VALTORGB':
            colors=[vec(e.color[:3]) for e in src.color_ramp.elements]
            item['linear_ramp']=colors
            item['palette']=[''.join('%02x'%round(p**(1/2.2)*255) for p in q) for q in colors]
        scales=[n for n in m.node_tree.nodes if n.type=='VECT_MATH' and n.operation=='MULTIPLY']
        if scales:item['noise_scale']=vec(scales[0].inputs[1].default_value)
    mats[i]=item
    return i
def object_tris(o,g):
    ev=o.evaluated_get(dg)
    m=ev.to_mesh()
    try:
        m.calc_loop_triangles()
        p=attr(m.vertices,'co')
        v=attr(m.loop_triangles,'vertices',3,np.int32)
        l=attr(m.loop_triangles,'loops',3,np.int32)
        slot=attr(m.loop_triangles,'material_index',1,np.int32)
        indices=np.asarray([matidx(s.material) for s in ev.material_slots],dtype=np.int32)
        a=np.array(ev.matrix_world)
        rot=a[:3,:3]
        w=p@rot.T+a[:3,3]
        normals=attr(m.corner_normals,'vector')@np.linalg.inv(rot)
        signs=np.linalg.det(rot)
        if signs<0: v,l=v[:,::-1],l[:,::-1]
        tri=w[v]; cn=normals[l]
        cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        areas=np.linalg.norm(cross,axis=1)
        bad=np.linalg.norm(cn,axis=2)<1e-10
        if bad.any():cn[bad]=np.broadcast_to(cross[:,None,:],cn.shape)[bad]
        cn/=np.maximum(np.linalg.norm(cn,axis=2,keepdims=True),1.e-30)
        data=np.empty((len(v),3,8),dtype='<f4')
        data[:,:,:3]=tri; data[:,:,3]=indices[slot,None]; data[:,:,4:7]=cn; data[:,:,7]=g
        good=areas>1.e-13
        if not good.all():data=data[good]
        assert np.isfinite(data).all() and np.allclose(np.linalg.norm(data[:,:,4:7],axis=2),1,atol=1.e-5),o.name
        return data
    finally:
        ev.to_mesh_clear()
obs=[]
for o in scene.objects:
    if o.type not in ['MESH','CURVE'] or o.hide_render:continue
    if o.name=='影棚台面':continue
    g=group(o)
    if g==11:continue
    if g is None:raise ValueError('未知分组 '+o.name)
    obs.append((g,o))
count=0
with (ROOT/'mesh.bin').open('wb') as f:
    for g,o in sorted(obs,key=lambda e:(e[0],e[1].name)):
        tris=object_tris(o,g)
        if not len(tris):continue
        item=groups.setdefault(g,{'name':root(o).name if g!=13 else '13  视觉联动 · 固定件'})
        item.setdefault('first_vertex',count*3)
        item['triangles']=item.get('triangles',0)+len(tris)
        item['objects']=item.get('objects',0)+1
        item['min']=vec(np.minimum(item.get('min',[np.inf]*3),tris[:,:,:3].min(axis=(0,1))))
        item['max']=vec(np.maximum(item.get('max',[-np.inf]*3),tris[:,:,:3].max(axis=(0,1))))
        count+=len(tris)
        tris.tofile(f)
info['triangles']=count
info['bytes']=count*3*8*4
assert (ROOT/'mesh.bin').stat().st_size==info['bytes']
for g in sorted(groups):print(g,groups[g])
print(info['wing_ears'], count,info['bytes'])
info['groups']=dict(sorted(groups.items()));info['materials']=dict(sorted(mats.items()))
(ROOT/'mesh.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')

import bpy,sys,json,numpy as np
from pathlib import Path
p=Path(sys.argv[-2]);name=sys.argv[-1];ref=p/'reference/quaternius'
bpy.ops.wm.open_mainfile(filepath=str(ref/(name+'-outfit.blend')))
a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
outfit=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups),key=lambda o:len(o.data.vertices))
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(ref/('Superhero_Male_FullBody.gltf' if name=='male' else 'Superhero_Female_FullBody.gltf')))
new=[o for o in bpy.data.objects if o not in before]
rig=next(o for o in new if o.type=='ARMATURE')
orig=max((o for o in new if o.type=='MESH' and o.vertex_groups),key=lambda o:len(o.data.vertices))
# identical bone rest matrices checked before using original skin on outfit rig
err=max(max(abs(x-y) for r,s in zip(b.matrix_local,rig.data.bones[b.name].matrix_local) for x,y in zip(r,s)) for b in a.data.bones)
assert err<1e-5,err
mw=orig.matrix_world.copy();orig.parent=a;orig.matrix_world=mw
for m in orig.modifiers:
 if m.type=='ARMATURE':m.object=a
for tr in a.animation_data.nla_tracks:tr.mute=True
def coords(mesh):
 v=np.empty(len(mesh.vertices)*3,dtype=np.float32);mesh.vertices.foreach_get('co',v);return v.reshape(-1,3).astype(float)
def metric(o):
 rest=coords(o.data);v=coords(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data);e=np.array([list(x.vertices) for x in o.data.edges]);l=np.linalg.norm(rest[e[:,0]]-rest[e[:,1]],axis=1);m=(rest[e[:,0]]+rest[e[:,1]])/2
 r=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)/np.maximum(l,1e-12)
 return {k:float(np.quantile(r[mask&(l>.004)],.99)) for k,mask in {'hip':(m[:,2]>.76)&(m[:,2]<1.08)&(abs(m[:,0])<.30),'shoulder':(m[:,2]>1.28)&(m[:,2]<1.56)&(abs(m[:,0])>.12)&(abs(m[:,0])<.35)}.items()}
out={}
for k,t in [('stance',8),('highGuard',6),('side',24),('spin',29)]:
 a.animation_data.action=bpy.data.actions[k];a.animation_data.action_slot=a.animation_data.action.slots[0];bpy.context.scene.frame_set(t);bpy.context.view_layer.update();out[k]={'sourceBody':metric(orig),'outfit':metric(outfit)}
print('COMPARE'+json.dumps({'restMatrixError':err,'poses':out}))

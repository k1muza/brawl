import bpy,json,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
out={}
for name in ['male.glb','female.glb','mechanic.fbx']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path=root/'reference'/'characters'/name
 if name.endswith('.glb'):bpy.ops.import_scene.gltf(filepath=str(path))
 else:bpy.ops.import_scene.fbx(filepath=str(path))
 rigs=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
 a=rigs[0]
 out[name]={'rig':a.name,'matrix':[list(r) for r in a.matrix_world],'bones':{b.name:{'head':list(a.matrix_world@b.head_local),'tail':list(a.matrix_world@b.tail_local),'parent':b.parent.name if b.parent else None} for b in a.data.bones},'meshes':[{'name':o.name,'verts':len(o.data.vertices),'faces':len(o.data.polygons),'materials':[m.name for m in o.data.materials],'skin':sum(m.type=='ARMATURE' for m in o.modifiers)} for o in meshes]}
(root/'reference'/'characters'/'rig-inventory.json').write_text(json.dumps(out,indent=2))

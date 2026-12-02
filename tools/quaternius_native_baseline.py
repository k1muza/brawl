"""Native animation baseline: untouched Quaternius body and weight data.
Transfers local rotational deltas from Quaternius's own mannequin animation rig,
preserving superhero proportions. No ACCAD clips or procedural fists.
"""
import bpy,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];REF=ROOT/'reference/quaternius';DEST=ROOT/'lab/characters'
CLIPS=['Idle_Loop','Punch_Jab','Punch_Cross','Crouch_Idle_Loop','Walk_Loop','Hit_Chest','Hit_Head','Death01']
def fingerprint(o):
 return hashlib.sha256(repr(([(tuple(v.co),[(g.group,g.weight) for g in v.groups]) for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])).encode()).hexdigest()
def main(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(REF/'UAL1_Standard.glb'))
 src=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 old=set(bpy.data.objects);actions={k:bpy.data.actions[k] for k in CLIPS}
 for t in src.animation_data.nla_tracks:t.mute=True
 fps=bpy.context.scene.render.fps/bpy.context.scene.render.fps_base
 bpy.ops.import_scene.gltf(filepath=str(REF/('Superhero_Male_FullBody.gltf' if name=='male' else 'Superhero_Female_FullBody.gltf')))
 a=next(o for o in bpy.context.scene.objects if o not in old and o.type=='ARMATURE')
 meshes=[o for o in bpy.context.scene.objects if o not in old and o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
 body=max(meshes,key=lambda o:len(o.data.vertices));initial=fingerprint(body)
 a.animation_data_clear();a.animation_data_create()
 for b in a.pose.bones:b.rotation_mode='QUATERNION';b.matrix_basis.identity()
 rest={b.name:b.matrix_local.to_quaternion() for b in a.data.bones}
 sr={b.name:b.matrix_local.to_quaternion() for b in src.data.bones}
 ratio=(a.data.bones['thigh_l'].head_local-a.data.bones['foot_l'].head_local).length/(src.data.bones['thigh_l'].head_local-src.data.bones['foot_l'].head_local).length
 clips=[]
 for k,act in actions.items():
  src.animation_data.action=act;src.animation_data.action_slot=act.slots[0];start,end=act.frame_range
  n=round((end-start)/fps*60)
  samples=[]
  for i in range(n+1):
   t=start+(end-start)*i/max(1,n);bpy.context.scene.frame_set(int(t),subframe=t-int(t))
   data={}
   for b in src.pose.bones:
    q=b.matrix_basis.to_quaternion();v=b.matrix_basis.to_translation()
    data[b.name]=(q,v)
   samples.append(data)
  a.animation_data.action=None
  dest=bpy.data.actions.new('Native_'+k);a.animation_data.action=dest
  for i,row in enumerate(samples):
   for b in a.pose.bones:
    q,v=row[b.name];c=rest[b.name].inverted()@sr[b.name]
    b.rotation_quaternion=(c@q@c.inverted()).normalized()
    b.location=c@v*ratio if b.name in ('root','pelvis') else Vector((0,0,0))
    b.keyframe_insert(data_path='rotation_quaternion',frame=i,group=b.name)
    if b.name in ('root','pelvis'):b.keyframe_insert(data_path='location',frame=i,group=b.name)
  a.animation_data.action=None;t=a.animation_data.nla_tracks.new();t.name=k;t.strips.new(k,0,dest);t.mute=True
  clips.append({'id':k,'ticks':n,'duration':n/60})
 for o in old:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 for o in list(bpy.context.scene.objects):
  if o.type=='MESH' and o not in meshes:bpy.data.objects.remove(o,do_unlink=True)
 for b in a.pose.bones:b.matrix_basis.identity()
 assert fingerprint(body)==initial
 bpy.context.scene.render.fps=60;bpy.context.scene.render.fps_base=1;bpy.context.scene.frame_start=0
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(REF/(name+'-native-original.blend')))
 for t in a.animation_data.nla_tracks:t.mute=False
 bpy.ops.export_scene.gltf(filepath=str(DEST/('native-'+name+'.glb')),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=True)
 (REF/(name+'-native-baseline.json')).write_text(json.dumps({'fingerprint':initial,'bodyVertices':len(body.data.vertices),'bodyFaces':len(body.data.polygons),'clips':clips,'ratio':ratio},indent=2))
if __name__=='__main__':main(sys.argv[-1])

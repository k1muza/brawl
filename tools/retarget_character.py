"""Experimental joint-direction retarget for the matched Grab3D candidate pair.
Run in Blender background. Uses captured pose directions, no IK or twist solve.
This is a feasibility prototype; target foot lock and mesh deformation remain gates.
"""
import bpy, json, math, sys
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'lab'/'data'
DEST=ROOT/'lab'/'characters'
DEST.mkdir(exist_ok=True)
CLIPS=['stance','jab','cross','front','roundhouse','highGuard','lowGuard','crouch','recoverStance']
def load(k):return json.loads((DATA/(k+'-arcade.json')).read_text())
def basis(x,y):
 x=x.normalized();y=(y-x*y.dot(x)).normalized();z=x.cross(y).normalized()
 return Matrix((x,y,z)).transposed()
def convert(v):return Vector((-v[2],-v[0],v[1]))
MAP={'Hips':'Hips','Spine02':'ToSpine','Spine01':'Spine','Spine':'Spine1','neck':'Neck','Head':'Head'}
for side in ['Left','Right']:
 for n in ['Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase']:MAP[side+n]=side+n
CHILD={'Spine02':'Spine01','Spine01':'Spine','neck':'Head','Head':'head_end'}
for side in ['Left','Right']:
 for a,b in [('Shoulder','Arm'),('Arm','ForeArm'),('ForeArm','Hand'),('UpLeg','Leg'),('Leg','Foot'),('Foot','ToeBase')]:CHILD[side+a]=side+b

def setup(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(ROOT/'reference'/'characters'/(name+'.glb')))
 a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers)]
 for o in list(bpy.context.scene.objects):
  if o.type=='MESH' and o not in meshes:bpy.data.objects.remove(o,do_unlink=True)
 a.animation_data_clear()
 for act in list(bpy.data.actions):bpy.data.actions.remove(act)
 # Importer can assign oversized display bone lengths. Only head positions are
 # used; the rest matrices and original skin bind remain unchanged.
 for b in a.pose.bones:b.rotation_mode='QUATERNION';b.matrix_basis.identity()
 bpy.context.view_layer.update()
 inv=a.matrix_world.inverted();world=a.matrix_world
 rest={b.name:world@b.head_local for b in a.data.bones}
 rq={b.name:(world@b.matrix_local).to_quaternion() for b in a.data.bones}
 st=load('stance');ix={n:i for i,n in enumerate(st['names'])}
 def src(f,n):return convert(f[ix[n]])
 ref=st['frames'][0]
 leg=lambda r:sum((r[x]-r[y]).length for x,y in [('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot')])
 ratio=leg(rest)/leg({n:src(ref,n) for n in ix})
 hip_basis=basis(rest['LeftUpLeg']-rest['RightUpLeg'],rest['Spine02']-rest['Hips'])
 chest_basis=basis(rest['LeftArm']-rest['RightArm'],rest['neck']-rest['Spine01'])
 # Build exact pose rotations in world, convert to each bone's local delta.
 def pose(f,origin,offset):
  S={n:src(f,n) for n in ix}
  hrot=(basis(S['LeftUpLeg']-S['RightUpLeg'],S['ToSpine']-S['Hips'])@hip_basis.transposed()).to_quaternion()
  crot=(basis(S['LeftArm']-S['RightArm'],S['Neck']-S['Spine'])@chest_basis.transposed()).to_quaternion()
  delta={}
  for b in a.pose.bones:
   n=b.name;parent=b.parent.name if b.parent else None
   pd=delta.get(parent,Quaternion())
   if n=='Hips':q=hrot
   elif n=='Spine':q=crot
   elif n in CHILD:
    c=CHILD[n];sn=MAP.get(n);sc=MAP.get(c,'Head_end' if c=='head_end' else None)
    if sn in S and sc in S:
     v=pd@(rest[c]-rest[n]);w=S[sc]-S[sn]
     q=v.rotation_difference(w)@pd if v.length>1e-6 and w.length>1e-6 else pd
    else:q=pd
   else:q=pd
   delta[n]=q
   desired=q@rq[n]
   parent_desired=delta[parent]@rq[parent] if parent else Quaternion()
   rest_local=rq[parent].inverted()@rq[n] if parent else rq[n]
   local=rest_local.inverted()@parent_desired.inverted()@desired
   b.rotation_quaternion=local.normalized()
   b.location=(0,0,0)
  h=a.pose.bones['Hips']
  root=Vector((S['Hips'].x-origin.x,S['Hips'].y-origin.y,S['Hips'].z))*ratio
  root.z+=offset
  # matrix_basis translation is in the rest-bone local basis.
  h.location=h.bone.matrix_local.to_3x3().inverted()@(inv@root-h.bone.head_local)
 # Compute a single character grounding offset from reference stance. Do not
 # apply per-frame vertical corrections (which would hide foot skating).
 pose(ref,src(ref,'Hips'),0);bpy.context.view_layer.update()
 toe=min((world@a.pose.bones[n].head).z for n in ['LeftToeBase','RightToeBase'])
 rest_toe=min(rest[n].z for n in ['LeftToeBase','RightToeBase'])
 offset=rest_toe-toe
 results=[]
 for k in CLIPS:
  d=load(k);f=d['frames'];origin=src(f[0],'Hips')
  act=bpy.data.actions.new(k);a.animation_data_create();a.animation_data.action=act
  toes=[]
  for i,row in enumerate(f):
   pose(row,origin,offset)
   for b in a.pose.bones:
    b.keyframe_insert(data_path='rotation_quaternion',frame=i,group=b.name)
   a.pose.bones['Hips'].keyframe_insert(data_path='location',frame=i,group='Hips')
   if i in [0,len(f)//2,len(f)-1,d.get('contactTick',0)]:
    bpy.context.view_layer.update();toes.append(min((world@a.pose.bones[n].head).z for n in ['LeftToeBase','RightToeBase']))
  a.animation_data.action=None
  track=a.animation_data.nla_tracks.new();track.name=k;strip=track.strips.new(k,0,act);strip.name=k;track.mute=True
  results.append({'clip':k,'frames':len(f),'sampleMinToe':min(toes)})
 # Set review default pose, keep NLA actions independently selectable.
 a.animation_data.action=None;pose(ref,src(ref,'Hips'),offset);bpy.context.view_layer.update()
 bpy.context.scene.render.fps=60
 bpy.context.scene.frame_start=0
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'reference'/'characters'/(name+'-retarget.blend')))
 for track in a.animation_data.nla_tracks:track.mute=False
 bpy.ops.export_scene.gltf(filepath=str(DEST/(name+'.glb')),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=True)
 return {'name':name,'ratio':ratio,'groundOffset':offset,'clips':results,'meshFaces':sum(len(o.data.polygons) for o in meshes)}
if __name__=='__main__':
 name=sys.argv[-1]
 result=setup(name)
 (ROOT/'reference'/'characters'/(name+'-retarget.json')).write_text(json.dumps(result,indent=2))

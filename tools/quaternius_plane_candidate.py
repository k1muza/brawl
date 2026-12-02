"""Experimental anatomical-plane ACCAD retarget on untouched Quaternius bodies.
Calibrate upper/lower limb twist and hand poses from native Quaternius actions.
No geometry/weight changes, no foot IK; retain fixed grounding for comparison.
"""
import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from quaternius_native_baseline import fingerprint
from quaternius_outfit import MAP,CHILD,basis,convert,load
REF=ROOT/'reference/quaternius';DEST=ROOT/'lab/characters'
CLIPS=['stance','jab','highGuard','front','roundhouse']
def pose_ref(a,act,t):
 a.animation_data.action=act;a.animation_data.action_slot=act.slots[0]
 bpy.context.scene.frame_set(int(t),subframe=t-int(t));bpy.context.view_layer.update()
 return {b.name:(b.head.copy(),b.matrix.to_quaternion(),b.matrix_basis.to_quaternion()) for b in a.pose.bones}
def frame_basis(direction,normal):
 x=direction.normalized();y=(normal-x*normal.dot(x)).normalized();return Matrix((x,y,x.cross(y).normalized())).transposed()
def main(name):
 bpy.ops.wm.open_mainfile(filepath=str(REF/(name+'-native-clothed.blend')))
 a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups and not o.name.startswith('Garment')),key=lambda o:len(o.data.vertices))
 orig=fingerprint(body);assert orig==json.loads((REF/(name+'-native-baseline.json')).read_text())['fingerprint']
 for t in a.animation_data.nla_tracks:t.mute=True
 rest={b.name:b.head_local.copy() for b in a.data.bones};rq={b.name:b.matrix_local.to_quaternion() for b in a.data.bones}
 ref=load('stance');idx={n:i for i,n in enumerate(ref['names'])};S0={n:convert(ref['frames'][0][i]) for n,i in idx.items()}
 ratio=((rest['thigh_l']-rest['calf_l']).length+(rest['calf_l']-rest['foot_l']).length)/((S0['LeftUpLeg']-S0['LeftLeg']).length+(S0['LeftLeg']-S0['LeftFoot']).length)
 hip_basis=basis(rest['thigh_l']-rest['thigh_r'],rest['spine_01']-rest['pelvis'])
 chest_basis=basis(rest['upperarm_l']-rest['upperarm_r'],rest['neck_01']-rest['spine_02'])
 refs={};hand_ref={}
 for side in ('l','r'):
  for group,chain,actname in [('leg',('thigh','calf','foot'),'Native_Crouch_Idle_Loop'),('arm',('upperarm','lowerarm','hand'),'Native_Punch_Jab')]:
   names=[n+'_'+side for n in chain];act=bpy.data.actions[actname]
   best=(-1,None)
   for t in range(0,int(act.frame_range[1])+1,3):
    r=pose_ref(a,act,t);u=r[names[1]][0]-r[names[0]][0];v=r[names[2]][0]-r[names[1]][0]
    score=u.normalized().cross(v.normalized()).length
    if score>best[0]:best=(score,r)
   r=best[1];u=r[names[1]][0]-r[names[0]][0];v=r[names[2]][0]-r[names[1]][0];normal=u.cross(v).normalized()
   refs[(side,group)]=(names,r,frame_basis(u,normal),frame_basis(v,normal))
   if group=='arm':hand_ref[side]=r
 for tr in list(a.animation_data.nla_tracks):a.animation_data.nla_tracks.remove(tr)
 a.animation_data.action=None
 for b in a.pose.bones:b.rotation_mode='QUATERNION';b.matrix_basis.identity()
 def pose(row,origin,offset,prev):
  S={n:convert(row[i]) for n,i in idx.items()}
  hrot=(basis(S['LeftUpLeg']-S['RightUpLeg'],S['ToSpine']-S['Hips'])@hip_basis.transposed()).to_quaternion()
  crot=(basis(S['LeftArm']-S['RightArm'],S['Neck']-S['Spine'])@chest_basis.transposed()).to_quaternion()
  overrides={}
  for (side,group),(names,r,A,B) in refs.items():
   src=[MAP[n] for n in names];u=S[src[1]]-S[src[0]];v=S[src[2]]-S[src[1]]
   norm=u.normalized().cross(v.normalized());key=(side,group)
   if norm.length<.12 and key in prev:
    norm=prev[key]-u.normalized()*prev[key].dot(u.normalized())
   if norm.length<1e-5:norm=Vector((1,0,0))
   norm.normalize()
   # Keep plane orientation continuous near full extension; avoid 180-degree flips.
   if key in prev and norm.dot(prev[key])<0 and u.normalized().cross(v.normalized()).length<.30:norm=-norm
   prev[key]=norm.copy()
   q1=(frame_basis(u,norm)@A.transposed()).to_quaternion()@r[names[0]][1]
   q2=(frame_basis(v,norm)@B.transposed()).to_quaternion()@r[names[1]][1]
   overrides[names[0]]=q1;overrides[names[1]]=q2
   if group=='arm':overrides[names[2]]=q2@r[names[1]][1].inverted()@r[names[2]][1]
  desired={}
  for b in a.pose.bones:
   n=b.name;parent=b.parent.name if b.parent else None
   pd=desired[parent]@rq[parent].inverted() if parent else Quaternion()
   if n in overrides:q=overrides[n]
   elif n=='pelvis':q=hrot@rq[n]
   elif n=='spine_03':q=crot@rq[n]
   elif n=='Head':
    w=(S['Head_end']-S['Head']).normalized();up=Vector((0,0,1));forward=crot@Vector((0,-1,0));forward.z=0
    yaw=Vector((0,-1,0)).rotation_difference(forward.normalized()) if forward.length>1e-6 else Quaternion()
    tilt=up.rotation_difference(w);q=Quaternion(tilt.axis,min(tilt.angle,math.radians(12)))@yaw@rq[n]
   elif n in CHILD:
    c=CHILD[n];sn=MAP[n];sc=MAP[c];v=pd@(rest[c]-rest[n]);w=S[sc]-S[sn]
    if n.startswith('foot_'):
     # Toe direction plus up vector for grounded feet, preserving foot pitch.
     v0=rest[c]-rest[n];up=Vector((0,0,1))
     normal0=v0.cross(up);normal=w.cross(up)
     if normal.length>.001 and normal0.length>.001:
      q=(frame_basis(w,normal)@frame_basis(v0,normal0).transposed()).to_quaternion()@rq[n]
     else:q=(v.rotation_difference(w)@pd)@rq[n]
    else:q=(v.rotation_difference(w)@pd)@rq[n] if v.length>1e-6 and w.length>1e-6 else pd@rq[n]
   else:q=pd@rq[n]
   rp=rq[parent].inverted()@rq[n] if parent else rq[n]
   local=rp.inverted()@desired[parent].inverted()@q if parent else rp.inverted()@q
   if n.split('_')[0] in ('index','middle','ring','pinky','thumb'):
    local=hand_ref[n[-1]][n][2];q=(desired[parent]@rp@local) if parent else rp@local
   b.rotation_quaternion=local.normalized();b.location=(0,0,0);desired[n]=q.normalized()
  h=a.pose.bones['pelvis'];root=Vector((S['Hips'].x-origin.x,S['Hips'].y-origin.y,S['Hips'].z))*ratio;root.z+=offset
  h.location=h.bone.matrix_local.to_3x3().inverted()@(root-h.bone.head_local)
 pose(ref['frames'][0],S0['Hips'],0,{});bpy.context.view_layer.update()
 # Calibrate one constant from actual body sole in reference stance, not bone heads.
 dg=bpy.context.evaluated_depsgraph_get();ev=body.evaluated_get(dg)
 minz=min((ev.matrix_world@v.co).z for v in ev.data.vertices);offset=-minz
 for k in CLIPS:
  d=load(k);f=d['frames'];origin=convert(f[0][idx['Hips']]);act=bpy.data.actions.new('Plane_'+k);a.animation_data.action=act;prev={}
  for t,row in enumerate(f):
   pose(row,origin,offset,prev)
   for b in a.pose.bones:
    b.keyframe_insert(data_path='rotation_quaternion',frame=t,group=b.name)
   a.pose.bones['pelvis'].keyframe_insert(data_path='location',frame=t,group='pelvis')
  a.animation_data.action=None;track=a.animation_data.nla_tracks.new();track.name=k;track.strips.new(k,0,act);track.mute=True
 assert fingerprint(body)==orig
 bpy.context.scene.render.fps=60;bpy.context.scene.frame_start=0
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(REF/(name+'-plane-candidate.blend')))
 for tr in a.animation_data.nla_tracks:tr.mute=False
 bpy.ops.export_scene.gltf(filepath=str(DEST/('plane-'+name+'.glb')),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=True)
 (REF/(name+'-plane-report.json')).write_text(json.dumps({'bodyFingerprint':orig,'offset':offset,'clips':CLIPS},indent=2))
if __name__=='__main__':main(sys.argv[-1])

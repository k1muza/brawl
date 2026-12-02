"""Quaternius UBC outfit and retarget prototype. Run in isolated Blender process.
Fitted garments are created by cutting and reshaping the original weighted
surface. This is not a separate cloth-simulation garment system.
"""
import bpy, bmesh, json, math, sys
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'reference/quaternius'
DATA=ROOT/'lab/data'
DEST=ROOT/'lab/characters'
DEST.mkdir(exist_ok=True)
CLIPS=['stance','jab','cross','hook','uppercut','front','roundhouse','bodyRoundhouse','side','spin','advance','retreat','dash','backdash','highGuard','lowGuard','duck','evade','crouch','recoverStance','victory']
def load(k):return json.loads((DATA/(k+'-arcade.json')).read_text())
def basis(x,y):
 x=x.normalized();y=(y-x*y.dot(x)).normalized()
 return Matrix((x,y,x.cross(y).normalized())).transposed()
def convert(v):return Vector((-v[2],-v[0],v[1]))
def material(name,color,rough=.76,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def outfit(body,name):
 male=name=='male';body.name='Atlas | fitted fight kit' if male else 'Nova | fitted fight kit'
 # Deliberately distinct palettes; preserve skin/face original baked maps.
 palette=[('Fabric | main',(0.035,.065,.105) if male else (.055,.12,.145)),('Fabric | accent',(.58,.075,.035) if male else (.035,.36,.32)),('Fabric | trousers',(.105,.12,.15) if male else (.095,.12,.145)),('Fabric | cuff & belt',(.025,.032,.044)),('Fabric | trim',(.83,.57,.19) if male else (.85,.72,.38)),('Leather | gloves',(.07,.085,.10)),('Leather | boots',(.035,.044,.055)),('Rubber | sole',(.018,.022,.025))]
 for n,c in palette:body.data.materials.append(material(n,c))
 waist=1.055 if male else 1.04; belt=waist-.065;neck=1.525 if male else 1.49;collar=neck-.035;sleeve=.40 if male else .32;cuff=sleeve-.025
 wrist0=.59 if male else .52;wrist1=.76 if male else .69
 boot=.195;bootrim=.22;neckcap=neck+.065;collarwidth=.098;accentstart=.255 if male else .205
 bm=bmesh.new();bm.from_mesh(body.data)
 # Plane cuts allow clean silhouette boundaries and preserve UV/skin weights
 # through BMesh interpolation; face regions are reassigned below.
 for axis,val in [(2,z) for z in [.028,boot,bootrim,belt,waist-.012,waist,collar,neck,neckcap]]+[(0,x*s) for s in [-1,1] for x in [collarwidth,accentstart,cuff,sleeve,wrist0,wrist0+.023,wrist1]]:
  co=Vector((0,0,0));co[axis]=val;normal=Vector((0,0,0));normal[axis]=1
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=co,plane_no=normal)
 bm.normal_update()
 def region(co):
  x,y,z=co;ax=abs(x)
  if z<.028:return 8
  if z<boot:return 7
  if z<bootrim:return 4
  if z<belt:
   return 3
  if z<waist:return 4 if z<waist-.012 else 5
  if ax>=wrist0 and ax<wrist1 and z>1.18:
   return 5 if ax<wrist0+.023 else 6
  if z>neckcap or (ax<collarwidth and z>neck) or ax>sleeve:return 0
  if ax<collarwidth and z>collar:return 5
  if ax>cuff:return 4
  if ax>accentstart:return 2
  return 1
 for f in bm.faces:f.material_index=region(f.calc_center_median())
 # Reshape trousers slightly away from body to read as fabric rather than skin.
 # Shared boundary vertices are not separated: no underlying duplicate mesh.
 for v in bm.verts:
  x,y,z=v.co;ax=abs(x);mats={f.material_index for f in v.link_faces}
  if mats and mats<=set(range(1,9)):
   if bootrim<z<belt:
    amt=.016*min(1,max(0,(z-bootrim)/.075),max(0,(belt-z)/.08))
    center=.114 if x>=0 else -.114
    rad=Vector((x-center,y-.035,0))
    if rad.length>1e-6:
     # Limit widening at inner thighs, avoid crossing centre line.
     shift=rad.normalized()*amt
     if abs(x+shift.x)>.012:v.co+=shift
   elif belt<z<waist:v.co+=Vector((v.normal.x,v.normal.y,0))*.006
   elif waist<z<collar and ax<sleeve:v.co+=v.normal*.003
   elif wrist0<ax<wrist1 and z>1.18:v.co+=v.normal*.005
   elif z<bootrim:v.co+=Vector((v.normal.x,v.normal.y,0))*.006
 bm.to_mesh(body.data);bm.free();body.data.update()
 return {'vertices':len(body.data.vertices),'faces':len(body.data.polygons),'materials':len(body.data.materials)}
def add_hair(rig,name):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(REF/('Hair_Buzzed.gltf' if name=='male' else 'Hair_Buns.gltf')))
 new=[o for o in bpy.data.objects if o not in before];hair=[o for o in new if o.type=='MESH' and 'Hair_' in o.name][0]
 mw=hair.matrix_world.copy();hair.parent=rig;hair.matrix_world=mw
 for m in hair.modifiers:
  if m.type=='ARMATURE':m.object=rig
 for o in new:
  if o!=hair:bpy.data.objects.remove(o,do_unlink=True)
 return hair
MAP={'pelvis':'Hips','spine_01':'ToSpine','spine_02':'Spine','spine_03':'Spine1','neck_01':'Neck','Head':'Head'}
CHILD={'spine_01':'spine_02','spine_02':'spine_03','neck_01':'Head'}
for side,s in [('Left','l'),('Right','r')]:
 for tgt,src in [('clavicle','Shoulder'),('upperarm','Arm'),('lowerarm','ForeArm'),('hand','Hand'),('thigh','UpLeg'),('calf','Leg'),('foot','Foot'),('ball','ToeBase'),('ball_leaf','ToeBase_end')]:MAP[tgt+'_'+s]=side+src
 for a,b in [('clavicle','upperarm'),('upperarm','lowerarm'),('lowerarm','hand'),('thigh','calf'),('calf','foot'),('foot','ball'),('ball','ball_leaf')]:CHILD[a+'_'+s]=b+'_'+s
def setup(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(REF/('Superhero_Male_FullBody.gltf' if name=='male' else 'Superhero_Female_FullBody.gltf')))
 a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 for o in list(bpy.context.scene.objects):
  if o.type=='MESH' and not any(m.type=='ARMATURE' for m in o.modifiers):bpy.data.objects.remove(o,do_unlink=True)
 body=max((o for o in bpy.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
 stats=outfit(body,name);hair=add_hair(a,name)
 hair.data.materials.clear();hair.data.materials.append(material('Hair | dark espresso',(.045,.025,.017),.72))
 for poly in hair.data.polygons:poly.material_index=0
 for o in bpy.context.scene.objects:
  if o.type=='MESH' and 'Eyebrow' in o.name:
   o.data.materials.clear();o.data.materials.append(material('Brows | espresso',(.045,.025,.017)))
 a.animation_data_clear()
 for act in list(bpy.data.actions):bpy.data.actions.remove(act)
 for b in a.pose.bones:b.rotation_mode='QUATERNION';b.matrix_basis.identity()
 bpy.context.view_layer.update()
 world=a.matrix_world;inv=world.inverted()
 rest={b.name:world@b.head_local for b in a.data.bones};rq={b.name:(world@b.matrix_local).to_quaternion() for b in a.data.bones}
 st=load('stance');ix={n:i for i,n in enumerate(st['names'])}
 def src(f,n):return convert(f[ix[n]])
 ref=st['frames'][0]
 ratio=((rest['thigh_l']-rest['calf_l']).length+(rest['calf_l']-rest['foot_l']).length)/((src(ref,'LeftUpLeg')-src(ref,'LeftLeg')).length+(src(ref,'LeftLeg')-src(ref,'LeftFoot')).length)
 hip_basis=basis(rest['thigh_l']-rest['thigh_r'],rest['spine_01']-rest['pelvis'])
 chest_basis=basis(rest['upperarm_l']-rest['upperarm_r'],rest['neck_01']-rest['spine_02'])
 def pose(f,origin,offset,grip=True):
  S={n:src(f,n) for n in ix}
  hrot=(basis(S['LeftUpLeg']-S['RightUpLeg'],S['ToSpine']-S['Hips'])@hip_basis.transposed()).to_quaternion()
  crot=(basis(S['LeftArm']-S['RightArm'],S['Neck']-S['Spine'])@chest_basis.transposed()).to_quaternion()
  delta={}
  for b in a.pose.bones:
   n=b.name;parent=b.parent.name if b.parent else None;pd=delta.get(parent,Quaternion())
   if n=='pelvis':q=hrot
   elif n=='spine_03':q=crot
   elif n in CHILD:
    c=CHILD[n];sn=MAP[n];sc=MAP[c]
    v=pd@(rest[c]-rest[n]);w=S[sc]-S[sn];q=v.rotation_difference(w)@pd if v.length>1e-6 and w.length>1e-6 else pd
   elif n=='Head':
    w=(S['Head_end']-S['Head']).normalized();up=Vector((0,0,1));forward=crot@Vector((0,-1,0));forward.z=0
    yaw=Vector((0,-1,0)).rotation_difference(forward.normalized()) if forward.length>1e-6 else Quaternion()
    tilt=up.rotation_difference(w);angle=min(tilt.angle,math.radians(12));q=Quaternion(tilt.axis,angle)@yaw
   elif n.startswith('hand_'):
    side=n[-1];sn=MAP[n];child='middle_01_'+side
    v=pd@(rest[child]-rest[n]);w=S[sn+'_end']-S[sn];q=v.rotation_difference(w)@pd if w.length>1e-6 else pd
   else:q=pd
   delta[n]=q
   desired=q@rq[n];parent_desired=delta[parent]@rq[parent] if parent else Quaternion();rest_local=rq[parent].inverted()@rq[n] if parent else rq[n]
   local=rest_local.inverted()@parent_desired.inverted()@desired
   if grip and n.split('_')[0] in ('index','middle','ring','pinky','thumb') and '_leaf_' not in n:
    # Approximate closed fist in rest frame; curl fingers toward palm.
    side=n[-1];segment=int(n.split('_')[1]);ang=([.95,1.20,.70] if not n.startswith('thumb') else [.22,.38,.30])[segment-1]
    axis=rq[n].inverted()@Vector((0,1 if side=='l' else -1,0));local=local@Quaternion(axis,ang)
   b.rotation_quaternion=local.normalized();b.location=(0,0,0)
  h=a.pose.bones['pelvis'];root=Vector((S['Hips'].x-origin.x,S['Hips'].y-origin.y,S['Hips'].z))*ratio;root.z+=offset
  h.location=h.bone.matrix_local.to_3x3().inverted()@(inv@root-h.bone.head_local)
 pose(ref,src(ref,'Hips'),0);bpy.context.view_layer.update()
 toe=min((world@a.pose.bones[n].head).z for n in ['ball_l','ball_r']);offset=min(rest[n].z for n in ['ball_l','ball_r'])-toe
 results=[]
 for k in CLIPS:
  d=load(k);f=d['frames'];origin=src(f[0],'Hips')
  act=bpy.data.actions.new(k);a.animation_data_create();a.animation_data.action=act;toes=[]
  for i,row in enumerate(f):
   pose(row,origin,offset,k!='victory')
   for b in a.pose.bones:
    b.keyframe_insert(data_path='rotation_quaternion',frame=i,group=b.name)
   a.pose.bones['pelvis'].keyframe_insert(data_path='location',frame=i,group='pelvis')
   if i in (0,len(f)//2,len(f)-1,d.get('contactTick',0)):
    bpy.context.view_layer.update();toes.append(min((world@a.pose.bones[n].head).z for n in ['ball_l','ball_r']))
  a.animation_data.action=None;track=a.animation_data.nla_tracks.new();track.name=k;track.strips.new(k,0,act);track.mute=True
  results.append({'clip':k,'frames':len(f),'sampleMinToe':min(toes)})
 pose(ref,src(ref,'Hips'),offset);bpy.context.view_layer.update()
 bpy.context.scene.render.fps=60;bpy.context.scene.frame_start=0
 # Pack texture resources so the checkpoint can be opened independently.
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(REF/(name+'-outfit.blend')))
 for tr in a.animation_data.nla_tracks:tr.mute=False
 bpy.ops.export_scene.gltf(filepath=str(DEST/('quaternius-'+name+'.glb')),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=True)
 (REF/(name+'-outfit-report.json')).write_text(json.dumps({'name':name,'ratio':ratio,'offset':offset,'mesh':stats,'hair':hair.name,'clips':results},indent=2))
if __name__=='__main__':setup(sys.argv[-1])

"""Separate weighted garment-shell prototype on untouched original body.
The underlying mesh, topology, materials and skin weights are preserved.
The garment inherits source skin weights but has independent geometry/materials.
"""
import bpy,bmesh,math,sys,json
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from quaternius_native_baseline import fingerprint
from quaternius_outfit import material,add_hair
ROOT=Path(__file__).resolve().parents[1];REF=ROOT/'reference/quaternius';DEST=ROOT/'lab/characters'
def shell(body,rig,name,kind):
 male=name=='male'
 o=body.copy();o.data=body.data.copy();bpy.context.collection.objects.link(o);o.name='Garment | '+kind
 bm=bmesh.new();bm.from_mesh(o.data)
 # Weld duplicated bind vertices in garment ONLY (UV/normal split seams).
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.00001)
 bm.normal_update()
 waist=1.055 if male else 1.04
 neck=1.54 if male else 1.50
 sleeve=.37 if male else .31
 boot=.19
 cuts={'shirt':[(2,waist-.025),(2,neck),(0,-sleeve),(0,sleeve)],'trousers':[(2,boot),(2,waist)],'boots':[(2,boot+.008)],'wraps':[(0,x*s) for s in (-1,1) for x in ((.58,.715) if male else (.51,.65))]}[kind]
 for axis,val in cuts:
  co=Vector((0,0,0));co[axis]=val;normal=Vector((0,0,0));normal[axis]=1
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=co,plane_no=normal)
 def keep(v):
  x,y,z=v;ax=abs(x)
  if kind=='shirt':return waist-.025<=z<=neck and ax<=sleeve
  if kind=='trousers':return boot<=z<=waist
  if kind=='boots':return z<boot+.008
  return ((.58<=ax<=.715) if male else (.51<=ax<=.65)) and z>1.18
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context='FACES')
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
 bm.normal_update()
 # clearance, independent silhouette: loose lower legs, structured upper body.
 for v in bm.verts:
  x,y,z=v.co;normal=v.normal.copy();gap=.012
  if kind=='shirt':gap=.012+.005*math.sin(math.pi*max(0,min(1,(z-waist)/(neck-waist))))
  elif kind=='trousers':gap=.014+.012*math.exp(-((z-.37)/.20)**2)
  elif kind=='boots':gap=.008
  else:gap=.009
  v.co+=normal*gap
 bm.to_mesh(o.data);bm.free();o.data.update()
 o.data.materials.clear()
 color={'shirt':(.025,.07,.13) if male else (.025,.17,.15),'trousers':(.10,.11,.14) if male else (.085,.10,.13),'boots':(.025,.03,.04),'wraps':(.35,.065,.025) if male else (.025,.28,.25)}[kind]
 o.data.materials.append(material('Garment | '+kind,color))
 for f in o.data.polygons:f.material_index=0
 # Independent material surface. Thin shell thickness, applied before skinning.
 mod=o.modifiers.new('Garment thickness','SOLIDIFY');mod.thickness=.003;mod.offset=-1
 bpy.context.view_layer.objects.active=o
 while o.modifiers.find(mod.name)>0:bpy.ops.object.modifier_move_up(modifier=mod.name)
 bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def main(name):
 bpy.ops.wm.open_mainfile(filepath=str(REF/(name+'-native-original.blend')))
 a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 body=max((o for o in bpy.context.scene.objects if o.type=='MESH' and o.vertex_groups),key=lambda o:len(o.data.vertices))
 before=fingerprint(body)
 objects=[shell(body,a,name,k) for k in ['shirt','trousers','boots','wraps']]
 hair=add_hair(a,name);hair.data.materials.clear();hair.data.materials.append(material('Hair | dark espresso',(.045,.025,.017)))
 for f in hair.data.polygons:f.material_index=0
 assert fingerprint(body)==before
 original=json.loads((REF/(name+'-native-baseline.json')).read_text())
 assert before==original['fingerprint']
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(REF/(name+'-native-clothed.blend')))
 for t in a.animation_data.nla_tracks:t.mute=False
 bpy.ops.export_scene.gltf(filepath=str(DEST/('native-clothed-'+name+'.glb')),export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_frame_range=False,export_force_sampling=True)
 (REF/(name+'-garment-baseline.json')).write_text(json.dumps({'originalFingerprint':before,'garments':[(o.name,len(o.data.vertices),len(o.data.polygons)) for o in objects]},indent=2))
if __name__=='__main__':main(sys.argv[-1])

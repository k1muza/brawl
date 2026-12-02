"""Read-only audit of the final GLB, reimported into Blender.
Evaluates every 60 Hz source tick, measures skinned vertices, not just bone heads.
"""
import bpy,sys,json,math,numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
name=sys.argv[-1]
variant=sys.argv[-2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ROOT/'lab/characters'/(variant+'-'+name+'.glb')))
a=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
body=max([o for o in bpy.context.scene.objects if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers) and not o.name.startswith('Garment')],key=lambda x:len(x.data.vertices))
for tr in a.animation_data.nla_tracks:tr.mute=True
a.animation_data.action=None
for b in a.pose.bones:b.matrix_basis.identity()
bpy.context.view_layer.update()
def coords(m):
 v=np.empty(len(m.vertices)*3,dtype=np.float32);m.vertices.foreach_get('co',v);return v.reshape(-1,3).astype(np.float64)
rest=coords(body.data)
edges=np.array([list(e.vertices) for e in body.data.edges])
lens=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
valid=lens>.004;edges=edges[valid];lens=lens[valid]
# Region classification in bind coordinates.
mid=(rest[edges[:,0]]+rest[edges[:,1]])/2
regions={'hip':(mid[:,2]>.76)&(mid[:,2]<1.08)&(abs(mid[:,0])<.30),'knee':(mid[:,2]>.43)&(mid[:,2]<.66),'shoulder':(mid[:,2]>1.28)&(mid[:,2]<1.56)&(abs(mid[:,0])>.12)&(abs(mid[:,0])<.35),'hands':abs(mid[:,0])>.65}
foot={s:(rest[:,2]<.20)&(rest[:,0]*(1 if s=='l' else -1)>0) for s in ['l','r']}
# Duplicate bind vertices split by material/UV seams. Quantify divergence.
groups={}
for i,v in enumerate(rest):groups.setdefault(tuple(np.round(v,5)),[]).append(i)
pairs=np.array([(g[0],i) for g in groups.values() for i in g[1:]],dtype=int)
counts=[];bad=0;no=0;maxsum=0
for v in body.data.vertices:
 w=[g.weight for g in v.groups if g.weight>1e-7];counts.append(len(w));no+=not w;bad+=len(w)>4;maxsum=max(maxsum,abs(sum(w)-1))
def angle(p,q,r):
 u=p-q;v=r-q;return math.degrees(math.acos(max(-1,min(1,u.normalized().dot(v.normalized())))))
out={'name':name,'bones':len(a.data.bones),'bodyVertices':len(rest),'bodyTriangles':len(body.data.polygons),'unweighted':no,'over4Influences':bad,'weightSumMaxError':maxsum,'seamPairs':len(pairs),'clips':{}}
fps=bpy.context.scene.render.fps/bpy.context.scene.render.fps_base
world=np.array(body.matrix_world)
dg=bpy.context.evaluated_depsgraph_get()
for act in list(bpy.data.actions):
 k=act.name;n=round((act.frame_range[1]-act.frame_range[0])/fps*60)+1;a.animation_data.action=act;a.animation_data.action_slot=act.slots[0]
 record={'ticks':n,'minZ':1e9,'minTick':0,'belowZeroTicks':0,'belowFloorTicks':0,'worstStretch':{},'maxSeamGap':0,'minKnee':180,'minElbow':180,'foot':{s:[] for s in foot}}
 for t in range(n):
  f=t*fps/60; bpy.context.scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  ev=body.evaluated_get(dg);v=coords(ev.data);v=v@world[:3,:3].T+world[:3,3]
  low=float(v[:,2].min())
  if low<record['minZ']:record['minZ']=low;record['minTick']=t
  record['belowZeroTicks']+=low<-.01;record['belowFloorTicks']+=low<-.025
  ratio=np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)/lens
  for region,mask in regions.items():
   if mask.any():
    r=ratio[mask];mx=float(np.quantile(r,.99));mn=float(np.quantile(r,.01));prev=record['worstStretch'].get(region,{'p99':0,'p01':1,'tick':0})
    if mx>prev['p99']:prev['p99']=mx;prev['tick']=t
    prev['p01']=min(prev['p01'],mn);record['worstStretch'][region]=prev
  if len(pairs):record['maxSeamGap']=max(record['maxSeamGap'],float(np.linalg.norm(v[pairs[:,0]]-v[pairs[:,1]],axis=1).max()))
  for s,mask in foot.items():
   p=v[mask];record['foot'][s].append([float(p[:,2].min()),float(p[:,0].mean()),float(p[:,1].mean())])
   pt=lambda n:a.matrix_world@a.pose.bones[n+'_'+s].head
   record['minKnee']=min(record['minKnee'],angle(pt('thigh'),pt('calf'),pt('foot')))
   record['minElbow']=min(record['minElbow'],angle(pt('upperarm'),pt('lowerarm'),pt('hand')))
 for s,rows in record['foot'].items():
  q=np.array(rows);mask=(q[:-1,0]<.025)&(q[1:,0]<.025)
  record['foot'][s]={'minZ':float(q[:,0].min()),'maxZ':float(q[:,0].max()),'nearGroundTravel':float(np.linalg.norm(np.diff(q[:,1:],axis=0),axis=1)[mask].sum()),'nearGroundPairs':int(mask.sum()),'startZ':float(q[0,0])}
 out['clips'][k]=record
(ROOT/'reference/quaternius'/('audit-'+variant+'-'+name+'.json')).write_text(json.dumps(out,indent=2))
print('AUDIT_COMPLETE',name,len(out['clips']))

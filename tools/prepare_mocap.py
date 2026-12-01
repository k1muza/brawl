"""Convert original ACCAD BVH data to a portable joint-position review format.
No synthetic strikes, motion trimming, or retargeting. Root travel preserved.
"""
from pathlib import Path
import json, zipfile, math, re, hashlib, urllib.request
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'reference'/'accad'/'Male2_bvh.zip'
DEST=ROOT/'lab'/'data'
CLIPS={
 'stance':'Male2_E8_Bounce.bvh','advance':'Male2_E3_Advance.bvh','retreat':'Male2_E5_Retreat.bvh',
 'dash':'Male2_E4_QuickAdvance.bvh','backdash':'Male2_E6_QuickRetreat.bvh',
 'jab':'Male2_E2_JabRight.bvh','cross':'Male2_E3_CrossLeft.bvh','hook':'Male2_E6_HookRight.bvh',
 'uppercut':'Male2_E8_UppercutRight.bvh','front':'Male2_G2_FrontKick.bvh',
 'roundhouse':'Male2_G8_RoundhouseLeft.bvh','bodyRoundhouse':'Male2_G14_RoundhouseBodyLeft.bvh',
 'side':'Male2_G3_SidekickLeadingRight.bvh','spin':'Male2_G4_SpinningBackKick.bvh',
 'highGuard':'Male2_E17_BlockMiddleHigh.bvh','lowGuard':'Male2_E18_BlockMiddleLow.bvh',
 'duck':'Male2_E21_DuckLeft.bvh','evade':'Male2_E19_DodgeLeft.bvh',
 'crouch':'Male2_D14_ReadyToCrouch.bvh','recoverStance':'Male2_D14_ReadyToCrouch.bvh',
 'victory':'Male2_D10_Victory2.bvh'
}
def mm(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,v):return [sum(a[i][j]*v[j] for j in range(3)) for i in range(3)]
def rot(axis,degrees):
 c=math.cos(math.radians(degrees));s=math.sin(math.radians(degrees))
 return {'X':[[1,0,0],[0,c,-s],[0,s,c]],'Y':[[c,0,s],[0,1,0],[-s,0,c]],'Z':[[c,-s,0],[s,c,0],[0,0,1]]}[axis]
def parse(raw,heading=0):
 h,m=raw.decode('ascii').split('MOTION',1)
 t=iter(re.findall(r'[^\s{}]+|[{}]',h));assert next(t)=='HIERARCHY';nodes=[]
 def read(kind,parent):
  name=next(t) if kind!='End' else nodes[parent]['name']+'_end'
  if kind=='End':assert next(t)=='Site'
  assert next(t)=='{';assert next(t)=='OFFSET'
  off=[float(next(t)) for _ in range(3)];channels=[]
  n=len(nodes);nodes.append(dict(name=name,parent=parent,offset=off,channels=channels))
  a=next(t)
  if a=='CHANNELS':
   channels.extend(next(t) for _ in range(int(next(t))));a=next(t)
  while a!='}':read(a,n);a=next(t)
 read(next(t),-1)
 lines=m.strip().splitlines();nf=int(lines[0].split(':')[1]);dt=float(lines[1].split(':')[1]);assert nf==len(lines)-2
 frames=[]
 for row in lines[2:]:
  vals=iter(map(float,row.split()));poses=[];rs=[]
  for n in nodes:
   pos=n['offset'][:];R=[[1,0,0],[0,1,0],[0,0,1]]
   for ch in n['channels']:
    v=next(vals)
    if ch.endswith('position'):pos['XYZ'.index(ch[0])]=v if n['parent']==-1 else pos['XYZ'.index(ch[0])]+v
    else:R=mm(R,rot(ch[0],v))
   p=n['parent']
   if p>=0:
    pos=[a+b for a,b in zip(poses[p],mv(rs[p],pos))];R=mm(rs[p],R)
   poses.append(pos);rs.append(R)
  assert next(vals,None) is None
  frames.append(poses)
 # normalize horizontal origin and facing at first sample. Use anatomical hip axis and foot direction.
 names=[n['name'] for n in nodes];idx={n:i for i,n in enumerate(names)}
 first=frames[0];origin=first[0]
 L,R=first[idx['LeftUpLeg']],first[idx['RightUpLeg']]
 x,z=L[0]-R[0],L[2]-R[2];norm=math.hypot(x,z);fx,fz=-z/norm,x/norm
 foot=first[idx['LeftFoot']];toe=first[idx['LeftToeBase']]
 if (toe[0]-foot[0])*fx+(toe[2]-foot[2])*fz<0:fx,fz=-fx,-fz
 fx,fz=fx*math.cos(heading)-fz*math.sin(heading),fz*math.cos(heading)+fx*math.sin(heading)
 floor=min(first[i][1] for i,n in enumerate(names) if 'ToeBase' in n or n.endswith('Foot'))
 # Source units are centimetres; preserve root displacement and vertical motion.
 out=[]
 for frame in frames:
  out.append([[round(((v[0]-origin[0])*fx+(v[2]-origin[2])*fz)/100,5),round((v[1]-floor)/100,5),round((-(v[0]-origin[0])*fz+(v[2]-origin[2])*fx)/100,5)] for v in frame])
 # Rotation order and rigid segment lengths verified against source offsets.
 maxerr=0
 for f in out:
  for i,n in enumerate(nodes):
   if n['parent']>=0:maxerr=max(maxerr,abs(math.dist(f[i],f[n['parent']])-math.sqrt(sum(x*x for x in n['offset']))/100))
 assert maxerr<.00005,maxerr
 return {'names':names,'parents':[n['parent'] for n in nodes],'dt':dt,'frames':out,'duration':round((nf-1)*dt,4),'maxLengthError':round(maxerr,7)}
def main():
 if not ARCHIVE.exists():
  ARCHIVE.parent.mkdir(parents=True,exist_ok=True)
  with urllib.request.urlopen('https://accad.ohio-state.edu/sites/accad.osu.edu/files/Male2_bvh.zip',timeout=45) as response:raw=response.read()
  if hashlib.sha256(raw).hexdigest()!='f30dc56f8557d4b9f1bd6b8b0c4218c076471de0a9c1a20f3bc4a8b776cc14b1':raise ValueError('Source archive changed; review before use')
  ARCHIVE.write_bytes(raw)
 if hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()!='f30dc56f8557d4b9f1bd6b8b0c4218c076471de0a9c1a20f3bc4a8b776cc14b1':raise ValueError('Source archive checksum mismatch')
 DEST.mkdir(parents=True,exist_ok=True);manifest=[]
 with zipfile.ZipFile(ARCHIVE) as z:
  advance=parse(z.read(CLIPS['advance']))
  travel=advance['frames'][-1][0]
  heading=math.atan2(travel[2],travel[0])
  for key,file in CLIPS.items():
   data=parse(z.read(file),heading);data['headingOffsetDegrees']=round(math.degrees(heading),6)
   if key=='recoverStance':
    data['frames'].reverse();origin=data['frames'][0][0];data['frames']=[[[round(v[0]-origin[0],5),v[1],round(v[2]-origin[2],5)] for v in frame] for frame in data['frames']];data['reversed']=True
   (DEST/(key+'.json')).write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
   manifest.append({'id':key,'source':file+(' (reversed)' if key=='recoverStance' else ''),'frames':len(data['frames']),'duration':data['duration'],'lengthError':data['maxLengthError']})
 (DEST/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 print(json.dumps({'clips':len(manifest),'frames':sum(m['frames'] for m in manifest),'max_error_m':max(m['lengthError'] for m in manifest),'archive_sha256':hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()}))
if __name__=='__main__':
 main()
 from tune_arcade_motion import main as tune
 tune()

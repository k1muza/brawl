"""Extract the CC0 Quaternius Universal Base Characters Standard pack.
Pass the existing archive path; otherwise use the pinned public mirror.
"""
import hashlib,json,sys,urllib.request,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'reference/quaternius'
SHA='fdbf1804c90dfc1ea03e992bff7da2dfd1a79318e13270a660180f9308455f40'
URL='https://github.com/WaviestSun/atelier-packs/releases/download/packs-2/Universal-Base-Characters-Standard.zip'
def main():
 DEST.mkdir(parents=True,exist_ok=True)
 archive=Path(sys.argv[1]) if len(sys.argv)>1 else DEST/'Universal-Base-Characters-Standard.zip'
 if not archive.exists():
  if len(sys.argv)>1:raise FileNotFoundError(archive)
  with urllib.request.urlopen(URL,timeout=90) as r:archive.write_bytes(r.read())
 if hashlib.sha256(archive.read_bytes()).hexdigest()!=SHA:raise ValueError('Archive checksum mismatch')
 with zipfile.ZipFile(archive) as z:
  for n in z.namelist():
   if n.endswith('/'):continue
   if n.endswith('License_Standard.txt'):(DEST/'LICENSE.txt').write_bytes(z.read(n))
   if '/Godot - UE/' in n or '/Rigged to Head Bone/glTF (Godot -Unreal)/' in n:
    (DEST/Path(n).name).write_bytes(z.read(n))
  for n in z.namelist():
   if '/Textures/' in n and n.lower().endswith('.png') and not (DEST/Path(n).name).exists():
    (DEST/Path(n).name).write_bytes(z.read(n))
 for n in DEST.glob('*.gltf'):
  j=json.loads(n.read_text())
  for x in j.get('images',[]):
   u=x.get('uri','');v=u.replace('_png.png','.png')
   if not (DEST/u).exists() and (DEST/v).exists():x['uri']=v
  n.write_text(json.dumps(j))
 for n in ['Superhero_Male_FullBody.gltf','Superhero_Female_FullBody.gltf','Hair_Buzzed.gltf','Hair_Buns.gltf']:
  j=json.loads((DEST/n).read_text())
  for img in j.get('images',[]):assert (DEST/img['uri']).exists(),(n,img)
 native=DEST/'UAL1_Standard.glb'
 if not native.exists():
  with urllib.request.urlopen('https://github.com/WaviestSun/atelier-packs/releases/download/characters-1/UAL1_Standard.glb',timeout=90) as r:native.write_bytes(r.read())
 if hashlib.sha256(native.read_bytes()).hexdigest()!='69591853d817488edaa8fd9bf8fc1d821eaeaf789f8627b3cd23b41c4ed67997':raise ValueError('Native animation library checksum mismatch')
 print('Quaternius CC0 source assets and native animation reference ready.')
if __name__=='__main__':main()

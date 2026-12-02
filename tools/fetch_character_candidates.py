"""Acquire the review-only candidate models and pinned browser dependency.
No paid assets. Original downloaded files and generated GLBs are ignored by Git.
"""
from pathlib import Path
import urllib.request, hashlib, json, io, tarfile
ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'reference'/'characters'
MODELS={
 'male.glb':('https://grab3d.com/dl/man-base-character-rigged/man-base-character-rigged.glb','3038f56e1225d0ef9692189ed19ff688f1424e669281148a4cc6995fed568496'),
 'female.glb':('https://grab3d.com/dl/woman-base-character-rigged/woman-base-character-rigged.glb','ea49ef6644dfcaa503b2e009f37b43cf6b2069501201552dc10a5b5ab1fc8bfa'),
 'mechanic.fbx':('https://raw.githubusercontent.com/s0ck3t/VideoIntoBlenderModel/main/assets/rigs/attractor_mechanic_tpose.fbx','e6d104626d2ea92c77e90341f415f5c0b60fef2cb600351ced803e58e326deac')}
def fetch(url):
 with urllib.request.urlopen(url,timeout=60) as response:return response.read()
def main():
 DEST.mkdir(parents=True,exist_ok=True)
 for n,(u,sha) in MODELS.items():
  p=DEST/n;raw=p.read_bytes() if p.exists() else fetch(u)
  if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError('Asset checksum mismatch: '+n)
  p.write_bytes(raw)
 for slug in ['man-base-character','woman-base-character']:
  (DEST/(slug+'-LICENSE.txt')).write_bytes(fetch('https://grab3d.com/dl/'+slug+'/LICENSE.txt'))
 # Pin upstream version rather than using the existing prototype renderer.
 d=ROOT/'lab'/'vendor'/'three'
 with tarfile.open(fileobj=io.BytesIO(fetch('https://registry.npmjs.org/three/-/three-0.180.0.tgz')),mode='r:gz') as t:
  for n in ['build/three.module.js','build/three.core.js','examples/jsm/loaders/GLTFLoader.js','examples/jsm/utils/BufferGeometryUtils.js','examples/jsm/controls/OrbitControls.js','LICENSE']:
   p=d/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile('package/'+n).read())
 print('Candidate assets and Three.js 0.180.0 ready.')
if __name__=='__main__':main()

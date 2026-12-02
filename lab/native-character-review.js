import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id);
const moves={Idle_Loop:'Idle',Punch_Jab:'Native jab',Punch_Cross:'Native cross',Crouch_Idle_Loop:'Crouch',Walk_Loop:'Walk',Hit_Chest:'Chest hit',Hit_Head:'Head hit',Death01:'Fall'};
let current='Idle_Loop',playing=true,ready=false,elapsed=0,last=performance.now(),duration=1,error=null;
const loader=new GLTFLoader();
const panes=['A','B'].map((id,i)=>{
 const host=$('view'+id),scene=new THREE.Scene();scene.background=new THREE.Color(0x1b2531);
 const camera=new THREE.PerspectiveCamera(35,1,.05,100);camera.position.set(2.65,1.45,2.25);
 const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;host.append(renderer.domElement);
 const controls=new OrbitControls(camera,renderer.domElement);controls.target.set(0,.95,0);controls.enablePan=false;controls.minDistance=2.3;controls.maxDistance=7;controls.update();
 scene.add(new THREE.HemisphereLight(0xe7efff,0x394451,2.5));const key=new THREE.DirectionalLight(0xffe6c5,3);key.position.set(3,5,4);scene.add(key);const rim=new THREE.DirectionalLight(0x88bcff,2);rim.position.set(-4,3,-4);scene.add(rim);
 const floor=new THREE.Mesh(new THREE.CircleGeometry(2.5,64),new THREE.MeshStandardMaterial({color:0x303d4b,roughness:.85}));floor.rotation.x=-Math.PI/2;floor.position.y=-.001;scene.add(floor);const grid=new THREE.GridHelper(5,20,0x67798a,0x42505f);scene.add(grid);
 return {id,host,scene,camera,renderer,controls,model:null,mixer:null,actions:{},clips:[],name:i?'female':'male'};
});
function resize(p){const w=p.host.clientWidth,h=p.host.clientHeight;if(p.renderer.domElement.width!==Math.round(w*p.renderer.getPixelRatio())||p.renderer.domElement.height!==Math.round(h*p.renderer.getPixelRatio())){p.renderer.setSize(w,h,false);p.camera.aspect=w/h;p.camera.updateProjectionMatrix()}}
function view(mode){for(const p of panes){const a=mode==='side'?[3.8,1.45,0]:mode==='front'?[0,1.45,3.8]:[3.1,1.65,2.8];p.camera.position.set(...a);p.controls.target.set(0,.95,0);p.controls.update()}}
function select(id){if(!ready)return;current=id;elapsed=0;playing=true;for(const p of panes){p.mixer.stopAllAction();let a=p.actions[id];a.reset().setLoop(THREE.LoopOnce,1);a.clampWhenFinished=true;a.play();p.mixer.setTime(0)}duration=Math.max(...panes.map(p=>p.actions[id].getClip().duration));for(const b of $('moves').children)b.setAttribute('aria-pressed',String(b.dataset.motion===id));$('play').textContent='Pause'}
for(const [id,label] of Object.entries(moves)){let b=document.createElement('button');b.textContent=label;b.dataset.motion=id;b.disabled=true;b.onclick=()=>select(id);$('moves').append(b)}
$('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'Pause':'Play'};$('restart').onclick=()=>select(current);for(const n of ['side','three','front'])$(n).onclick=()=>view(n);
function seek(u){elapsed=Math.max(0,Math.min(duration,u*duration));applyPose()}
function applyPose(){for(const p of panes){const a=p.actions[current];a.enabled=true;a.paused=false;a.time=Math.min(elapsed,a.getClip().duration);p.mixer.update(0)}}
$('scrub').oninput=()=>{playing=false;$('play').textContent='Play';seek(Number($('scrub').value)/1000)};
window.characterLab={ready:()=>ready,state:()=>({ready,error,move:current,duration,elapsed,clips:panes.map(p=>p.clips),triangles:panes.map(p=>p.renderer.info.render.triangles)}),seek:u=>{playing=false;$('play').textContent='Play';seek(u)}};
try{await Promise.all(panes.map(async p=>{let g=await loader.loadAsync('./characters/native-clothed-'+p.name+'.glb?v=baseline2');p.model=g.scene;p.scene.add(p.model);p.mixer=new THREE.AnimationMixer(p.model);p.clips=g.animations.map(x=>x.name);for(const clip of g.animations)p.actions[clip.name]=p.mixer.clipAction(clip);for(const n of Object.keys(moves))if(!p.actions[n])throw Error('Missing '+n);$('status'+p.id).textContent='Ready'}));ready=true;for(const b of $('moves').children)b.disabled=false;$('play').disabled=$('restart').disabled=false;select(current)}catch(e){error=String(e);for(const p of panes)$('status'+p.id).textContent=error;console.error(e)}
let garments=true;
$('garments').onclick=()=>{garments=!garments;for(const p of panes)p.model?.traverse(o=>{if(o.name.startsWith('Garment')||o.name.startsWith('Hair_'))o.visible=garments});$('garments').textContent=garments?'Garments on':'Original body';$('garments').setAttribute('aria-pressed',String(garments))};
function tick(t){const dt=Math.min(.05,Math.max(0,(t-last)/1000));last=t;if(ready&&playing){elapsed+=dt*($('slow').checked?.5:1);if(elapsed>duration+.25){elapsed=0}applyPose();}if(ready){$('scrub').value=Math.round(Math.min(elapsed/duration,1)*1000);$('time').textContent=elapsed.toFixed(2)+' s'}for(const p of panes){resize(p);p.controls.update();p.renderer.render(p.scene,p.camera)}requestAnimationFrame(tick)}requestAnimationFrame(tick);

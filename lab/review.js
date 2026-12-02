const $=id=>document.getElementById(id);
const labels={stance:'Fighting stance / bounce',advance:'Fighting advance',retreat:'Fighting retreat',dash:'Quick advance',backdash:'Quick retreat',jab:'Right jab',cross:'Left cross',hook:'Right hook',uppercut:'Right uppercut',front:'Step-in front kick',roundhouse:'Left roundhouse kick',bodyRoundhouse:'Body roundhouse',side:'Leading side kick',spin:'Spinning back kick',highGuard:'High block',lowGuard:'Standing low block',duck:'Duck left',evade:'Dodge left',crouch:'Deep squat (source study)',recoverStance:'Reverse squat (source study)',victory:'Victory'};
const manifest=await fetch('./data/manifest.json').then(r=>{if(!r.ok)throw Error('Missing motion manifest');return r.json()});
const arcadeReport=await fetch('./data/arcade-manifest.json').then(r=>r.json());const arcade=new Map(arcadeReport.map(m=>[m.id,m]));
const groups=[
 ['Punches',[['jab','Jab'],['cross','Cross'],['hook','Hook'],['uppercut','Uppercut']]],
 ['Kicks',[['front','Step-in front kick'],['roundhouse','Roundhouse'],['bodyRoundhouse','Body roundhouse'],['side','Side kick'],['spin','Spinning back kick']]],
 ['Footwork',[['stance','Stance / bounce'],['advance','Advance'],['retreat','Retreat'],['dash','Dash'],['backdash','Backdash']]],
 ['Defence',[['highGuard','High block'],['lowGuard','Low guard / block'],['duck','Duck'],['evade','Evade']]],
 ['Transitions & reaction',[['crouch','Crouch'],['recoverStance','Return to stance'],['victory','Victory']]]
];
const cache=new Map(),panes=['A','B'].map((key,i)=>({key,canvas:$('view'+key),meta:$('meta'+key),title:$('title'+key),data:null,id:'roundhouse',variant:$('variant'+key),mode:i?'arcade':'original',preferred:i?'arcade':'original',request:0}));
let phase=0,playing=true,last=performance.now(),ready=false,target='both',visibleIds=[];
function pressed(container,attr,value){for(const b of container.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset[attr]===value))}
function updateLibrary(){
 const q=$('motionSearch').value.trim().toLowerCase(),only=$('arcadeOnly').checked;visibleIds=[];
 for(const group of $('motionLibrary').querySelectorAll('.motion-group')){
  let count=0;for(const b of group.querySelectorAll('.motion-button')){
   const id=b.dataset.motion,show=(!only||arcade.has(id))&&(!q||(labels[id]+' '+(arcade.get(id)?.role||'')+' '+b.querySelector('.motion-name').textContent).toLowerCase().includes(q));
   b.hidden=!show;if(show){count++;visibleIds.push(id)}
   const a=panes[0].id===id,bb=panes[1].id===id;b.classList.toggle('active-a',a);b.classList.toggle('active-b',bb);
   b.setAttribute('aria-pressed',String(target==='A'?a:target==='B'?bb:a&&bb));
   b.querySelector('.panel-mark').innerHTML=(a?'<span class="legend-a">A</span>':'')+(bb?'<span class="legend-b">B</span>':'');
  }group.hidden=!count;
 }$('emptyLibrary').hidden=visibleIds.length>0;$('prevMotion').disabled=$('nextMotion').disabled=!visibleIds.length;
}
for(const [name,motions] of groups){
 const section=document.createElement('section');section.className='motion-group';const h=document.createElement('h3');h.textContent=name;section.append(h);const grid=document.createElement('div');grid.className='motion-grid';
 for(const [id,name] of motions){const b=document.createElement('button');b.type='button';b.dataset.motion=id;b.className='motion-button';b.title=labels[id]+(arcade.has(id)?' · '+arcade.get(id).role:'');const n=document.createElement('span');n.className='motion-name';n.textContent=name;b.append(n);if(arcade.has(id)){const dot=document.createElement('span');dot.className='energy-dot';dot.textContent='✦';dot.setAttribute('aria-hidden','true');b.append(dot)}const mark=document.createElement('span');mark.className='panel-mark';b.append(mark);b.onclick=()=>choose(id);grid.append(b)}section.append(grid);$('motionLibrary').append(section);
}
for(const b of $('target').querySelectorAll('button'))b.onclick=()=>{target=b.dataset.target;pressed($('target'),'target',target);updateLibrary();updateHoldControls()};
$('motionSearch').oninput=updateLibrary;$('arcadeOnly').onchange=updateLibrary;
for(const p of panes)for(const b of p.variant.querySelectorAll('button'))b.onclick=()=>{p.preferred=b.dataset.variant;load(p,p.id).then(replay)};
function replay(){phase=0;playing=true;$('play').textContent='Pause';last=performance.now()}
async function load(p,id){
 const request=++p.request,mode=arcade.has(id)?p.preferred:'original',key=id+(mode==='arcade'?'-arcade':'');
 if(!cache.has(key))cache.set(key,fetch('./data/'+key+'.json').then(r=>{if(!r.ok)throw Error(key);return r.json()}));
 try{const data=await cache.get(key);if(request!==p.request)return;p.id=id;p.mode=mode;p.data=data;p.source=manifest.find(m=>m.id===id);
 p.title.textContent=mode==='arcade'&&data.kind?data.role.replace(' candidate',''):labels[id];p.variant.querySelector('[data-variant=arcade]').disabled=!arcade.has(id);pressed(p.variant,'variant',mode);updateLibrary();updateHoldControls();draw(p)}
 catch(e){cache.delete(key);p.meta.textContent='Unable to load movement: '+id;console.error(e)}
}
async function choose(id){await Promise.all(panes.filter(p=>target==='both'||p.key===target).map(p=>load(p,id)));replay()}
$('compareVersions').onclick=async()=>{let id=panes[target==='B'?1:0].id;panes[0].preferred='original';panes[1].preferred='arcade';target='both';pressed($('target'),'target',target);await Promise.all(panes.map(p=>load(p,id)));replay()};
$('swap').onclick=async()=>{const [a,b]=panes,ai=a.id,bi=b.id,ap=a.preferred,bp=b.preferred;a.preferred=bp;b.preferred=ap;await Promise.all([load(a,bi),load(b,ai)]);replay()};
function stepMotion(delta){if(!visibleIds.length)return;const id=panes[target==='B'?1:0].id,i=visibleIds.indexOf(id);choose(visibleIds[(i<0?(delta>0?0:visibleIds.length-1):(i+delta+visibleIds.length)%visibleIds.length)])}
$('prevMotion').onclick=()=>stepMotion(-1);$('nextMotion').onclick=()=>stepMotion(1);
updateLibrary();
function heldPane(){return panes.find(p=>p.key===(target==='A'?'A':'B')&&p.mode==='arcade'&&p.data?.holdTick!=null)||panes.find(p=>p.mode==='arcade'&&p.data?.holdTick!=null)}
function updateHoldControls(){const p=heldPane();$('holdPose').disabled=!p;$('releasePose').disabled=!p||p.data.releaseTick==null;}
function seekTick(p,tick){let time=tick/60;phase=$('sync').value==='phase'?time/p.data.duration:time/(duration()+.30);phase=Math.min(1,Math.max(0,phase));panes.forEach(draw)}
$('holdPose').onclick=()=>{let p=heldPane();if(!p)return;playing=false;$('play').textContent='Play';seekTick(p,p.data.holdTick)};
$('releasePose').onclick=()=>{let p=heldPane();if(!p||p.data.releaseTick==null)return;seekTick(p,p.data.releaseTick);playing=true;last=performance.now();$('play').textContent='Pause'};
function duration(){return Math.max(...panes.map(p=>p.data?.duration||1));}
function localPhase(p){return $('sync').value==='phase'?phase:Math.min(1,phase*(duration()+.30)/p.data.duration);}

function pos(d,u){let f=Math.max(0,Math.min(1,u))*(d.frames.length-1),i=Math.floor(f),j=Math.min(d.frames.length-1,i+1),a=f-i;return d.frames[i].map((v,k)=>v.map((x,l)=>x*(1-a)+d.frames[j][k][l]*a))}
function draw(p){if(!p.data)return;let c=p.canvas,d=p.data,ctx=c.getContext('2d'),w=c.clientWidth,h=c.clientHeight,px=Math.min(2,devicePixelRatio);if(c.width!==Math.round(w*px)||c.height!==Math.round(h*px)){c.width=Math.round(w*px);c.height=Math.round(h*px)}ctx.setTransform(px,0,0,px,0,0);ctx.clearRect(0,0,w,h);
 let mode=$('camera').value,az=mode==='side'?0:mode==='front'?Math.PI/2:mode==='top'?0:.45,el=mode==='top'?Math.PI/2:mode==='three'?.19:.07;
 let s=Math.min(w/3.55,h/2.65),cx=w*.5,cy=mode==='top'?h*.52:h*.83;
 let project=([x,y,z])=>{let q=x*Math.sin(az)+z*Math.cos(az),xx=x*Math.cos(az)-z*Math.sin(az);return [cx+xx*s,cy-(y*Math.cos(el)-q*Math.sin(el))*s,q*Math.cos(el)+y*Math.sin(el)]};
 function line(a,b,color,width=1){ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.lineWidth=width;ctx.lineCap='round';ctx.strokeStyle=color;ctx.stroke()}
 function circle(a,r,color){ctx.beginPath();ctx.arc(a[0],a[1],r,0,Math.PI*2);ctx.fillStyle=color;ctx.fill()}
 for(let i=-8;i<=8;i++){let g=i*.25;line(project([g,0,-1.7]),project([g,0,1.7]),'#273749');line(project([-2,0,g]),project([2,0,g]),'#273749')}
 line(project([-2,0,0]),project([2,0,0]),'#536175',1.5);line(project([0,0,-1.7]),project([0,0,1.7]),'#384c62',1.5);
 let u=localPhase(p),joints=pos(d,u),q=joints.map(project),segments=d.parents.map((parent,i)=>({i,parent,z:q[i][2]})).filter(x=>x.parent>=0).sort((a,b)=>b.z-a.z);
 if($('trail').checked){for(const [name,color] of [['RightFoot','#e4a24f88'],['LeftFoot','#54bfc788']]){let j=d.names.indexOf(name);if(j<0)continue;let prev=null;for(let k=0;k<=Math.ceil(u*(d.frames.length-1));k++){let pt=project(d.frames[Math.min(k,d.frames.length-1)][j]);if(prev)line(prev,pt,color,1.7);prev=pt}}}
 const col=n=>n.startsWith('Left')?'#68c9ce':n.startsWith('Right')?'#f0bb69':'#c5d1e0';
 for(const {i,parent} of segments){let n=d.names[i],color=col(n),width=n.includes('Leg')||n.includes('Arm')?7:5;line(q[parent],q[i],'#0b1017',width+3);line(q[parent],q[i],color,width)}
 for(let i=0;i<q.length;i++)circle(q[i],d.names[i].endsWith('_end')?2:3.5,col(d.names[i]));
 ctx.font='12px system-ui';ctx.fillStyle='#a8b3c2';ctx.fillText(mode.toUpperCase()+' · 25 CM GRID',12,20);ctx.fillStyle='#e2e9f3';ctx.font='bold 15px system-ui';ctx.fillText(p.mode==='arcade'&&d.kind?d.role.replace(' candidate',''):labels[p.id]||p.id,12,h-16);
 let elapsed=u*d.duration,report=arcade.get(p.id),stage='';
 if(p.mode==='arcade'&&d.phaseTimes){
  const [,chamber,contact,retract]=d.phaseTimes;
  stage=elapsed<chamber?'ANTICIPATION':elapsed<contact?'STRIKE':elapsed<retract?'FOLLOW-THROUGH':elapsed<d.actionableTime?'RECOVERY':'COSMETIC TAIL';
  ctx.font='bold 12px system-ui';ctx.fillStyle=stage==='STRIKE'?'#f0bb69':'#aab5c6';ctx.fillText(stage,w-120,20);
  // Subtle marker at proposed contact landmark, not an impact effect.
  if(Math.abs(elapsed-contact)<.045){let point=q[d.names.indexOf(d.strikingLimb)];ctx.beginPath();ctx.arc(point[0],point[1],9,0,Math.PI*2);ctx.strokeStyle='#f0bb69';ctx.lineWidth=2;ctx.stroke();}
 }
 if(p.mode==='arcade'&&d.kind){
  const tick=Math.round(elapsed*60);
  if(d.kind==='held')stage=tick<d.holdTick?'ENTER GUARD':tick<=d.releaseTick?'HELD GUARD':'RELEASE';
  else if(d.kind==='evasion')stage=tick<d.evasionPoseTick?'EVADE':tick===d.evasionPoseTick?'EVASION POSE':'RECOVER';
  else if(d.kind==='loop')stage='BOUNCE LOOP';
  else if(d.kind==='transition')stage=d.holdTick!=null?(tick>=d.holdTick?'CROUCH POSE':'LOWER'):'RISE';
  else stage='CELEBRATION';
  ctx.font='bold 12px system-ui';ctx.fillStyle='#aab5c6';ctx.textAlign='right';ctx.fillText(stage,w-12,20);ctx.textAlign='left';
 }
 p.meta.textContent=(p.mode==='arcade'?'ARCADE':'SOURCE')+' · '+d.duration.toFixed(2)+' s · '+elapsed.toFixed(2)+' s / frame '+Math.round(u*(d.frames.length-1))+' | '+(p.mode==='arcade'&&d.sourceComponents?Object.values(d.sourceComponents).join(' + '):p.source.source)+(report?.limb?' | peak '+(p.mode==='arcade'?report.arcadePeakSpeed:report.sourcePeakSpeed).toFixed(1)+' m/s'+(p.mode==='arcade'&&d.actionableTick?' | i'+(d.contactTick+1)+' · recovery '+(d.actionableTick-d.contactTick)+'f · candidate actionable tick '+d.actionableTick:''):report?.role==='single-step candidate'?' | single-step candidate':p.mode==='arcade'&&d.kind?' | '+d.role+(d.holdTick!=null?' · pose '+d.holdTick+'f':'')+(d.releaseDurationTicks?' · release '+d.releaseDurationTicks+'f':'')+(d.evasionPoseTick?' · evasion pose '+d.evasionPoseTick+'f':''):'');

}
await Promise.all(panes.map(p=>load(p,p.id)));ready=true;
$('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'Pause':'Play'};$('restart').onclick=()=>{phase=0};$('phase').oninput=e=>{phase=Number(e.target.value)/1000;playing=false;$('play').textContent='Play'};
window.motionLab={ready:()=>ready,state:()=>({phase,clips:panes.map(p=>p.id),frames:panes.map(p=>p.data?.frames.length),variants:panes.map(p=>p.mode),target,durations:panes.map(p=>p.data?.duration),localPhases:panes.map(localPhase),kinds:panes.map(p=>p.data?.kind||null),holdTicks:panes.map(p=>p.data?.holdTick??null)}),scrub:u=>{$('phase').value=Math.round(u*1000);$('phase').dispatchEvent(new Event('input'));panes.forEach(draw)}};
function tick(t){let dt=Math.max(0,Math.min(.05,(t-last)/1000));last=t;if(playing){const max=duration()+($('sync').value==='time'?.30:0);phase=(phase+dt*Number($('speed').value)/max)%1}panes.forEach(draw);$('phase').value=Math.round(phase*1000);$('pct').textContent=Math.round(phase*100)+'%';requestAnimationFrame(tick)}requestAnimationFrame(tick);

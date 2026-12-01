const $=id=>document.getElementById(id);
const labels={stance:'Fighting stance / bounce',advance:'Fighting advance',retreat:'Fighting retreat',dash:'Quick advance',backdash:'Quick retreat',jab:'Left jab',cross:'Right cross',hook:'Right hook',uppercut:'Right uppercut',front:'Front kick',roundhouse:'Right roundhouse kick',bodyRoundhouse:'Body roundhouse',side:'Leading side kick',spin:'Spinning back kick',highGuard:'High block',lowGuard:'Low block',duck:'Duck left',evade:'Dodge left',crouch:'Ready to crouch',recoverStance:'Crouch to ready',victory:'Victory'};
const manifest=await fetch('./data/manifest.json').then(r=>{if(!r.ok)throw Error('Missing motion manifest');return r.json()});
const arcadeReport=await fetch('./data/arcade-manifest.json').then(r=>r.json());const arcade=new Map(arcadeReport.map(m=>[m.id,m]));
const cache=new Map(),panes=['A','B'].map((key,i)=>({key,select:$('clip'+key),canvas:$('view'+key),meta:$('meta'+key),data:null,id:'roundhouse',variant:$('variant'+key),mode:i?'arcade':'original'}));
let phase=0,playing=true,last=performance.now(),ready=false;
for(const p of panes){for(const m of manifest){let o=document.createElement('option');o.value=m.id;o.textContent=labels[m.id]||m.id;p.select.append(o)}p.select.value=p.id;p.select.onchange=()=>load(p,p.select.value);p.variant.onchange=()=>load(p,p.select.value)}
async function load(p,id){
 p.id=id;p.variant.options[1].disabled=!arcade.has(id);
 if(!arcade.has(id))p.variant.value='original';
 p.mode=p.variant.value;const key=id+(p.mode==='arcade'?'-arcade':'');
 if(!cache.has(key))cache.set(key,fetch('./data/'+key+'.json').then(r=>{if(!r.ok)throw Error(key);return r.json()}));
 let data=await cache.get(key);if(p.id===id&&key===p.id+(p.mode==='arcade'?'-arcade':'')){p.data=data;p.source=manifest.find(m=>m.id===id);phase=0;draw(p)}
}
function duration(){return Math.max(...panes.map(p=>p.data?.duration||1));}
function localPhase(p){return $('sync').value==='phase'?phase:Math.min(1,phase*(duration()+.30)/p.data.duration);}

function pos(d,u){let f=u*(d.frames.length-1),i=Math.floor(f),j=Math.min(d.frames.length-1,i+1),a=f-i;return d.frames[i].map((v,k)=>v.map((x,l)=>x*(1-a)+d.frames[j][k][l]*a))}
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
 ctx.font='12px system-ui';ctx.fillStyle='#a8b3c2';ctx.fillText(mode.toUpperCase()+' · 25 CM GRID',12,20);ctx.fillStyle='#e2e9f3';ctx.font='bold 15px system-ui';ctx.fillText(labels[p.id]||p.id,12,h-16);
 let elapsed=u*d.duration,report=arcade.get(p.id),stage='';
 if(p.mode==='arcade'){
  const [,chamber,contact,retract]=d.phaseTimes;
  stage=elapsed<chamber?'ANTICIPATION':elapsed<contact?'STRIKE':elapsed<retract?'FOLLOW-THROUGH':'RECOVERY';
  ctx.font='bold 12px system-ui';ctx.fillStyle=stage==='STRIKE'?'#f0bb69':'#aab5c6';ctx.fillText(stage,w-120,20);
  // Subtle marker at proposed contact landmark, not an impact effect.
  if(Math.abs(elapsed-contact)<.045){let point=q[d.names.indexOf(d.strikingLimb)];ctx.beginPath();ctx.arc(point[0],point[1],9,0,Math.PI*2);ctx.strokeStyle='#f0bb69';ctx.lineWidth=2;ctx.stroke();}
 }
 p.meta.textContent=(p.mode==='arcade'?'ARCADE':'SOURCE')+' · '+d.duration.toFixed(2)+' s · '+elapsed.toFixed(2)+' s / frame '+Math.round(u*(d.frames.length-1))+' | '+p.source.source+(report?' | peak '+(p.mode==='arcade'?report.arcadePeakSpeed:report.sourcePeakSpeed).toFixed(1)+' m/s':'');

}
await Promise.all(panes.map(p=>load(p,p.id)));ready=true;
$('play').onclick=()=>{playing=!playing;$('play').textContent=playing?'Pause':'Play'};$('restart').onclick=()=>{phase=0};$('phase').oninput=e=>{phase=Number(e.target.value)/1000;playing=false;$('play').textContent='Play'};
window.motionLab={ready:()=>ready,state:()=>({phase,clips:panes.map(p=>p.id),frames:panes.map(p=>p.data?.frames.length),variants:panes.map(p=>p.mode),durations:panes.map(p=>p.data?.duration),localPhases:panes.map(localPhase)}),scrub:u=>{$('phase').value=Math.round(u*1000);$('phase').dispatchEvent(new Event('input'));panes.forEach(draw)}};
function tick(t){let dt=Math.min(.05,(t-last)/1000);last=t;if(playing){const max=duration()+($('sync').value==='time'?.30:0);phase=(phase+dt*Number($('speed').value)/max)%1}panes.forEach(draw);$('phase').value=Math.round(phase*1000);$('pct').textContent=Math.round(phase*100)+'%';requestAnimationFrame(tick)}requestAnimationFrame(tick);

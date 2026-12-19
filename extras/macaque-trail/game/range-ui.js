/* Local, keyboard- and pointer-playable arcade controller. */
(()=>{
'use strict';
const R=window.TrailRange;
const elem=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
function start(container,options,onFinish,cue=()=>{}){
 const r=R.create(options),abort=new AbortController(),signals={signal:abort.signal},keys=new Set(),aim={x:R.W/2,y:R.H/2};
 const wrap=elem('section','range-wrap'),hud=elem('div','range-hud');
 const fields={};
 for(const [k,label] of [['timer','Time'],['ammo','Rounds left'],['hits','Targets down'],['shots','Shots fired'],['reward',r.horror?'Bounty':'Food'],...(r.horror?[['breaches','Breaches']]:[])]){
   const v=elem('div','range-meter'),value=elem('strong','','0');value.id='range-'+k;v.append(elem('span','',label),value);hud.append(v);fields[k]=value;
 }
 const canvas=elem('canvas','range-canvas');canvas.id='range-canvas';canvas.width=R.W;canvas.height=R.H;canvas.tabIndex=0;canvas.setAttribute('aria-label','Hunting field. Aim with pointer or arrow keys; click or press Space to shoot.');
 const stage=elem('div','range-stage'),overlay=elem('div','range-overlay','Paused');overlay.hidden=true;stage.append(canvas,overlay);
 const footer=elem('div','range-footer'),desc=elem('p','',options.mode.includes('sandmaws')?'Watch the moving sand. Wait until the armored creature surfaces, then hit it twice.':'Aim with the mouse or arrow keys / WASD. Click or press Space to fire.');
 const controls=elem('div','range-controls'),pause=elem('button','button secondary','Pause'),end=elem('button','button primary',r.defense?'Retreat':r.horror?'End hunt':'End hunt');
 pause.id='range-pause';end.id='range-end';pause.type=end.type='button';controls.append(pause,end);footer.append(desc,controls);wrap.append(hud,stage,footer);container.append(wrap);
 const ctx=canvas.getContext('2d'),bg=document.createElement('canvas');bg.width=R.W;bg.height=R.H;R.drawBackdrop(bg.getContext('2d'),r.terrain,r.horror&&!options.mode.includes('sandmaws'),options.seed);
 let stopped=false,paused=false,frame=0,last=0;
 function update(){
   const values={timer:Math.max(0,Math.ceil(r.duration-r.elapsed))+'s',ammo:(r.unlimited?'∞':Math.max(0,r.limit-r.shots)),hits:r.hits,shots:r.shots,reward:r.horror?'$'+Math.min(150,r.cash):Math.min(110,r.food)+' lb',breaches:r.breaches+' / 5'};
   if(r.defense)values.reward='—';
   for(const [k,v]of Object.entries(fields))if(v.textContent!==String(values[k]))v.textContent=String(values[k]);
   R.draw(ctx,r,aim,bg);
 }
 function destroy(){if(stopped)return;stopped=true;cancelAnimationFrame(frame);abort.abort();keys.clear();}
 function finish(retreat=false){if(stopped)return;const result=R.finish(r,retreat);destroy();onFinish(result);}
 function setPause(value){paused=value;keys.clear();last=0;overlay.hidden=!paused;pause.textContent=paused?'Resume':'Pause';if(!paused)canvas.focus();}
 function fire(){if(stopped||paused)return;const result=R.shoot(r,aim.x,aim.y);if(result.fired)cue(result.hit?'success':'default');update();if(r.done)finish(false);}
 function pos(e){const q=canvas.getBoundingClientRect();aim.x=Math.max(0,Math.min(R.W,(e.clientX-q.left)*R.W/q.width));aim.y=Math.max(0,Math.min(R.H,(e.clientY-q.top)*R.H/q.height));}
 canvas.addEventListener('pointermove',pos,signals);canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();canvas.focus();pos(e);fire();},signals);
 const moves=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','a','d','w','s','A','D','W','S'];
 canvas.addEventListener('keydown',e=>{if(moves.includes(e.key)){e.preventDefault();keys.add(e.key.toLowerCase());}else if(e.code==='Space'){e.preventDefault();if(!e.repeat)fire();}},signals);
 window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()),signals);
 window.addEventListener('blur',()=>{if(!stopped)setPause(true);},signals);
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&!stopped)setPause(true);},signals);
 pause.addEventListener('click',()=>setPause(!paused),signals);end.addEventListener('click',()=>finish(true),signals);
 function loop(t){
  if(stopped)return;const dt=last?Math.min(.1,(t-last)/1000):0;last=t;
  if(!paused){const dx=(keys.has('arrowright')||keys.has('d')?1:0)-(keys.has('arrowleft')||keys.has('a')?1:0),dy=(keys.has('arrowdown')||keys.has('s')?1:0)-(keys.has('arrowup')||keys.has('w')?1:0);
    aim.x=Math.max(0,Math.min(R.W,aim.x+dx*dt*165));aim.y=Math.max(0,Math.min(R.H,aim.y+dy*dt*165));R.step(r,dt);update();if(r.done){finish(false);return;}}
  frame=requestAnimationFrame(loop);
 }
 update();frame=requestAnimationFrame(loop);requestAnimationFrame(()=>{if(!stopped)canvas.focus();});
 return {finish,destroy};
}
window.TrailRangeUI={start};
})();

/* Original pixel-art frontier shooting game and deterministic round simulation. */
(function(root){
'use strict';
const W=480,H=260, TYPES={
  hare:{w:22,h:15,speed:92,food:5,cash:0,hp:1},
  stag:{w:42,h:32,speed:57,food:22,cash:0,hp:1},
  boar:{w:36,h:22,speed:67,food:16,cash:0,hp:1},
  bird:{w:24,h:13,speed:118,food:7,cash:0,hp:1},
  zombie:{w:22,h:40,speed:18,food:0,cash:8,hp:1},
  werewolf:{w:36,h:34,speed:28,food:0,cash:14,hp:2},
  sandmaw:{w:54,h:38,speed:32,food:0,cash:23,hp:2}
};
const MODES={wildlife:'Wildlife hunt',zombies:'Undead bounty hunt',werewolves:'Werewolf bounty hunt','defend-zombies':'Defend the wagon — undead','defend-werewolves':'Defend the wagon — werewolves',sandmaws:'Sandmaw bounty hunt','defend-sandmaws':'Defend the wagon — Sandmaws'};
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
function random(r){r.seed=(1664525*r.seed+1013904223)>>>0;return r.seed/4294967296;}
function create({mode='wildlife',ammo=48,unlimited=false,difficulty='standard',seed=Date.now(),terrain='forest'}={}){
 if(!MODES[mode])throw Error('Unknown range');
 const r={mode,terrain,difficulty,seed:(seed>>>0)||1,horror:mode!=='wildlife',defense:mode.startsWith('defend-'),elapsed:0,duration:mode==='wildlife'?25:24,shots:0,hits:0,food:0,cash:0,breaches:0,retreat:false,targets:[],effects:[],nextSpawn:.5,nextID:1,cooldown:0,limit:unlimited?120:clamp(Math.floor(ammo)||0,0,mode==='wildlife'?12:18),unlimited,done:false};
 spawn(r,true);return r;
}
function spawn(r,first=false){
 const kind=r.horror?(r.mode.includes('sandmaws')?'sandmaw':r.mode.includes('werewolves')?'werewolf':'zombie'):['hare','stag','boar','bird'][Math.floor(random(r)*4)],d=TYPES[kind];
 const dir=random(r)<.5?1:-1;
 let x=dir===1?(first?15:-d.w):(first?W-d.w-15:W),y=kind==='bird'?70+random(r)*52:156+random(r)*70;
 if(r.horror){x=45+random(r)*(W-90);y=121;}
 r.targets.push({id:r.nextID++,kind,x,y,dir,age:0,progress:0,hp:d.hp,speed:d.speed*(.83+random(r)*.38),drift:(random(r)-.5)*26});
}
function exposed(t){return t.kind!=='sandmaw'||t.age%2.5>=.85;}
function bounds(t,r){const d=TYPES[t.kind],scale=r.horror?.55+t.progress*.95:1,w=d.w*scale,h=d.h*scale;return {x:t.x-w/2,y:t.y-h,w,h};}
function step(r,dt){
 if(r.done)return r;dt=clamp(Number(dt)||0,0,.25);r.elapsed=Math.min(r.duration,r.elapsed+dt);r.cooldown=Math.max(0,r.cooldown-dt);
 const risk=r.difficulty==='hardcore'?1.2:r.difficulty==='relaxed'?.82:1;
 for(const t of r.targets){t.age+=dt;if(r.horror){
   t.progress+=dt*t.speed*risk/115;t.y=121+t.progress*112;t.x=clamp(t.x+t.drift*dt,20,W-20);
   if(t.progress>=1){r.breaches++;t.dead=true;r.effects.push({x:t.x,y:235,life:.65,kind:'breach'});}
 }else{t.x+=t.dir*t.speed*dt*risk;if(t.x<-60||t.x>W+60)t.dead=true;}}
 r.targets=r.targets.filter(t=>!t.dead);
 r.effects.forEach(e=>e.life-=dt);r.effects=r.effects.filter(e=>e.life>0);
 if(r.elapsed>=r.nextSpawn&&r.targets.length<8&&r.elapsed<r.duration-1.2){spawn(r);r.nextSpawn=r.elapsed+(r.mode.includes('sandmaws')?2.65:r.mode.includes('werewolves')?2.25:r.horror?1.6:1.05)/risk+random(r)*.4;}
 if(r.elapsed>=r.duration||(!r.horror&&r.shots>=r.limit)||r.horror&&r.breaches>=5)r.done=true;
 return r;
}
function shoot(r,x,y){
 if(r.done||r.cooldown>0||r.shots>=r.limit||!Number.isFinite(x)||!Number.isFinite(y)||x<0||x>W||y<0||y>H)return {fired:false,hit:false};
 r.shots++;r.cooldown=.23;
 // Choose the animal/creature in front if their bounding boxes overlap.
 const candidates=[...r.targets].sort((a,b)=>b.y-a.y);
 const t=candidates.find(t=>{const q=bounds(t,r);return exposed(t)&&x>=q.x&&x<=q.x+q.w&&y>=q.y&&y<=q.y+q.h;});
 if(!t){r.effects.push({x,y,life:.24,kind:'miss'});if(!r.horror&&r.shots>=r.limit)r.done=true;return {fired:true,hit:false};}
 t.hp--;r.effects.push({x,y,life:.27,kind:'hit'});
 if(t.hp<=0){const d=TYPES[t.kind];r.hits++;r.food+=d.food;r.cash+=d.cash;r.targets=r.targets.filter(a=>a!==t);}
 if(!r.horror&&r.shots>=r.limit)r.done=true;
 return {fired:true,hit:true,defeated:t.hp<=0};
}
function finish(r,retreat=false){if(!r.done&&retreat)r.retreat=true;r.done=true;return {shots:r.shots,hits:r.hits,food:r.food,cash:r.cash,breaches:r.breaches,retreat:r.retreat};}
function rect(c,x,y,w,h,col){c.fillStyle=col;c.fillRect(Math.round(x),Math.round(y),Math.ceil(w),Math.ceil(h));}
function shape(c,pts,color){c.fillStyle=color;c.beginPath();c.moveTo(Math.round(pts[0][0]),Math.round(pts[0][1]));for(const p of pts.slice(1))c.lineTo(Math.round(p[0]),Math.round(p[1]));c.closePath();c.fill();}
function tree(c,x,y,h,col,light){rect(c,x-2,y-h/2,4,h/2,'#68543a');for(let i=0;i<3;i++){const yy=y-h+i*h*.24,half=h*(.22+i*.035);shape(c,[[x,yy],[x-half,yy+h*.42],[x+half,yy+h*.42]],col);if(light)shape(c,[[x,yy],[x-half,yy+h*.42],[x-2,yy+h*.42]],light);}}
function circle(c,cx,cy,r,col){for(let y=-r;y<=r;y++){const x=Math.floor(Math.sqrt(r*r-y*y));rect(c,cx-x,cy+y,x*2+1,1,col);}}
function drawBackdrop(c,terrain='forest',night=false,seed=1){
 const r={seed:(seed>>>0)||1};
 const desert=terrain==='desert',prairie=terrain==='prairie',mount=terrain==='mountains';
 for(let y=0;y<H;y+=4){const colors=night?['#14243c','#243c55','#40536a','#677480']:['#6e9ba1','#90b6b1','#b5c9ad','#ead3a0'];rect(c,0,y,W,4,colors[Math.min(3,Math.floor(y/34))]);}
 circle(c,370,52,night?21:24,night?'#dbe4cf':'#f9de97');if(night){for(let i=0;i<19;i++){let x=10+random(r)*460,y=6+random(r)*75;rect(c,x,y,1,1,'#e9efd4');}}
 const far=night?'#35475c':desert?'#ad8265':'#75958a',near=night?'#2a3d4b':desert?'#a26b52':'#5b8275';
 for(let i=0;i<8;i++){const x=i*75-40,h=(mount?70:35)+random(r)*25;shape(c,[[x,126],[x+42,126-h],[x+75,126-h*.37],[x+126,126]],far);if(mount)shape(c,[[x+29,126-h*.67],[x+42,126-h],[x+57,126-h*.65],[x+44,126-h*.72]],night?'#a6b4c3':'#e3e5cc');}
 shape(c,[[0,136],[0,101],[64,119],[120,93],[186,122],[247,108],[322,123],[396,97],[480,118],[480,150]],near);
 const grass=night?'#344a43':desert?'#b79160':'#7c9457',mid=night?'#293d38':desert?'#ae7d50':'#657d43',fore=night?'#1b302c':desert?'#977249':'#4c6940';
 rect(c,0,126,W,134,grass);shape(c,[[0,158],[120,143],[220,165],[355,149],[480,155],[480,260],[0,260]],mid);
 shape(c,[[0,219],[95,202],[153,221],[290,204],[410,221],[480,212],[480,260],[0,260]],fore);
 for(let i=0;i<65;i++){const x=random(r)*W,y=131+random(r)*126;rect(c,x,y,1+(random(r)*3),1,night?'#526153':desert?'#d0ac72':'#99ab66');if(y>190&&i%3===0){rect(c,x,y-3,1,3,fore);rect(c,x-2,y-2,2,1,fore);}}
 if(!desert){for(let i=0;i<(prairie?11:22);i++){let x=random(r)*W,y=126+random(r)*20;tree(c,x,y,16+random(r)*(prairie?13:34),night?'#213936':'#315f49',night?'#304943':'#497353');}}
 else for(let i=0;i<7;i++){let x=random(r)*W,y=144+random(r)*20;rect(c,x,y-18,4,18,'#727d48');rect(c,x-5,y-11,5,3,'#727d48');rect(c,x-5,y-16,3,6,'#727d48');rect(c,x+4,y-8,6,3,'#727d48');rect(c,x+7,y-14,3,7,'#727d48');}
 if(night){for(let i=0;i<8;i++)rect(c,0,145+i*4,W,1,'#9ab4bc0c');}
}
function wagon(c,x,y){rect(c,x-36,y-25,72,18,'#9c6941');rect(c,x-36,y-10,72,3,'#5f412f');shape(c,[[x-35,y-25],[x-35,y-48],[x-24,y-61],[x+24,y-61],[x+35,y-48],[x+35,y-25]],'#ead1a1');rect(c,x-24,y-57,3,32,'#c8aa77');rect(c,x+21,y-57,3,32,'#c8aa77');for(const a of [-25,25]){circle(c,x+a,y-4,10,'#3b3527');circle(c,x+a,y-4,7,'#af8851');rect(c,x+a-1,y-11,2,14,'#574331');rect(c,x+a-7,y-5,14,2,'#574331');}}
function sprite(c,t,r){
 const q=bounds(t,r);c.save();c.translate(Math.round(q.x),Math.round(q.y));c.scale(q.w/TYPES[t.kind].w,q.h/TYPES[t.kind].h);
 const d=TYPES[t.kind];if(t.dir===-1&&!r.horror){c.translate(d.w,0);c.scale(-1,1);}
 const f=Math.floor(t.age*8)%2,shadow='#26352c';
 if(t.kind==='hare'){rect(c,1,8,15,6,'#ab8a63');rect(c,13,5,7,7,'#d2b28b');rect(c,13,0,2,7,'#b59575');rect(c,17,0,2,6,'#b59575');rect(c,19,7,1,1,shadow);rect(c,2,11,7,3,'#806546');rect(c,f?12:9,13,6,2,'#876749');rect(c,0,7,4,4,'#ead7b1');}
 else if(t.kind==='stag'||t.kind==='boar'){
   const stag=t.kind==='stag',body=stag?'#b08759':'#786454',head=stag?'#c29c70':'#9c8873',top=stag?10:4,legY=stag?24:17;
   shape(c,[[1,top+4],[7,top],[d.w-14,top],[d.w-8,top+5],[d.w-7,top+12],[6,top+14],[1,top+10]],body);
   rect(c,d.w-13,top+2,9,11,head);rect(c,d.w-6,top+7,5,5,head);rect(c,d.w-5,top+6,1,1,shadow);
   if(stag){rect(c,d.w-13,6,4,9,head);rect(c,d.w-13,2,2,7,'#6d4d31');rect(c,d.w-17,0,7,2,'#6d4d31');rect(c,d.w-9,3,2,6,'#6d4d31');rect(c,d.w-8,2,4,2,'#6d4d31');}
   else{rect(c,d.w-13,1,4,5,body);rect(c,d.w-5,top+11,3,2,'#e5d3a7');}
   for(let j=0;j<4;j++){let x=6+j*(d.w-16)/3;rect(c,x+(j%2===f?2:-1),legY-2,3,d.h-legY+1,'#534c38');}
 }
 else if(t.kind==='bird'){rect(c,8,5,12,5,'#d2a579');rect(c,19,4,3,4,'#c18b55');rect(c,22,6,2,1,'#e7c57d');shape(c,[[11,6],[3,f?0:10],[7,f?2:12],[15,8]],'#5e6450');rect(c,4,7,6,2,'#8b785b');}
 else if(t.kind==='zombie'){
   const skin='#839b66',coat='#4e6260';rect(c,7,0,10,11,skin);rect(c,8,2,8,2,'#59684a');rect(c,9,5,2,2,'#e1c67c');rect(c,14,5,2,2,'#e1c67c');
   rect(c,5,12,13,17,coat);rect(c,3,13,3,12,skin);rect(c,18,13,3,12,skin);rect(c,7,28,4,10,'#39464b');rect(c,14,28,4,10,'#39464b');rect(c,6+(f?1:0),37,6,3,'#25343a');rect(c,13+(f?0:1),37,6,3,'#25343a');rect(c,6,18,3,1,'#a59667');
 }
 else if(t.kind==='sandmaw'){
   // An original six-plated, armored burrower with a broad mineral-like crown.
   if(!exposed(t)){shape(c,[[0,36],[8,31],[18,28],[37,28],[47,32],[54,36]],'#966d47');for(let i=0;i<8;i++)rect(c,(i*7+f*3)%51,27+(i%3)*3,3,2,'#d9b279');}
   else{
     shape(c,[[0,37],[5,27],[13,24],[17,10],[23,4],[34,2],[45,8],[51,19],[50,28],[54,37]],'#795c49');
     for(let i=0;i<5;i++){const y=12+i*5;shape(c,[[14-i*2,y],[27,y-3],[46+i,y+1],[45+i,y+6],[26,y+3],[12-i*2,y+4]],i%2?'#b08c63':'#cea578');}
     shape(c,[[16,10],[19,3],[29,0],[40,3],[49,11],[43,17],[23,17]],'#b6a58c');
     rect(c,23,7,4,3,'#f9b94d');rect(c,37,7,4,3,'#f9b94d');
     shape(c,[[22,13],[42,13],[38,21],[27,21]],'#392e2d');rect(c,26,15,12,2,'#e2c09a');
     if(t.hp===1)rect(c,42,22,3,5,'#efc06d');
   }
 }
 else {
   const fur='#817f76',dark='#4d5454';shape(c,[[2,15],[10,8],[23,8],[33,15],[29,25],[9,25]],fur);shape(c,[[9,3],[13,0],[16,5],[22,5],[26,0],[30,5],[29,12],[24,16],[13,13]],dark);rect(c,13,7,3,2,'#e6bf58');rect(c,24,7,3,2,'#e6bf58');rect(c,17,12,8,4,'#b6b4a0');rect(c,18,13,5,2,'#273538');
   rect(c,2,17,6,11,dark);rect(c,28,17,6,11,dark);rect(c,8+(f?1:0),24,6,9,dark);rect(c,23+(f?0:1),24,6,9,dark);rect(c,3,26,7,3,'#bcb7a0');rect(c,29,26,6,3,'#bcb7a0');
 }
 c.restore();
}
function draw(c,r,aim=null,backdrop=null){
 c.imageSmoothingEnabled=false;if(backdrop)c.drawImage(backdrop,0,0);else drawBackdrop(c,r.terrain,r.horror,r.seed);
 if(r.defense)wagon(c,W/2,259);
 for(const t of [...r.targets].sort((a,b)=>a.y-b.y))sprite(c,t,r);
 for(const e of r.effects){const color=e.kind==='hit'?'#f8e5a6':e.kind==='breach'?'#e67d63':'#e2d8b0';if(e.kind==='breach'){rect(c,0,H-4,W,4,color);}else {for(let i=0;i<4;i++){const d=4+(i%2)*3;rect(c,e.x-d,e.y-d,2,2,color);rect(c,e.x+d,e.y-d,2,2,color);rect(c,e.x-d,e.y+d,2,2,color);rect(c,e.x+d,e.y+d,2,2,color);}}}
 if(aim){const x=Math.round(aim.x),y=Math.round(aim.y);rect(c,x-12,y-1,9,3,'#1c352c');rect(c,x+4,y-1,9,3,'#1c352c');rect(c,x-1,y-12,3,9,'#1c352c');rect(c,x-1,y+4,3,9,'#1c352c');rect(c,x-11,y,7,1,'#ffe5a1');rect(c,x+5,y,7,1,'#ffe5a1');rect(c,x,y-11,1,7,'#ffe5a1');rect(c,x,y+5,1,7,'#ffe5a1');rect(c,x,y,1,1,'#fff8d8');}
}
function travelArt(canvas,terrain,night,day){canvas.width=W;canvas.height=H;const c=canvas.getContext('2d');drawBackdrop(c,terrain,night,day*17+7);wagon(c,350,225);}
const api={W,H,TYPES,MODES,create,step,shoot,finish,bounds,exposed,drawBackdrop,draw,travelArt};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.TrailRange=api;
})(typeof globalThis!=='undefined'?globalThis:this);

/* Original procedural landscape paintings, built from layered Canvas geometry. */
(()=>{
'use strict';
const scenes=new Map(),reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
function rng(seed){return ()=>{seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;};}
function poly(c,pts,fill){c.fillStyle=fill;c.beginPath();c.moveTo(pts[0][0],pts[0][1]);for(const [x,y] of pts.slice(1))c.lineTo(x,y);c.closePath();c.fill();}
function line(c,pts,color,width=1){c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(...pts[0]);for(const p of pts.slice(1))c.lineTo(...p);c.stroke();}
function ellipse(c,x,y,rx,ry,color){c.fillStyle=color;c.beginPath();c.ellipse(x,y,rx,ry,0,0,Math.PI*2);c.fill();}
function tree(c,x,y,h,color,r){let w=h*.31;c.fillStyle='#443d2c';c.fillRect(x-h*.03,y-h*.72,h*.06,h*.72);for(let i=0;i<4;i++){let yy=y-h*.96+i*h*.19;let ww=w*(.54+i*.17);poly(c,[[x,yy],[x-ww,yy+h*.42],[x-ww*.38,yy+h*.39],[x+ww*.9,yy+h*.43]],color);}}
function cactus(c,x,y,h){c.strokeStyle='#516347';c.lineWidth=h*.16;c.lineCap='round';c.beginPath();c.moveTo(x,y);c.lineTo(x,y-h);c.moveTo(x,y-h*.4);c.lineTo(x-h*.27,y-h*.4);c.lineTo(x-h*.27,y-h*.75);c.moveTo(x,y-h*.53);c.lineTo(x+h*.26,y-h*.53);c.lineTo(x+h*.26,y-h*.85);c.stroke();c.lineCap='butt';}
function wagon(c,x,y,s){
 c.save();c.translate(x,y);c.scale(s,s);
 ellipse(c,9,9,107,12,'#19302555');
 // wheels: wood rim and distinct spokes, drawn behind the wagon body
 function wheel(cx,cy,r){ellipse(c,cx,cy,r+2,r+2,'#33271f');ellipse(c,cx,cy,r-3,r-3,'#bb9560');ellipse(c,cx,cy,r-6,r-6,'#574631');for(let i=0;i<10;i++){let a=i*Math.PI/5;line(c,[[cx,cy],[cx+Math.cos(a)*(r-5),cy+Math.sin(a)*(r-5)]],'#b58650',2.1);}ellipse(c,cx,cy,4,4,'#e1bc79');}
 wheel(-43,-9,23);wheel(57,-10,25);
 poly(c,[[-77,-59],[79,-59],[69,-28],[-72,-28]],'#5c3627');
 poly(c,[[-80,-65],[81,-65],[79,-58],[-77,-57]],'#ac7544');
 for(let i=0;i<5;i++)line(c,[[-66+i*29,-57],[-62+i*29,-31]],'#7b5330',2);
 line(c,[[-72,-34],[68,-34]],'#c69456',3);
 // canvas canopy: original expedition wagon with high arched hooped canvas
 const tar=c.createLinearGradient(0,-136,0,-59);tar.addColorStop(0,'#fff0c3');tar.addColorStop(.5,'#e7cd90');tar.addColorStop(1,'#b58e58');
 c.fillStyle=tar;c.beginPath();c.moveTo(-72,-64);c.bezierCurveTo(-79,-117,-53,-142,-24,-134);c.bezierCurveTo(0,-147,34,-145,59,-129);c.bezierCurveTo(77,-111,78,-88,77,-64);c.closePath();c.fill();
 for(const dx of [-53,-20,14,47]){c.strokeStyle='#b799665c';c.lineWidth=2;c.beginPath();c.moveTo(dx-8,-65);c.quadraticCurveTo(dx-14,-123,dx+1,-134);c.stroke();}
 c.fillStyle='#4b422c';c.beginPath();c.ellipse(70,-94,9,27,-.1,0,Math.PI*2);c.fill();c.strokeStyle='#e1c58b';c.lineWidth=4;c.stroke();
 line(c,[[75,-47],[131,-42]],'#543b29',5);
 // Two sturdy draft animals. No detailed reproduction of any external sprite.
 for(let z=0;z<2;z++){let ax=138+z*16,ay=-30-z*10;ellipse(c,ax+18,ay-20,26,13,z?'#5e5038':'#85603d');poly(c,[[ax+34,ay-25],[ax+43,ay-45],[ax+54,ay-40],[ax+56,ay-20],[ax+44,ay-14]],z?'#62503a':'#9e774b');ellipse(c,ax+55,ay-22,10,6,'#3f3429');for(let k of [4,29])line(c,[[ax+k,ay-11],[ax+k-2,ay+17]],'#493527',4);line(c,[[ax+42,ay-42],[ax+38,ay-49]],'#312e25',2.5);line(c,[[ax+51,ay-41],[ax+55,ay-47]],'#312e25',2.5);line(c,[[ax-6,ay-17],[ax-15,ay-3]],'#3c3127',2);}
 c.restore();
}
function paint(canvas,terrain='prairie',weather='Clear',day=1,start=false,horror=null) {
 const rect=canvas.getBoundingClientRect();if(rect.width<2||rect.height<2)return null;
 const scale=Math.min(2,devicePixelRatio||1);const w=Math.round(rect.width*scale),h=Math.round(rect.height*scale);
 canvas.width=w;canvas.height=h;
 const bg=document.createElement('canvas');bg.width=w;bg.height=h;const ctx=bg.getContext('2d');ctx.scale(w/1000,h/330);
 const r=rng(1121+Math.floor(day/3)*21+terrain.length*95);
 const dry=terrain==='desert',mountain=terrain==='mountains',wet=weather==='Rain'||weather==='Storm',snow=weather==='Snow';
 const sky=ctx.createLinearGradient(0,0,0,330);sky.addColorStop(0,wet?'#56696f':snow?'#809baf':dry?'#cc986c':'#759c99');sky.addColorStop(.52,wet?'#a6aaa2':snow?'#dce4db':'#f4d29b');sky.addColorStop(1,wet?'#8a9c90':'#e5aa70');ctx.fillStyle=sky;ctx.fillRect(0,0,1000,330);
 if(horror){const night=ctx.createLinearGradient(0,0,0,270);night.addColorStop(0,'#162b46');night.addColorStop(.7,'#647a8b');night.addColorStop(1,'#9aac9a');ctx.fillStyle=night;ctx.fillRect(0,0,1000,330);}
 const sunX=start?725:780-(day%8)*18;
 if(!wet&&!snow){const glow=ctx.createRadialGradient(sunX,80,5,sunX,80,120);glow.addColorStop(0,'#fff1b6a0');glow.addColorStop(1,'#ffe4a000');ctx.fillStyle=glow;ctx.fillRect(0,0,1000,230);ellipse(ctx,sunX,80,35,35,horror?'#e1e7dc':'#ffe5ae');}
 for(let i=0;i<8;i++){let x=r()*1000,y=25+r()*70,ww=60+r()*150;ellipse(ctx,x,y,ww,4+r()*6,wet?'#75898b66':'#fff1c244');}
 const far=wet?'#789090':dry?'#b47d73':'#75948d',mid=snow?'#748c99':dry?'#9f614e':'#527c72',near=snow?'#718985':dry?'#a97851':'#50775d';
 function range(y,height,col,step,peak){const pts=[[0,330]];for(let x=-step;x<=1000+step;x+=step){let yy=y-r()*height;if(peak&&r()>.4){pts.push([x-step*.25,yy+height*.45],[x,yy],[x+step*.24,yy+height*.38]);}else pts.push([x,yy]);}pts.push([1000,330]);poly(ctx,pts,col);}
 range(170,mountain?122:78,far,75,true);range(196,mountain?124:65,mid,102,true);
 if(mountain||snow){for(let k=0;k<9;k++){let x=80+k*115,y=95+r()*50;poly(ctx,[[x-24,y+21],[x,y-23],[x+29,y+22],[x+7,y+12],[x-2,y+19],[x-11,y+9]],'#e4e4d8b0');}}
 range(219,54,near,74,false);
 const grass=dry?'#c39b61':snow?'#cdd1bb':'#9fa568';
 ctx.fillStyle=grass;ctx.beginPath();ctx.moveTo(0,229);ctx.bezierCurveTo(230,184,410,218,590,208);ctx.bezierCurveTo(800,200,950,226,1000,206);ctx.lineTo(1000,330);ctx.lineTo(0,330);ctx.fill();
 const earth=dry?'#bd8b57':snow?'#b0af99':'#8d9761';
 poly(ctx,[[0,270],[155,235],[370,240],[510,220],[690,228],[880,218],[1000,236],[1000,330],[0,330]],earth);
 if(!dry){
   // River through the valley, with a narrow glint from the sun.
   ctx.fillStyle=wet?'#5c7b7b':'#81acac';ctx.beginPath();ctx.moveTo(440,213);ctx.bezierCurveTo(360,230,480,242,380,259);ctx.bezierCurveTo(300,277,164,278,116,330);ctx.lineTo(0,330);ctx.bezierCurveTo(65,283,252,260,333,251);ctx.bezierCurveTo(470,230,330,228,425,213);ctx.closePath();ctx.fill();
   line(ctx,[[442,214],[410,221],[403,227],[432,233],[426,239],[399,245],[338,253]],'#e6dcac90',1.7);
 }
 // Meandering dusty track toward the far side of the valley.
 ctx.fillStyle=dry?'#e0ba83':'#d8bc87';ctx.beginPath();ctx.moveTo(618,213);ctx.bezierCurveTo(680,230,606,250,653,268);ctx.bezierCurveTo(708,294,865,304,905,330);ctx.lineTo(630,330);ctx.bezierCurveTo(625,301,538,277,586,252);ctx.bezierCurveTo(618,234,625,224,605,213);ctx.closePath();ctx.fill();
 for(let i=0;i<220;i++){const x=r()*1000,y=222+r()*108,len=1+(y-222)*.03;if(y>268&&x>530&&x<950)continue;line(ctx,[[x,y],[x+(r()-.5)*len*2,y-len]],dry?'#855d3c55':'#455f4055',.8);}
 for(let i=0;i<64;i++){const x=r()*1000,y=208+r()*57;if(x>550&&x<800)continue;if(!dry&&(terrain==='forest'||r()<.48)){tree(ctx,x,y,13+(y-208)*.45+r()*18,wet?'#34564e':'#385e49',r);}else if(dry&&r()<.22)cactus(ctx,x,y,9+r()*17);}
 for(const [x,y,size] of [[26,305,76],[125,270,51],[940,279,57],[985,327,83]])if(!dry)tree(ctx,x,y,size,'#264b3d',r);else cactus(ctx,x,y,size*.6);
 wagon(ctx,start?722:685,302,start?.91:.82);
 if(horror){
   ctx.fillStyle='#15243c60';ctx.fillRect(0,0,1000,330);
   const fog=ctx.createLinearGradient(0,190,0,330);fog.addColorStop(0,'#b3c4cf00');fog.addColorStop(.45,'#b3c4cf50');fog.addColorStop(1,'#b3c4cf00');ctx.fillStyle=fog;ctx.fillRect(0,190,1000,140);
   for(let i=0;i<4;i++){
     const x=410+i*40,y=250+i*5;
     if(horror==='zombies'){
       ellipse(ctx,x,y-24,4,5,'#243432');line(ctx,[[x,y-19],[x-2,y-6],[x-8,y]],'#243432',5);line(ctx,[[x-2,y-12],[x+10,y-16]],'#243432',3);line(ctx,[[x-2,y-6],[x+4,y+3]],'#243432',3);ellipse(ctx,x+2,y-25,.7,.7,'#bdac83');
     }else{
       ellipse(ctx,x,y-4,13,6,'#1e2b2d');poly(ctx,[[x+8,y-6],[x+17,y-14],[x+20,y-10],[x+24,y-6],[x+11,y]],'#1e2b2d');poly(ctx,[[x+15,y-12],[x+15,y-18],[x+20,y-13]],'#1e2b2d');line(ctx,[[x-12,y-3],[x-22,y-10]],'#1e2b2d',3);line(ctx,[[x-6,y],[x-10,y+8]],'#1e2b2d',2);line(ctx,[[x+8,y],[x+11,y+8]],'#1e2b2d',2);ellipse(ctx,x+19,y-9,.8,.8,'#e6c876');
     }
   }
 }
 // Light paper grain and watercolor-style strokes.
 for(let i=0;i<2200;i++){const x=r()*1000,y=r()*330;ctx.fillStyle=r()<.5?'#ffffe30b':'#152e2410';ctx.fillRect(x,y,.9,r()*1.5+.4);}
 const s={canvas,bg,w,h,weather};scenes.set(canvas,s);render(s,0);return s;
}
function render(s,t){if(!s.canvas.isConnected||s.canvas.hidden)return;const c=s.canvas.getContext('2d');c.drawImage(s.bg,0,0);if(reduced)return;const r=rng(778);const rainy=s.weather==='Rain'||s.weather==='Storm',snow=s.weather==='Snow';if(rainy||snow){c.strokeStyle=rainy?'#e2f1eb65':'#fff8e3a0';c.fillStyle='#fff9e5c0';c.lineWidth=1.2;for(let i=0;i<95;i++){let x=(r()*s.w+(rainy?t*.065:t*.018))%s.w,y=(r()*s.h+t*(rainy?.24:.035))%s.h;if(rainy)line(c,[[x,y],[x-7,y+18]],'#e4f5f27c',1);else ellipse(c,x,y,1.5,1.5,'#fff9e5b0');}}else {for(let i=0;i<8;i++){const x=(r()*s.w+t*.008)%s.w,y=s.h*(.8+r()*.18);ellipse(c,x,y,1.1,1.1,'#fff1c46b');}}}
let last=0;function loop(t){if(t-last>85){last=t;if(!document.hidden)for(const s of scenes.values()){if(s.canvas.getBoundingClientRect().width>0)render(s,t);}}requestAnimationFrame(loop);}requestAnimationFrame(loop);
window.TrailScene={paint,stop:canvas=>scenes.delete(canvas)};
})();

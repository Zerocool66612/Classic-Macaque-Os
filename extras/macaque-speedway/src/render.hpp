#pragma once
#include "canvas.hpp"
#include "game.hpp"
#include <cstdio>
namespace speedway {
inline void poly(Canvas&c,std::initializer_list<std::pair<int,int>> v,Color col){
 std::vector<std::pair<int,int>> p(v);if(p.size()<3)return;int low=c.h,high=0;for(auto [x,y]:p){low=std::min(low,y);high=std::max(high,y);}
 for(int y=std::max(0,low);y<=std::min(c.h-1,high);y++){std::vector<double> xs;for(size_t i=0;i<p.size();i++){auto[a,b]=p[i];auto[d,e]=p[(i+1)%p.size()];if((b<=y&&e>y)||(e<=y&&b>y))xs.push_back(a+(d-a)*(double(y-b)/(e-b)));}std::sort(xs.begin(),xs.end());for(size_t i=0;i+1<xs.size();i+=2){int l=std::ceil(xs[i]),r=std::floor(xs[i+1]);c.rect(l,y,r-l+1,1,col);}}
}
inline void oval(Canvas&c,int x,int y,int rx,int ry,Color color){if(rx<=0||ry<=0)return;for(int j=-ry;j<=ry;j++){int d=int(rx*std::sqrt(std::max(0.,1.-double(j*j)/(ry*ry))));c.rect(x-d,y+j,2*d+1,1,color);}}
struct Palette{Color sky,sky2,mountain,mountain2,grass,grass2,road,road2,rumble,rumble2;};
inline const Palette palettes[]={
 {rgb(36,126,178),rgb(255,205,128),rgb(95,131,103),rgb(54,99,79),rgb(91,134,61),rgb(74,116,48),rgb(75,76,91),rgb(68,70,83),rgb(238,216,175),rgb(191,64,51)},
 {rgb(57,73,139),rgb(231,139,111),rgb(76,83,106),rgb(47,56,83),rgb(77,85,79),rgb(60,69,68),rgb(72,76,87),rgb(65,69,81),rgb(240,194,80),rgb(36,40,49)},
 {rgb(91,151,182),rgb(229,234,212),rgb(150,177,183),rgb(103,140,161),rgb(210,225,225),rgb(186,205,214),rgb(91,107,120),rgb(83,100,113),rgb(231,236,236),rgb(57,114,158)},
 {rgb(72,141,178),rgb(254,195,108),rgb(190,112,68),rgb(140,81,58),rgb(184,131,75),rgb(165,112,64),rgb(77,72,79),rgb(67,64,71),rgb(237,200,123),rgb(153,61,41)},
 {rgb(20,20,50),rgb(80,58,109),rgb(85,66,110),rgb(58,47,83),rgb(108,103,130),rgb(93,89,113),rgb(56,58,79),rgb(49,51,70),rgb(200,166,246),rgb(106,71,144)},
 {rgb(20,22,46),rgb(112,61,116),rgb(68,64,111),rgb(44,47,78),rgb(52,60,66),rgb(43,51,59),rgb(60,63,82),rgb(52,55,73),rgb(254,199,69),rgb(199,65,109)}
};
constexpr int Horizon=140;
inline double project(double z){return Near/(Near+std::max(z,0.));}
inline int roadY(double z){return Horizon+int((SH-Horizon)*project(z));}
inline double roadW(double z){return 625*project(z);}
inline double center(const Race&g,double z){double base=g.s-CameraBack;return SW*.5+(g.shape(base+z)-g.shape(base)-g.slope(base)*z)*project(z)*2.0-g.x*roadW(z)*.96;}
inline void carSprite(Canvas&c,int X,int Y,double w,int idx,double lean=0,bool lights=false,bool giant=false,Color overrideColor=0){
 const Car&car=cars[idx%CarCount];double h=w*.66;int x=X-int(w*.5),y=Y-int(h);auto R=[&](double a,double b,double d,double e,Color col){c.rect(x+int(a*w/100+lean*(100-b)*w/700),y+int(b*h/100),std::max(1,int(d*w/100)),std::max(1,int(e*h/100)),col);};
 auto P=[&](std::array<std::pair<int,int>,4> pts,Color col){auto a=pts[0],b=pts[1],d=pts[2],e=pts[3];auto xx=[&](auto p){return x+int(p.first*w/100+lean*(100-p.second)*w/700);};auto yy=[&](auto p){return y+int(p.second*h/100);};poly(c,{{xx(a),yy(a)},{xx(b),yy(b)},{xx(d),yy(d)},{xx(e),yy(e)}},col);};
 Color body=overrideColor?overrideColor:car.color,dark=shade(body,.46),mid=shade(body,.78),hi=shade(body,1.24),glass=rgb(35,65,91),black=rgb(15,18,27),steel=rgb(148,158,177);
 oval(c,X,Y-1,int(w*.54),std::max(1,int(h*.12)),rgb(28,29,37));
 int tire=giant?24:17;R(4,62,tire,36,black);R(96-tire,62,tire,36,black);R(8,70,tire-8,19,rgb(65,66,79));R(100-8-tire,70,tire-8,19,rgb(65,66,79));
 if(car.type==2){R(23,12,54,60,dark);R(28,9,44,42,body);R(35,4,30,29,black);R(42,3,16,23,steel);R(12,58,76,24,body);R(20,63,60,11,hi);R(44,44,12,18,rgb(232,174,80));}
 else if(car.type==3){R(18,12,64,48,steel);R(22,17,56,38,rgb(39,53,67));for(int i=24;i<78;i+=9)R(i,18,3,37,steel);for(int i=24;i<55;i+=9)R(22,i,56,3,steel);R(17,58,66,12,hi);R(30,5,40,5,rgb(218,78,81));R(28,69,45,10,dark);}
 else if(car.type==4){R(31,3,38,44,hi);R(35,7,30,33,body);R(46,9,8,5,steel);P({{{27,39},{73,39},{88,68},{12,68}}},hi);R(20,51,60,24,body);R(31,47,38,13,glass);R(23,72,54,12,dark);R(38,76,24,8,steel);}
 else if(car.type==5){P({{{34,5},{67,8},{96,72},{4,72}}},dark);P({{{39,9},{63,12},{85,57},{13,57}}},hi);P({{{28,33},{70,21},{77,45},{24,49}}},glass);R(15,57,70,21,body);R(28,68,44,5,hi);R(48,4,7,14,rgb(104,89,49));}
 else{
  int roof=car.type==1?9:24;P({{{26,roof},{74,roof},{88,61},{12,61}}},dark);P({{{30,roof+4},{70,roof+4},{80,50},{20,50}}},mid);
  P({{{34,roof+9},{66,roof+9},{75,47},{25,47}}},glass);P({{{35,roof+10},{47,roof+10},{40,43},{29,43}}},rgb(85,117,147));R(12,51,76,27,body);R(18,53,64,5,hi);R(8,70,84,15,dark);R(19,76,62,5,mid);
  if(car.type==1){R(31,5,38,5,rgb(242,212,132));R(35,11,30,7,body);}else{R(9,46,82,5,dark);R(14,45,72,3,hi);R(45,51,10,20,hi);}
 }
 R(12,65,18,9,lights?rgb(255,117,85):rgb(191,44,53));R(70,65,18,9,lights?rgb(255,117,85):rgb(191,44,53));R(16,67,10,3,rgb(255,181,126));R(74,67,10,3,rgb(255,181,126));R(34,72,32,10,rgb(22,27,36));R(40,74,20,6,rgb(238,226,177));R(9,85,82,6,steel);R(16,90,14,5,black);R(70,90,14,5,black);
}
inline void patrolSprite(Canvas&c,int x,int y,double w,double time){
 carSprite(c,x,y,w,0,0,false,false,rgb(66,108,176));
 int ww=std::max(2,int(w*.75)),hh=std::max(1,int(w*.11));
 c.rect(x-ww/2,y-int(w*.29),ww,hh,rgb(236,236,225));
 if(w>=50)text(c,x-tw("POLICE",1)/2,y-int(w*.27),"POLICE",1,rgb(34,56,83));
 int lightW=std::max(4,int(w*.46)),lightH=std::max(2,int(w*.06)),lightY=y-int(w*.59);
 c.rect(x-lightW/2-1,lightY-1,lightW+2,lightH+2,rgb(23,30,44));
 bool phase=int(time*8)%2;
 c.rect(x-lightW/2,lightY,lightW/2-1,lightH,phase?rgb(255,65,65):rgb(108,42,55));
 c.rect(x,lightY,lightW/2,lightH,phase?rgb(45,74,113):rgb(84,190,255));
}
inline void scene(Canvas&c,const Race&g){
 auto p=palettes[tracks[g.track].theme];for(int y=0;y<=Horizon;y++)c.rect(0,y,SW,1,mix(p.sky,p.sky2,double(y)/Horizon));
 int sunX=620-int(std::sin(g.s/2600)*80);oval(c,sunX,70,30,30,g.track>=4?rgb(207,200,223):rgb(255,224,151));
 if(g.track>=4){for(int i=0;i<75;i++){int x=hash(i,2)%SW,y=hash(i,4)%115;c.dot(x,y,rgb(210,209,234));}}
 else for(int i=0;i<7;i++){int x=int(wrap(i*165-g.s*.035,SW+200))-75,y=25+int(hash(i,6)%67);Color cloud=mix(p.sky2,rgb(255,255,243),.5);oval(c,x,y,24,7,cloud);oval(c,x+18,y+3,31,6,cloud);oval(c,x-12,y+4,26,5,cloud);}
 if(g.track==1||g.track==5){for(int i=0;i<35;i++){int x=int(wrap(i*32-g.s*.12,SW+70))-30,w=24+hash(i,5)%22,h=24+hash(i,4)%72;c.rect(x,Horizon-h,w,h,p.mountain2);c.rect(x+3,Horizon-h+2,w-6,2,p.mountain);for(int a=4;a<w-4;a+=9)for(int b=7;b<h-5;b+=12)if(hash(i,a,b)%3)c.rect(x+a,Horizon-h+b,3,5,g.track==5?rgb(237,165,84):p.mountain);}}
 else{
  for(int i=-1;i<10;i++){int x=i*112-int(wrap(g.s*.08,112)),h=32+hash(i+17,7)%54;poly(c,{{x-60,Horizon},{x+35,Horizon-h},{x+151,Horizon}},p.mountain);if(g.track==2)poly(c,{{x+35,Horizon-h},{x+8,Horizon-h+23},{x+40,Horizon-h+17},{x+57,Horizon-h+25}},rgb(235,240,236));}
  for(int i=-1;i<10;i++){int x=i*124-int(wrap(g.s*.16,124)),h=12+hash(i+35,9)%30;poly(c,{{x-70,Horizon},{x+30,Horizon-h},{x+150,Horizon}},p.mountain2);}
 }
 for(int y=Horizon+1;y<SH;y++){
  double z=Near*(double(SH-Horizon)/(y-Horizon)-1),d=g.s-CameraBack+z;double cx=center(g,z),w=roadW(z);int l=int(cx-w),rr=int(cx+w),edge=std::max(1,int(w*.065));bool band=int(std::floor(d/17))%2==0;
  c.rect(0,y,SW,1,band?p.grass:p.grass2);c.rect(l-edge,y,rr-l+edge*2,1,band?p.rumble:p.rumble2);c.rect(l,y,rr-l,1,band?p.road:p.road2);
  int stripe=std::max(1,int(w*.012));c.rect(l+edge/3,y,stripe,1,rgb(226,218,176));c.rect(rr-edge/3-stripe,y,stripe,1,rgb(226,218,176));
  if(int(std::floor(d/12))%3!=2)for(int k=1;k<=2;k++)c.rect(int(cx+w*(k==1?-1./3:1./3))-stripe/2,y,stripe,1,rgb(208,204,181));
  if(wrap(d,g.t().length)<8){int size=std::max(2,int(w/12));for(int j=0;j<24;j++)c.rect(l+j*size,y,size,1,((j+int(d/2))&1)?rgb(232,230,211):rgb(32,32,39));}
 }
 struct Item{double z,lane;int kind,id;};std::vector<Item> items;
 double base=g.s-CameraBack;int first=int(std::floor(base/42));
 for(int i=first;i<first+16;i++){double z=i*42-base;if(z<3||z>600)continue;items.push_back({z,-1.23-double(hash(i,13)%20)/100,2,i});items.push_back({z+5,1.24+double(hash(i,19)%20)/100,2,i+13});}
 for(size_t i=0;i<g.hazards.size();i++){auto&o=g.hazards[i];double pos=g.obstaclePos(o),z=wrap(pos-base,g.t().length);int lap=int(std::floor((base+z)/g.t().length));if(z<600&&o.usedLap!=lap)items.push_back({z,g.obstacleLane(o),0,int(i)});}
 for(size_t i=0;i<g.strips.size();i++){auto&strip=g.strips[i];double z=strip.s-base;if(!strip.consumed&&z>=2&&z<600){items.push_back({z,strip.lane,3,int(i)});items.push_back({z+17,strip.lane>0?1.11:-1.11,4,int(i)});}}
 for(size_t i=0;i<g.rivals.size();i++){auto&r=g.rivals[i];double z=r.s-base;if(z>2&&z<600)items.push_back({z,r.lane,1,int(i)});}
 std::sort(items.begin(),items.end(),[](auto&a,auto&b){return a.z>b.z;});
 for(auto o:items){double scale=project(o.z);int x=int(center(g,o.z)+roadW(o.z)*o.lane),y=roadY(o.z);if(x<-200||x>SW+200||y<=Horizon)continue;
  if(o.kind==1){auto&r=g.rivals[o.id];carSprite(c,x,y,170*scale,r.car,0,false);continue;}
  if(o.kind==4){patrolSprite(c,x,y,170*scale,g.time);continue;}
  if(o.kind==3){
   const auto&strip=g.strips[o.id];int half=std::max(2,int(roadW(o.z)*strip.width)),h=std::max(2,int(17*scale));
   c.rect(x-half,y-h,half*2,h,rgb(29,33,43));
   c.rect(x-half,y-h,half*2,std::max(1,h/3),rgb(250,158,45));
   int count=std::max(2,std::min(12,half/4));
   for(int j=0;j<count;j++){int a=x-half+j*2*half/count,b=x-half+(j+1)*2*half/count;poly(c,{{a,y-1},{(a+b)/2,y-h*2},{b,y-1}},rgb(219,225,225));}
   // Bright end markers make the boundaries readable in the distance.
   for(int dx:{-half,half}){int xx=x+dx;c.rect(xx-std::max(1,h/3),y-h*4,std::max(2,h*2/3),h*4,rgb(240,128,55));c.rect(xx-std::max(1,h/3),y-h*3,std::max(2,h*2/3),std::max(1,h/2),rgb(250,227,174));}
   if(half>42){c.rect(x-34,y-h*5-10,68,11,rgb(23,30,42));text(c,x-tw("SPIKES!",1)/2,y-h*5-8,"SPIKES!",1,rgb(255,180,79));}
   continue;
  }
  int size=std::max(2,int(80*scale));
  auto R=[&](double a,double b,double w,double h,Color col){c.rect(x+int(a*size),y+int(b*size),std::max(1,int(w*size)),std::max(1,int(h*size)),col);};
  if(o.kind==2){
   if(g.track==0&&o.id%9==3){ // An angry farmer shakes a fist from the safe roadside.
    R(-.18,-1.02,.36,.57,rgb(89,118,155));R(-.18,-.46,.14,.46,rgb(49,61,78));R(.03,-.46,.14,.46,rgb(49,61,78));R(-.14,-1.30,.28,.29,rgb(208,150,101));R(-.27,-1.36,.54,.12,rgb(173,137,82));R(-.15,-1.5,.30,.17,rgb(189,153,94));R(.16,-1.02,.26,.1,rgb(208,150,101));R(.35,-1.21,.09,.27,rgb(208,150,101));
   }else if(o.id%6==0){R(-.65,-1.6,.12,1.6,rgb(109,91,70));R(.54,-1.6,.12,1.6,rgb(109,91,70));R(-.8,-1.68,1.6,.64,rgb(232,193,108));R(-.74,-1.62,1.48,.52,rgb(50,70,83));if(size>18){std::string sign=o.id%3==0?"NO BRAKES":o.id%3==1?"NO REFUNDS":"HONK!";text(c,x-tw(sign,1)/2,y-int(size*1.45),sign,1,rgb(246,220,139));}}
   else if(g.track==0||g.track==2){Color leaf=g.track==2?rgb(66,96,99):rgb(43,101,62);R(-.09,-.85,.20,.85,rgb(107,77,52));oval(c,x,y-int(size*1.15),int(size*.47),int(size*.75),leaf);oval(c,x-int(size*.15),y-int(size*1.42),int(size*.27),int(size*.42),shade(leaf,1.35));}
   else if(g.track==3){R(-.09,-1.3,.23,1.3,rgb(66,122,78));R(-.39,-.97,.3,.18,rgb(66,122,78));R(-.4,-1.21,.13,.4,rgb(66,122,78));R(.1,-.63,.28,.17,rgb(84,143,78));R(.28,-.97,.13,.45,rgb(84,143,78));}
   else{R(-.08,-1.75,.15,1.75,rgb(111,119,133));R(-.12,-1.8,.6,.09,rgb(111,119,133));R(.35,-1.78,.21,.14,rgb(250,216,139));}
   continue;
  }
  auto &h=g.hazards[o.id];oval(c,x,y,int(size*.5),std::max(1,int(size*.11)),rgb(35,35,43));
  switch(h.kind){
   case Chicken:case Cow:{bool cow=h.kind==Cow;int sz=cow?size:int(size*.65);Color body=cow?rgb(232,229,217):rgb(255,238,201);oval(c,x,y-int(sz*.35),int(sz*.52),int(sz*.3),body);oval(c,x+int(sz*.36),y-int(sz*.64),int(sz*.22),int(sz*.25),body);R(.4,-.55,.2,.11,rgb(233,169,69));R(.3,-.75,.12,.11,cow?rgb(58,51,48):rgb(224,64,50));R(-.23,-.24,.07,.24,rgb(232,161,57));R(.12,-.24,.07,.24,rgb(232,161,57));if(cow)oval(c,x-int(sz*.15),y-int(sz*.41),int(sz*.23),int(sz*.16),rgb(57,53,61));break;}
   case Cone:poly(c,{{x,y-int(size*.96)},{x-int(size*.39),y},{x+int(size*.39),y}},rgb(234,106,46));R(-.25,-.43,.5,.11,rgb(246,232,190));R(-.48,-.12,.96,.12,rgb(49,43,46));break;
   case Peel:poly(c,{{x,y-int(size*.56)},{x-int(size*.48),y-int(size*.09)},{x+int(size*.12),y-int(size*.26)},{x+int(size*.48),y},{x+int(size*.13),y-int(size*.53)}},rgb(252,208,48));R(0,-.63,.12,.14,rgb(114,92,36));break;
   case Hay:oval(c,x,y-int(size*.35),int(size*.5),int(size*.39),rgb(191,146,71));oval(c,x,y-int(size*.35),int(size*.37),int(size*.29),rgb(221,180,88));R(-.12,-.7,.1,.68,rgb(119,85,43));break;
   case Police:patrolSprite(c,x,y,size*1.9,g.time);break;
   case Repair:R(-.46,-.62,.92,.62,rgb(38,74,73));R(-.40,-.55,.80,.49,rgb(111,213,144));R(-.16,-.46,.32,.32,rgb(235,242,214));R(-.30,-.37,.60,.14,rgb(235,242,214));R(-.08,-.55,.16,.49,rgb(235,242,214));break;
   default:R(-.4,-.62,.8,.6,rgb(33,77,103));R(-.36,-.57,.72,.51,rgb(63,206,196));R(-.28,-.51,.56,.37,rgb(35,103,124));if(size>11){poly(c,{{x,y-int(size*.54)},{x+int(size*.24),y-int(size*.35)},{x+int(size*.06),y-int(size*.35)},{x-int(size*.12),y-int(size*.09)},{x-int(size*.02),y-int(size*.35)},{x-int(size*.24),y-int(size*.35)}},rgb(255,236,126));}break;
  }
 }
 int px=SW/2+int(g.steer*16)+(g.shake>0?int(std::sin(g.time*65)*6):0),py=roadY(CameraBack);
 if(g.moon||g.track==4)py-=int(4+4*std::sin(g.time*4));
 carSprite(c,px,py+10,g.giant?150:126,g.car,g.steer,g.speed>10&&g.flash>0,g.giant);
 if(g.boost>0&&g.speed>g.c().top){for(int i=0;i<8;i++){int dx=int(hash(i,int(g.time*22))%80)-40;poly(c,{{px+dx-5,py+6},{px+dx+5,py+6},{px+dx,py+17+int(hash(i,7)%18)}},i&1?rgb(85,221,255):rgb(255,209,78));}}
 if(g.pursuit>0){
  // Police draw in a small rear-view display, not over the player's race lane.
  c.rect(16,60,156,71,rgb(21,29,43));c.frame(16,60,156,71,rgb(119,147,166));text(c,23,67,"REAR VIEW / POLICE",1,rgb(252,156,104));
  c.rect(24,80,140,43,rgb(64,72,84));c.line(34,121,78,80,rgb(214,213,187));c.line(154,121,109,80,rgb(214,213,187));
  int xx=94+int(clamp(g.patrolLane-g.x,-.8,.8)*38),yy=121-int(clamp(g.patrolGap/110,0,1)*15);
  patrolSprite(c,xx,yy,clamp(62-g.patrolGap*.28,30,62),g.time);
 }
 if(g.tireDamage>0){for(int i=0;i<6;i++){int sx=px+(i%2?-46:46)+int(hash(i,int(g.time*12))%17)-8;int sy=py+6+int(hash(i,19)%18);oval(c,sx,sy,3+i%3,2,rgb(136,126,124));}}

 if(g.shake>0&&g.damage>0){for(int i=0;i<3;i++){int dx=(i-1)*46+int((1-g.shake)*85*(i==1?1:-1)),dy=int((1-g.shake)*45);oval(c,px+dx,py-dy-35,7,3,rgb(206,199,179));}}
 if(g.track==2||g.track==5){for(int i=0;i<(g.track==2?80:45);i++){int xx=int(wrap(double(hash(i,8)%SW)+g.time*(g.track==2?11:68),SW)),yy=int(wrap(double(hash(i,9)%SH)+g.time*(g.track==2?28:160),SH));if(g.track==2)c.rect(xx,yy,2,2,rgb(232,239,236));else c.line(xx,yy,xx-4,yy+9,rgb(111,121,147));}}
 if(g.flash>0)c.tint(rgb(230,109,55),g.flash*.24);
}
inline std::string clockText(double t){char b[32];int q=int(std::max(t,0.)*10);std::snprintf(b,sizeof b,"%02d:%02d.%d",q/600,(q/10)%60,q%10);return b;}
inline void gauge(Canvas&c,int x,int y,int w,const std::string&label,double amount,Color color){text(c,x,y,label,1,rgb(184,200,216));c.rect(x,y+12,w,9,rgb(35,45,59));c.rect(x,y+12,int(w*clamp(amount,0,1)),9,color);c.frame(x,y+12,w,9,rgb(111,139,154));}
inline void hud(Canvas&c,const Race&g){
 Color cream=rgb(250,236,198),cyan=rgb(100,224,221),panel=rgb(18,25,39),muted=rgb(155,171,187),orange=rgb(255,186,82);
 c.rect(10,10,780,42,panel);c.rect(10,50,780,2,cyan);
 text(c,22,18,"POS",1,muted);text(c,22,30,std::to_string(g.place)+"/6",2,cream);text(c,111,18,"LAP",1,muted);text(c,111,30,std::to_string(std::min(g.laps+1,g.t().laps))+"/"+std::to_string(g.t().laps),2,cream);
 centered(c,18,g.t().name,2,cream);centered(c,37,clockText(g.time),1,muted);text(c,635,18,"TURBO",1,muted);c.rect(635,31,138,11,rgb(52,61,77));c.rect(635,31,int(138*g.boost/100),11,cyan);
 c.rect(0,390,800,60,panel);c.rect(0,390,800,2,rgb(78,115,137));gauge(c,14,404,118,"BUMPER",1-g.damage/100,orange);
 gauge(c,146,404,108,g.tireDamage>0?"FLAT TIRE":"TIRES",g.tireDamage>0?1-g.tireDamage/8:1,g.tireDamage>0?rgb(236,87,70):cyan);
 text(c,271,404,g.c().name,1,muted);text(c,272,419,std::to_string(int(g.speed*1.45)),3,cream);text(c,332,425,"KM/H",1,muted);
 gauge(c,400,404,142,"RACE PROGRESS",g.s/(g.t().length*g.t().laps),cyan);text(c,558,405,"SPACE TURBO",1,cream);text(c,558,422,"ESC PAUSE / H HORN",1,muted);
 if(g.pursuit>0){c.rect(316,59,168,20,panel);c.frame(316,59,168,20,rgb(231,82,70));centered(c,65,"POLICE PURSUIT",1,rgb(255,147,97));}
 if(g.nextStrip()<360){c.rect(289,85,222,28,panel);c.frame(289,85,222,28,orange);centered(c,92,"SPIKE STRIP AHEAD!",1,orange);centered(c,103,std::to_string(int(g.nextStrip()))+" M",1,cream);}
 if(g.cheated)text(c,658,70,"CHEAT RUN",1,orange);
 if(g.sayTime>0){c.rect(118,350,564,31,panel);c.rect(118,350,3,31,orange);text(c,130,356,"TRACKSIDE ANNOUNCER",1,orange);centered(c,369,g.message,1,cream);}
 if(g.countdown>0){c.rect(344,167,112,75,panel);centered(c,181,std::to_string(std::max(1,int(std::ceil(g.countdown)))),7,orange);}
}
}

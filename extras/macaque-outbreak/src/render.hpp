#pragma once
#include "game.hpp"
#include <cstring>
namespace outbreak {
using Color=uint32_t;
inline Color rgb(int r,int g,int b){return 0xff000000u|(uint32_t(std::clamp(r,0,255))<<16)|(uint32_t(std::clamp(g,0,255))<<8)|uint32_t(std::clamp(b,0,255));}
inline Color shade(Color c,double light){return rgb(int(((c>>16)&255)*light),int(((c>>8)&255)*light),int((c&255)*light));}
inline Color mix(Color a,Color b,double t){return rgb(int(((a>>16)&255)*(1-t)+((b>>16)&255)*t),int(((a>>8)&255)*(1-t)+((b>>8)&255)*t),int((a&255)*(1-t)+(b&255)*t));}
struct Canvas{
 int w,h;std::vector<Color> p;
 Canvas(int W=SW,int H=SH):w(W),h(H),p(W*H,0){}
 void clear(Color c){std::fill(p.begin(),p.end(),c);}
 void dot(int x,int y,Color c){if(x>=0&&y>=0&&x<w&&y<h)p[y*w+x]=c;}
 void rect(int x,int y,int W,int H,Color c){int l=std::max(0,x),r=std::min(w,x+W);if(r<=l)return;for(int j=std::max(0,y);j<std::min(h,y+H);j++)std::fill(p.begin()+j*w+l,p.begin()+j*w+r,c);}
 void frame(int x,int y,int W,int H,Color c){rect(x,y,W,1,c);rect(x,y+H-1,W,1,c);rect(x,y,1,H,c);rect(x+W-1,y,1,H,c);}
 void line(int x,int y,int X,int Y,Color c){int dx=std::abs(X-x),sx=x<X?1:-1,dy=-std::abs(Y-y),sy=y<Y?1:-1,err=dx+dy;for(;;){dot(x,y,c);if(x==X&&y==Y)break;int e=err*2;if(e>=dy){err+=dy;x+=sx;}if(e<=dx){err+=dx;y+=sy;}}}
 void tint(Color c,double t,int from=0,int to=SH){for(int y=std::max(0,from);y<std::min(h,to);y++)for(int x=0;x<w;x++)p[y*w+x]=mix(p[y*w+x],c,t);}
};
inline const std::array<uint8_t,7>& glyph(char c){
 static const std::array<std::array<uint8_t,7>,45> g={{
 {14,17,17,31,17,17,17},{30,17,17,30,17,17,30},{14,17,16,16,16,17,14},{30,17,17,17,17,17,30},
 {31,16,16,30,16,16,31},{31,16,16,30,16,16,16},{14,17,16,23,17,17,14},{17,17,17,31,17,17,17},
 {14,4,4,4,4,4,14},{7,2,2,2,18,18,12},{17,18,20,24,20,18,17},{16,16,16,16,16,16,31},
 {17,27,21,21,17,17,17},{17,25,21,19,17,17,17},{14,17,17,17,17,17,14},{30,17,17,30,16,16,16},
 {14,17,17,17,21,18,13},{30,17,17,30,20,18,17},{15,16,16,14,1,1,30},{31,4,4,4,4,4,4},
 {17,17,17,17,17,17,14},{17,17,17,17,17,10,4},{17,17,17,21,21,21,10},{17,17,10,4,10,17,17},
 {17,17,10,4,4,4,4},{31,1,2,4,8,16,31},
 {14,17,19,21,25,17,14},{4,12,4,4,4,4,14},{14,17,1,2,4,8,31},{30,1,1,14,1,1,30},
 {2,6,10,18,31,2,2},{31,16,16,30,1,1,30},{14,16,16,30,17,17,14},{31,1,2,4,8,8,8},
 {14,17,17,14,17,17,14},{14,17,17,15,1,1,14},
 {0,0,0,0,0,0,0},{0,0,0,31,0,0,0},{0,4,4,0,4,4,0},{0,0,0,0,0,4,4},
 {1,2,2,4,8,8,16},{0,4,4,31,4,4,0},{4,4,4,4,4,0,4},{14,17,1,6,4,0,4},{16,8,4,2,4,8,16}
 }};
 if(c>='a'&&c<='z')c-=32;
 if(c>='A'&&c<='Z')return g[c-'A'];
 if(c>='0'&&c<='9')return g[26+c-'0'];
 switch(c){case ' ':return g[36];case '-':return g[37];case ':':return g[38];case '.':return g[39];case '/':return g[40];case '+':return g[41];case '!':return g[42];case '?':return g[43];case '>':return g[44];default:return g[36];}
}
inline int tw(const std::string&s,int scale){return int(s.size())*6*scale-scale;}
inline void text(Canvas&c,int x,int y,const std::string&s,int scale,Color col){for(char ch:s){if(ch=='\n'){y+=9*scale;continue;}auto&g=glyph(ch);for(int j=0;j<7;j++)for(int i=0;i<5;i++)if(g[j]&(1<<(4-i)))c.rect(x+i*scale,y+j*scale,scale,scale,col);x+=6*scale;}}
inline void centered(Canvas&c,int y,const std::string&s,int scale,Color col){text(c,(c.w-tw(s,scale))/2,y,s,scale,col);}
inline std::string num(int x){return std::to_string(x);}
inline uint32_t hash(int x,int y,int z=0){uint32_t h=uint32_t(x)*374761393u+uint32_t(y)*668265263u+uint32_t(z)*2246822519u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
struct Art {
 std::array<Canvas,6>walls={Canvas(64,64),Canvas(64,64),Canvas(64,64),Canvas(64,64),Canvas(64,64),Canvas(64,64)};
 std::array<Canvas,int(Kind::Count)*2>sprites;
 Art(){
 for(int k=0;k<6;k++){auto&t=walls[k];for(int y=0;y<64;y++)for(int x=0;x<64;x++){
  int noise=int(hash(x,y,k)%15)-7;Color col=rgb(65+noise,76+noise,74+noise);
  if(k==1)col=rgb(86+noise,77+noise,66+noise);
  if(k==2)col=rgb(57+noise,75+noise,85+noise);
  if(k<3){if(x<2||x>61||y%32<2)col=rgb(28,35,36);if(x==3||y%32==2)col=rgb(109,120,111);if((x==6||x==57)&&(y==7||y==25||y==39||y==57))col=rgb(173,170,142);if(x%8==4&&y>8&&y<26)col=shade(col,.92);if(y>45&&hash(x/5,y/4,k)%9==0)col=mix(col,rgb(45,36,33),.42);}
  else if(k==3){col=rgb(79+noise,89+noise,88+noise);if(x<4||x>59||y<4||y>59||x==31||x==32)col=rgb(25,34,37);if(y>=7&&y<=12)col=((x+y)/6)%2?rgb(179,137,47):rgb(31,38,38);if(y>=47&&y<57&&x>=48&&x<55)col=rgb(80,211,139);}
  else if(k==4){col=rgb(71+noise,80+noise,77+noise);if(x<2||x>61||y%32<2)col=rgb(30,36,37);if(y>49&&x>=45&&x<50)col=rgb(134,116,68);}
  else{col=rgb(59+noise,64+noise,65+noise);if(y%16<2||x%32<2)col=rgb(27,34,35);if(y>27&&y<39)col=rgb(75+noise,64+noise,48+noise);}
  t.dot(x,y,col);
 }}
 for(int k=0;k<9;k++)for(int f=0;f<2;f++){auto&t=sprites[k*2+f];t=Canvas(48,64);auto r=[&](int x,int y,int w,int h,Color c){t.rect(x,y,w,h,c);};
  auto dark=rgb(27,35,36),steel=rgb(91,111,113),light=rgb(173,199,185),red=rgb(180,55,53),amber=rgb(214,158,66),green=rgb(110,210,141);
  if(k<=2){bool big=k==2,runner=k==1;int l=big?8:runner?13:12;Color coat=big?rgb(79,101,95):runner?rgb(124,79,47):rgb(126,143,134),skin=big?steel:runner?rgb(156,159,95):rgb(122,153,110);
   // Silhouette, boots, animated legs, torn uniform, angular head and red eyes.
   r(l,13,48-2*l,31,dark);r(l+2,15,44-2*l,27,coat);r(l+3,16,4,26,shade(coat,.7));r(22,18,4,23,dark);
   r(16,4,16,17,dark);r(18,3,12,2,skin);r(18,5,12,13,skin);r(17,8,2,8,skin);r(29,8,2,8,shade(skin,.6));r(19,9,3,2,red);r(26,9,3,2,red);r(21,14,7,3,dark);r(23,14,3,1,light);
   r(l-5,19+f*2,7,18,dark);r(l-4,20+f*2,5,14,coat);r(l-4,34+f*2,5,5,skin);r(41-l,17+(1-f)*2,8,22,dark);r(42-l,18+(1-f)*2,6,14,coat);r(42-l,32+(1-f)*2,6,6,skin);
   r(14,43,9,15+(1-f)*3,dark);r(25,43,9,15+f*3,dark);r(15,44,7,12+(1-f)*3,shade(coat,.5));r(26,44,7,12+f*3,shade(coat,.5));r(12,57+(1-f)*3,11,4,dark);r(25,57+f*3,11,4,dark);
   if(big){r(7,16,9,11,steel);r(32,16,9,11,steel);r(18,2,12,4,steel);r(17,7,14,7,dark);r(19,9,10,2,red);r(15,23,18,5,steel);r(21,31,6,5,red);}
   else{r(26,23,5,9,shade(red,.55));r(16,20,4,3,light);
      // Uneven shaded cloth, weathered face, tears and staggered shoulder shape.
      r(18,5,3,3,shade(skin,.68));r(27,5,3,3,shade(skin,.77));r(18,12,3,4,shade(skin,.68));r(27,12,3,4,shade(skin,.72));r(22,10,3,3,shade(skin,1.16));
      r(18,7,3,1,dark);r(26,7,4,1,dark);r(20,15,2,1,light);r(27,15,1,1,light);
      r(l+1,14,4,2,dark);r(43-l,14,4,3,dark);r(l+2,19,2,18,shade(coat,.62));r(32,20,2,18,shade(coat,.55));
      r(15,37,6,2,shade(coat,.48));r(27,38,4,2,shade(coat,.48));r(19,24,2,3,shade(coat,1.22));r(19,29,2,2,shade(coat,1.22));}
  }else if(k==3||k==4){r(7,39,34,19,dark);r(9,40,30,16,k==3?rgb(80,115,56):rgb(129,72,46));for(int i=0;i<5;i++){r(12+i*5,42,3,10,amber);r(12+i*5,41,3,2,light);}r(8,55,32,2,steel);}
  else if(k==5){r(7,35,34,24,dark);r(9,37,30,20,light);r(20,40,8,14,red);r(16,44,16,6,red);}
  else if(k==6){r(7,33,34,25,dark);r(9,35,30,21,green);r(12,39,10,13,steel);r(26,39,10,3,dark);r(26,45,7,2,dark);r(9,54,30,2,shade(green,.55));}
  else if(k==7){r(3,44,39,8,dark);r(5,45,36,5,steel);r(8,51,12,4,rgb(132,81,48));r(29,41,10,4,dark);r(38,43,6,7,dark);}
  else{r(6,2,36,62,dark);r(9,4,30,55,steel);r(12,9,24,23,rgb(15,37,34));r(14,12,20,2,green);r(14,17,14,2,green);r(14,22,17,2,green);r(12,36,24,8,dark);r(16,38,15,3,amber);r(10,48,28,10,shade(steel,.65));}
 }
 for(int f=0;f<2;f++){
  auto set=[&](Kind k,Kind base,Color tint){auto&t=sprites[int(k)*2+f];t=sprites[int(base)*2+f];for(auto&c:t.p)if(c)c=mix(c,tint,.37);return &t;};
  auto*crawler=set(Kind::Crawler,Kind::Runner,rgb(134,166,75));crawler->rect(6,35,36,12,rgb(41,62,28));crawler->rect(9,35,30,8,rgb(121,156,67));crawler->rect(7,40+f*2,8,12,rgb(72,91,42));crawler->rect(33,40+(1-f)*2,8,12,rgb(72,91,42));
  auto*spitter=set(Kind::Spitter,Kind::Walker,rgb(64,152,82));spitter->rect(16,18,16,13,rgb(38,77,43));spitter->rect(18,19,12,9,rgb(145,232,79));spitter->rect(19,11,10,3,rgb(173,255,100));
  auto*brute=set(Kind::Brute,Kind::Warden,rgb(155,78,45));brute->rect(4,15,13,16,rgb(80,51,37));brute->rect(31,15,13,16,rgb(80,51,37));brute->rect(5,16,12,4,rgb(229,138,61));brute->rect(31,16,12,4,rgb(229,138,61));brute->rect(15,24,18,14,rgb(103,63,42));brute->rect(21,28,6,6,rgb(245,149,41));
  auto*overseer=set(Kind::Overseer,Kind::Warden,rgb(81,66,151));overseer->rect(13,1,22,18,rgb(46,31,62));overseer->rect(15,2,18,5,rgb(125,97,175));overseer->rect(16,8,16,3,rgb(242,71,180));overseer->rect(6,18,10,13,rgb(96,74,139));overseer->rect(32,18,10,13,rgb(96,74,139));overseer->rect(17,25,14,13,rgb(52,34,81));overseer->rect(20,27,8,8,rgb(224,77,208));
  auto*smg=set(Kind::SMG,Kind::Scatter,rgb(72,104,119));smg->rect(14,48,7,12,rgb(36,48,55));smg->rect(6,43,28,5,rgb(110,133,139));
  auto*plasma=set(Kind::Plasma,Kind::Scatter,rgb(75,172,171));plasma->rect(8,42,30,5,rgb(77,227,211));plasma->rect(18,47,13,10,rgb(25,59,62));
  set(Kind::SMGAmmo,Kind::Ammo,rgb(65,116,174));auto*cells=set(Kind::PlasmaAmmo,Kind::Shells,rgb(50,166,160));for(int i=0;i<4;i++)cells->rect(12+i*6,42,4,10,rgb(99,240,215));
  auto*fuse=set(Kind::Fuse,Kind::Card,rgb(207,139,58));fuse->rect(11,37,26,19,rgb(73,54,37));fuse->rect(16,39,16,14,rgb(240,177,60));fuse->rect(20,41,8,10,rgb(255,233,140));
  auto*magnum=set(Kind::Magnum,Kind::Scatter,rgb(185,152,114));magnum->rect(8,42,29,7,rgb(175,161,134));magnum->rect(14,49,8,11,rgb(67,43,32));magnum->rect(22,45,9,7,rgb(71,67,62));
  auto*carbine=set(Kind::Carbine,Kind::Scatter,rgb(93,132,76));carbine->rect(4,44,40,6,rgb(109,131,84));carbine->rect(18,49,8,10,rgb(42,53,44));carbine->rect(25,41,12,3,rgb(69,86,67));
  auto*arc=set(Kind::ArcGun,Kind::Plasma,rgb(138,93,208));arc->rect(10,41,29,5,rgb(196,129,250));arc->rect(17,46,15,10,rgb(47,27,75));
  auto*launch=set(Kind::Launcher,Kind::Scatter,rgb(164,103,59));launch->rect(3,38,42,12,rgb(114,94,53));launch->rect(6,40,35,6,rgb(171,145,82));launch->rect(36,36,8,16,rgb(48,43,31));launch->rect(13,49,8,11,rgb(65,57,44));
  set(Kind::MagnumAmmo,Kind::Ammo,rgb(178,125,64));set(Kind::CarbineAmmo,Kind::Ammo,rgb(78,129,68));auto*arcs=set(Kind::ArcAmmo,Kind::Shells,rgb(128,84,185));for(int i=0;i<4;i++)arcs->rect(12+i*6,42,4,10,rgb(209,143,249));
  auto*rockets=set(Kind::Rockets,Kind::Ammo,rgb(173,77,41));for(int i=0;i<3;i++){rockets->rect(12+i*8,37,5,16,rgb(157,102,50));rockets->rect(13+i*8,35,3,3,rgb(237,149,51));}
  auto*hatch=set(Kind::SecretExit,Kind::Exit,rgb(118,75,174));hatch->rect(12,9,24,23,rgb(36,22,61));hatch->rect(14,12,20,3,rgb(212,123,244));hatch->rect(17,18,14,10,rgb(166,83,221));
 }
 }
};
inline void drawMap(Canvas&c,const Game&g){
 const int size=8,x=SW-MW*size-12,y=12; c.rect(x-4,y-4,MW*size+8,MH*size+8,rgb(10,17,18));
 std::array<bool,MW*MH> known{};std::queue<std::pair<int,int>> q;q.push({int(g.x),int(g.y)});known[int(g.y)*MW+int(g.x)]=true;
 while(!q.empty()){auto [i,j]=q.front();q.pop();for(auto [dx,dy]:std::array<std::pair<int,int>,4>{{{1,0},{-1,0},{0,1},{0,-1}}}){int X=i+dx,Y=j+dy;if(X<0||Y<0||X>=MW||Y>=MH||known[Y*MW+X]||g.world.get(X,Y)=='#'||g.world.get(X,Y)=='S')continue;known[Y*MW+X]=true;q.push({X,Y});}}
 for(int j=0;j<MH;j++)for(int i=0;i<MW;i++){char t=known[j*MW+i]?g.world.get(i,j):'#';c.rect(x+i*size,y+j*size,size-1,size-1,t=='.'?rgb(66,87,81):t=='D'?rgb(164,121,54):rgb(29,40,41));}
 for(auto&e:g.world.entities)if(e.alive&&e.kind!=Kind::Card&&e.kind!=Kind::SecretExit&&!enemy(e.kind)&&known[int(e.y)*MW+int(e.x)])c.rect(x+int(e.x*size)-1,y+int(e.y*size)-1,3,3,e.kind==Kind::Exit?rgb(209,186,91):rgb(111,192,139));
 int X=x+int(g.x*size),Y=y+int(g.y*size);c.rect(X-2,Y-2,5,5,rgb(255,234,168));c.line(X,Y,X+int(std::cos(g.a)*9),Y+int(std::sin(g.a)*9),rgb(255,234,168));
}
inline void weapon(Canvas&c,const Game&g){
 const int x=320+int(std::sin(g.bob)*g.step*7),y=VIEW-14+int(std::sin(g.bob*2)*g.step*3)+int(g.shot*13)+(g.reload>0?int(18*std::sin(g.reload*PI)):0);
 auto dark=rgb(24,29,30),metal=rgb(80,91,92),edge=rgb(136,152,147),hand=rgb(142,107,83),glove=rgb(45,49,43);
 if(g.stats.weapon==1){c.rect(x-37,y-12,74,38,glove);c.rect(x-26,y-22,54,31,hand);c.rect(x-15,y-38,30,52,dark);c.rect(x-12,y-44,24,40,metal);c.rect(x-10,y-42,20,4,edge);c.rect(x-7,y-42,14,29,rgb(40,47,49));c.rect(x-3,y-46,6,3,edge);c.rect(x-19,y-7,38,15,dark);}
 else if(g.stats.weapon==2){c.rect(x-54,y-8,108,36,glove);c.rect(x-39,y-20,78,24,hand);c.rect(x-23,y-42,46,51,dark);c.rect(x-18,y-45,36,35,metal);c.rect(x-13,y-48,11,31,edge);c.rect(x+2,y-48,11,31,edge);c.rect(x-12,y-47,9,27,dark);c.rect(x+3,y-47,9,27,dark);for(int i=0;i<4;i++)c.rect(x-21,y-10-i*5,42,3,rgb(110,73,47));}
 else if(g.stats.weapon==3){c.rect(x-50,y-9,100,30,glove);c.rect(x-30,y-24,60,24,hand);c.rect(x-22,y-38,44,48,dark);c.rect(x-18,y-43,36,35,metal);c.rect(x-12,y-54,24,24,dark);c.rect(x-9,y-52,18,17,edge);for(int i=0;i<4;i++)c.rect(x-17,y-30+i*5,34,2,dark);c.rect(x-4,y-58,8,5,edge);}
 else if(g.stats.weapon==4){c.rect(x-62,y-8,124,28,glove);c.rect(x-45,y-23,90,24,hand);c.rect(x-36,y-42,72,52,dark);c.rect(x-30,y-48,60,39,metal);c.rect(x-18,y-55,36,29,rgb(22,48,53));c.rect(x-13,y-53,26,21,rgb(62,183,172));c.rect(x-8,y-51,16,13,rgb(149,255,227));for(int i=0;i<3;i++){c.rect(x-30,y-38+i*9,12,4,rgb(81,218,190));c.rect(x+18,y-38+i*9,12,4,rgb(81,218,190));}}
 else if(g.stats.weapon==5){c.rect(x-42,y-11,84,34,glove);c.rect(x-28,y-21,56,29,hand);c.rect(x-19,y-44,38,57,dark);c.rect(x-16,y-48,32,34,rgb(150,143,125));c.rect(x-11,y-67,22,34,metal);c.rect(x-8,y-65,16,29,edge);c.rect(x-5,y-64,10,10,dark);c.rect(x-15,y-37,30,13,rgb(113,104,91));for(int i=0;i<3;i++)c.rect(x-11+i*8,y-36,3,11,dark);}
 else if(g.stats.weapon==6){c.rect(x-57,y-8,114,32,glove);c.rect(x-37,y-22,74,24,hand);c.rect(x-27,y-48,54,58,dark);c.rect(x-23,y-51,46,39,rgb(88,105,69));c.rect(x-11,y-71,22,33,metal);c.rect(x-6,y-69,12,27,dark);c.rect(x-4,y-74,8,6,edge);for(int i=0;i<5;i++)c.rect(x-20,y-43+i*6,40,2,dark);c.rect(x+17,y-33,11,17,rgb(58,68,46));}
 else if(g.stats.weapon==7){c.rect(x-61,y-7,122,29,glove);c.rect(x-46,y-22,92,24,hand);c.rect(x-42,y-39,84,49,dark);c.rect(x-37,y-44,74,35,rgb(78,60,105));c.rect(x-34,y-58,15,26,rgb(129,93,171));c.rect(x+19,y-58,15,26,rgb(129,93,171));c.rect(x-30,y-56,8,17,rgb(203,130,249));c.rect(x+22,y-56,8,17,rgb(203,130,249));c.rect(x-13,y-45,26,21,rgb(44,30,65));c.rect(x-8,y-42,16,16,rgb(168,94,228));if(g.blast>0&&g.blastWeapon==7){c.line(x-26,y-58,x-9,y-70,rgb(238,182,255));c.line(x-9,y-70,x+9,y-59,rgb(248,219,255));c.line(x+9,y-59,x+26,y-58,rgb(238,182,255));}}
 else{c.rect(x-68,y-8,136,35,glove);c.rect(x-50,y-20,100,24,hand);c.rect(x-40,y-57,80,73,dark);c.rect(x-34,y-61,68,53,rgb(109,101,52));c.rect(x-31,y-65,62,28,edge);c.rect(x-25,y-61,50,23,dark);c.rect(x-20,y-59,40,18,rgb(53,57,42));c.rect(x-28,y-31,56,7,rgb(214,146,54));c.rect(x-11,y-19,22,24,rgb(73,59,37));}
 double total=fireDelay(g.stats.weapon);if(g.shotWeapon==g.stats.weapon&&g.shot>total-.085){int yy=y-51;Color flash=g.stats.weapon==4?rgb(111,255,220):g.stats.weapon==7?rgb(210,133,255):rgb(252,213,100);c.rect(x-6,yy-17,12,28,flash);c.rect(x-16,yy-7,32,9,flash);c.rect(x-4,yy-9,8,15,rgb(255,249,205));}
}
inline void scene(Canvas&c,const Game&g,const Art&art){
 std::array<double,SW> depth{};double ca=std::cos(g.a),sa=std::sin(g.a),px=-sa*.69,py=ca*.69;
 const std::array<Color,9> colors={rgb(91,109,102),rgb(124,94,67),rgb(67,105,139),rgb(153,92,51),rgb(130,107,90),rgb(58,139,75),rgb(162,91,53),rgb(63,128,172),rgb(48,129,133)};
 int theme=g.world.theme;Color tint=colors.at(theme);double amb=theme==2?.43:theme==1?.54:theme==6?.52:theme==7?.58:.66;
 for(int y=0;y<VIEW;y++){
   double row=std::abs(y-VIEW/2.0)+.5,d=VIEW/(row*2);double fx=g.x+d*(ca-px),fy=g.y+d*(sa-py),sx=2*d*px/SW,sy=2*d*py/SW;
   for(int x=0;x<SW;x++,fx+=sx,fy+=sy){
     int ix=int(std::floor(fx)),iy=int(std::floor(fy));double u=fx-ix,v=fy-iy;
     Color col=y>VIEW/2?(((ix+iy)&1)?rgb(66,69,62):rgb(75,78,70)):rgb(46,56,56);
     if(g.level>=3){
       col=mix(col,tint,.40);
       if(y>VIEW/2&&theme==8&&int((u+v)*12+g.time*2)%5==0)col=mix(col,rgb(84,160,162),.35);
       if(y>VIEW/2&&theme==5&&hash(ix,iy)%3==0)col=mix(col,rgb(45,79,39),.42);
       if(y>VIEW/2&&theme==6&&(ix+iy)%4==0&&v<.17)col=mix(col,rgb(220,158,46),.55);
     }
     if(u<.027||v<.027)col=shade(col,.65);
     if(y<VIEW/2&&ix%3==0&&u>.35&&u<.65&&v>.18&&v<.82)col=rgb(127,153,138);
     double cone=std::max(0.,1-std::abs(x-SW*.5)/(SW*.55));
     double lum=clamp((amb+(g.flashlight?.65*cone:0))/(1+d*.18),.13,1.15);c.p[y*SW+x]=shade(col,lum);
   }
 }
 for(int x=0;x<SW;x++){
   double cam=2.0*x/SW-1,dx=ca+px*cam,dy=sa+py*cam;Ray r=cast(g.world,g.x,g.y,dx,dy);depth[x]=r.d;
   double H=VIEW/r.d;int y0=std::max(0,int(VIEW*.5-H*.5)),y1=std::min(VIEW-1,int(VIEW*.5+H*.5));int k=r.wall=='D'?3:r.wall=='S'?4:((r.x+r.y)%5==0?5:theme%3);
   const auto&tex=art.walls[k];int u=std::clamp(int(r.u*64),0,63);double cone=std::max(0.,1-std::abs(cam)),illum=clamp((amb+(g.flashlight?.75*cone:0))/(1+r.d*.18)*(r.side?.78:1),.12,1.2);
   for(int y=y0;y<=y1;y++){int v=std::clamp(int((y-(VIEW*.5-H*.5))/H*64),0,63);Color color=tex.p[v*64+u];
    if(g.level>=3&&r.wall!='D'){
      color=mix(color,tint,.39);
      if(r.wall!='S'){
       if(theme==2&&v%16<2)color=rgb(137,156,169);
       if(theme==3&&u>41&&u<56)color= v%16<3?rgb(77,56,43):rgb(137,89,54);
       if(theme==4&&u>7&&u<57&&v>9&&v<48&&(r.x+r.y)%3==0)color=v%8<2?rgb(56,45,35):rgb(116+int(hash(u/5,v/8)%35),91,68);
       if(theme==5&&u>5&&u<59&&v>8&&v<51&&(r.x+r.y)%3==0)color=hash(u/3,v/3)%5==0?rgb(115,170,67):rgb(43,88+int(hash(u/5,v/4)%32),48);
       if(theme==6&&u>27&&u<35&&v>5&&v<58)color=v%12<3?rgb(72,51,39):rgb(224,130,42);
       if(theme==7&&v>43&&hash(u/3,v/3)%3==0)color=mix(color,rgb(173,209,224),.62);
       if(theme==8&&v>43)color=v%8==0?rgb(79,140,149):mix(color,rgb(25,77,84),.55);
      }
    }
    c.p[y*SW+x]=shade(color,illum);}
 }
 std::vector<const Entity*> list;for(const auto&e:g.world.entities)if(e.alive)list.push_back(&e);std::sort(list.begin(),list.end(),[&](auto*a,auto*b){return dist(g.x,g.y,a->x,a->y)>dist(g.x,g.y,b->x,b->y);});
 for(auto*e:list){double ox=e->x-g.x,oy=e->y-g.y,z=ca*ox+sa*oy,lateral=-sa*ox+ca*oy;if(z<.25)continue;
  double size=enemy(e->kind)?(e->kind==Kind::Overseer?1.24:e->kind==Kind::Brute?1.13:e->kind==Kind::Warden?1.0:e->kind==Kind::Crawler?.52:.87):(e->kind==Kind::Exit||e->kind==Kind::SecretExit)?1.:.60;
  int H=std::min(VIEW*3,int(VIEW/z*size)),W=H*48/64;if(H<1||W<1)continue;double mid=SW/2.+lateral/z/.69*SW/2.;
  int x0=int(mid-W*.5),base=int(VIEW/2.+VIEW/(2*z)),y0=base-H;
  const auto&s=art.sprites[int(e->kind)*2+(int(e->phase*6)%2)];double lum=clamp((amb+(g.flashlight?.55:0))/(1+z*.13),.18,1.1);
  for(int X=std::max(0,x0);X<std::min(SW,x0+W);X++){if(z>=depth[X])continue;int u=(X-x0)*48/W;
    for(int Y=std::max(0,y0);Y<std::min(VIEW,y0+H);Y++){int v=(Y-y0)*64/H;Color col=s.p[v*48+u];if(col)c.p[Y*SW+X]=e->flash>0?mix(shade(col,lum),rgb(255,224,180),.42):shade(col,lum);}}
 }
 if(g.blast>0&&g.blastWeapon==8){
  double ox=g.impactX-g.x,oy=g.impactY-g.y,z=ca*ox+sa*oy,lateral=-sa*ox+ca*oy;
  if(z>.15&&visible(g.world,g.x,g.y,g.impactX,g.impactY)){
   int mid=int(SW/2.+lateral/z/.69*SW/2.),cy=VIEW/2;
   double growth=clamp((.35-g.blast)/.35,0,1);
   int radius=std::clamp(int((.3+.75*growth)*VIEW/z),8,160);
   for(int X=std::max(0,mid-radius);X<std::min(SW,mid+radius);X++)if(z<depth[X]+.12)for(int Y=std::max(0,cy-radius);Y<std::min(VIEW,cy+radius);Y++){
    double d=std::hypot(double(X-mid),double(Y-cy))/radius;double noise=double(hash(X/3,Y/3,int(growth*8))%100)/100.;
    if(d+noise*.22<1){Color col=d<.35?rgb(255,235,136):d<.65?rgb(247,158,50):rgb(142,67,30);c.p[Y*SW+X]=mix(c.p[Y*SW+X],col,.85*(1-growth*.55));}
   }
  }
 }
 weapon(c,g);
 if(g.blast>0)c.tint(g.blastWeapon==7?rgb(164,92,245):rgb(244,147,48),g.blast*.45,0,VIEW);
 if(g.damage>0)c.tint(rgb(172,26,24),g.damage*.48,0,VIEW);
 Color white=rgb(204,220,197),gold=rgb(222,176,86);
 c.rect(316,VIEW/2,3,1,white);c.rect(322,VIEW/2,3,1,white);c.rect(320,VIEW/2-4,1,3,white);c.rect(320,VIEW/2+2,1,3,white);
 if(g.noticeTime>0){int w=tw(g.notice,1)+14;c.rect((SW-w)/2,7,w,15,rgb(19,28,27));centered(c,11,g.notice,1,gold);}
 auto r=cast(g.world,g.x,g.y,ca,sa);std::string action;if(r.d<1.5&&r.wall=='D')action="E / OPEN BULKHEAD";for(auto&e:g.world.entities)if(e.alive&&(e.kind==Kind::Exit||e.kind==Kind::SecretExit)&&dist(g.x,g.y,e.x,e.y)<1.7&&visible(g.world,g.x,g.y,e.x,e.y))action=e.kind==Kind::SecretExit?"E / HIDDEN HATCH":"E / ACCESS LIFT";
 if(!action.empty()){c.rect(220,VIEW-77,200,16,rgb(13,23,23));centered(c,VIEW-73,action,1,white);}
 c.rect(0,VIEW,SW,SH-VIEW,rgb(20,30,31));c.rect(0,VIEW,SW,2,rgb(109,129,117));
 auto label=rgb(139,163,148),value=rgb(235,230,192);
 text(c,12,VIEW+8,"HEALTH",1,label);text(c,12,VIEW+20,num(g.stats.health),3,g.stats.health<30?rgb(225,83,72):value);c.frame(81,VIEW+22,86,12,rgb(93,112,104));c.rect(83,VIEW+24,int(82*g.stats.health/100.),8,g.stats.health<30?rgb(201,67,59):rgb(100,166,113));
 text(c,183,VIEW+8,num(g.stats.weapon)+" / "+weaponName(g.stats.weapon),1,label);text(c,183,VIEW+20,(g.infinite?"INF":num(g.ammoClip())+"/"+num(g.ammoReserve())),3,value);
 text(c,352,VIEW+8,"CLEARANCE",1,label);text(c,352,VIEW+20,g.card?"CARD FOUND":"NO CARD",2,g.card?rgb(113,211,137):gold);if(g.world.powerRequired)text(c,352,VIEW+40,"FUSES "+num(g.fuses)+"/"+num(g.world.powerRequired),1,g.fuses==g.world.powerRequired?rgb(113,211,137):gold);
 text(c,511,VIEW+8,"NEUTRALIZED",1,label);text(c,511,VIEW+22,num(g.stats.kills),3,value);text(c,577,VIEW+24,"S:"+num(g.stats.secrets),1,label);
 text(c,8,VIEW-19,g.world.title,1,white);if(g.map)drawMap(c,g);
 else for(auto&e:g.world.entities)if(e.alive&&boss(e.kind)&&visible(g.world,g.x,g.y,e.x,e.y)&&dist(g.x,g.y,e.x,e.y)<8){int max=e.kind==Kind::Overseer?32:e.kind==Kind::Brute?18:10;const char*name=e.kind==Kind::Overseer?"OVERSEER":e.kind==Kind::Brute?"BRUTE":"WARDEN";c.rect(228,29,184,25,rgb(19,28,27));centered(c,32,name,1,gold);c.frame(235,43,170,7,rgb(135,99,78));c.rect(236,44,int(168.*clamp(double(e.hp)/max,0,1)),5,rgb(194,60,52));break;}
 if(g.god||g.infinite)text(c,8,VIEW-10,"CHEATS ACTIVE",1,gold);
}
inline void writePPM(const Canvas&c,const std::string&file){std::ofstream out(file,std::ios::binary);out<<"P6\n"<<c.w<<" "<<c.h<<"\n255\n";for(auto p:c.p){char b[3]={char(p>>16),char(p>>8),char(p)};out.write(b,3);}}
}

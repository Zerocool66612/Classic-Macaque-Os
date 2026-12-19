#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <queue>
#include <random>
#include <string>
#include <vector>
namespace outbreak {
constexpr int MW=28,MH=22,SW=640,SH=360,VIEW=307;
constexpr double PI=3.14159265358979323846;
inline double dist(double ax,double ay,double bx,double by){return std::hypot(ax-bx,ay-by);}
inline double clamp(double n,double a,double b){return std::max(a,std::min(b,n));}
inline double wrap(double a){while(a>PI)a-=2*PI;while(a<-PI)a+=2*PI;return a;}
enum class Kind { Walker,Runner,Warden,Ammo,Shells,Med,Card,Scatter,Exit };
inline bool enemy(Kind k){return k==Kind::Walker||k==Kind::Runner||k==Kind::Warden;}
struct Entity {Kind kind; double x,y; int hp=1; bool alive=true,alert=false; double cooldown=0,flash=0,phase=0;};
struct World {
 std::array<std::string,MH> tiles{};std::vector<Entity> entities;std::string title,brief;double sx=2.5,sy=2.5,angle=0;int secrets=0;
 char get(int x,int y)const{return x<0||y<0||x>=MW||y>=MH?'#':tiles[y][x];}
 bool solid(int x,int y)const{return get(x,y)!='.';}
 bool solid(double x,double y)const{return solid(int(std::floor(x)),int(std::floor(y)));}
 void room(int x,int y,int w,int h){for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++)if(i>0&&j>0&&i<MW-1&&j<MH-1)tiles[j][i]='.';}
 void hall(int x,int y,int X,int Y){while(x!=X){room(x,y,1,1);x+=X>x?1:-1;}while(y!=Y){room(x,y,1,1);y+=Y>y?1:-1;}room(x,y,1,1);}
 void door(int x,int y,char c='D'){tiles[y][x]=c;if(c=='S')secrets++;}
 void put(Kind k,int x,int y){entities.push_back({k,x+.5,y+.5,k==Kind::Walker?2:k==Kind::Runner?3:k==Kind::Warden?10:1});}
};
inline World makeWorld(int n){
 World w;for(auto& row:w.tiles)row=std::string(MW,'#');
 if(n==0){
 w.title="01 / LOCKDOWN";w.brief="Find the green clearance card. Reach the containment lift.";
 w.sx=3.5;w.sy=4.5;w.angle=0;
 w.room(2,2,6,6);w.room(11,2,6,6);w.room(20,2,6,7);w.room(2,12,7,7);w.room(12,12,6,7);w.room(21,13,5,6);
 w.hall(7,4,11,4);w.door(9,4);w.hall(16,5,20,5);w.door(18,5);w.hall(5,7,5,12);w.door(5,10);w.hall(8,15,12,15);w.door(10,15);
 w.hall(14,7,14,12);w.door(14,10);w.hall(17,16,21,16);w.door(19,16);w.hall(23,8,23,13);w.door(23,11);
 w.room(9,18,2,3);w.room(8,17,1,1);w.door(9,17,'S');
 w.put(Kind::Walker,13,4);w.put(Kind::Walker,23,4);w.put(Kind::Walker,23,7);w.put(Kind::Walker,6,15);w.put(Kind::Runner,15,15);w.put(Kind::Walker,24,17);
 w.put(Kind::Ammo,6,3);w.put(Kind::Ammo,15,6);w.put(Kind::Med,3,16);w.put(Kind::Card,23,3);w.put(Kind::Med,13,17);w.put(Kind::Scatter,10,19);w.put(Kind::Shells,9,20);w.put(Kind::Exit,24,14);
 }else if(n==1){
 w.title="02 / CONTAINMENT";w.brief="Recover the security card from the specimen ward. Find the service lift.";
 w.sx=3.5;w.sy=17.5;w.angle=-PI/2;
 w.room(2,14,6,6);w.room(2,3,6,7);w.room(11,2,6,6);w.room(20,2,6,7);w.room(11,12,6,8);w.room(20,13,6,7);w.room(9,9,3,2);
 w.hall(5,14,5,9);w.door(5,11);w.hall(7,6,11,6);w.door(9,6);w.hall(16,5,20,5);w.door(18,5);w.hall(23,8,23,13);w.door(23,10);w.hall(7,17,11,17);w.door(9,17);w.hall(16,16,20,16);w.door(18,16);w.hall(14,7,14,12);w.door(14,9);w.hall(11,10,14,10);
 w.room(3,10,2,3);w.door(4,13,'S');
 w.put(Kind::Walker,5,5);w.put(Kind::Runner,6,8);w.put(Kind::Walker,13,4);w.put(Kind::Runner,15,6);w.put(Kind::Walker,22,4);w.put(Kind::Runner,23,7);w.put(Kind::Walker,14,15);w.put(Kind::Runner,24,16);w.put(Kind::Walker,21,18);
 w.put(Kind::Ammo,6,18);w.put(Kind::Scatter,12,3);w.put(Kind::Shells,16,6);w.put(Kind::Card,24,3);w.put(Kind::Med,12,19);w.put(Kind::Ammo,3,5);w.put(Kind::Shells,4,11);w.put(Kind::Med,3,11);w.put(Kind::Exit,24,18);
 }else{
 w.title="03 / BLACKOUT";w.brief="Find the emergency access cell, defeat the Warden, and escape.";
 w.sx=3.5;w.sy=4.5;w.angle=0;
 w.room(2,2,6,7);w.room(11,2,6,7);w.room(20,2,6,7);w.room(2,13,6,7);w.room(11,12,6,8);w.room(20,12,6,8);
 w.hall(7,5,11,5);w.door(9,5);w.hall(16,5,20,5);w.door(18,5);w.hall(23,8,23,12);w.door(23,10);w.hall(5,8,5,13);w.door(5,11);w.hall(7,16,11,16);w.door(9,16);w.hall(16,16,20,16);w.door(18,16);w.hall(14,8,14,12);w.door(14,10);
 w.room(8,18,2,3);w.door(8,17,'S');w.room(7,17,1,1);
 w.put(Kind::Runner,12,4);w.put(Kind::Walker,15,7);w.put(Kind::Runner,23,5);w.put(Kind::Walker,24,7);w.put(Kind::Runner,4,16);w.put(Kind::Walker,12,14);w.put(Kind::Runner,15,17);w.put(Kind::Warden,23,16);w.put(Kind::Runner,24,18);
 w.put(Kind::Ammo,6,4);w.put(Kind::Scatter,12,3);w.put(Kind::Shells,15,6);w.put(Kind::Med,21,3);w.put(Kind::Card,24,3);w.put(Kind::Med,3,18);w.put(Kind::Ammo,13,18);w.put(Kind::Shells,9,19);w.put(Kind::Med,8,19);w.put(Kind::Exit,25,18);
 }
 return w;
}
struct Ray {double d=40;int x=0,y=0,side=0;char wall='#';double u=0;};
inline Ray cast(const World&w,double x,double y,double dx,double dy){
 int mx=int(x),my=int(y);double ddx=std::abs(dx)<1e-9?1e10:std::abs(1/dx),ddy=std::abs(dy)<1e-9?1e10:std::abs(1/dy);
 int stepx=dx<0?-1:1,stepy=dy<0?-1:1;double sx=(dx<0?x-mx:mx+1-x)*ddx,sy=(dy<0?y-my:my+1-y)*ddy;int side=0;double d=40;
 for(int i=0;i<90;i++){if(sx<sy){mx+=stepx;d=sx;sx+=ddx;side=0;}else{my+=stepy;d=sy;sy+=ddy;side=1;}
  char c=w.get(mx,my);if(c!='.'){double u=side?x+d*dx:y+d*dy;return {std::max(.001,d),mx,my,side,c,u-std::floor(u)};}}
 return {};
}
inline bool visible(const World&w,double x,double y,double X,double Y){double d=dist(x,y,X,Y);if(d<.001)return true;auto r=cast(w,x,y,(X-x)/d,(Y-y)/d);return r.d>=d-.10;}
inline bool freeAt(const World&w,double x,double y,double r=.20){return !w.solid(x-r,y-r)&&!w.solid(x+r,y-r)&&!w.solid(x-r,y+r)&&!w.solid(x+r,y+r);}
struct Stats {int health=100,clip=8,reserve=50,shellClip=4,shells=12,weapon=1,kills=0,secrets=0;bool scatter=false;};
struct Checkpoint {int level=0,difficulty=1;Stats stats;};
inline bool valid(const Checkpoint&c){
 auto s=c.stats;return c.level>=0&&c.level<3&&c.difficulty>=0&&c.difficulty<3&&s.health>0&&s.health<=100&&s.clip>=0&&s.clip<=8&&s.reserve>=0&&s.reserve<=999&&s.shellClip>=0&&s.shellClip<=4&&s.shells>=0&&s.shells<=999&&s.weapon>=1&&s.weapon<=2&&(s.weapon==1||s.scatter)&&s.kills>=0&&s.kills<=1000&&s.secrets>=0&&s.secrets<=3;
}
inline std::filesystem::path savePath(){const char*x=std::getenv("XDG_DATA_HOME");const char*h=std::getenv("HOME");return (x&&*x?std::filesystem::path(x):std::filesystem::path(h?h:".")/".local/share")/"MacaqueOS/MacaqueOutbreak/checkpoint";}
inline bool readCheckpoint(const std::filesystem::path&p,Checkpoint&c){
 std::ifstream f(p);std::string magic;int sc;Checkpoint q;
 if(!(f>>magic>>q.level>>q.difficulty>>q.stats.health>>q.stats.clip>>q.stats.reserve>>q.stats.shellClip>>q.stats.shells>>q.stats.weapon>>q.stats.kills>>q.stats.secrets>>sc)||magic!="OUTBREAK1"||(sc!=0&&sc!=1))return false;
 std::string tail;if(f>>tail)return false;q.stats.scatter=sc;if(!valid(q))return false;c=q;return true;
}
inline bool writeCheckpoint(const std::filesystem::path&p,const Checkpoint&c){
 if(!valid(c))return false;
 std::error_code ec;std::filesystem::create_directories(p.parent_path(),ec);if(ec)return false;
 auto tmp=p;tmp+=".tmp";std::ofstream f(tmp,std::ios::trunc);auto s=c.stats;
 f<<"OUTBREAK1 "<<c.level<<' '<<c.difficulty<<' '<<s.health<<' '<<s.clip<<' '<<s.reserve<<' '<<s.shellClip<<' '<<s.shells<<' '<<s.weapon<<' '<<s.kills<<' '<<s.secrets<<' '<<s.scatter<<'\n';f.close();if(!f){std::filesystem::remove(tmp,ec);return false;}std::filesystem::rename(tmp,p,ec);if(ec){std::error_code cleanup;std::filesystem::remove(tmp,cleanup);return false;}return true;
}
enum class Cue {None,Shot,Scatter,Pickup,Door,Hit,Dead,Empty,Reload,Alert};
struct Game {
 World world;Stats stats;Checkpoint start;int level=0,difficulty=1;double x=3.5,y=4.5,a=0,time=0,bob=0,shot=0,reload=0,damage=0,noticeTime=0,step=0;bool card=false,flashlight=true,map=false,dead=false,won=false,god=false,infinite=false,cheated=false,practice=false;std::string notice;Cue cue=Cue::None;
 void say(std::string t,double seconds=2.5){notice=std::move(t);noticeTime=seconds;}
 void load(Checkpoint cp,bool keepCheats=false){bool g=god,i=infinite,ch=cheated,pr=practice;*this=Game();if(keepCheats){god=g;infinite=i;cheated=ch;}practice=pr;start=cp;level=cp.level;difficulty=cp.difficulty;stats=cp.stats;world=makeWorld(level);x=world.sx;y=world.sy;a=world.angle;say(world.brief,5);}
 void newGame(int diff,bool training=false){practice=training;Checkpoint cp;cp.difficulty=diff;load(cp);practice=training;if(training){stats.scatter=true;stats.shells=50;stats.reserve=200;infinite=true;god=true;start.stats=stats;}}
 void move(double forward,double strafe,double dt,bool sprint){
  double speed=(sprint?3.7:2.5)*dt,dx=(std::cos(a)*forward-std::sin(a)*strafe)*speed,dy=(std::sin(a)*forward+std::cos(a)*strafe)*speed;
  if(freeAt(world,x+dx,y))x+=dx;
  if(freeAt(world,x,y+dy))y+=dy;
  bob+=(std::abs(forward)+std::abs(strafe))*dt*10;step=std::min(1.,std::abs(forward)+std::abs(strafe));
 }
 int&clip(){return stats.weapon==1?stats.clip:stats.shellClip;}
 int&reserve(){return stats.weapon==1?stats.reserve:stats.shells;}
 int capacity()const{return stats.weapon==1?8:4;}
 void equip(int n){if(n==1||(n==2&&stats.scatter)){stats.weapon=n;reload=0;}}
 void reloading(){if(reload<=0&&clip()<capacity()&&(reserve()>0||infinite)){reload=stats.weapon==1?.7:1.;cue=Cue::Reload;say("RELOADING",reload);}}
 bool shoot(){
  if(dead||won||shot>0||reload>0)return false;
  if(clip()<=0&&!infinite){cue=Cue::Empty;reloading();shot=.18;return false;}
  if(!infinite)--clip();
  int power=stats.weapon==1?1:4;shot=stats.weapon==1?.27:.65;cue=stats.weapon==1?Cue::Shot:Cue::Scatter;
  Entity*hit=nullptr;double best=100;
  for(auto&e:world.entities){if(!e.alive||!enemy(e.kind))continue;double d=dist(x,y,e.x,e.y),ang=std::abs(wrap(std::atan2(e.y-y,e.x-x)-a));double tolerance=std::atan2(e.kind==Kind::Warden?.38:.24,d)+(stats.weapon==2?.08:0);
   if(d<best&&d<(stats.weapon==1?15:8)&&ang<tolerance&&visible(world,x,y,e.x,e.y)){hit=&e;best=d;}if(d<9)e.alert=true;}
  if(hit){hit->hp-=power;hit->flash=.16;if(hit->hp<=0){hit->alive=false;stats.kills++;say("THREAT NEUTRALIZED",.8);}}
  return true;
 }
 void hurt(int n){if(god)return;stats.health=std::max(0,stats.health-n);damage=.3;cue=Cue::Hit;if(stats.health==0){dead=true;cue=Cue::Dead;}}
 int use(){
  auto ray=cast(world,x,y,std::cos(a),std::sin(a));
  if(ray.d<1.5&&(ray.wall=='D'||ray.wall=='S')){world.tiles[ray.y][ray.x]='.';cue=Cue::Door;if(ray.wall=='S'){stats.secrets++;say("SECRET CACHE FOUND",3);}else say("BULKHEAD OPEN",1.2);return 1;}
  for(auto&e:world.entities)if(e.alive&&e.kind==Kind::Exit&&dist(x,y,e.x,e.y)<1.7&&visible(world,x,y,e.x,e.y)){
   if(!card){say("ACCESS CARD REQUIRED",2);return 0;}
   if(level==2&&std::any_of(world.entities.begin(),world.entities.end(),[](auto&v){return v.kind==Kind::Warden&&v.alive;})){say("WARDEN STILL ACTIVE",2);return 0;}
   if(level==2){won=true;return 3;}
   Checkpoint cp{level+1,difficulty,stats};cp.stats.health=std::max(35,stats.health);cp.stats.reserve=std::clamp(stats.reserve+16,0,999);cp.stats.shells=std::min(999,stats.shells+4);load(cp,true);return 2;
  }
  return 0;
 }
 void pickup(Entity&e){
  switch(e.kind){
   case Kind::Ammo:stats.reserve=std::min(999,stats.reserve+16);say("+16 PISTOL ROUNDS");break;
   case Kind::Shells:stats.shells=std::min(999,stats.shells+8);say("+8 SHELLS");break;
   case Kind::Med:if(stats.health>=100)return;stats.health=std::min(100,stats.health+35);say("+ MEDICAL KIT");break;
   case Kind::Card:card=true;say("ACCESS CARD RECOVERED",4);break;
   case Kind::Scatter:stats.scatter=true;stats.shells=std::min(999,stats.shells+6);equip(2);say("SCATTERGUN ACQUIRED",3);break;
   default:return;
  }
  e.alive=false;cue=Cue::Pickup;
 }
 void tick(double dt){
  if(dead||won)return;
  dt=clamp(dt,0,.06);time+=dt;shot=std::max(0.,shot-dt);damage=std::max(0.,damage-dt);noticeTime=std::max(0.,noticeTime-dt);
  if(reload>0){reload-=dt;if(reload<=0){int n=infinite?capacity()-clip():std::min(capacity()-clip(),reserve());clip()+=n;if(!infinite)reserve()-=n;reload=0;}}
  for(auto&e:world.entities)if(e.alive){double d=dist(x,y,e.x,e.y);
   if(!enemy(e.kind)){if(d<.48&&e.kind!=Kind::Exit)pickup(e);continue;}
   e.phase+=dt;e.flash=std::max(0.,e.flash-dt);e.cooldown=std::max(0.,e.cooldown-dt);
   bool sight=d<9&&visible(world,e.x,e.y,x,y);if(sight)e.alert=true;
   if(e.alert&&sight&&d>.70){
    double sp=(e.kind==Kind::Runner?1.45:e.kind==Kind::Warden?1.05:.82)*(difficulty==0?.75:difficulty==2?1.25:1);double dx=(x-e.x)/d*sp*dt,dy=(y-e.y)/d*sp*dt;
    auto clear=[&](double X,double Y){if(!freeAt(world,X,Y,.19)||dist(X,Y,x,y)<.48)return false;for(const auto&o:world.entities)if(&o!=&e&&o.alive&&enemy(o.kind)&&dist(o.x,o.y,X,Y)<.42)return false;return true;};
    if(clear(e.x+dx,e.y))e.x+=dx;
    if(clear(e.x,e.y+dy))e.y+=dy;
   }
   if(sight&&d<.80&&e.cooldown<=0){e.cooldown=1.05;int n=e.kind==Kind::Warden?18:e.kind==Kind::Runner?12:8;hurt(difficulty==0?n/2:difficulty==2?n+4:n);}
  }
 }
};
}

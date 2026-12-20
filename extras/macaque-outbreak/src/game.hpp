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
enum class Kind { Walker,Runner,Warden,Ammo,Shells,Med,Card,Scatter,Exit,Crawler,Spitter,Brute,Overseer,SMG,Plasma,SMGAmmo,PlasmaAmmo,Fuse,SecretExit,Magnum,Carbine,ArcGun,Launcher,MagnumAmmo,CarbineAmmo,ArcAmmo,Rockets,Count };
constexpr int CampaignLevels=20,TotalLevels=22;
inline bool boss(Kind k){return k==Kind::Warden||k==Kind::Brute||k==Kind::Overseer;}
inline bool enemy(Kind k){return k==Kind::Walker||k==Kind::Runner||k==Kind::Crawler||k==Kind::Spitter||boss(k);}
struct Entity {Kind kind; double x,y; int hp=1; bool alive=true,alert=false; double cooldown=0,flash=0,phase=0,vocalAt=-1,shuffleAt=0;unsigned vocalCount=0;};
struct World {
 std::array<std::string,MH> tiles{};std::vector<Entity> entities;std::string title,brief;double sx=2.5,sy=2.5,angle=0;int secrets=0,theme=0,powerRequired=0;bool bossRequired=false;
 char get(int x,int y)const{return x<0||y<0||x>=MW||y>=MH?'#':tiles[y][x];}
 bool solid(int x,int y)const{return get(x,y)!='.';}
 bool solid(double x,double y)const{return solid(int(std::floor(x)),int(std::floor(y)));}
 void room(int x,int y,int w,int h){for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++)if(i>0&&j>0&&i<MW-1&&j<MH-1)tiles[j][i]='.';}
 void hall(int x,int y,int X,int Y){while(x!=X){room(x,y,1,1);x+=X>x?1:-1;}while(y!=Y){room(x,y,1,1);y+=Y>y?1:-1;}room(x,y,1,1);}
 void door(int x,int y,char c='D'){tiles[y][x]=c;if(c=='S')secrets++;}
 void put(Kind k,int x,int y){entities.push_back({k,x+.5,y+.5,k==Kind::Walker?2:k==Kind::Runner?3:k==Kind::Warden?10:k==Kind::Crawler?2:k==Kind::Spitter?4:k==Kind::Brute?18:k==Kind::Overseer?32:1});}
};
struct StageDef {const char* title;const char* graph;int hidden,start,card,exit,theme,power;Kind guardian;int branch;const char* brief;};
inline const std::array<StageDef,19> stages={{
 {"04 / THE MORGUE","03 34 41 12 25 47 76 45",8,0,2,6,2,0,Kind::Count,-1,"Crawlers have breached the morgue. Find the clearance card."},
 {"05 / MAINTENANCE","12 25 58 87 74 43 36 14",0,6,2,8,3,1,Kind::Count,-1,"Restore lift power with a fuse and recover the card."},
 {"06 / LOST ARCHIVE","01 14 45 58 87 76 63 34",2,0,6,5,4,0,Kind::Count,20,"Recover the archive clearance card. Beware ranged mutants."},
 {"07 / HYDROPONICS","03 34 47 78 85 52 21 14",6,3,2,8,5,1,Kind::Count,-1,"Spitters roam the infected greenhouse. Restore the lift."},
 {"08 / SERVICE TUNNELS","01 12 25 58 87 76 63",4,0,8,3,3,0,Kind::Count,-1,"Find a path through the winding service tunnels."},
 {"09 / QUARANTINE","03 36 34 41 12 25 58",7,6,2,8,1,0,Kind::Count,-1,"Cut through the quarantined wards. Locate the access card."},
 {"10 / REACTOR","01 14 45 52 58 87 76",3,0,6,8,6,2,Kind::Brute,-1,"Recover two fuses, the card, and defeat the Reactor Brute."},
 {"11 / FREIGHT DEPOT","03 36 67 74 45 52 58 78",1,2,0,8,3,0,Kind::Count,-1,"Search the freight depot for evacuation clearance."},
 {"12 / COLD STORAGE","01 12 14 43 36 67 78 47",5,2,6,8,7,0,Kind::Count,-1,"The cold storage specimens have awakened."},
 {"13 / PUMP WORKS","01 12 25 54 43 36 67 47",8,5,0,7,8,1,Kind::Count,-1,"Restore power in the flooded facility. Find the card."},
 {"14 / SECURITY BLOCK","03 36 67 78 85 54 41 01",2,8,1,6,1,1,Kind::Count,-1,"Recover a security card and fuse from the occupied block."},
 {"15 / OBSERVATORY","14 43 36 67 78 85 52 21",0,3,8,2,4,0,Kind::Count,21,"Reach the observation lift. Watch for spitting mutants."},
 {"16 / SPORE GARDENS","03 36 67 78 85 52 21",4,1,6,0,5,0,Kind::Count,-1,"Push through the contaminated research gardens."},
 {"17 / COMMAND CENTER","01 14 43 45 52 58 87 47",6,3,2,7,2,1,Kind::Warden,-1,"Defeat the Command Warden and restore the escape lift."},
 {"18 / ARMORY","03 34 45 52 36 67 78 85",1,0,2,8,3,0,Kind::Count,-1,"Rearm before the final evacuation. Recover clearance."},
 {"19 / EVACUATION RAIL","21 10 03 34 47 76 78 36",5,2,6,8,8,0,Kind::Count,-1,"Find the rail terminal and prepare for the last defense."},
 {"20 / LAST STAND","01 12 25 54 47 76 78 85",3,6,0,8,6,2,Kind::Overseer,-1,"Destroy the Overseer. Restore power and escape Blackridge."},
 {"SECRET / THE VAULT","01 14 43 36 45 52 58 85",7,6,2,8,7,0,Kind::Brute,-1,"A sealed research vault. Defeat its guardian for the return lift."},
 {"SECRET / THE RIFT","01 12 25 54 43 36 67 47",8,5,6,7,5,1,Kind::Overseer,-1,"An experimental rift. Defeat its guardian and restore the lift."}
}};
inline World extendedWorld(int n){
 const auto&d=stages.at(n-3);World w;for(auto&r:w.tiles)r=std::string(MW,'#');w.title=d.title;w.brief=d.brief;w.theme=d.theme;w.powerRequired=d.power;w.bossRequired=d.guardian!=Kind::Count;
 const int X[]={4,13,23,4,13,23,4,13,23},Y[]={4,4,4,11,11,11,17,17,17};
 for(int i=0;i<9;i++){int hw=2+((n+i)%3==0),hh=1+((n+i)%2==0);w.room(X[i]-hw,Y[i]-hh,2*hw+1,2*hh+1);}
 auto link=[&](int a,int b,char type){w.hall(X[a],Y[a],X[b],Y[b]);w.door((X[a]+X[b])/2,(Y[a]+Y[b])/2,type);};
 std::string graph=d.graph;for(size_t i=0;i+1<graph.size();i+=3)link(graph[i]-'0',graph[i+1]-'0','D');
 std::vector<int> adjacent;for(int i=0;i<9;i++)if(std::abs(i/3-d.hidden/3)+std::abs(i%3-d.hidden%3)==1)adjacent.push_back(i);
 link(d.hidden,adjacent[n%adjacent.size()],'S');
 w.sx=X[d.start]+.5;w.sy=Y[d.start]+.5;w.angle=0;
 for(size_t i=0;i+1<graph.size();i+=3){int a=graph[i]-'0',b=graph[i+1]-'0';if(a==d.start||b==d.start){int dest=a==d.start?b:a;w.angle=std::atan2(Y[dest]-Y[d.start],X[dest]-X[d.start]);break;}}
 // Stable, non-overlapping entity placement inside each room.
 auto put=[&](Kind k,int room){
  const int dx[]={0,1,-1,2,-2,0,0,1,-1,1,-1,2,-2,2,-2},dy[]={0,0,0,0,0,1,-1,1,1,-1,-1,1,1,-1,-1};
  for(int i=0;i<15;i++){int x=X[room]+dx[i],y=Y[room]+dy[i];if(w.get(x,y)!='.'||(x+.5==w.sx&&y+.5==w.sy))continue;bool used=false;for(auto&e:w.entities)if(int(e.x)==x&&int(e.y)==y)used=true;if(!used){w.put(k,x,y);return;}}
 };
 put(Kind::Card,d.card);put(Kind::Exit,d.exit);
 if(w.bossRequired)put(d.guardian,d.exit);
 int fuses=0;for(int i=0;i<9&&fuses<d.power;i++){int room=(n+3*i)%9;if(room==d.hidden||room==d.start||room==d.exit)continue;put(Kind::Fuse,room);++fuses;}
 // A second pass covers any repeated room indices in the deterministic sequence.
 for(int i=0;i<9&&fuses<d.power;i++)if(i!=d.hidden&&i!=d.start&&i!=d.exit){put(Kind::Fuse,i);++fuses;}
 put(Kind::Ammo,d.start);put(Kind::Med,d.start);put(Kind::Scatter,d.start);if(n>=4)put(Kind::SMG,d.start);if(n>=9)put(Kind::Plasma,d.start);
 for(int i=0;i<9;i++)if(i!=d.start&&i!=d.hidden){
  const Kind threats[]={Kind::Walker,Kind::Runner,Kind::Crawler,Kind::Spitter};int span=n<5?3:4;
  put(threats[(n+i)%span],i);
  if(n>=5&&(i+n)%3!=0)put(threats[(n+i+1)%span],i);
  if(n>=12&&(i+n)%4==0)put(threats[(n+2*i)%span],i);
  put(i%3==0?Kind::Ammo:i%3==1?Kind::Shells:n>=9?Kind::PlasmaAmmo:Kind::SMGAmmo,i);
  if(i%2==0)put(Kind::Med,i);
  if(n>=4&&i%3==1)put(Kind::SMGAmmo,i);
 }
 put(Kind::Med,d.hidden);put(Kind::Shells,d.hidden);put(n>=9?Kind::PlasmaAmmo:Kind::SMGAmmo,d.hidden);
 if(d.branch>=0)put(Kind::SecretExit,d.hidden);else if(n>=9)put(Kind::Plasma,d.hidden);else put(Kind::SMG,d.hidden);
 return w;
}
inline World baseWorld(int n){
 if(n>=3)return extendedWorld(n);
 World w;w.theme=n;w.bossRequired=n==2;for(auto& row:w.tiles)row=std::string(MW,'#');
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
 w.title="03 / BLACKOUT";w.brief="Find the emergency access cell, defeat the Warden, and reach the lower facility.";
 w.sx=3.5;w.sy=4.5;w.angle=0;
 w.room(2,2,6,7);w.room(11,2,6,7);w.room(20,2,6,7);w.room(2,13,6,7);w.room(11,12,6,8);w.room(20,12,6,8);
 w.hall(7,5,11,5);w.door(9,5);w.hall(16,5,20,5);w.door(18,5);w.hall(23,8,23,12);w.door(23,10);w.hall(5,8,5,13);w.door(5,11);w.hall(7,16,11,16);w.door(9,16);w.hall(16,16,20,16);w.door(18,16);w.hall(14,8,14,12);w.door(14,10);
 w.room(8,18,2,3);w.door(8,17,'S');w.room(7,17,1,1);
 w.put(Kind::Runner,12,4);w.put(Kind::Walker,15,7);w.put(Kind::Runner,23,5);w.put(Kind::Walker,24,7);w.put(Kind::Runner,4,16);w.put(Kind::Walker,12,14);w.put(Kind::Runner,15,17);w.put(Kind::Warden,23,16);w.put(Kind::Runner,24,18);
 w.put(Kind::Ammo,6,4);w.put(Kind::Scatter,12,3);w.put(Kind::Shells,15,6);w.put(Kind::Med,21,3);w.put(Kind::Card,24,3);w.put(Kind::Med,3,18);w.put(Kind::Ammo,13,18);w.put(Kind::Shells,9,19);w.put(Kind::Med,8,19);w.put(Kind::Exit,25,18);
 }
 return w;
}
// New arsenal is added to existing maps without moving exits, keys or secrets.
constexpr int WeaponCount=8;
constexpr std::array<int,4> extraCap={6,30,8,1},extraSupply={12,40,12,4},extraUnlock={1,4,9,13};
constexpr std::array<Kind,4> extraKind={Kind::Magnum,Kind::Carbine,Kind::ArcGun,Kind::Launcher};
constexpr std::array<Kind,4> extraAmmoKind={Kind::MagnumAmmo,Kind::CarbineAmmo,Kind::ArcAmmo,Kind::Rockets};
inline World makeWorld(int n){
 World w=baseWorld(n);std::array<bool,MW*MH> room{};std::queue<std::pair<int,int>> q;q.push({int(w.sx),int(w.sy)});room[int(w.sy)*MW+int(w.sx)]=true;
 while(!q.empty()){auto[x,y]=q.front();q.pop();for(auto[dx,dy]:std::array<std::pair<int,int>,4>{{{1,0},{-1,0},{0,1},{0,-1}}}){int X=x+dx,Y=y+dy;if(X<=0||Y<=0||X>=MW-1||Y>=MH-1||room[Y*MW+X]||w.get(X,Y)!='.')continue;room[Y*MW+X]=true;q.push({X,Y});}}
 auto occupied=[&](int x,int y){if(int(w.sx)==x&&int(w.sy)==y)return true;for(auto&e:w.entities)if(int(e.x)==x&&int(e.y)==y)return true;return false;};
 auto place=[&](Kind k,double cx,double cy,bool spawnRoom){double best=1e9;int X=-1,Y=-1;for(int y=1;y<MH-1;y++)for(int x=1;x<MW-1;x++){
  if(w.get(x,y)!='.'||occupied(x,y)||(spawnRoom&&!room[y*MW+x]))continue;
  double d=dist(cx,cy,x+.5,y+.5);if(d<best){best=d;X=x;Y=y;}
 }if(X>=0&&best<(spawnRoom?8:3.5))w.put(k,X,Y);};
 std::vector<Entity> original=w.entities;
 for(int i=0;i<4;i++)if(n>=extraUnlock[i]){
  place(extraKind[i],w.sx,w.sy,true);
  // Supplies appear next to regular ammo caches; each weapon also has a
  // small guaranteed refill at the next checkpoint.
  int count=0;for(const auto&e:original)if(e.kind==Kind::Ammo||e.kind==Kind::Shells){if((count++ + n+i)%2==0)place(extraAmmoKind[i],e.x,e.y,false);}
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
struct Stats {int health=100,clip=8,reserve=50,shellClip=4,shells=12,weapon=1,kills=0,secrets=0;bool scatter=false;int smgClip=24,smgAmmo=48,plasmaClip=12,plasmaAmmo=24;bool smg=false,plasma=false;std::array<int,4> extraClip=extraCap,extraAmmo=extraSupply;unsigned extraOwned=0;};
inline const char* weaponName(int n){constexpr const char* names[]={"PISTOL","SCATTERGUN","SMG","PLASMA","MAGNUM","CARBINE","ARC GUN","ROCKET LAUNCHER"};return n>=1&&n<=WeaponCount?names[n-1]:"UNKNOWN";}
inline double fireDelay(int n){constexpr double delay[]={.27,.65,.115,.42,.52,.16,.72,1.1};return delay[std::clamp(n,1,WeaponCount)-1];}
inline int weaponCap(int n){constexpr int cap[]={8,4,24,12,6,30,8,1};return cap[std::clamp(n,1,WeaponCount)-1];}
inline bool owns(const Stats&s,int n){return n==1||(n==2&&s.scatter)||(n==3&&s.smg)||(n==4&&s.plasma)||(n>=5&&n<=WeaponCount&&(s.extraOwned&(1u<<(n-5))));}
inline void unlockAll(Stats&s){s.scatter=s.smg=s.plasma=true;s.extraOwned=15;}

struct Checkpoint {int level=0,difficulty=1;Stats stats;};
inline bool valid(const Checkpoint&c){
 auto s=c.stats;if(s.extraOwned>15)return false;for(int i=0;i<4;i++)if(s.extraClip[i]<0||s.extraClip[i]>extraCap[i]||s.extraAmmo[i]<0||s.extraAmmo[i]>999)return false;return c.level>=0&&c.level<TotalLevels&&c.difficulty>=0&&c.difficulty<3&&s.health>0&&s.health<=100&&s.clip>=0&&s.clip<=8&&s.reserve>=0&&s.reserve<=999&&s.shellClip>=0&&s.shellClip<=4&&s.shells>=0&&s.shells<=999&&s.weapon>=1&&s.weapon<=WeaponCount&&owns(s,s.weapon)&&s.smgClip>=0&&s.smgClip<=24&&s.smgAmmo>=0&&s.smgAmmo<=999&&s.plasmaClip>=0&&s.plasmaClip<=12&&s.plasmaAmmo>=0&&s.plasmaAmmo<=999&&s.kills>=0&&s.kills<=1000&&s.secrets>=0&&s.secrets<=TotalLevels;
}
inline std::filesystem::path savePath(){const char*x=std::getenv("XDG_DATA_HOME");const char*h=std::getenv("HOME");return (x&&*x?std::filesystem::path(x):std::filesystem::path(h?h:".")/".local/share")/"MacaqueOS/MacaqueOutbreak/checkpoint";}
inline bool readCheckpoint(const std::filesystem::path&p,Checkpoint&c){
 std::ifstream f(p);std::string magic;int sc;Checkpoint q;
 if(!(f>>magic>>q.level>>q.difficulty>>q.stats.health>>q.stats.clip>>q.stats.reserve>>q.stats.shellClip>>q.stats.shells>>q.stats.weapon>>q.stats.kills>>q.stats.secrets>>sc)||(magic!="OUTBREAK1"&&magic!="OUTBREAK2"&&magic!="OUTBREAK3")||(sc!=0&&sc!=1))return false;
 if(magic=="OUTBREAK2"||magic=="OUTBREAK3"){int smg,plasma;if(!(f>>q.stats.smgClip>>q.stats.smgAmmo>>q.stats.plasmaClip>>q.stats.plasmaAmmo>>smg>>plasma)||(smg!=0&&smg!=1)||(plasma!=0&&plasma!=1))return false;q.stats.smg=smg;q.stats.plasma=plasma;}
 else if(q.level>2||q.stats.weapon>2)return false;
 if(magic=="OUTBREAK2"&&q.stats.weapon>4)return false;
 if(magic=="OUTBREAK3"){if(!(f>>q.stats.extraOwned))return false;for(int i=0;i<4;i++)if(!(f>>q.stats.extraClip[i]>>q.stats.extraAmmo[i]))return false;}
 std::string tail;if(f>>tail)return false;q.stats.scatter=sc;if(!valid(q))return false;c=q;return true;
}
inline bool writeCheckpoint(const std::filesystem::path&p,const Checkpoint&c){
 if(!valid(c))return false;
 std::error_code ec;std::filesystem::create_directories(p.parent_path(),ec);if(ec)return false;
 auto tmp=p;tmp+=".tmp";std::ofstream f(tmp,std::ios::trunc);auto s=c.stats;
 f<<"OUTBREAK3 "<<c.level<<' '<<c.difficulty<<' '<<s.health<<' '<<s.clip<<' '<<s.reserve<<' '<<s.shellClip<<' '<<s.shells<<' '<<s.weapon<<' '<<s.kills<<' '<<s.secrets<<' '<<s.scatter<<' '<<s.smgClip<<' '<<s.smgAmmo<<' '<<s.plasmaClip<<' '<<s.plasmaAmmo<<' '<<s.smg<<' '<<s.plasma<<' '<<s.extraOwned;for(int i=0;i<4;i++)f<<' '<<s.extraClip[i]<<' '<<s.extraAmmo[i];f<<'\n';f.close();if(!f){std::filesystem::remove(tmp,ec);return false;}std::filesystem::rename(tmp,p,ec);if(ec){std::error_code cleanup;std::filesystem::remove(tmp,cleanup);return false;}return true;
}
enum class Cue {None,Shot,Scatter,Pickup,Door,Hit,Dead,Empty,Reload,Alert,SMGShot,PlasmaShot,MagnumShot,CarbineShot,ArcShot,RocketShot,Explosion,Step,StepMetal,StepWater,RunnerGrowl,CrawlerHiss,SpitterGrowl,BossRoar,EnemyHit,EnemyDeath,EnemyAttack,Spit,Medkit,Keycard,FusePower,Secret,Denied,Lift,Victory,Equip,Ready,Switch,Menu,Heartbeat,ZombieMoanLow,ZombieMoanRagged,ZombieAlert,ZombieAttack,ZombiePain,ZombieDeath,ZombieShuffle,RunnerBreath,RunnerAttack,RunnerPain,RunnerDeath,BodyFall,Count};
struct SoundEvent {Cue cue;double pan=0,gain=1;bool muffled=false;double pitch=1;};
inline bool zombie(Kind k){return k==Kind::Walker||k==Kind::Runner;}
inline Cue enemyVoice(Kind k){return boss(k)?Cue::BossRoar:k==Kind::Runner?Cue::RunnerGrowl:k==Kind::Crawler?Cue::CrawlerHiss:k==Kind::Spitter?Cue::SpitterGrowl:Cue::ZombieAlert;}

struct Game {
 World world;Stats stats;Checkpoint start;int level=0,difficulty=1,fuses=0,shotWeapon=1,blastWeapon=0;double x=3.5,y=4.5,a=0,time=0,bob=0,shot=0,reload=0,damage=0,noticeTime=0,step=0,stepDistance=0,blast=0,impactX=0,impactY=0,heartbeat=0,ambientClock=0,zombieClock=0,shuffleClock=0;bool card=false,flashlight=true,map=false,dead=false,won=false,god=false,infinite=false,cheated=false,practice=false;std::string notice;std::vector<SoundEvent> sounds;
 void emit(Cue c,double pan=0,double gain=1,bool muffled=false,double pitch=1){if(sounds.size()<48)sounds.push_back({c,pan,gain,muffled,pitch});}
 void spatial(Cue c,double X,double Y,double gain=1,bool muffled=false,double pitch=1){double d=dist(x,y,X,Y);emit(c,std::sin(wrap(std::atan2(Y-y,X-x)-a)),gain/(1+d*.22),muffled,pitch);}
 double voicePitch(const Entity&e)const{return .88+.24*std::fmod(std::abs(e.x*1.713+e.y*.839+e.vocalCount*.317),1.);}
 void creatureSound(Cue c,const Entity&e,double gain=1,bool muffled=false){spatial(c,e.x,e.y,gain,muffled,zombie(e.kind)?voicePitch(e):1.);}
 void alertCreature(Entity&e,bool sight){if(e.alert)return;e.alert=true;e.vocalAt=time+2.8;creatureSound(enemyVoice(e.kind),e,sight?1.:.60,!sight);}

 void say(std::string t,double seconds=2.5){notice=std::move(t);noticeTime=seconds;}
 void load(Checkpoint cp,bool keepCheats=false){bool g=god,i=infinite,ch=cheated,pr=practice;*this=Game();if(keepCheats){god=g;infinite=i;cheated=ch;}practice=pr;start=cp;level=cp.level;difficulty=cp.difficulty;stats=cp.stats;world=makeWorld(level);x=world.sx;y=world.sy;a=world.angle;say(world.brief,5);}
 void newGame(int diff,bool training=false,int sector=0){practice=training;Checkpoint cp;cp.difficulty=diff;cp.level=training?sector:0;load(cp);practice=training;if(training){unlockAll(stats);stats.shells=50;stats.reserve=200;infinite=true;god=true;start.stats=stats;}}
 void move(double forward,double strafe,double dt,bool sprint){
  double ox=x,oy=y;double speed=(sprint?3.7:2.5)*dt,dx=(std::cos(a)*forward-std::sin(a)*strafe)*speed,dy=(std::sin(a)*forward+std::cos(a)*strafe)*speed;
  if(freeAt(world,x+dx,y))x+=dx;
  if(freeAt(world,x,y+dy))y+=dy;
  double walked=dist(ox,oy,x,y);bob+=walked*4;step=walked>.0001?1:0;stepDistance+=walked;
  if(stepDistance>=(sprint?.85:.65)){stepDistance=0;emit(world.theme==8?Cue::StepWater:(world.theme==3||world.theme==6)?Cue::StepMetal:Cue::Step,0,sprint?.9:.6);}
 }
 int&clip(){return stats.weapon==1?stats.clip:stats.weapon==2?stats.shellClip:stats.weapon==3?stats.smgClip:stats.weapon==4?stats.plasmaClip:stats.extraClip[stats.weapon-5];}
 int ammoClip()const{return stats.weapon==1?stats.clip:stats.weapon==2?stats.shellClip:stats.weapon==3?stats.smgClip:stats.weapon==4?stats.plasmaClip:stats.extraClip[stats.weapon-5];}
 int&reserve(){return stats.weapon==1?stats.reserve:stats.weapon==2?stats.shells:stats.weapon==3?stats.smgAmmo:stats.weapon==4?stats.plasmaAmmo:stats.extraAmmo[stats.weapon-5];}
 int ammoReserve()const{return stats.weapon==1?stats.reserve:stats.weapon==2?stats.shells:stats.weapon==3?stats.smgAmmo:stats.weapon==4?stats.plasmaAmmo:stats.extraAmmo[stats.weapon-5];}
 int capacity()const{return weaponCap(stats.weapon);}
 void equip(int n){if(owns(stats,n)&&stats.weapon!=n){stats.weapon=n;reload=0;emit(Cue::Equip);}}
 void reloading(){if(reload<=0&&clip()<capacity()&&(reserve()>0||infinite)){reload=stats.weapon==1?.7:stats.weapon==8?1.5:stats.weapon==5?1.25:1.;emit(Cue::Reload);say("RELOADING",reload);}}
 bool shoot(){
  if(dead||won||shot>0||reload>0)return false;
  if(clip()<=0&&!infinite){emit(Cue::Empty);reloading();shot=.18;shotWeapon=0;return false;}
  if(!infinite)--clip();
  constexpr int powers[]={1,4,1,6,5,2,4,12};constexpr Cue gunCues[]={Cue::Shot,Cue::Scatter,Cue::SMGShot,Cue::PlasmaShot,Cue::MagnumShot,Cue::CarbineShot,Cue::ArcShot,Cue::RocketShot};
  int power=powers[stats.weapon-1];shot=fireDelay(stats.weapon);shotWeapon=stats.weapon;emit(gunCues[stats.weapon-1]);
  Entity*hit=nullptr;double best=100;
  for(auto&e:world.entities){if(!e.alive||!enemy(e.kind))continue;double d=dist(x,y,e.x,e.y),ang=std::abs(wrap(std::atan2(e.y-y,e.x-x)-a));double tolerance=std::atan2(boss(e.kind)?.45:.24,d)+(stats.weapon==2?.08:0);
   if(d<best&&d<(stats.weapon==2?8:15)&&ang<tolerance&&visible(world,x,y,e.x,e.y)){hit=&e;best=d;}if(d<9&&!e.alert)alertCreature(e,visible(world,x,y,e.x,e.y));}
  auto strike=[&](Entity&e,int damage){e.hp-=damage;e.flash=.16;if(e.hp<=0){e.alive=false;stats.kills++;creatureSound(e.kind==Kind::Walker?Cue::ZombieDeath:e.kind==Kind::Runner?Cue::RunnerDeath:Cue::EnemyDeath,e);if(zombie(e.kind))creatureSound(Cue::BodyFall,e,.7);say("THREAT NEUTRALIZED",.8);}else{creatureSound(e.kind==Kind::Walker?Cue::ZombiePain:e.kind==Kind::Runner?Cue::RunnerPain:Cue::EnemyHit,e,.85);e.vocalAt=time+1.7;}};
  if(stats.weapon==8){
   auto ray=cast(world,x,y,std::cos(a),std::sin(a));double range=std::min(15.,std::max(.05,ray.d-.15));double X=hit?hit->x:x+std::cos(a)*range,Y=hit?hit->y:y+std::sin(a)*range;
   for(auto&e:world.entities)if(e.alive&&enemy(e.kind)&&dist(X,Y,e.x,e.y)<1.8&&visible(world,X,Y,e.x,e.y))strike(e,&e==hit?power:6);
   blast=.35;blastWeapon=8;impactX=X;impactY=Y;spatial(Cue::Explosion,X,Y,1.2);if(dist(x,y,X,Y)<1.5&&visible(world,x,y,X,Y))hurt(10);
  }else if(hit){
   strike(*hit,power);
   if(stats.weapon==7){int chained=0;for(auto&e:world.entities)if(&e!=hit&&e.alive&&enemy(e.kind)&&dist(e.x,e.y,hit->x,hit->y)<2.2&&visible(world,hit->x,hit->y,e.x,e.y)&&chained<2){strike(e,3);++chained;}blast=.13;blastWeapon=7;impactX=hit->x;impactY=hit->y;}
  }
  return true;
 }
 void hurt(int n){if(god)return;stats.health=std::max(0,stats.health-n);damage=.3;emit(Cue::Hit);if(stats.health==0){dead=true;emit(Cue::Dead);}}
 int use(){
  auto ray=cast(world,x,y,std::cos(a),std::sin(a));
  if(ray.d<1.5&&(ray.wall=='D'||ray.wall=='S')){world.tiles[ray.y][ray.x]='.';emit(ray.wall=='S'?Cue::Secret:Cue::Door);if(ray.wall=='S'){stats.secrets++;say("SECRET CACHE FOUND",3);}else say("BULKHEAD OPEN",1.2);return 1;}
  for(auto&e:world.entities)if(e.alive&&(e.kind==Kind::Exit||e.kind==Kind::SecretExit)&&dist(x,y,e.x,e.y)<1.7&&visible(world,x,y,e.x,e.y)){
   if(!card){emit(Cue::Denied);say("ACCESS CARD REQUIRED",2);return 0;}
   if(fuses<world.powerRequired){emit(Cue::Denied);say("POWER FUSES REQUIRED",2);return 0;}
   if(world.bossRequired&&std::any_of(world.entities.begin(),world.entities.end(),[](auto&v){return boss(v.kind)&&v.alive;})){emit(Cue::Denied);say("SECTOR GUARDIAN STILL ACTIVE",2);return 0;}
   if(level==CampaignLevels-1){won=true;emit(Cue::Victory);return 3;}
   int next=level==20?6:level==21?15:level+1;
   if(e.kind==Kind::SecretExit){if(level==5)next=20;else if(level==14)next=21;else return 0;}
   Checkpoint cp{next,difficulty,stats};cp.stats.health=std::max(35,stats.health);cp.stats.reserve=std::clamp(stats.reserve+16,0,999);cp.stats.shells=std::min(999,stats.shells+4);if(stats.smg)cp.stats.smgAmmo=std::min(999,stats.smgAmmo+24);if(stats.plasma)cp.stats.plasmaAmmo=std::min(999,stats.plasmaAmmo+6);for(int i=0;i<4;i++)if(cp.stats.extraOwned&(1u<<i))cp.stats.extraAmmo[i]=std::min(999,cp.stats.extraAmmo[i]+std::max(1,extraSupply[i]/3));load(cp,true);emit(Cue::Lift);return 2;
  }
  return 0;
 }
 void pickup(Entity&e){
  for(int i=0;i<4;i++)if(e.kind==extraKind[i]||e.kind==extraAmmoKind[i]){
   bool fresh=e.kind==extraKind[i]&&!owns(stats,i+5);if(!fresh&&stats.extraAmmo[i]>=999)return;
   if(fresh){stats.extraOwned|=1u<<i;equip(i+5);say(std::string(weaponName(i+5))+" ACQUIRED",3);emit(Cue::Equip);}
   else{stats.extraAmmo[i]=std::min(999,stats.extraAmmo[i]+extraSupply[i]);say("+"+std::to_string(extraSupply[i])+" "+weaponName(i+5)+" AMMO");emit(Cue::Pickup);}
   e.alive=false;return;
  }
  switch(e.kind){
   case Kind::Ammo:stats.reserve=std::min(999,stats.reserve+16);say("+16 PISTOL ROUNDS");break;
   case Kind::Shells:stats.shells=std::min(999,stats.shells+8);say("+8 SHELLS");break;
   case Kind::Med:if(stats.health>=100)return;stats.health=std::min(100,stats.health+35);say("+ MEDICAL KIT");break;
   case Kind::Card:card=true;say("ACCESS CARD RECOVERED",4);break;
   case Kind::SMG:if(stats.smg){stats.smgAmmo=std::min(999,stats.smgAmmo+48);say("+48 SMG ROUNDS");}else{stats.smg=true;equip(3);say("SMG ACQUIRED",3);}break;
   case Kind::Plasma:if(stats.plasma){stats.plasmaAmmo=std::min(999,stats.plasmaAmmo+18);say("+18 PLASMA CELLS");}else{stats.plasma=true;equip(4);say("PLASMA RIFLE ACQUIRED",3);}break;
   case Kind::SMGAmmo:stats.smgAmmo=std::min(999,stats.smgAmmo+48);say("+48 SMG ROUNDS");break;
   case Kind::PlasmaAmmo:stats.plasmaAmmo=std::min(999,stats.plasmaAmmo+18);say("+18 PLASMA CELLS");break;
   case Kind::Fuse:++fuses;say("POWER FUSE "+std::to_string(fuses)+"/"+std::to_string(world.powerRequired),3);break;
   case Kind::Scatter:stats.shells=std::min(999,stats.shells+6);if(stats.scatter)say("+6 SHELLS");else{stats.scatter=true;equip(2);say("SCATTERGUN ACQUIRED",3);}break;
   default:return;
  }
  e.alive=false;emit(e.kind==Kind::Med?Cue::Medkit:e.kind==Kind::Card?Cue::Keycard:e.kind==Kind::Fuse?Cue::FusePower:Cue::Pickup);
 }
 void tick(double dt){
  if(dead||won)return;
  dt=clamp(dt,0,.06);time+=dt;shot=std::max(0.,shot-dt);damage=std::max(0.,damage-dt);noticeTime=std::max(0.,noticeTime-dt);blast=std::max(0.,blast-dt);heartbeat-=dt;ambientClock-=dt;zombieClock-=dt;shuffleClock-=dt;
  if(stats.health<30&&heartbeat<=0&&!god){emit(Cue::Heartbeat,0,.65);heartbeat=.85;}
  if(reload>0){reload-=dt;if(reload<=0){int n=infinite?capacity()-clip():std::min(capacity()-clip(),reserve());clip()+=n;if(!infinite)reserve()-=n;reload=0;emit(Cue::Ready);}}
  for(auto&e:world.entities)if(e.alive){double d=dist(x,y,e.x,e.y);
   if(!enemy(e.kind)){if(d<.48&&e.kind!=Kind::Exit&&e.kind!=Kind::SecretExit)pickup(e);continue;}
   e.phase+=dt;e.flash=std::max(0.,e.flash-dt);e.cooldown=std::max(0.,e.cooldown-dt);
   bool sight=d<9&&visible(world,e.x,e.y,x,y);
   if(sight&&!e.alert)alertCreature(e,true);
   if(zombie(e.kind)){
    // Every zombie has a staggered vocal schedule. Distant and obstructed
    // zombies remain audible without revealing their position on the map.
    if(e.vocalAt<0)e.vocalAt=time+.35+std::fmod(e.x*1.37+e.y*.89,3.1);
    if(time>=e.vocalAt&&d<12&&zombieClock<=0){
     Cue voice=e.kind==Kind::Runner?(e.alert?Cue::RunnerGrowl:Cue::RunnerBreath):
      (e.vocalCount%2?Cue::ZombieMoanRagged:Cue::ZombieMoanLow);
     creatureSound(voice,e,sight?.75:.58,!sight);
     ++e.vocalCount;e.vocalAt=time+4.5+std::fmod(e.x*.51+e.y*.71+e.vocalCount*1.31,4.);
     zombieClock=1.1;
    }
   }else if(sight&&ambientClock<=0){spatial(enemyVoice(e.kind),e.x,e.y,.45);ambientClock=3.5;}

   if(e.alert&&sight&&d>(e.kind==Kind::Spitter?3.2:.70)){
    double sp=(e.kind==Kind::Runner?1.45:e.kind==Kind::Crawler?1.85:e.kind==Kind::Spitter?.8:e.kind==Kind::Brute?.69:e.kind==Kind::Overseer?1.13:e.kind==Kind::Warden?1.05:.82)*(difficulty==0?.75:difficulty==2?1.25:1);double dx=(x-e.x)/d*sp*dt,dy=(y-e.y)/d*sp*dt;
    auto clear=[&](double X,double Y){if(!freeAt(world,X,Y,.19)||dist(X,Y,x,y)<.48)return false;for(const auto&o:world.entities)if(&o!=&e&&o.alive&&enemy(o.kind)&&dist(o.x,o.y,X,Y)<.42)return false;return true;};
    double ox=e.x,oy=e.y;
    if(clear(e.x+dx,e.y))e.x+=dx;
    if(clear(e.x,e.y+dy))e.y+=dy;
    if(zombie(e.kind)&&d<6&&time>=e.shuffleAt&&shuffleClock<=0&&dist(ox,oy,e.x,e.y)>.001){
     creatureSound(Cue::ZombieShuffle,e,e.kind==Kind::Runner?.5:.66);e.shuffleAt=time+(e.kind==Kind::Runner?.32:.78);shuffleClock=.16;
    }
   }
   if(sight&&e.kind==Kind::Spitter&&d<5.5&&d>=.8&&e.cooldown<=0){e.cooldown=2.1;e.flash=.25;spatial(Cue::Spit,e.x,e.y);hurt(difficulty==0?4:difficulty==2?12:8);}
   if(sight&&d<.80&&e.cooldown<=0){e.cooldown=1.05;creatureSound(e.kind==Kind::Walker?Cue::ZombieAttack:e.kind==Kind::Runner?Cue::RunnerAttack:Cue::EnemyAttack,e);e.vocalAt=time+2.;int n=e.kind==Kind::Overseer?25:e.kind==Kind::Brute?20:e.kind==Kind::Warden?18:e.kind==Kind::Runner?12:e.kind==Kind::Crawler?7:8;hurt(difficulty==0?n/2:difficulty==2?n+4:n);}
  }
 }
};
}

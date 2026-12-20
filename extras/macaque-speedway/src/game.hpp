#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>
namespace speedway {
constexpr double PI=3.141592653589793, Near=22.0, CameraBack=18.0;
inline double clamp(double x,double a,double b){return std::clamp(x,a,b);}
inline double wrap(double x,double m){x=std::fmod(x,m);return x<0?x+m:x;}
struct Track{const char*name;const char*desc;double length,curve;int laps,theme,unlock;};
inline constexpr Track tracks[]={
 {"CHICKEN COUNTY","FARM COUNTRY / DUCK THE CHICKENS",3200,1.0,3,0,0},
 {"CONE ZONE","CITY STREETS / CONES AND POLICE",3400,1.3,3,1,1},
 {"SNOW JOKE PASS","SNOW / SLIPPERY CORNERS",3400,1.55,3,2,2},
 {"DUSTY DISASTER","DESERT / WIND AND TUMBLEWEEDS",3700,1.8,3,3,3},
 {"MOON MOOTORWAY","LOW GRAVITY / SPACE COWS",3300,1.6,3,4,4},
 {"BANANA BOULEVARD","NIGHT / THE FINAL PEEL",3800,2.0,4,5,5}
};
struct Car{const char*name;const char*bio;double top,acc,handling;uint32_t color;int type,unlock;};
inline constexpr Car cars[]={
 {"RUST ROCKET","THE CHECK ENGINE LIGHT IS DECORATIVE.",176,58,1.08,0xffe55d36,0,0},
 {"GRANNY EXPRESS","LATE FOR BINGO. ZERO MERCY.",170,63,1.22,0xff53b8aa,1,0},
 {"LAWN ENFORCEMENT","FRESHLY CUT GRASS. QUESTIONABLE BRAKES.",164,70,1.34,0xff80ba49,2,1},
 {"TURBO TROLLEY","PLEASE RETURN AFTER CHECKOUT.",184,63,1.18,0xffa7afbd,3,2},
 {"PORCELAIN GT","THE FASTEST SEAT IN THE WEST.",194,67,1.10,0xffe5e9d7,4,3},
 {"BANANA BULLET","POTASSIUM-POWERED PERFORMANCE.",205,73,1.32,0xfff8c83e,5,5}
};
constexpr int TrackCount=sizeof(tracks)/sizeof(*tracks),CarCount=sizeof(cars)/sizeof(*cars);
enum Hazard{Chicken,Cone,Peel,Hay,Boost,Police,TurboCrate,Cow,Repair};
enum Cue{Blip,Crash,Squeak,Cluck,Bonk,Siren,Turbo,Go,Win,Horn,Skid,TirePop,RepairDing};
struct Obstacle{double s,lane;Hazard kind;int usedLap=-1;};
struct SpikeStrip{double s,lane,width=.34;bool consumed=false;};
struct Rival{double s,lane,speed,target;int car;double wobble;bool finished=false;double finish=0;};
inline uint32_t rand32(uint32_t&r){r=r*1664525u+1013904223u;return r;}
inline double rnd(uint32_t&r){return double(rand32(r)>>8)/16777216.;}
struct Progress{
 int unlocked=0,wins=0;std::array<double,TrackCount> records{};
 static std::filesystem::path file(){
  const char*x=getenv("XDG_DATA_HOME"),*h=getenv("HOME");if(x&&*x)return std::filesystem::path(x)/"macaque-speedway/progress";
  return std::filesystem::path(h&&*h?h:".")/".local/share/macaque-speedway/progress";
 }
 bool read(const std::filesystem::path&p){std::ifstream f(p);std::string magic;Progress next;if(!(f>>magic>>next.unlocked>>next.wins)||magic!="SPEEDWAY1"||next.unlocked<0||next.unlocked>=TrackCount||next.wins<0)return false;for(double&t:next.records)if(!(f>>t)||!std::isfinite(t)||t<0||t>36000)return false;*this=next;return true;}
 bool write(const std::filesystem::path&p)const{std::error_code ec;std::filesystem::create_directories(p.parent_path(),ec);if(ec)return false;auto tmp=p;tmp+=".tmp";std::ofstream f(tmp);f<<"SPEEDWAY1 "<<unlocked<<" "<<wins;for(auto t:records)f<<" "<<t;f<<"\n";f.close();if(!f)return false;std::filesystem::rename(tmp,p,ec);return !ec;}
};
struct Controls{bool gas=false,brake=false,left=false,right=false,turbo=false,repair=false,horn=false;};
struct Race{
 int track=0,car=0,difficulty=1;bool practice=false,finished=false,cheated=false,moon=false,infinite=false,giant=false,invincible=false,reverse=false;
 double s=0,x=0,speed=0,steer=0,time=0,countdown=3.3,boost=100,damage=0,spin=0,shake=0,flash=0,sayTime=0,collisionWait=0,overtakeWait=0,pursuit=0,patrolGap=65,patrolLane=0,patrolCooldown=0,tireDamage=0,spikeTimer=0,sirenTimer=0;int tickets=0,escapes=0,spikesHit=0,spikesDeployed=0,spikeBudget=0;int place=6,oldPlace=6,laps=0;uint32_t rng=42;
 std::string message="START YOUR QUESTIONABLE ENGINES!";
 std::vector<Obstacle> hazards;std::vector<SpikeStrip> strips;std::vector<Rival> rivals;std::vector<Cue> cues;
 const Track& t()const{return tracks[track];}const Car& c()const{return cars[car];}
 double shape(double d)const{double u=(reverse?-1:1)*d/t().length*2*PI;return t().curve*(115*std::sin(u*2)+45*std::sin(u*5+.6));}
 double slope(double d)const{double u=(reverse?-1:1)*d/t().length*2*PI;return (reverse?-1:1)*t().curve*(230*std::cos(u*2)+225*std::cos(u*5+.6))*2*PI/t().length;}
 double turn(double d)const{return clamp((slope(d+45)-slope(d-45))*.8,-.85,.85);}
 double obstacleLane(const Obstacle&o)const{double l=reverse?-o.lane:o.lane;if(o.kind==Chicken||o.kind==Cow)l+=.23*std::sin(time*2.8+o.s);if(o.kind==Police)l+=.28*std::sin(time*1.3+o.s);return clamp(l,-.85,.85);}
 double tireFactor()const{return tireDamage>0?.72:1.;}
 double topSpeed()const{return c().top*(1-damage*.0035)*tireFactor();}
 double nextStrip()const{double closest=1e9;for(const auto& strip:strips)if(!strip.consumed&&strip.s>=s)closest=std::min(closest,strip.s-s);return closest;}
 double obstaclePos(const Obstacle&o)const{return reverse?wrap(t().length-o.s,t().length):o.s;}
 void say(std::string msg,double dur=3){message=std::move(msg);sayTime=dur;}
 void start(int tr,int ca,int diff,bool prac=false){
  *this=Race();track=std::clamp(tr,0,TrackCount-1);car=std::clamp(ca,0,CarCount-1);difficulty=std::clamp(diff,0,2);practice=prac;rng=0xa91c17u+track*18931;
  for(int i=0;i<5;i++){double lane=(i%2?-.45:.45)+(i/2)*.04;double z=6+(5-i)*9;rivals.push_back({z,lane,0,100+i*10.,(car+i+1)%CarCount,rnd(rng)*6});}
  for(double z=115;z<t().length-80;z+=84+rnd(rng)*85){int k=int(rnd(rng)*6);Hazard h=k==0?Peel:k==1?Boost:k==2?TurboCrate:track==0?(k==3?Chicken:Hay):track==1?(k==3?Police:Cone):track==2?(k==3?Cow:Cone):track==3?(k==3?Hay:Cone):track==4?(k==3?Cow:Peel):(k==3?Police:Peel);double lane=(int(rnd(rng)*3)-1)*.57;hazards.push_back({z,lane,h});}
  // Ensure every circuit offers recoverable turbo and its signature joke hazard.
  hazards.push_back({t().length*.49,-.65,Boost});hazards.push_back({t().length*.76,.65,TurboCrate});hazards.push_back({t().length*.34,.18,Hazard(track==0?Chicken:track==1?Police:track==4?Cow:Peel)});
  hazards.push_back({t().length*.25,.58,Repair});hazards.push_back({t().length*.59,-.58,Repair});hazards.push_back({t().length*.88,.58,Repair});
  say("START YOUR QUESTIONABLE ENGINES!",4);
 }
 void cheat(int which){cheated=true;if(which==0)infinite=!infinite;if(which==1)moon=!moon;if(which==2)giant=!giant;if(which==3){invincible=!invincible;damage=0;tireDamage=0;}if(which==4){reverse=!reverse;for(auto &o:hazards)o.usedLap=-1;strips.clear();spikeTimer=1;}if(which==5){damage=0;boost=100;tireDamage=0;}}
 void spikeHit(){
  if(invincible){cues.push_back(Bonk);say("INDESTRUCTIBLE TIRES. THE LAW IS CONFUSED.");return;}
  spikesHit++;tireDamage=8;damage=std::min(90.,damage+8);speed*=.66;shake=.65;flash=.35;spin=.75;cues.push_back(TirePop);
  say("POP! YOUR TIRES HAVE RESIGNED.",3.5);
 }
 void beginPursuit(){
  pursuit=track==1||track==5?13:10;patrolGap=32;patrolLane=clamp(x+.35,-.8,.8);patrolCooldown=25;spikeTimer=1.25;spikeBudget=difficulty==2?2:1;sirenTimer=0;
  cues.push_back(Siren);say(track==4?"SPACE PATROL! YOU BROKE THE MOON SPEED LIMIT.":"POLICE PURSUIT! YOUR FAN CLUB HAS ARRIVED.",3);
 }
 bool deployStrip(){
  // Deliberately exaggerated arcade obstacle, limited to part of the road.
  if(spikeBudget<=0||s+320>=t().length*t().laps)return false;
  double lane=(rnd(rng)<.5?-.48:.48);
  strips.push_back({s+clamp(speed*1.65,190.,335.),lane,.35,false});
  spikeBudget--;spikesDeployed++;cues.push_back(Siren);say("SPIKES AHEAD! THE COPS BROUGHT EXTRA POINTS.",3.0);return true;
 }
 void hit(const Obstacle&o){
  if(o.kind==Repair){tireDamage=0;damage=std::max(0.,damage-18);cues.push_back(RepairDing);say("FREE PIT SERVICE! DO NOT READ THE WARRANTY.");return;}
  if(o.kind==Boost||o.kind==TurboCrate){boost=std::min(100.,boost+(o.kind==Boost?35:65));speed=std::min(c().top*1.18,speed+15);cues.push_back(Turbo);say(o.kind==TurboCrate?"EXTRA SPICY TURBO DELIVERED!":"TURBO! WHAT COULD POSSIBLY GO WRONG?");return;}
  if(invincible){cues.push_back(Bonk);say("NOT EVEN INSURANCE CAN STOP YOU.");return;}
  collisionWait=.7;shake=.5;flash=.25;speed*=o.kind==Peel?.79:.64;damage=std::min(90.,damage+(o.kind==Police?15:9));
  switch(o.kind){case Chicken:cues.push_back(Cluck);say("THE CHICKEN HAS FILED A COMPLAINT.");spin=.45;break;
  case Cow:cues.push_back(Bonk);say("MOO-VE! THAT WAS A PRETTY BIG SPEED BUMP.");spin=.6;break;
  case Peel:cues.push_back(Squeak);say("BANANA 1. DRIVER 0.");spin=moon?1.1:.9;break;
  case Police:cues.push_back(Siren);say("THE OFFICER WOULD LIKE A WORD. SEVERAL WORDS.");break;
  case Hay:cues.push_back(Crash);say("HAY! WATCH WHERE YOU ARE GOING.");break;
  default:cues.push_back(Bonk);say("CONE GRATULATIONS. YOU HIT ONE.");break;}
 }
 void step(double dt,Controls a){
  if(finished||dt<=0)return;
  dt=std::min(dt,.05);
  sayTime=std::max(0.,sayTime-dt);shake=std::max(0.,shake-dt);flash=std::max(0.,flash-dt);spin=std::max(0.,spin-dt);collisionWait=std::max(0.,collisionWait-dt);overtakeWait=std::max(0.,overtakeWait-dt);
  if(countdown>0){countdown-=dt;if(countdown<=0){cues.push_back(Go);say("GO! THE BRAKES ARE OPTIONAL!",2.5);}return;}
  time+=dt;if(tireDamage>0){tireDamage=std::max(0.,tireDamage-dt);if(tireDamage==0){cues.push_back(RepairDing);say("TIRES FIXED! THE PIT CREW USED DUCT TAPE.",2.5);}}double old=s;double oldX=x;double top=topSpeed();bool turbo=a.turbo&&boost>0&&speed>22&&a.gas;double target=top*(turbo?1.36:1);
  if(a.gas)speed+=c().acc*(turbo?1.72:1)*tireFactor()*dt;
  else speed-=dt*(17+speed*.12);
  if(a.brake)speed-=dt*115;
  if(speed>target)speed-=dt*72;
  speed=clamp(speed,0.,target+2);
  if(turbo){if(!infinite)boost=std::max(0.,boost-dt*23);if(int(time*4)!=int((time-dt)*4))cues.push_back(Turbo);}
  else boost=std::min(100.,boost+dt*1.9);
  double control=(a.right?1:0)-(a.left?1:0);steer+=(control-steer)*std::min(1.,dt*(track==2?3.3:8.));
  if(spin>0)steer+=std::sin(time*19)*.5;
  x+=steer*dt*c().handling*(.32+speed*.0075)*(tireDamage>0?.74:1)/(moon?1.45:1.0);
  if(tireDamage>0)x+=std::sin(time*16)*dt*.18;
  x-=turn(s)*dt*(speed/top)*(speed/top)*.67;
  if(std::abs(x)>1){speed-=dt*65;if(std::abs(x)>1.22&&collisionWait<=0){damage=std::min(90.,damage+(invincible?0:2));collisionWait=.55;cues.push_back(Skid);say("THE ROAD IS OVER THERE.",2.0);shake=.24;}}
  x=clamp(x,-1.25,1.25);speed=std::max(0.,speed);s+=speed*dt;
  // Cartoon patrols join every circuit; city and night circuits sustain longer chases.
  patrolCooldown=std::max(0.,patrolCooldown-dt);
  if(patrolCooldown<=0&&speed>(difficulty==0?138:125)&&time>8&&pursuit<=0)beginPursuit();
  if(pursuit>0){
   pursuit-=dt;spikeTimer-=dt;sirenTimer-=dt;
   if(sirenTimer<=0){cues.push_back(Siren);sirenTimer=2.2;}
   if(spikeTimer<=0&&spikeBudget>0){if(deployStrip())spikeTimer=4.8;else spikeBudget=0;}
   patrolLane+=(x-patrolLane)*dt*.55;patrolGap+=dt*(speed-(c().top*.89+8+4*difficulty));patrolGap=clamp(patrolGap,1.,110.);
   // Allow a short opening chase so the spike deployment is visible before the cartoon ticket.
   if(spikeBudget<(difficulty==2?2:1)&&patrolGap<4&&std::abs(patrolLane-x)<.28&&spikeTimer<3.5){
    if(!invincible){speed*=.76;damage=std::min(90.,damage+6);}
    pursuit=0;tickets++;shake=.32;cues.push_back(Siren);say("TICKET ISSUED: EXCESSIVE NONSENSE.");
   }else if(pursuit<=0||(patrolGap>=108&&spikeBudget<(difficulty==2?2:1))){pursuit=0;escapes++;say("POLICE LOST! THEY STOPPED FOR DONUTS.",3);cues.push_back(Blip);}
  }
  // Swept collision with absolute-distance one-shot obstacles. Lane interpolation
  // prevents crossing the whole strip between simulation frames without a hit.
  for(auto& strip:strips)if(!strip.consumed&&old<=strip.s&&s>=strip.s){
   strip.consumed=true;double f=clamp((strip.s-old)/std::max(.001,s-old),0.,1.),lane=oldX+(x-oldX)*f;
   if(std::abs(lane-strip.lane)<=strip.width+(giant?.16:.10))spikeHit();
   else{cues.push_back(Blip);say("NICE! ZERO POINTS FOR THE SPIKE SQUAD.",2.5);}
  }
  strips.erase(std::remove_if(strips.begin(),strips.end(),[&](const auto& strip){return strip.s<s-90;}),strips.end());
  if(a.horn){cues.push_back(Horn);say("HONK IF YOUR WARRANTY IS VOID!",2.3);}
  // Each obstacle is consumed only once per lap, including FPS-independent swept hits.
  for(auto&o:hazards){double pos=obstaclePos(o);int lap=int((s-pos)/t().length);if(s<pos)lap=-1;double z=pos+lap*t().length;if(lap>=0&&o.usedLap!=lap&&old<=z+3&&s>=z&&std::abs(x-obstacleLane(o))<(giant?.34:.24)){
   if(o.kind==Boost||o.kind==TurboCrate||o.kind==Repair||collisionWait<=0){hit(o);o.usedLap=lap;}
  }}
  for(auto&r:rivals){
   if(r.finished)continue;
   double goal=(cars[r.car].top*.81+9+9*difficulty+7*std::sin(r.wobble+time*.37))*(practice?.96:1);
   r.speed+=clamp(goal-r.speed,-52*dt,50*dt);double before=r.s;r.s+=r.speed*dt;
   double laneTarget=.65*std::sin(time*.24+r.wobble)+.1*std::sin(time*.9+r.wobble);r.lane+=(laneTarget-r.lane)*dt*.9;
   if(collisionWait<=0&&std::abs(s-r.s)<9&&s>=before-7&&s<r.s+7&&std::abs(x-r.lane)<.23&&speed>r.speed+5){speed*=.81;r.speed*=.94;damage=std::min(90.,damage+(invincible?0:4));collisionWait=.8;shake=.3;cues.push_back(Bonk);say("THAT IS NOT HOW BUMP DRAFTING WORKS.");}
   if(r.s>=t().length*t().laps){r.finished=true;r.finish=time;}
  }
  place=1;for(auto&r:rivals)if(r.s>s||r.finished)place++;
  if(place<oldPlace&&overtakeWait<=0){say("OVERTAKE! SOMEONE TELL THEIR GRANDMA.",2.3);overtakeWait=4;cues.push_back(Blip);}oldPlace=place;
  int lap=int(s/t().length);if(lap>laps&&lap<t().laps){say(lap+1==t().laps?"FINAL LAP! KEEP THE WHEELS ATTACHED!":"LAP COMPLETE! YOUR INSURER IS CRYING.");cues.push_back(Go);}laps=lap;
  if(s>=t().length*t().laps){s=t().length*t().laps;finished=true;place=1;for(auto&r:rivals)if(r.finished&&r.finish<time)place++;cues.push_back(Win);say(place==1?"YOU WON! INVEST IN A NEW BUMPER.":place<=3?"PODIUM! BEHOLD THE POWER OF BAD DRIVING.":"YOU FINISHED! TECHNICALLY A SUCCESS.");}
 }
 bool reward(Progress&p)const{if(!finished||practice||cheated)return false;if(!p.records[track]||time<p.records[track])p.records[track]=time;if(place==1)p.wins++;if(place<=3&&track==p.unlocked&&p.unlocked<TrackCount-1)p.unlocked++;return true;}
};
}

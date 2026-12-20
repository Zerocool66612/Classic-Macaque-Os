#include "sdl_compat.hpp"
#include "render.hpp"
#include "audio.hpp"
#include <cstring>
#include <iostream>
#include <cassert>
using namespace speedway;
enum Key{A=4,D=7,H=11,M=16,S=22,W=26,ENTER=40,ESC=41,SPACE=44,F1=58,F11=68,RIGHT=79,LEFT=80,DOWN=81,UP=82,LSHIFT=225,RSHIFT=229};
struct Input{std::array<uint8_t,512> now{},old{};bool l=false,previous=false;float x=0,y=0;
 void read(SDL_Renderer*r){old=now;previous=l;SDL_PumpEvents();int n=0;auto*k=SDL_GetKeyboardState(&n);now.fill(0);if(k&&n>0)std::memcpy(now.data(),k,std::min(n,int(now.size())));int mx,my;l=SDL_GetMouseState(&mx,&my)&1;SDL_RenderWindowToLogical(r,mx,my,&x,&y);}
 bool held(int k)const{return now[k];}bool press(int k)const{return now[k]&&!old[k];}bool click()const{return l&&!previous;}
};
enum class Screen{Title,Garage,Tracks,Play,Pause,Cheats,Controls,Results};
struct App{
 SDL_Window*w;SDL_Renderer*r;SDL_Texture*t;Canvas canvas;Race race;Audio audio;Input input;Progress progress;
 Screen screen=Screen::Title,back=Screen::Title;int selection=0,car=0,track=0,difficulty=1;bool running=true,fullscreen=true,practice=false,saveError=false;
 double attract=0;
 Color ink=rgb(16,23,38),rowColor=rgb(29,41,59),edge=rgb(79,112,138),cream=rgb(246,232,192),muted=rgb(151,181,196),yellow=rgb(255,192,78),teal=rgb(96,222,208);
 App(SDL_Window*win,SDL_Renderer*ren,SDL_Texture*tex,bool fs):w(win),r(ren),t(tex),fullscreen(fs){progress.read(Progress::file());race.start(0,0,1,true);}
 void set(Screen s){selection=0;screen=s;SDL_ShowCursor(s==Screen::Play?0:1);}
 void start(){race.start(track,car,difficulty,practice);audio.effects.clear();saveError=false;set(Screen::Play);}
 void toggleFull(){if(SDL_SetWindowFullscreen(w,fullscreen?0u:SDL_WINDOW_FULLSCREEN_DESKTOP)==0)fullscreen=!fullscreen;}
 bool available(int unlock)const{return practice||progress.unlocked>=unlock;}
 std::vector<std::string> rows()const{
  switch(screen){
   case Screen::Title:return {"CHAMPIONSHIP","QUICK RACE / PRACTICE","GARAGE","DIFFICULTY / "+std::string(difficulty==0?"SUNDAY DRIVER":difficulty==1?"STANDARD":"ROAD RAGE"),"HOW TO DRIVE","QUIT"};
   case Screen::Garage:return {"PREVIOUS VEHICLE","NEXT VEHICLE",available(cars[car].unlock)?"SELECT AND RETURN":"LOCKED / KEEP RACING","BACK"};
   case Screen::Tracks:return {"PREVIOUS CIRCUIT","NEXT CIRCUIT",available(tracks[track].unlock)?"START RACE":"LOCKED / PLACE IN TOP 3","BACK"};
   case Screen::Pause:return {"RESUME RACE","RESTART RACE","SECRET CHEATS","HOW TO DRIVE","RETURN TO TITLE","QUIT"};
   case Screen::Cheats:return {std::string("ABSURD TURBO / ")+(race.infinite?"ON":"OFF"),std::string("MOON GRAVITY / ")+(race.moon?"ON":"OFF"),std::string("GIANT WHEELS / ")+(race.giant?"ON":"OFF"),std::string("INVINCIBLE BUMPER / ")+(race.invincible?"ON":"OFF"),std::string("BACKWARDS CIRCUIT / ")+(race.reverse?"ON":"OFF"),"FREE REPAIR AND TURBO","BACK TO RACE"};
   case Screen::Results:return {(!practice&&race.place<=3&&track<TrackCount-1&&!race.cheated)?"NEXT CIRCUIT":"CHOOSE CIRCUIT","RACE AGAIN","RETURN TO TITLE"};
   default:return {};
  }
 }
 void action(int i){audio.play(Blip);
  if(screen==Screen::Title){if(i<=1){practice=i==1;if(!available(cars[car].unlock))car=0;track=practice?track:progress.unlocked;set(Screen::Tracks);}else if(i==2){practice=false;if(!available(cars[car].unlock))car=0;set(Screen::Garage);}else if(i==3)difficulty=(difficulty+1)%3;else if(i==4){back=screen;set(Screen::Controls);}else if(i==5)running=false;}
  else if(screen==Screen::Garage){if(i==0)car=(car+CarCount-1)%CarCount;else if(i==1)car=(car+1)%CarCount;else if(i==2&&available(cars[car].unlock))set(Screen::Title);else if(i==3){if(!available(cars[car].unlock))car=0;set(Screen::Title);}}
  else if(screen==Screen::Tracks){if(i==0)track=(track+TrackCount-1)%TrackCount;else if(i==1)track=(track+1)%TrackCount;else if(i==2&&available(tracks[track].unlock))start();else if(i==3)set(Screen::Title);}
  else if(screen==Screen::Pause){if(i==0)set(Screen::Play);else if(i==1)start();else if(i==2)set(Screen::Cheats);else if(i==3){back=screen;set(Screen::Controls);}else if(i==4)set(Screen::Title);else if(i==5)running=false;}
  else if(screen==Screen::Cheats){if(i<6)race.cheat(i);else set(Screen::Play);}
  else if(screen==Screen::Results){if(i==0){if(!practice&&race.place<=3&&track<TrackCount-1&&!race.cheated&&progress.unlocked>track)track++;set(Screen::Tracks);}else if(i==1)start();else set(Screen::Title);}
 }
 void keyframe(double dt){
  input.read(r);if(SDL_HasEvent(SDL_QUIT))running=false;SDL_FlushEvents(SDL_FIRSTEVENT,SDL_LASTEVENT);
  if(input.press(F11))toggleFull();
  if(input.press(M))audio.toggle();
  if(screen==Screen::Play){if(input.press(ESC)||!(SDL_GetWindowFlags(w)&SDL_WINDOW_INPUT_FOCUS)){set(Screen::Pause);return;}if(input.press(F1)){set(Screen::Cheats);return;}
   Controls a;a.gas=input.held(W)||input.held(UP);a.brake=input.held(S)||input.held(DOWN);a.left=input.held(A)||input.held(LEFT);a.right=input.held(D)||input.held(RIGHT);a.turbo=input.held(SPACE)||input.held(LSHIFT)||input.held(RSHIFT);a.horn=input.press(H);
   race.step(dt,a);for(auto cue:race.cues)audio.play(cue);race.cues.clear();if(race.finished){if(race.reward(progress))saveError=!progress.write(Progress::file());set(Screen::Results);}
  }else if(screen==Screen::Controls){if(input.press(ESC)||input.press(ENTER)||input.click())set(back);}
  else if(input.press(ESC)){if(screen==Screen::Pause||screen==Screen::Cheats)set(Screen::Play);else if(screen!=Screen::Title){if(screen==Screen::Garage&&!available(cars[car].unlock))car=0;set(Screen::Title);}}
  else{
   auto items=rows();if(!items.empty()){
    if(input.press(UP))selection=(selection+int(items.size())-1)%items.size();
    if(input.press(DOWN))selection=(selection+1)%items.size();
    if(screen==Screen::Garage||screen==Screen::Tracks){if(input.press(LEFT))action(0);if(input.press(RIGHT))action(1);}
    if(input.click()&&input.x>=46&&input.x<=405&&input.y>=168){int i=int(input.y-168)/32;if(i>=0&&i<int(items.size())&&int(input.y-168)%32<28){selection=i;action(i);}}
    else if(input.press(ENTER)||input.press(SPACE))action(selection);
   }
  }
  audio.update(race.speed,screen==Screen::Play,input.held(SPACE));
 }
 void menu(){
  canvas.tint(ink,.57);canvas.rect(26,24,748,402,ink);canvas.frame(26,24,748,402,edge);canvas.rect(26,24,748,4,yellow);
  if(screen==Screen::Title){
   text(canvas,46,41,"MACAQUE EXTRAS / ARCADE SERIES",1,muted);text(canvas,44,58,"SPEEDWAY",8,cream);canvas.rect(44,119,710,2,teal);text(canvas,46,131,"FAST CARS. BAD DECISIONS.",2,yellow);
   Race preview;preview.start(0,car,1,true);preview.s=370;preview.countdown=0;preview.time=5;Canvas art;scene(art,preview);
   // Wide inset poster crops the horizon and player's car from the original engine.
   for(int y=0;y<169;y++)for(int x=0;x<318;x++)canvas.dot(433+x,170+y,art.p[(90+y*2)*SW+(82+x*2)]);
   canvas.frame(432,169,320,171,edge);text(canvas,434,353,"6 CIRCUITS / 6 QUESTIONABLE CARS",1,cream);text(canvas,434,369,"WIN RACES. UNLOCK NONSENSE.",1,teal);text(canvas,434,385,"POLICE CHASES / SPIKE STRIPS",1,muted);
  }else{
   std::string name=screen==Screen::Garage?"THE GARAGE":screen==Screen::Tracks?"CIRCUIT SELECT":screen==Screen::Pause?"PIT STOP":screen==Screen::Cheats?"SECRET CHEATS":screen==Screen::Controls?"DRIVING SCHOOL":screen==Screen::Results?"RACE RESULTS":"";
   text(canvas,46,42,"MACAQUE SPEEDWAY",1,muted);text(canvas,44,62,name,5,cream);canvas.rect(44,111,710,2,teal);
   if(screen==Screen::Garage){text(canvas,46,132,"PICK YOUR QUESTIONABLE VEHICLE",2,yellow);carSprite(canvas,592,295,222,car);centeredRight(307,cars[car].name,2,cream);centeredRight(327,available(cars[car].unlock)?"READY TO RACE":"UNLOCK AT CIRCUIT "+std::to_string(cars[car].unlock+1),1,available(cars[car].unlock)?teal:yellow);gauge(canvas,435,350,144,"TOP SPEED",cars[car].top/220,teal);gauge(canvas,606,350,144,"HANDLING",cars[car].handling/1.5,yellow);text(canvas,434,382,cars[car].bio,1,muted);}
   if(screen==Screen::Tracks){text(canvas,46,132,practice?"PRACTICE / ALL CIRCUITS":"CHAMPIONSHIP / TOP 3 TO ADVANCE",2,yellow);Race preview;preview.start(track,car,difficulty,true);preview.s=1300;preview.countdown=0;Canvas art;scene(art,preview);for(int y=0;y<152;y++)for(int x=0;x<318;x++)canvas.dot(433+x,168+y,art.p[(56+y*2)*SW+(82+x*2)]);canvas.frame(432,167,320,154,edge);centeredRight(330,tracks[track].name,2,cream);centeredRight(349,tracks[track].desc,1,muted);centeredRight(365,std::to_string(tracks[track].laps)+" LAPS / "+(available(tracks[track].unlock)?"UNLOCKED":"LOCKED"),1,teal);if(progress.records[track]>0)centeredRight(382,"BEST "+clockText(progress.records[track]),1,yellow);}
   if(screen==Screen::Pause||screen==Screen::Cheats){text(canvas,46,132,screen==Screen::Cheats?"CHEATS DISABLE RECORDS AND UNLOCKS":"THE PIT CREW IS REASSESSING ITS CHOICES",1,yellow);carSprite(canvas,594,298,220,race.car);centeredRight(315,race.c().name,2,cream);centeredRight(341,"POSITION "+std::to_string(race.place)+"/6   LAP "+std::to_string(std::min(race.laps+1,race.t().laps)),1,muted);centeredRight(358,race.cheated?"SANDBOX RACE":"RACE IN PROGRESS",1,teal);}
   if(screen==Screen::Results){text(canvas,46,132,race.message,1,yellow);centeredRight(175,race.place==1?"FIRST PLACE":race.place<=3?"PODIUM FINISH":"FINISHED",2,yellow);centeredRight(200,std::to_string(race.place)+"/6",7,cream);centeredRight(272,clockText(race.time),2,teal);carSprite(canvas,594,365,155,race.car);text(canvas,48,287,"POLICE LOST "+std::to_string(race.escapes)+" / TICKETS "+std::to_string(race.tickets),1,teal);text(canvas,48,304,"SPIKE STRIPS HIT "+std::to_string(race.spikesHit),1,muted);centeredRight(380,saveError?"SAVE FAILED":race.practice||race.cheated?"PRACTICE / NO RECORD":"CHAMPIONSHIP RESULT SAVED",1,muted);}
   if(screen==Screen::Controls){
    std::array<std::pair<std::string,std::string>,8> controls={{{"W / UP","ACCELERATE"},{"S / DOWN","BRAKE"},{"A D / LEFT RIGHT","STEER"},{"SPACE / SHIFT","TURBO BOOST"},{"H","HONK YOUR QUESTIONABLE HORN"},{"ESC","PAUSE / PIT STOP"},{"F1","SECRET CHEATS"},{"F11 / M","FULLSCREEN / MUTE"}}};
    for(size_t i=0;i<controls.size();i++){int y=135+i*29;text(canvas,52,y,controls[i].first,2,yellow);text(canvas,346,y,controls[i].second,2,cream);canvas.rect(48,y+20,702,1,rowColor);}
    centered(canvas,382,"ENTER / ESC / CLICK TO RETURN",1,muted);return;
   }
  }
  auto options=rows();for(size_t i=0;i<options.size();i++){int y=168+int(i)*32;bool sel=int(i)==selection;canvas.rect(46,y,359,28,sel?rgb(48,76,93):rowColor);canvas.frame(46,y,359,28,sel?yellow:edge);if(sel)canvas.rect(46,y,4,28,yellow);text(canvas,57,y+10,sel?">":" ",1,yellow);text(canvas,72,y+10,options[i],1,cream);}
  text(canvas,46,407,"ARROWS / ENTER OR CLICK",1,muted);text(canvas,435,407,audio.mute?"M / MUTED":"M / SOUND ON",1,muted);text(canvas,628,407,"F11 / FULLSCREEN",1,muted);
 }
 void centeredRight(int y,std::string s,int size,Color col){text(canvas,592-tw(s,size)/2,y,s,size,col);}
 void draw(){if(screen==Screen::Title){race.s=340+attract;scene(canvas,race);}else scene(canvas,race);if(screen==Screen::Play)hud(canvas,race);else menu();
   SDL_UpdateTexture(t,nullptr,canvas.p.data(),SW*4);SDL_SetRenderDrawColor(r,0,0,0,255);SDL_RenderClear(r);SDL_RenderCopy(r,t,nullptr,nullptr);SDL_RenderPresent(r);
 }
};
void ppm(const Canvas&c,const std::string&path){std::ofstream f(path,std::ios::binary);f<<"P6\n"<<c.w<<" "<<c.h<<"\n255\n";for(auto p:c.p){char b[]={char(p>>16),char(p>>8),char(p)};f.write(b,3);}}
void selftest(){
 for(int tr=0;tr<TrackCount;tr++){Race g;g.start(tr,tr%CarCount,0);assert(g.hazards.size()>10&&g.rivals.size()==5);g.countdown=0;g.invincible=true;g.infinite=true;g.cheated=true;
  for(int i=0;i<22000&&!g.finished;i++){Controls u;u.gas=true;u.turbo=true;u.right=g.x<-.06;u.left=g.x>.06;g.step(.016,u);assert(std::isfinite(g.s)&&std::abs(g.x)<=1.251&&g.boost>=0&&g.boost<=100);}
  assert(g.finished&&g.place>=1&&g.place<=6&&g.spikesDeployed>0);Progress p;assert(!g.reward(p));std::cout<<tracks[tr].name<<" : "<<g.time<<" sec, position "<<g.place<<"\n";
 }
 // Deterministic spike/repair, pursuit and safe-lane regression scenarios.
 for(int tr=0;tr<TrackCount;tr++){
  Race p;p.start(tr,0,1);p.countdown=0;p.time=9;p.s=300;p.speed=165;p.hazards.clear();p.rivals.clear();Controls a;a.gas=true;
  for(int f=0;f<160&&p.spikesDeployed==0;f++){a.left=p.x>.03;a.right=p.x<-.03;p.step(.016,a);}
  assert(p.spikesDeployed==1&&!p.strips.empty()&&p.strips.front().s>p.s);
 }
 Race spike;spike.start(1,0,1);spike.countdown=0;spike.time=3;spike.s=100;spike.x=-.48;spike.speed=130;spike.hazards.clear();spike.rivals.clear();spike.strips={{103,-.48,.35,false}};Controls drive;drive.gas=true;
 spike.step(.04,drive);assert(spike.spikesHit==1&&spike.tireDamage>0&&spike.strips[0].consumed&&spike.topSpeed()<spike.c().top*.75);spike.step(.04,drive);assert(spike.spikesHit==1);
 spike.hit({0,0,Repair});assert(spike.tireDamage==0&&spike.topSpeed()>spike.c().top*.95);
 Race dodge;dodge.start(1,0,1);dodge.countdown=0;dodge.s=100;dodge.x=.60;dodge.speed=130;dodge.hazards.clear();dodge.rivals.clear();dodge.strips={{103,-.48,.35,false}};dodge.step(.04,drive);assert(dodge.spikesHit==0&&dodge.tireDamage==0&&dodge.strips[0].consumed);
 dodge.invincible=true;dodge.spikeHit();assert(!dodge.tireDamage);
 spike.tireDamage=.01;spike.step(.04,drive);assert(spike.tireDamage==0);
 Race chase;chase.start(0,0,1);chase.countdown=0;chase.beginPursuit();chase.pursuit=.001;chase.step(.02,drive);assert(chase.escapes==1&&chase.pursuit==0);
 chase.beginPursuit();chase.patrolGap=1;chase.patrolLane=chase.x;chase.spikeBudget=0;chase.spikeTimer=1;chase.step(.02,drive);assert(chase.tickets==1&&chase.pursuit==0);
 std::cout<<"Police chase, spike deployment on six circuits, swept hit/miss, repair and escape tests passed.\n";
 Race g;g.start(0,0,1);g.countdown=0;g.s=100;g.speed=100;g.x=0;g.hazards={{102,0,Peel}};Controls u;u.gas=true;g.step(.03,u);assert(g.spin>0&&g.damage>0&&g.hazards[0].usedLap==0);g.cheat(0);assert(g.infinite&&g.cheated);g.start(0,0,1);g.finished=true;g.time=45;g.place=2;Progress p;assert(g.reward(p)&&p.unlocked==1&&p.records[0]==45);g.practice=true;assert(!g.reward(p));auto temp=std::filesystem::temp_directory_path()/("speedway-selftest-"+std::to_string(std::rand()))/"progress";assert(p.write(temp));Progress p2;assert(p2.read(temp)&&p2.unlocked==1&&p2.records[0]==45);std::filesystem::remove(temp);std::filesystem::remove(temp.parent_path());std::cout<<"Gameplay, collision, unlock, cheat and persistence tests passed.\n";
}
int main(int argc,char**argv){
 bool fs=true,smoke=false;std::string preview;for(int i=1;i<argc;i++){std::string a=argv[i];if(a=="--self-test"){selftest();return 0;}if(a=="--windowed")fs=false;if(a=="--smoke-test"){smoke=true;fs=false;}if(a=="--preview"&&i+1<argc)preview=argv[++i];}
 if(SDL_Init(SDL_INIT_VIDEO|SDL_INIT_TIMER)!=0){std::cerr<<SDL_GetError()<<"\n";return 1;}SDL_SetHint("SDL_RENDER_SCALE_QUALITY","0");
 auto*w=SDL_CreateWindow("Macaque Speedway",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,1280,720,SDL_WINDOW_RESIZABLE|SDL_WINDOW_ALLOW_HIGHDPI|(fs?SDL_WINDOW_FULLSCREEN_DESKTOP:0));if(!w&&fs){fs=false;w=SDL_CreateWindow("Macaque Speedway",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,1280,720,SDL_WINDOW_RESIZABLE);}if(!w){std::cerr<<SDL_GetError()<<"\n";SDL_Quit();return 1;}
 auto*r=SDL_CreateRenderer(w,-1,SDL_RENDERER_ACCELERATED|SDL_RENDERER_PRESENTVSYNC);if(!r)r=SDL_CreateRenderer(w,-1,SDL_RENDERER_SOFTWARE);if(!r){std::cerr<<SDL_GetError()<<"\n";SDL_DestroyWindow(w);SDL_Quit();return 1;}SDL_RenderSetLogicalSize(r,SW,SH);
 auto*t=SDL_CreateTexture(r,SDL_PIXELFORMAT_ARGB8888,SDL_TEXTUREACCESS_STREAMING,SW,SH);if(!t){SDL_DestroyRenderer(r);SDL_DestroyWindow(w);SDL_Quit();return 1;}
 {App app(w,r,t,fs);if(smoke){app.draw();if(!preview.empty())ppm(app.canvas,preview+"-title.ppm");app.set(Screen::Garage);app.car=3;app.draw();if(!preview.empty())ppm(app.canvas,preview+"-garage.ppm");for(int i=0;i<TrackCount;i++){app.track=i;app.car=i;app.start();app.race.countdown=0;app.race.s=270;app.race.speed=160;app.race.time=3.8;app.race.say(i==0?"THE CHICKEN HAS FILED A COMPLAINT.":i==1?"POLICE PURSUIT! YOUR FAN CLUB HAS ARRIVED.":i==2?"THE ROAD IS OVER THERE.":i==3?"HAY! WATCH WHERE YOU ARE GOING.":i==4?"MOO-VE! THAT WAS A PRETTY BIG SPEED BUMP.":"BANANA 1. DRIVER 0.");app.draw();if(!preview.empty())ppm(app.canvas,preview+"-track-"+std::to_string(i+1)+".ppm");}app.track=1;app.car=0;app.start();app.race.countdown=0;app.race.s=620;app.race.speed=172;app.race.time=12;app.race.beginPursuit();app.race.strips={{675,-.48,.35,false}};app.race.say("SPIKES AHEAD! THE COPS BROUGHT EXTRA POINTS.");app.draw();if(!preview.empty())ppm(app.canvas,preview+"-police.ppm");app.race.strips[0].consumed=true;app.race.spikeHit();app.draw();if(!preview.empty())ppm(app.canvas,preview+"-flat-tire.ppm");app.audio.play(Cluck);app.audio.play(Horn);app.audio.play(TirePop);app.audio.play(RepairDing);app.audio.update(110,true,true);std::cout<<"SDL texture, six scenes, menus and audio smoke test passed.\n";}
 else{uint32_t last=SDL_GetTicks();while(app.running){uint32_t now=SDL_GetTicks();double dt=std::min(.05,double(now-last)/1000);last=now;app.attract+=dt*12;app.keyframe(dt);app.draw();uint32_t elapsed=SDL_GetTicks()-now;if(elapsed<16)SDL_Delay(16-elapsed);}}}
 SDL_DestroyTexture(t);SDL_DestroyRenderer(r);SDL_DestroyWindow(w);SDL_Quit();return 0;
}

#include "sdl_compat.hpp"
#include "game.hpp"
#include "render.hpp"
#include "sound.hpp"
#include <cstdlib>
#include <cstring>
#include <cassert>
namespace ob=outbreak;
using namespace outbreak;
// SDL's physical scancode indices let the native game work with any keyboard layout.
enum Key{A=4,D=7,E=8,F=9,M=16,R=21,S=22,W=26,K1=30,K2=31,K3=32,K4=33,K5=34,K6=35,K7=36,K8=37,ENTER=40,ESC=41,TAB=43,SPACE=44,F1=58,F11=68,RIGHT=79,LEFT=80,DOWN=81,UP=82,LSHIFT=225,RSHIFT=229};
struct Input{std::array<uint8_t,512> now{},old{};bool left=false,previousLeft=false;int mx=0,my=0,dx=0,dy=0;float lx=0,ly=0;
 void read(SDL_Renderer*r){old=now;previousLeft=left;SDL_PumpEvents();int n=0;auto keys=SDL_GetKeyboardState(&n);now.fill(0);if(keys&&n>0)std::memcpy(now.data(),keys,std::min(n,int(now.size())));left=(SDL_GetMouseState(&mx,&my)&1)!=0;SDL_GetRelativeMouseState(&dx,&dy);SDL_RenderWindowToLogical(r,mx,my,&lx,&ly);}
 bool held(int k)const{return now[k];}bool press(int k)const{return now[k]&&!old[k];}bool click()const{return left&&!previousLeft;}
};
enum class Screen {Title,Play,Pause,Controls,Cheats,Dead,Victory};
struct App {
 SDL_Window*window;SDL_Renderer*renderer;SDL_Texture*texture;Canvas canvas;Art art;Game game;Sound sound;Input input;
 Screen screen=Screen::Title,back=Screen::Title;int selected=0,difficulty=1,practiceSector=0;bool run=true,fullscreen=true,fireReady=false;Checkpoint saved;bool hasSave=false;uint32_t last=0;
 const Color cream=rgb(231,229,199),muted=rgb(150,174,161),amber=rgb(221,176,85),red=rgb(180,72,63),panel=rgb(19,30,31);
 App(SDL_Window*w,SDL_Renderer*r,SDL_Texture*t,bool fs):window(w),renderer(r),texture(t),fullscreen(fs){game.newGame(1);hasSave=readCheckpoint(savePath(),saved);setScreen(Screen::Title);}
 void setScreen(Screen s){screen=s;selected=0;fireReady=false;SDL_SetRelativeMouseMode(s==Screen::Play?SDL_TRUE:SDL_FALSE);SDL_ShowCursor(s==Screen::Play?0:1);int x,y;SDL_GetRelativeMouseState(&x,&y);}
 void saveProgress(){if(game.practice||game.cheated)return;if(writeCheckpoint(savePath(),game.start)){saved=game.start;hasSave=true;}else game.say("CHECKPOINT COULD NOT BE WRITTEN",3);}
 void startRun(bool practice=false){sound.clear();game.newGame(difficulty,practice,practiceSector);if(!practice)saveProgress();setScreen(Screen::Play);}
 void restart(){sound.clear();game.load(game.start,true);setScreen(Screen::Play);}
 std::vector<std::string> menu()const{
  switch(screen){case Screen::Title:return {"NEW CAMPAIGN",hasSave?"CONTINUE CHECKPOINT":"CONTINUE / NO SAVE",std::string("DIFFICULTY / ")+(difficulty==0?"STORY":difficulty==1?"STANDARD":"HARDCORE"),"PRACTICE / SECTOR "+num(practiceSector+1)+"  < >","CONTROLS","QUIT GAME"};
   case Screen::Pause:return {"RESUME GAME","RESTART CHECKPOINT","CONTROLS","CHEATS","RETURN TO TITLE","QUIT GAME"};
   case Screen::Cheats:return {std::string("GOD MODE / ")+(game.god?"ON":"OFF"),std::string("UNLIMITED AMMO / ")+(game.infinite?"ON":"OFF"),"RESTORE HEALTH AND AMMO","UNLOCK ALL WEAPONS","BACK TO GAME"};
   case Screen::Dead:return {"RETRY CHECKPOINT","RETURN TO TITLE","QUIT GAME"};
   case Screen::Victory:return {"NEW CAMPAIGN","RETURN TO TITLE","QUIT GAME"};
   default:return {};}
 }
 void action(int i){sound.play(Cue::Menu);
  if(screen==Screen::Title){if(i==0)startRun();else if(i==1&&hasSave){game.practice=false;game.load(saved);setScreen(Screen::Play);}else if(i==2)difficulty=(difficulty+1)%3;else if(i==3)startRun(true);else if(i==4){back=screen;setScreen(Screen::Controls);}else if(i==5)run=false;}
  else if(screen==Screen::Pause){if(i==0)setScreen(Screen::Play);else if(i==1)restart();else if(i==2){back=screen;setScreen(Screen::Controls);}else if(i==3)setScreen(Screen::Cheats);else if(i==4)setScreen(Screen::Title);else if(i==5)run=false;}
  else if(screen==Screen::Cheats){if(i<4)game.cheated=true;if(i==0)game.god=!game.god;else if(i==1)game.infinite=!game.infinite;else if(i==2){game.stats.health=100;game.stats.clip=8;game.stats.reserve=200;game.stats.shellClip=4;game.stats.shells=100;game.stats.smgClip=24;game.stats.smgAmmo=200;game.stats.plasmaClip=12;game.stats.plasmaAmmo=100;game.stats.extraClip=extraCap;for(int i=0;i<4;i++)game.stats.extraAmmo[i]=extraSupply[i]*5;}else if(i==3){unlockAll(game.stats);game.equip(8);}else if(i==4)setScreen(Screen::Play);}
  else if(screen==Screen::Dead){if(i==0)restart();else if(i==1)setScreen(Screen::Title);else if(i==2)run=false;}
  else if(screen==Screen::Victory){if(i==0)startRun();else if(i==1)setScreen(Screen::Title);else if(i==2)run=false;}
 }
 void toggleFull(){auto flags=fullscreen?0u:SDL_WINDOW_FULLSCREEN_DESKTOP;if(SDL_SetWindowFullscreen(window,flags)==0)fullscreen=!fullscreen;}
 void controls(){
  canvas.tint(rgb(9,15,15),.78);canvas.rect(123,25,394,310,panel);canvas.frame(123,25,394,310,muted);centered(canvas,39,"FIELD CONTROLS",3,cream);
  const std::vector<std::pair<std::string,std::string>> items={{"WASD / UP DOWN","MOVE / STRAFE"},{"MOUSE / LEFT RIGHT","LOOK / TURN"},{"LMB / SPACE","FIRE"},{"E","OPEN / INTERACT"},{"R","RELOAD"},{"1 - 8","SELECT WEAPON"},{"F / TAB","FLASHLIGHT / MAP"},{"SHIFT","SPRINT"},{"F1 / ESC","CHEATS / PAUSE"},{"F11 / M","FULLSCREEN / SOUND"}};
  for(size_t i=0;i<items.size();i++){int y=75+int(i)*21;text(canvas,139,y,items[i].first,1,amber);text(canvas,337,y,items[i].second,1,cream);canvas.rect(139,y+12,362,1,rgb(40,57,55));}
  canvas.rect(234,294,172,26,rgb(49,75,67));canvas.frame(234,294,172,26,amber);centered(canvas,304,"ENTER / BACK",1,cream);
 }
 void menuDraw(){
  canvas.tint(rgb(8,13,14),screen==Screen::Title?.70:.65);
  if(screen==Screen::Controls){controls();return;}
  canvas.rect(30,22,580,316,panel);canvas.frame(30,22,580,316,rgb(77,105,99));canvas.rect(30,22,580,4,red);
  if(screen==Screen::Title){
   text(canvas,50,39,"MACAQUE CLASSIC PRESENTS",1,muted);text(canvas,48,55,"OUTBREAK",7,cream);
   canvas.rect(48,110,544,2,red);text(canvas,50,119,"BLACKRIDGE RESEARCH COMPLEX",2,amber);
   text(canvas,50,139,"THE LOCKDOWN FAILED. GET OUT ALIVE.",1,muted);
   text(canvas,386,169,"NATIVE RETRO FPS",1,muted);text(canvas,386,186,"20 CAMPAIGN SECTORS",1,cream);text(canvas,386,203,"8 WEAPONS / 7 THREATS",1,cream);text(canvas,386,220,"HIDDEN SECTORS / CACHES",1,cream);text(canvas,386,247,"WASD / MOUSE / E",1,amber);text(canvas,386,263,"F11 / FULLSCREEN",1,amber);
  }else{
   std::string title=screen==Screen::Pause?"PAUSED":screen==Screen::Cheats?"FIELD CHEATS":screen==Screen::Dead?"SIGNAL LOST":"ESCAPED";
   text(canvas,50,44,title,5,cream);canvas.rect(48,92,544,2,screen==Screen::Victory?rgb(98,165,113):red);
   text(canvas,50,107,screen==Screen::Cheats?"CHEATS DISABLE NEW CAMPAIGN CHECKPOINT SAVES.":screen==Screen::Victory?"YOU SURVIVED THE BLACKRIDGE LOCKDOWN.":screen==Screen::Dead?"RETRY FROM THE SECTOR ENTRY CHECKPOINT.":game.world.title,1,muted);
   text(canvas,386,169,"HEALTH / "+num(game.stats.health),1,cream);text(canvas,386,188,"THREATS / "+num(game.stats.kills),1,cream);text(canvas,386,207,"SECRETS / "+num(game.stats.secrets),1,cream);if(game.cheated)text(canvas,386,234,"SANDBOX RUN",1,amber);
  }
  auto rows=menu();for(size_t i=0;i<rows.size();i++){int y=154+int(i)*27;bool active=int(i)==selected;canvas.rect(48,y,318,24,active?rgb(59,87,75):rgb(29,45,44));canvas.frame(48,y,318,24,active?amber:rgb(55,77,72));text(canvas,57,y+8,active?">":" ",1,amber);text(canvas,73,y+8,rows[i],1,(screen==Screen::Title&&i==1&&!hasSave)?muted:cream);}
  text(canvas,50,322,"ARROWS / ENTER OR CLICK",1,muted);
  text(canvas,386,322,sound.mute?"M / MUTED":"M / SOUND ON",1,muted);text(canvas,538,322,"V0.3.1",1,muted);
 }
 void frame(double dt){
  input.read(renderer);if(SDL_HasEvent(SDL_QUIT))run=false;SDL_FlushEvents(SDL_FIRSTEVENT,SDL_LASTEVENT);
  if(input.press(F11))toggleFull();
  if(input.press(M)){sound.toggle();game.say(sound.mute?"SOUND OFF":"SOUND ON",1.5);}
  if(screen==Screen::Play){
   if(!(SDL_GetWindowFlags(window)&SDL_WINDOW_INPUT_FOCUS)){setScreen(Screen::Pause);return;}
   if(input.press(ESC)){setScreen(Screen::Pause);return;}
   if(input.press(F1)){setScreen(Screen::Cheats);return;}
   game.a=wrap(game.a+input.dx*.0032+((input.held(RIGHT)?1:0)-(input.held(LEFT)?1:0))*dt*2.2);
   double forward=(input.held(W)||input.held(UP)?1:0)-(input.held(S)||input.held(DOWN)?1:0),strafe=(input.held(D)?1:0)-(input.held(A)?1:0);if(forward&&strafe){forward*=.7071;strafe*=.7071;}
   game.move(forward,strafe,dt,input.held(LSHIFT)||input.held(RSHIFT));
   if(input.press(K1))game.equip(1);
   if(input.press(K2))game.equip(2);
   if(input.press(K3))game.equip(3);
   if(input.press(K4))game.equip(4);
   if(input.press(K5))game.equip(5);
   if(input.press(K6))game.equip(6);
   if(input.press(K7))game.equip(7);
   if(input.press(K8))game.equip(8);
   if(input.press(R))game.reloading();
   if(input.press(F)){game.flashlight=!game.flashlight;game.emit(Cue::Switch);}
   if(input.press(TAB)){game.map=!game.map;game.emit(Cue::Switch);}
   if(input.press(E)){int result=game.use();if(result==2)saveProgress();if(result==3){if(!game.practice&&!game.cheated){std::error_code ec;std::filesystem::remove(savePath(),ec);if(!ec)hasSave=false;}setScreen(Screen::Victory);}}
   if(!input.held(SPACE)&&!input.left)fireReady=true;
   if(fireReady&&(input.held(SPACE)||input.left))game.shoot();
   game.tick(dt);if(game.dead)setScreen(Screen::Dead);for(const auto&event:game.sounds)sound.play(event);game.sounds.clear();
  }else if(screen==Screen::Controls){if(input.press(ENTER)||input.press(ESC)||(input.click()&&input.ly>=294&&input.ly<=320))setScreen(back);}
  else {
   if(input.press(ESC)){if(screen==Screen::Pause||screen==Screen::Cheats)setScreen(Screen::Play);else if(screen!=Screen::Title)setScreen(Screen::Title);}
   else{auto rows=menu();if(!rows.empty()){if(input.press(UP)){selected=(selected+int(rows.size())-1)%int(rows.size());sound.play(Cue::Menu);}if(input.press(DOWN)){selected=(selected+1)%int(rows.size());sound.play(Cue::Menu);}
    if(input.click()&&input.lx>=48&&input.lx<=366&&input.ly>=154){int i=int(input.ly-154)/27;if(i>=0&&i<int(rows.size())&&int(input.ly-154)%27<24){selected=i;action(i);}}
    else if(input.press(ENTER)||input.press(SPACE))action(selected);
    else if(screen==Screen::Title&&selected==2&&(input.press(LEFT)||input.press(RIGHT)))difficulty=(difficulty+(input.press(LEFT)?2:1))%3;
    else if(screen==Screen::Title&&selected==3&&(input.press(LEFT)||input.press(RIGHT)))practiceSector=(practiceSector+(input.press(LEFT)?CampaignLevels-1:1))%CampaignLevels;
   }}
  }
  sound.pump(screen==Screen::Play,game.world.theme);scene(canvas,game,art);if(screen!=Screen::Play)menuDraw();
  SDL_UpdateTexture(texture,nullptr,canvas.p.data(),SW*4);SDL_SetRenderDrawColor(renderer,0,0,0,255);SDL_RenderClear(renderer);SDL_RenderCopy(renderer,texture,nullptr,nullptr);SDL_RenderPresent(renderer);
 }
};
static void require(bool v,const char*what){if(!v){std::cerr<<"FAIL: "<<what<<"\n";std::exit(2);}}
int selfTest(){
 for(int i=0;i<TotalLevels;i++){World w=makeWorld(i);std::cout<<"Check "<<w.title<<"\n";std::array<bool,MW*MH> seen{};std::queue<std::pair<int,int>>q;q.push({int(w.sx),int(w.sy)});seen[int(w.sy)*MW+int(w.sx)]=true;
  while(!q.empty()){auto[x,y]=q.front();q.pop();for(auto [dx,dy]:std::array<std::pair<int,int>,4>{{{1,0},{-1,0},{0,1},{0,-1}}}){int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=MW||Y>=MH||seen[Y*MW+X]||w.get(X,Y)=='#')continue;seen[Y*MW+X]=true;q.push({X,Y});}}
  std::array<bool,MW*MH> regular{};q.push({int(w.sx),int(w.sy)});regular[int(w.sy)*MW+int(w.sx)]=true;
  while(!q.empty()){auto[x,y]=q.front();q.pop();for(auto [dx,dy]:std::array<std::pair<int,int>,4>{{{1,0},{-1,0},{0,1},{0,-1}}}){int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=MW||Y>=MH||regular[Y*MW+X]||w.get(X,Y)=='#'||w.get(X,Y)=='S')continue;regular[Y*MW+X]=true;q.push({X,Y});}}
  int cards=0,exits=0,fuses=0,hidden=0,guardians=0;std::array<int,4> added{};
  for(auto&e:w.entities){if(e.kind==Kind::Card||e.kind==Kind::Exit||e.kind==Kind::Fuse||boss(e.kind))require(regular[int(e.y)*MW+int(e.x)],"required entity reachable without secret");for(int k=0;k<4;k++)if(e.kind==extraKind[k]){++added[k];require(regular[int(e.y)*MW+int(e.x)],"weapon pickup accessible");}cards+=e.kind==Kind::Card;exits+=e.kind==Kind::Exit;fuses+=e.kind==Kind::Fuse;guardians+=boss(e.kind);if(e.kind==Kind::SecretExit){hidden++;require(!regular[int(e.y)*MW+int(e.x)],"secret hatch behind hidden wall");}require(w.get(int(e.x),int(e.y))=='.',"entity on open floor");require(seen[int(e.y)*MW+int(e.x)],"every entity reachable through doors");}require(w.secrets==1,"one secret cache per sector");require(cards==1&&exits==1&&fuses==w.powerRequired&&hidden==(i==5||i==14)&&((guardians>0)==w.bossRequired),"sector objectives");
  for(int k=0;k<4;k++)require(added[k]==(i>=extraUnlock[k]?1:0),"staged weapon availability");
  for(int x=0;x<MW;x++)require(w.get(x,0)=='#'&&w.get(x,MH-1)=='#',"closed exterior");
  for(int y=0;y<MH;y++)require(w.get(0,y)=='#'&&w.get(MW-1,y)=='#',"closed exterior");
 }
 Game g;g.newGame(1);require(g.stats.health==100&&g.stats.clip==8,"new campaign");g.x=8.4;g.y=4.5;g.a=0;require(g.use()==1&&g.world.get(9,4)=='.',"door opens");
 g.world.entities.clear();g.world.entities.push_back({Kind::Walker,11.5,4.5,2});g.x=10.5;g.y=4.5;g.a=0;require(g.shoot(),"first pistol shot");require(g.stats.clip==7&&g.world.entities[0].hp==1,"pistol hit");require(!g.shoot(),"cooldown");for(int i=0;i<10;i++)g.tick(.04);require(g.shoot()&&g.stats.kills==1,"enemy defeated");
 g.stats.clip=0;g.stats.reserve=9;g.reloading();for(int i=0;i<25;i++)g.tick(.04);require(g.stats.clip==8&&g.stats.reserve==1,"reload");
 g.world.entities.push_back({Kind::Card,g.x,g.y});g.tick(.01);require(g.card,"card pickup");g.world.entities.push_back({Kind::Exit,g.x,g.y});require(g.use()==2&&g.level==1,"advance sector");g.load({2,1,Stats{}});g.card=true;for(auto&e:g.world.entities)if(e.kind==Kind::Exit){g.x=e.x;g.y=e.y;}require(g.use()==0,"warden gate");for(auto&e:g.world.entities)if(e.kind==Kind::Warden)e.alive=false;require(g.use()==2&&g.level==3,"warden opens lower facility");
 auto exitAt=[&](Kind kind){for(auto&e:g.world.entities)if(e.kind==kind){g.x=e.x;g.y=e.y;g.a=.73;return;}require(false,"exit exists");};
 g.newGame(1);for(int level=0;level<CampaignLevels;level++){require(g.level==level,"campaign order");exitAt(Kind::Exit);require(g.use()==0,"card gate");g.card=true;if(g.world.powerRequired){require(g.use()==0,"power gate");g.fuses=g.world.powerRequired;}if(g.world.bossRequired){require(g.use()==0,"guardian gate");for(auto&e:g.world.entities)if(boss(e.kind))e.alive=false;}require(g.use()==(level==19?3:2),"advance all 20 levels");}require(g.won,"campaign complete");
 for(int branch:{5,14}){g.load({branch,1,Stats{}});g.card=true;exitAt(Kind::SecretExit);require(g.use()==2&&g.level==(branch==5?20:21),"hidden sector entry");g.card=true;g.fuses=g.world.powerRequired;for(auto&e:g.world.entities)if(boss(e.kind))e.alive=false;exitAt(Kind::Exit);require(g.use()==2&&g.level==branch+1,"hidden sector return");}
 g.newGame(1,true,17);require(g.level==17&&g.practice&&g.stats.smg&&g.stats.plasma,"practice level select");g.infinite=false;g.world.entities.clear();g.equip(3);require(g.shoot()&&g.stats.smgClip==23,"smg fire");g.shot=0;g.equip(4);require(g.shoot()&&g.stats.plasmaClip==11,"plasma fire");g.stats.plasmaClip=0;g.reloading();for(int i=0;i<30;i++)g.tick(.04);require(g.stats.plasmaClip==12&&g.stats.plasmaAmmo==12,"plasma reload");
 // Test the entire expanded arsenal, original pickups, ammo and area effects.
 g.newGame(1,true,17);g.infinite=false;g.world.entities.clear();g.world.room(1,1,MW-2,MH-2);g.x=6.5;g.y=6.5;g.a=0;
 constexpr Cue weaponSounds[]={Cue::Shot,Cue::Scatter,Cue::SMGShot,Cue::PlasmaShot,Cue::MagnumShot,Cue::CarbineShot,Cue::ArcShot,Cue::RocketShot};
 auto heard=[&](Cue c){return std::any_of(g.sounds.begin(),g.sounds.end(),[&](auto&e){return e.cue==c;});};
 for(int w=1;w<=WeaponCount;w++){g.equip(w);g.shot=0;g.sounds.clear();int before=g.ammoClip();require(g.shoot()&&g.ammoClip()==before-1&&heard(weaponSounds[w-1]),"every weapon fires distinct cue");g.clip()=0;int reserve=g.ammoReserve();g.shot=0;g.reloading();for(int i=0;i<40;i++)g.tick(.04);require(g.ammoClip()==g.capacity()&&g.ammoReserve()==reserve-g.capacity()&&heard(Cue::Ready),"every weapon reloads");}
 g.equip(7);g.shot=0;g.world.entities={{Kind::Walker,9.5,6.5,2},{Kind::Runner,9.5,7.5,3},{Kind::Crawler,10.5,6.5,2}};require(g.shoot()&&std::none_of(g.world.entities.begin(),g.world.entities.end(),[](auto&e){return e.alive;}),"arc chain damage");
 g.equip(8);g.shot=0;g.world.entities={{Kind::Brute,10.5,6.5,18},{Kind::Runner,10.5,7.5,3}};g.sounds.clear();require(g.shoot()&&g.world.entities[0].hp==6&&!g.world.entities[1].alive&&heard(Cue::Explosion),"rocket direct and splash damage");
 g.newGame(1);g.world.entities.clear();for(int i=0;i<4;i++){g.world.entities={{extraKind[i],g.x,g.y}};g.tick(.01);require(owns(g.stats,i+5)&&g.stats.weapon==i+5,"new weapon pickup");int before=g.stats.extraAmmo[i];g.world.entities={{extraAmmoKind[i],g.x,g.y}};g.tick(.01);require(g.stats.extraAmmo[i]==before+extraSupply[i],"new ammo pickup");}
 g.sounds.clear();g.world.room(1,1,MW-2,MH-2);g.move(1,0,.4,false);require(heard(Cue::Step),"movement produces footstep");g.sounds.clear();g.hurt(80);g.tick(.05);require(heard(Cue::Heartbeat),"low health heartbeat");
 // Lifecycle cues: hear an idle zombie behind a wall, then alert, shuffle,
 // attack, pain, death and body impact. Dead creatures never vocalize again.
 g.newGame(1,true,0);g.world.entities.clear();g.world.room(1,1,MW-2,MH-2);g.x=6.5;g.y=6.5;g.a=0;
 g.world.tiles[6][8]='#';g.world.entities={{Kind::Walker,10.5,6.5,3}};g.world.entities[0].vocalAt=0;g.sounds.clear();g.tick(.02);
 require(heard(Cue::ZombieMoanLow)&&!g.world.entities[0].alert,"idle zombie audible without visual detection");
 auto moan=std::find_if(g.sounds.begin(),g.sounds.end(),[](auto&e){return e.cue==Cue::ZombieMoanLow;});require(moan!=g.sounds.end()&&moan->muffled&&moan->gain<.6,"occluded moan is muffled and distance attenuated");
 g.sounds.clear();g.tick(.02);require(!heard(Cue::ZombieMoanLow),"idle vocal cooldown");
 g.world.tiles[6][8]='.';g.sounds.clear();g.tick(.05);require(heard(Cue::ZombieAlert)&&heard(Cue::ZombieShuffle),"alert and moving zombie shuffle");
 g.world.entities[0].x=g.x+.65;g.sounds.clear();g.tick(.02);require(heard(Cue::ZombieAttack),"zombie attack snarl");
 g.equip(1);g.shot=0;g.sounds.clear();require(g.shoot()&&heard(Cue::ZombiePain),"zombie hit vocal");
 g.shot=0;g.equip(5);g.sounds.clear();require(g.shoot()&&heard(Cue::ZombieDeath)&&heard(Cue::BodyFall)&&!g.world.entities[0].alive,"zombie death and body impact");g.sounds.clear();for(int i=0;i<200;i++)g.tick(.04);require(!heard(Cue::ZombieMoanLow)&&!heard(Cue::ZombieMoanRagged)&&!heard(Cue::ZombieAttack),"dead zombies remain silent");
 g.world.entities={{Kind::Runner,g.x+.70,g.y,3}};g.sounds.clear();g.tick(.02);require(heard(Cue::RunnerGrowl)&&heard(Cue::RunnerAttack),"runner uses separate attack voice");
 g.equip(1);g.shot=0;g.sounds.clear();require(g.shoot()&&heard(Cue::RunnerPain),"runner pain voice");g.equip(5);g.shot=0;g.sounds.clear();require(g.shoot()&&heard(Cue::RunnerDeath)&&heard(Cue::BodyFall),"runner death voice");
 Mixer mixer;for(int i=1;i<int(Cue::Count);i++){const auto&v=mixer.bank.samples[i];require(!v.empty()&&std::any_of(v.begin(),v.end(),[](float n){return std::abs(n)>.01;}),"each cue has audible generated sample");}
 mixer.play({Cue::MagnumShot,-1,1});mixer.play({Cue::Step,-1,1});auto pcm=mixer.mix(512,false,0);int energyL=0,energyR=0;for(size_t i=0;i<pcm.size();i+=2){energyL+=std::abs(int(pcm[i]));energyR+=std::abs(int(pcm[i+1]));}require(energyL>0&&energyR==0&&mixer.voices.size()==2,"overlapping stereo voices and pan");
 mixer.voices.clear();mixer.play({Cue::ZombieMoanRagged,1,.65,true,.9});pcm=mixer.mix(2048,false,0);energyL=energyR=0;for(size_t i=0;i<pcm.size();i+=2){energyL+=std::abs(int(pcm[i]));energyR+=std::abs(int(pcm[i+1]));}require(energyR>0&&energyL==0&&mixer.voices.size()==1&&mixer.voices[0].filter<1,"muffled, pitch-varied directional zombie playback");
mixer.voices.clear();pcm=mixer.mix(1024,true,6);require(std::any_of(pcm.begin(),pcm.end(),[](int16_t v){return v!=0;}),"ambient bed");
 g.newGame(1);g.hurt(100);require(g.dead,"death");g.newGame(1);g.god=true;g.hurt(500);require(g.stats.health==100,"god mode");
 auto path=std::filesystem::temp_directory_path()/"macaque-outbreak-test"/"checkpoint";Checkpoint cp{21,2,Stats{}};cp.stats.plasma=true;cp.stats.extraOwned=15;cp.stats.weapon=8;cp.stats.extraAmmo[3]=27;require(writeCheckpoint(path,cp),"write checkpoint");Checkpoint loaded;require(readCheckpoint(path,loaded)&&loaded.level==21&&loaded.difficulty==2&&loaded.stats.plasma&&loaded.stats.weapon==8&&loaded.stats.extraOwned==15&&loaded.stats.extraAmmo[3]==27,"read checkpoint");{std::ofstream f(path);f<<"OUTBREAK1 2 1 100 8 50 4 12 2 10 1 1\n";}require(readCheckpoint(path,loaded)&&loaded.level==2&&loaded.stats.scatter&&!loaded.stats.plasma,"legacy checkpoint");{std::ofstream f(path);f<<"OUTBREAK2 15 1 80 8 50 4 12 4 10 1 1 24 48 12 24 1 1\n";}require(readCheckpoint(path,loaded)&&loaded.level==15&&loaded.stats.weapon==4&&loaded.stats.extraOwned==0,"0.2.0 checkpoint migration");{std::ofstream f(path);f<<"corrupt";}require(!readCheckpoint(path,loaded),"corrupt checkpoint rejected");std::error_code ec;std::filesystem::remove_all(path.parent_path(),ec);
 std::cout<<"PASS: all 20 campaign and 2 hidden maps, reachable pickups and exits, doors, shooting, reload, progression, boss and fuse gates, secret transitions, eight weapons, splash/chain damage, audio cues, zombie lifecycle and occlusion, stereo mixing, health, cheats and all three checkpoint versions.\n";return 0;
}
int main(int argc,char**argv){
 bool smoke=false,windowed=false;std::string preview;
 for(int i=1;i<argc;i++){std::string a=argv[i];if(a=="--self-test")return selfTest();if(a=="--windowed")windowed=true;if(a=="--smoke-test"){smoke=true;windowed=true;}if(a=="--preview"&&i+1<argc){preview=argv[++i];smoke=true;windowed=true;}if(a=="--help"){std::cout<<"Macaque Outbreak 0.3.1\n--windowed  Start in a window\n--self-test  Test campaign logic\n";return 0;}}
 if(SDL_Init(SDL_INIT_VIDEO|SDL_INIT_TIMER)!=0){std::cerr<<SDL_GetError()<<"\n";return 1;}
 SDL_SetHint("SDL_RENDER_SCALE_QUALITY","0");Uint32 flags=SDL_WINDOW_RESIZABLE|SDL_WINDOW_ALLOW_HIGHDPI;if(!windowed)flags|=SDL_WINDOW_FULLSCREEN_DESKTOP;
 auto*w=SDL_CreateWindow("Macaque Outbreak",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,1280,720,flags);
 if(!w&&!windowed){windowed=true;w=SDL_CreateWindow("Macaque Outbreak",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,1280,720,SDL_WINDOW_RESIZABLE);}
 if(!w){std::cerr<<SDL_GetError()<<"\n";SDL_Quit();return 1;}
 auto*r=SDL_CreateRenderer(w,-1,SDL_RENDERER_ACCELERATED|SDL_RENDERER_PRESENTVSYNC);if(!r)r=SDL_CreateRenderer(w,-1,SDL_RENDERER_SOFTWARE);if(!r){std::cerr<<SDL_GetError()<<"\n";SDL_DestroyWindow(w);SDL_Quit();return 1;}
 SDL_RenderSetLogicalSize(r,SW,SH);auto*t=SDL_CreateTexture(r,SDL_PIXELFORMAT_ARGB8888,SDL_TEXTUREACCESS_STREAMING,SW,SH);if(!t){std::cerr<<SDL_GetError()<<"\n";SDL_DestroyRenderer(r);SDL_DestroyWindow(w);SDL_Quit();return 1;}
 {App app(w,r,t,!windowed);if(smoke){
   scene(app.canvas,app.game,app.art);app.menuDraw();if(!preview.empty())writePPM(app.canvas,preview+"-title.ppm");SDL_UpdateTexture(t,nullptr,app.canvas.p.data(),SW*4);SDL_RenderCopy(r,t,nullptr,nullptr);SDL_RenderPresent(r);
   app.game.newGame(1);app.game.x=11.4;app.game.y=4.5;app.game.a=0;app.game.shot=.23;
   for(int i=0;i<40;i++){app.game.tick(.016);scene(app.canvas,app.game,app.art);}
   if(!preview.empty())writePPM(app.canvas,preview+"-game.ppm");
   SDL_UpdateTexture(t,nullptr,app.canvas.p.data(),SW*4);SDL_RenderCopy(r,t,nullptr,nullptr);SDL_RenderPresent(r);
   for(int i=0;i<TotalLevels;i++){app.game.newGame(1,true,i);app.game.equip(1+i%WeaponCount);scene(app.canvas,app.game,app.art);if(!preview.empty()&&(i==6||i==9||i==11||i==19||i==21))writePPM(app.canvas,preview+"-sector-"+num(i+1)+".ppm");}
   for(int i=1;i<=WeaponCount;i++){app.game.newGame(1,true,17);app.game.equip(i);app.game.shoot();for(const auto&event:app.game.sounds)app.sound.play(event);app.sound.pump(true,app.game.world.theme);scene(app.canvas,app.game,app.art);if(!preview.empty())writePPM(app.canvas,preview+"-weapon-"+num(i)+".ppm");}
   require(app.sound.device!=0,"SDL audio device opens");app.sound.toggle();require(app.sound.mute&&SDL_GetQueuedAudioSize(app.sound.device)==0,"instant mute clears queued sound");app.sound.toggle();
   std::cout<<"PASS: native SDL window, renderer, eight weapon renders, 22 sectors, stereo audio queue and mute.\n";
  }else{uint32_t last=SDL_GetTicks();while(app.run){uint32_t tick=SDL_GetTicks();double dt=clamp((tick-last)/1000.,.001,.05);last=tick;app.frame(dt);uint32_t elapsed=SDL_GetTicks()-tick;if(elapsed<16)SDL_Delay(16-elapsed);}}}
 SDL_DestroyTexture(t);SDL_DestroyRenderer(r);SDL_DestroyWindow(w);SDL_Quit();return 0;
}

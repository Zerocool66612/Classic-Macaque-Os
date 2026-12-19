#pragma once
#include "sdl_compat.hpp"
#include "game.hpp"
#include <array>
#include <vector>
#include <cstdint>
#include <cmath>
#include <algorithm>

namespace outbreak {
constexpr int AudioRate=22050;
// Original procedural sound design. No recordings, network requests or game assets.
struct SoundProfile {
 double length,frequency,end,noise,decay,gain,lowpass,echo;
 int mode=0; // 1 metallic pulses, 2 creature, 3 tonal chime, 4 fluid/static, 5 heartbeat
};
inline SoundProfile profile(Cue c){
 switch(c){
  case Cue::Shot: return {.20,142,46,.76,4.2,.82,.52,.16};
  case Cue::Scatter: return {.34,92,32,.84,3.4,1.0,.31,.27};
  case Cue::SMGShot: return {.125,235,86,.72,4.8,.66,.68,.10};
  case Cue::PlasmaShot: return {.31,880,120,.19,2.9,.68,.36,.2,3};
  case Cue::MagnumShot: return {.30,105,35,.69,3.0,.98,.25,.24};
  case Cue::CarbineShot: return {.18,180,58,.82,4.1,.78,.57,.14};
  case Cue::ArcShot: return {.42,1450,270,.51,2.0,.73,.67,.10,4};
  case Cue::RocketShot: return {.38,180,740,.78,2.8,.68,.35,.16,4};
  case Cue::Explosion: return {.78,78,24,.83,3.1,1.05,.18,.32};
  case Cue::Pickup: return {.18,660,880,.02,2.8,.32,.4,.04,3};
  case Cue::Medkit: return {.25,310,640,.03,2,.36,.4,.05,3};
  case Cue::Keycard: return {.34,500,910,.02,2,.44,.4,.12,3};
  case Cue::FusePower: return {.46,100,330,.25,2,.44,.24,.17,3};
  case Cue::Door: return {.54,105,62,.57,1.7,.58,.16,.12,1};
  case Cue::Secret: return {.65,240,490,.12,1.5,.48,.3,.18,3};
  case Cue::Denied: return {.22,175,150,.04,1.4,.43,.36,.03,1};
  case Cue::Lift: return {.86,78,115,.48,1.0,.55,.13,.13,1};
  case Cue::Victory: return {.84,440,660,.01,1.1,.55,.4,.15,3};
  case Cue::Hit: return {.21,125,78,.5,3.2,.65,.28,.08};
  case Cue::Dead: return {.85,190,34,.27,1.7,.64,.13,.20,2};
  case Cue::Empty: return {.07,850,310,.8,4.5,.40,.65,.01,1};
  case Cue::Reload: return {.44,440,155,.78,1.7,.39,.58,.02,1};
  case Cue::Ready: return {.13,390,665,.57,3.3,.36,.5,.03,1};
  case Cue::Equip: return {.16,205,320,.59,2.5,.35,.43,.03,1};
  case Cue::Alert: return {.82,88,52,.25,1.5,.49,.16,.15,2};
  case Cue::RunnerGrowl: return {.55,185,94,.38,1.5,.52,.29,.12,2};
  case Cue::CrawlerHiss: return {.46,520,230,.73,1.8,.49,.51,.11,4};
  case Cue::SpitterGrowl: return {.64,130,215,.45,1.3,.51,.19,.14,2};
  case Cue::BossRoar: return {1.2,64,38,.41,1.2,.71,.15,.30,2};
  case Cue::EnemyHit: return {.14,125,41,.64,2.8,.39,.26,.05};
  case Cue::EnemyDeath: return {.55,143,47,.38,1.8,.50,.18,.13,2};
  case Cue::EnemyAttack: return {.21,225,84,.65,2.6,.44,.31,.06};
  case Cue::Spit: return {.35,640,175,.75,1.9,.56,.35,.14,4};
  case Cue::Step: return {.12,105,49,.65,3.3,.34,.18,.03};
  case Cue::StepMetal: return {.16,380,120,.45,3.0,.38,.42,.13,1};
  case Cue::StepWater: return {.19,150,370,.84,2.7,.37,.26,.08,4};
  case Cue::Switch: return {.09,570,390,.54,3.0,.27,.5,.02,1};
  case Cue::Menu: return {.08,730,820,.04,2.3,.23,.4,.01,3};
  case Cue::Heartbeat: return {.46,56,40,.18,2.3,.52,.10,.03,5};
  default:return {0,1,1,0,1,0,.1,0};
 }
}
inline std::vector<float> synth(Cue cue){
 const auto p=profile(cue);int size=int(p.length*AudioRate);std::vector<float> result(size);
 uint32_t rng=0x952f86c9u+unsigned(cue)*2654435761u;double filtered=0,phase=0,slow=0;
 for(int i=0;i<size;i++){
  double t=double(i)/AudioRate,u=t/p.length;
  rng=rng*1664525u+1013904223u;double raw=(double(rng>>8)/8388608.)-1;filtered+=(raw-filtered)*p.lowpass;
  slow+=(raw-slow)*.015;double f=p.frequency+(p.end-p.frequency)*u;
  if(p.mode==2)f*=1+.27*std::sin(2*PI*t*10)+.15*std::sin(2*PI*t*3);
  if(p.mode==3){int note=std::min(2,int(u*3));f=p.frequency*(note==0?1:note==1?1.25:1.5);}
  if(p.mode==4)f*=1+.20*std::sin(2*PI*t*24);
  phase+=2*PI*f/AudioRate;
  double wave=.74*std::sin(phase)+.20*std::sin(phase*2.01)+.06*std::sin(phase*3.03);
  if(p.mode==2)wave=.55*wave+.3*std::sin(phase*.51)+.15*std::sin(phase*3.97);
  if(p.mode==4)wave=.55*wave+.22*std::sin(phase*1.41);
  double env=std::pow(std::max(0.,1-u),p.decay)*std::min(1.,t/(p.mode==2?.045:.006));
  if(p.mode==1){double pulse=std::fmod(u*3.5,1.);env*=.19+.81*std::exp(-pulse*7);}
  if(p.mode==3)env*=.42+.58*std::exp(-std::fmod(u*3,1.)*3);
  if(p.mode==5)env=std::min(1.,t/.012)*(std::exp(-std::pow((t-.055)/.043,2))+.65*std::exp(-std::pow((t-.23)/.048,2)));
  double mixed=((1-p.noise)*wave+p.noise*(.66*filtered+.24*raw+.1*slow))*env*p.gain;
  int delay=int(AudioRate*.063);if(i>=delay)mixed+=result[i-delay]*p.echo;
  result[i]=float(clamp(mixed,-1,1));
 }
 return result;
}
struct SoundBank {
 std::array<std::vector<float>,int(Cue::Count)> samples{};
 SoundBank(){for(int i=1;i<int(Cue::Count);i++)samples[i]=synth(Cue(i));}
};
struct Mixer {
 struct Voice {const std::vector<float>* sample;size_t pos=0;double left=0,right=0;};
 SoundBank bank;std::vector<Voice> voices;double time=0,ambientGain=0;
 void play(SoundEvent event){
  int i=int(event.cue);if(i<=0||i>=int(Cue::Count))return;const auto&sample=bank.samples[i];if(sample.empty())return;
  if(voices.size()>=40)voices.erase(voices.begin());
  double pan=clamp(event.pan,-1,1),gain=clamp(event.gain,0,1.4);
  voices.push_back({&sample,0,gain*std::sqrt((1-pan)*.5),gain*std::sqrt((1+pan)*.5)});
 }
 std::vector<int16_t> mix(int frames,bool active,int theme){
  std::vector<int16_t> pcm(size_t(frames)*2);
  for(int i=0;i<frames;i++){
   ambientGain+=(double(active)-ambientGain)*.0014;
   double hz=theme==6?51:theme==7?40:theme==8?33:theme==5?43:46;
   double bed=(std::sin(2*PI*hz*time)*.012+std::sin(2*PI*(hz*1.97)*time)*.009*(.65+.35*std::sin(time*.8))+std::sin(2*PI*(hz*.51)*time)*.008)*ambientGain;
   if(theme==8)bed+=std::sin(2*PI*96*time+4*std::sin(time*1.9))*.006*ambientGain;
   double left=bed,right=bed;for(auto&v:voices)if(v.pos<v.sample->size()){double sample=(*v.sample)[v.pos++];left+=sample*v.left;right+=sample*v.right;}
   // Smooth saturation lets gunfire and nearby creatures overlap without clipping.
   pcm[size_t(i)*2]=int16_t(std::tanh(left*.9)*28000);
   pcm[size_t(i)*2+1]=int16_t(std::tanh(right*.9)*28000);
   time+=1./AudioRate;
  }
  voices.erase(std::remove_if(voices.begin(),voices.end(),[](const Voice&v){return v.pos>=v.sample->size();}),voices.end());return pcm;
 }
};
struct Sound {
 SDL_AudioDeviceID device=0;bool mute=false;Mixer mixer;
 Sound(){if(SDL_InitSubSystem(SDL_INIT_AUDIO)==0){SDL_AudioSpec want{};want.freq=AudioRate;want.format=AUDIO_S16SYS;want.channels=2;want.samples=512;device=SDL_OpenAudioDevice(nullptr,0,&want,nullptr,0);if(device)SDL_PauseAudioDevice(device,0);}}
 ~Sound(){if(device)SDL_CloseAudioDevice(device);}
 void play(SoundEvent event){if(device&&!mute)mixer.play(event);}
 void play(Cue c){play(SoundEvent{c});}
 void clear(){mixer.voices.clear();mixer.ambientGain=0;if(device)SDL_ClearQueuedAudio(device);}
 void toggle(){mute=!mute;clear();}
 void pump(bool active,int theme){
  if(!device||mute)return;
  constexpr int block=256,target=1024,bytesPerFrame=4;
  for(int i=0;i<8&&SDL_GetQueuedAudioSize(device)<target*bytesPerFrame;i++){
   auto pcm=mixer.mix(block,active,theme);if(SDL_QueueAudio(device,pcm.data(),uint32_t(pcm.size()*sizeof(int16_t)))!=0)break;
  }
 }
};
}

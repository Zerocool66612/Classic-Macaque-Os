#pragma once
#include "sdl_compat.hpp"
#include "game.hpp"
namespace speedway {
struct Audio{
 SDL_AudioDeviceID dev=0;bool mute=false;double phase=0;uint32_t seed=113;
 struct Effect{Cue cue;double t=0;};std::vector<Effect> effects;
 Audio(){if(SDL_InitSubSystem(SDL_INIT_AUDIO)!=0)return;SDL_AudioSpec want{};want.freq=22050;want.format=AUDIO_S16SYS;want.channels=1;want.samples=512;SDL_AudioSpec got{};dev=SDL_OpenAudioDevice(nullptr,0,&want,&got,0);if(dev)SDL_PauseAudioDevice(dev,0);}
 ~Audio(){if(dev)SDL_CloseAudioDevice(dev);}
 void toggle(){mute=!mute;if(dev)SDL_ClearQueuedAudio(dev);effects.clear();}
 void play(Cue c){if(!mute&&effects.size()<12)effects.push_back({c,0});}
 double effect(Effect&e){
  double t=e.t,duration=.2,f=440,g=.2,noise=0;
  switch(e.cue){case Blip:duration=.13;f=680+700*t;g=.15;break;case Crash:duration=.45;f=55+120*std::exp(-t*9);noise=.55;g=.42;break;case Squeak:duration=.7;f=1050-900*t+70*std::sin(t*80);g=.32;noise=.08;break;case Cluck:duration=.48;f=370+170*std::sin(t*58);g=.35*(.3+.7*std::pow(std::sin(t*23),2));noise=.1;break;case Bonk:duration=.27;f=220-390*t;g=.38;noise=.12;break;case Siren:duration=1.1;f=610+230*std::sin(t*19);g=.30;break;case Turbo:duration=.18;f=320+1100*t;g=.12;noise=.22;break;case Go:duration=.5;f=t<.23?510:790;g=.21;break;case Win:duration=1.6;f=t<.22?523:t<.46?659:t<.72?784:t<1.0?1047:1319;g=.25;break;case Horn:duration=.4;f=235+18*std::sin(t*150);g=.31;break;case Skid:duration=.25;f=1180-1500*t;g=.22;noise=.45;break;case TirePop:duration=.7;f=90+360*std::exp(-t*30);g=.48;noise=.83;break;case RepairDing:duration=.38;f=t<.14?550:t<.27?740:880;g=.22;break;}
  if(t>=duration){e.t=2;return 0;}
  double n=rnd(seed)*2-1;double a=std::min(1.,t*100)*std::min(1.,(duration-t)*12);double v=std::sin(2*PI*f*t)+.24*std::sin(4*PI*f*t);e.t+=1./22050.;if(e.t>=duration)e.t=2.;return a*g*(v*(1-noise)+n*noise);
 }
 void update(double speed,bool running,bool turbo){
  if(!dev||mute)return;
  while(SDL_GetQueuedAudioSize(dev)<2048){std::array<int16_t,512> b{};for(auto &sample:b){double v=0;if(running){double f=38+speed*.65;phase=wrap(phase+f/22050,1);double n=rnd(seed)*2-1;v=.075*std::sin(phase*2*PI)+.043*std::sin(phase*6*PI)+.019*(phase*2-1)+.009*n;if(turbo)v+=.035*n;}
   for(auto&e:effects)if(e.t<2)v+=effect(e);
   sample=int16_t(clamp(v,-.95,.95)*32000);}
   effects.erase(std::remove_if(effects.begin(),effects.end(),[](auto&e){return e.t>=2;}),effects.end());SDL_QueueAudio(dev,b.data(),sizeof b);
  }
 }
};
}

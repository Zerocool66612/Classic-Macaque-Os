#pragma once
// Prefer the official SDL2 development header. The small fallback exposes only
// stable SDL2 C ABI calls used by this game, for runtime-only build environments.
#if __has_include(<SDL2/SDL.h>)
#include <SDL2/SDL.h>
#else
#include <cstdint>
extern "C" {
struct SDL_Window; struct SDL_Renderer; struct SDL_Texture; struct SDL_Rect {int x,y,w,h;};
using Uint32=std::uint32_t;using Uint16=std::uint16_t;using Uint8=std::uint8_t;using SDL_AudioDeviceID=Uint32;
struct SDL_AudioSpec {int freq;Uint16 format;Uint8 channels,silence;Uint16 samples,padding;Uint32 size;void(*callback)(void*,Uint8*,int);void*userdata;};
int SDL_Init(Uint32);int SDL_InitSubSystem(Uint32);void SDL_Quit();const char* SDL_GetError();
SDL_Window* SDL_CreateWindow(const char*,int,int,int,int,Uint32);void SDL_DestroyWindow(SDL_Window*);
SDL_Renderer* SDL_CreateRenderer(SDL_Window*,int,Uint32);void SDL_DestroyRenderer(SDL_Renderer*);
SDL_Texture* SDL_CreateTexture(SDL_Renderer*,Uint32,int,int,int);void SDL_DestroyTexture(SDL_Texture*);
int SDL_UpdateTexture(SDL_Texture*,const SDL_Rect*,const void*,int);int SDL_RenderSetLogicalSize(SDL_Renderer*,int,int);
int SDL_RenderCopy(SDL_Renderer*,SDL_Texture*,const SDL_Rect*,const SDL_Rect*);void SDL_RenderPresent(SDL_Renderer*);
int SDL_SetRenderDrawColor(SDL_Renderer*,Uint8,Uint8,Uint8,Uint8);int SDL_RenderClear(SDL_Renderer*);
int SDL_SetWindowFullscreen(SDL_Window*,Uint32);Uint32 SDL_GetWindowFlags(SDL_Window*);void SDL_GetWindowSize(SDL_Window*,int*,int*);
void SDL_RenderWindowToLogical(SDL_Renderer*,int,int,float*,float*);
int SDL_SetRelativeMouseMode(int);int SDL_ShowCursor(int);
void SDL_PumpEvents();int SDL_HasEvent(Uint32);void SDL_FlushEvents(Uint32,Uint32);
const Uint8* SDL_GetKeyboardState(int*);Uint32 SDL_GetMouseState(int*,int*);Uint32 SDL_GetRelativeMouseState(int*,int*);
Uint32 SDL_GetTicks();void SDL_Delay(Uint32);int SDL_SetHint(const char*,const char*);
SDL_AudioDeviceID SDL_OpenAudioDevice(const char*,int,const SDL_AudioSpec*,SDL_AudioSpec*,int);
void SDL_CloseAudioDevice(SDL_AudioDeviceID);void SDL_PauseAudioDevice(SDL_AudioDeviceID,int);
int SDL_QueueAudio(SDL_AudioDeviceID,const void*,Uint32);Uint32 SDL_GetQueuedAudioSize(SDL_AudioDeviceID);void SDL_ClearQueuedAudio(SDL_AudioDeviceID);
}
constexpr Uint32 SDL_INIT_VIDEO=0x20,SDL_INIT_AUDIO=0x10,SDL_INIT_TIMER=1;
constexpr Uint32 SDL_WINDOW_FULLSCREEN_DESKTOP=0x1001,SDL_WINDOW_RESIZABLE=0x20,SDL_WINDOW_ALLOW_HIGHDPI=0x2000,SDL_WINDOW_INPUT_FOCUS=0x200;
constexpr int SDL_WINDOWPOS_CENTERED=0x2fff0000,SDL_TEXTUREACCESS_STREAMING=1;
constexpr Uint32 SDL_RENDERER_SOFTWARE=1,SDL_RENDERER_ACCELERATED=2,SDL_RENDERER_PRESENTVSYNC=4,SDL_PIXELFORMAT_ARGB8888=0x16362004;
constexpr Uint32 SDL_QUIT=0x100,SDL_FIRSTEVENT=0,SDL_LASTEVENT=0xffff;
constexpr Uint16 AUDIO_S16SYS=0x8010;
#define SDL_TRUE 1
#define SDL_FALSE 0
#endif

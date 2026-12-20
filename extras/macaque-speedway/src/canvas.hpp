#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <string>
#include <vector>
constexpr int SW=800, SH=450;
#include <cstring>
namespace speedway {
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
}

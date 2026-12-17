#ifndef POSE_SKELETON_H_
#define POSE_SKELETON_H_
#include <stdint.h>

namespace pose_skeleton {
// MoveNet's 17-joint order: nose, eyes, ears, shoulders, elbows, wrists,
// hips, knees, ankles. Never connect joints belonging to different people.
static const uint8_t edges[18][2] = {
  {0,1},{0,2},{1,3},{2,4},{0,5},{0,6},
  {5,7},{7,9},{6,8},{8,10},{5,6},{5,11},{6,12},
  {11,12},{11,13},{13,15},{12,14},{14,16}
};
static const unsigned edge_count = sizeof(edges)/sizeof(edges[0]);

template<class PixelWriter>
unsigned line(int x0,int y0,int x1,int y1,int width,int height,
              uint32_t color,PixelWriter put) {
  if(width<=0 || height<=0 || x0<0 || x0>=width || x1<0 || x1>=width ||
     y0<0 || y0>=height || y1<0 || y1>=height)return 0;
  const int dx=x1>x0?x1-x0:x0-x1, sx=x0<x1?1:-1;
  const int dy=y1>y0?y0-y1:y1-y0, sy=y0<y1?1:-1;
  int error=dx+dy;unsigned pixels=0;
  for(;;) {
    put(x0,y0,color);++pixels;
    if(x0==x1 && y0==y1)break;
    const int twice=2*error;
    if(twice>=dy){error+=dy;x0+=sx;}
    if(twice<=dx){error+=dx;y0+=sy;}
  }
  return pixels;
}

template<class PixelWriter>
unsigned person(const volatile uint32_t* x,const volatile uint32_t* y,
                const volatile uint8_t* visible,unsigned base,
                int width,int height,uint32_t color,PixelWriter put) {
  unsigned bones=0;
  for(unsigned edge=0;edge<edge_count;++edge) {
    const unsigned a=base+edges[edge][0],b=base+edges[edge][1];
    if(!visible[a] || !visible[b])continue;
    // Check unsigned coordinates before narrowing; malformed values cannot wrap.
    if(x[a]>=unsigned(width) || x[b]>=unsigned(width) ||
       y[a]>=unsigned(height) || y[b]>=unsigned(height))continue;
    if(line(int(x[a]),int(y[a]),int(x[b]),int(y[b]),width,height,color,put))++bones;
  }
  return bones;
}

// Exercise the actual line/visibility path at boot even when no person is found.
inline bool self_test() {
  uint32_t pixels[16*16]={},x[17]={},y[17]={};uint8_t visible[17]={};
  struct Writer {
    uint32_t* pixels;
    void operator()(int x,int y,uint32_t color)const{pixels[y*16+x]=color;}
  } put={pixels};
  x[5]=2;y[5]=2;x[7]=8;y[7]=2;x[9]=8;y[9]=8;
  visible[5]=visible[7]=visible[9]=1;
  if(person(x,y,visible,0,16,16,1,put)!=2)return false;
  for(int row=0;row<16;++row)for(int col=0;col<16;++col) {
    const bool expected=(row==2 && col>=2 && col<=8)||(col==8 && row>=2 && row<=8);
    if(pixels[row*16+col] != unsigned(expected))return false;
  }
  visible[7]=0;
  return person(x,y,visible,0,16,16,1,put)==0;
}
}  // namespace pose_skeleton
#endif

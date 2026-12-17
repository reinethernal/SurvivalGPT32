#pragma once
#include <stdint.h>
#include <stddef.h>
#include <cmath>
#include <cstring>
#include "runtime_model.h"
#include "topics.h"
struct Prediction { int best; float score; float margin; bool accepted; };
inline size_t embedding(const char* s,float* hidden) {
  // Match Python lowercasing for Russian and ASCII; bounded UTF-8 input.
  uint8_t b[770]; size_t len=0; b[len++]=' ';
  const unsigned char* p=(const unsigned char*)s;
  while(*p && *p<=32) ++p;
  while(*p && len<767) {
    unsigned c=*p++;
    if(c>='A'&&c<='Z') c+=32;
    if(c==0xd0 && *p) {
      unsigned d=*p;
      if(d==0x81 || d==0xb5) {b[len++]=0xd0;b[len++]=0xb5;++p;continue;}
      if(d>=0x90&&d<=0x9f){b[len++]=0xd0;b[len++]=d+32;++p;continue;}
      if(d>=0xa0&&d<=0xaf){b[len++]=0xd1;b[len++]=d-32;++p;continue;}
    }
    if(c==0xd1 && *p==0x91){b[len++]=0xd0;b[len++]=0xb5;++p;continue;}
    b[len++]=c;
  }
  while(len>1 && b[len-1]<=32) --len;
  b[len++]=' ';
  uint8_t x[model::D]={0};
  for(size_t n=2;n<=4;++n) for(size_t i=0;i+n<=len;++i){uint32_t h=2166136261u;for(size_t k=0;k<n;++k)h=(h^b[i+k])*16777619u;x[h%model::D]=1;}
  const auto* m=runtime_model::active;
  for(int j=0;j<model::H;++j){int32_t sum=0;for(int i=0;i<model::D;++i)sum+=x[i]*(m?m->w1:model::W1)[j*model::D+i];float v=sum*(m?m->s1:model::S1)+(m?m->b1:model::B1)[j];hidden[j]=v>0?v:0;}
  return len;
}
inline Prediction infer(const char* s) {
  float hidden[model::H];size_t len=embedding(s,hidden);const auto* m=runtime_model::active;
  float scores[model::C];int best=0;
  for(int j=0;j<model::C;++j){float v=0;for(int i=0;i<model::H;++i)v+=hidden[i]*(m?m->w2:model::W2)[j*model::H+i];scores[j]=v*(m?m->s2:model::S2)+(m?m->b2:model::B2)[j];if(scores[j]>scores[best])best=j;}
  float z=0,second=0;for(int j=0;j<model::C;++j){float v=std::exp(scores[j]-scores[best]);z+=v;if(j!=best&&v>second)second=v;}
  float prob=1/z,margin=(1-second)/z;
  return {best,prob,margin,best!=model::C-1&&prob>=0.85f&&margin>=0.35f&&len>=8};
}

#pragma once
#include "runtime_model.h"
#include <math.h>
#include <string.h>
#include <stdint.h>
#ifdef ARDUINO
#include <Arduino.h>
#endif
namespace tiny_lm {
using namespace lmweights;
inline float sig(float x){return 1.f/(1.f+expf(-x));}
struct State{
 float h[H]={}, next[H]={}, logits[V]={};
 void step(int t){
  const auto* m=runtime_model::active;
  const int8_t* e=(m?m->emb:emb_weight)+t*E;
  for(int j=0;j<H;j++){
   float a[3],b[3];
   for(int g=0;g<3;g++){
    int k=g*H+j;int32_t sum=0;float r=0;
    for(int i=0;i<E;i++)sum+=int(e[i])*int((m?m->ih:gru_weight_ih_l0)[k*E+i]);
    for(int i=0;i<H;i++)r+=h[i]*(m?m->hh:gru_weight_hh_l0)[k*H+i];
    a[g]=sum*(m?m->s[0]:emb_weight_scale)*(m?m->s[1]:gru_weight_ih_l0_scale)+(m?m->bi:gru_bias_ih_l0)[k]*(m?m->s[3]:gru_bias_ih_l0_scale);
    b[g]=r*(m?m->s[2]:gru_weight_hh_l0_scale)+(m?m->bh:gru_bias_hh_l0)[k]*(m?m->s[4]:gru_bias_hh_l0_scale);
   }
   float reset=sig(a[0]+b[0]), update=sig(a[1]+b[1]);
   next[j]=(1-update)*tanhf(a[2]+reset*b[2])+update*h[j];
#ifdef ARDUINO
   if((j&31)==31)yield();
#endif
  }
  memcpy(h,next,sizeof(h));
  for(int v=0;v<V;v++){float s=0;for(int j=0;j<H;j++)s+=h[j]*(m?m->out:out_weight)[v*H+j];logits[v]=s*(m?m->s[5]:out_weight_scale)+(m?m->bo:out_bias)[v]*(m?m->s[6]:out_bias_scale);}
 }
 bool prompt(const char* p){
  memset(h,0,sizeof(h));step(1);int count=0;
  while(*p){if(++count>48)return false;unsigned char c=*p;int n=c<128?1:(c>=194&&c<=223?2:(c>=224&&c<=239?3:(c>=240&&c<=244?4:0)));if(!n||strlen(p)<size_t(n))return false;for(int i=1;i<n;i++)if((p[i]&0xc0)!=0x80)return false;
   int t=3;for(int v=4;v<V;v++)if(strlen(vocab[v])==size_t(n)&&memcmp(p,vocab[v],n)==0){t=v;break;}if(t==3)return false;step(t);p+=n;
  }return true;
 }
 bool generate(const char* p,char* out,size_t cap,int maxchars=48){
  if(!cap)return false;
  out[0]=0;if(!prompt(p))return false;size_t len=0;
  for(int n=0;n<maxchars;n++){int best=2;for(int v=4;v<V;v++)if(logits[v]>logits[best])best=v;if(best==2)break;size_t k=strlen(vocab[best]);if(len+k>=cap)break;memcpy(out+len,vocab[best],k);len+=k;out[len]=0;step(best);}
  return true;
 }
};
}

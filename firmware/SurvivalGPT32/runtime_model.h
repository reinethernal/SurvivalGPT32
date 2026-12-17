#pragma once
#include "model.h"
#include "lm_weights.h"
#include "knowledge.h"
#include <cmath>
#include <initializer_list>
namespace runtime_model {
struct Payload {
 float s1,s2,b1[model::H],b2[model::C],s[7];
 int8_t w1[sizeof(model::W1)],w2[sizeof(model::W2)];
 int8_t emb[sizeof(lmweights::emb_weight)],ih[sizeof(lmweights::gru_weight_ih_l0)],hh[sizeof(lmweights::gru_weight_hh_l0)],bi[sizeof(lmweights::gru_bias_ih_l0)],bh[sizeof(lmweights::gru_bias_hh_l0)],out[sizeof(lmweights::out_weight)],bo[sizeof(lmweights::out_bias)];
};
inline const Payload* active=nullptr;
inline uint32_t vocabCRC(){uint32_t c=~0u;for(auto v:lmweights::vocab)c=kb::crc(c,(const uint8_t*)v,strlen(v)+1);for(int x:{model::D,model::H,model::C,lmweights::V,lmweights::E,lmweights::H}){uint8_t b[4]={(uint8_t)x,(uint8_t)(x>>8),0,0};c=kb::crc(c,b,4);}return ~c;}
inline bool validate(const void* data,size_t n){auto p=(const uint8_t*)data;if(n!=16+sizeof(Payload)||memcmp(p,"SMD1",4)||kb::u32(p+4)!=n||kb::u32(p+8)!=vocabCRC()||kb::u32(p+12)!=~kb::crc(~0u,p+16,n-16))return false;auto m=(const Payload*)(p+16);if(!std::isfinite(m->s1)||m->s1<=0||m->s1>1||!std::isfinite(m->s2)||m->s2<=0||m->s2>1)return false;for(float x:m->b1)if(!std::isfinite(x)||fabsf(x)>100)return false;for(float x:m->b2)if(!std::isfinite(x)||fabsf(x)>100)return false;for(float x:m->s)if(!std::isfinite(x)||x<=0||x>1)return false;return true;}
}

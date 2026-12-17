#pragma once
#include "knowledge.h"
#include "inference.h"
#include <cstdio>
namespace rag {
static constexpr int K=5;
struct Hit {int index=-1;float score=0,semantic=0,lexical=0;};
inline void vectorize(const char* s,int8_t* v){float h[model::H];embedding(s,h);float norm=0;for(float x:h)norm+=x*x;norm=sqrtf(norm);for(int i=0;i<model::H;i++)v[i]=norm>0?int8_t(roundf(127*h[i]/norm)):0;}
inline float lexical(const char* q,const kb::Meta& m){static char a[770],b[1027],word[770];kb::fold(q,a,sizeof(a));snprintf(word,sizeof(word),"%s %s %s",m.field[1],m.field[2],m.field[3]);kb::fold(word,b,sizeof(b));int total=0,matched=0;char* p=a;while(*p){while(*p==' ')p++;if(!*p)break;char* e=p;while(*e&&*e!=' ')e++;char save=*e;*e=0;size_t n=e-p;const char* stop[]={"как","что","для","если","можно","нужно","делать","мне","при","это","когда","где","или","чтобы","меня","подскажи","пожалуйста"};bool skip=n<4;for(auto w:stop)if(!strcmp(p,w))skip=true;if(!skip){total++;if(strstr(b,p))matched++;else if(n>=8){size_t k=n-2;if((uint8_t(p[k])&0xc0)==0x80)k--;char c=p[k];p[k]=0;if(strstr(b,p))matched++;p[k]=c;}}*e=save;p=e;}return total?float(matched)/total:0;}
inline void search(const kb::DB& d,const char* q,Hit (&hits)[K],void(*tick)()=nullptr){int8_t v[model::H],w[model::H];vectorize(q,v);static kb::Meta m;static char text[769];for(int i=0;i<d.count;i++){if(tick&&i%4==0)tick();if(!d.meta(i,m))continue;snprintf(text,sizeof(text),"%s %s %s",m.field[1],m.field[2],m.field[3]);vectorize(text,w);int dot=0;for(int j=0;j<model::H;j++)dot+=int(v[j])*w[j];float sem=dot/16129.f;float lex=lexical(q,m);if(lex<=0)continue;float score=.65f*lex+.35f*sem;if(score<.28f)continue;Hit h{i,score,sem,lex};for(auto& x:hits)if(h.score>x.score){Hit old=x;x=h;h=old;}}}
}

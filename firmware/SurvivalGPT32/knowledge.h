#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
namespace kb {
static constexpr uint32_t MAX_FILE=820*1024;
struct Reader { void* ctx; uint32_t size; bool (*read)(void*,uint32_t,void*,size_t); };
inline uint16_t u16(const uint8_t* p){return p[0]|uint16_t(p[1])<<8;}
inline uint32_t u32(const uint8_t* p){return uint32_t(u16(p))|uint32_t(u16(p+2))<<16;}
inline uint32_t crc(uint32_t c,const uint8_t* p,size_t n){while(n--){c^=*p++;for(int i=0;i<8;i++)c=(c>>1)^(0xedb88320u&uint32_t(-int(c&1)));}return c;}
struct Entry {uint32_t offset; uint16_t meta,packed,raw; uint32_t checksum;};
struct Meta {char buf[1025]; const char* field[6];};
struct DB {
 Reader r{};uint16_t count=0;
 bool read(uint32_t p,void* out,size_t n)const{return p<=r.size&&n<=r.size-p&&r.read(r.ctx,p,out,n);}
 bool entry(uint16_t i,Entry& e)const{uint8_t b[16];if(i>=count||!read(20+16u*i,b,16))return false;e={u32(b),u16(b+4),u16(b+6),u16(b+8),u32(b+12)};return e.offset>=20+16u*count&&e.meta>0&&e.meta<=1024&&e.raw>0&&e.raw<=4096&&e.packed>0&&e.packed<=4352&&u16(b+10)==0&&e.offset<=r.size&&uint32_t(e.meta)+e.packed<=r.size-e.offset;}
 bool open(Reader input,void(*tick)()=nullptr){r=input;count=0;uint8_t h[20];if(r.size>MAX_FILE||!read(0,h,20)||memcmp(h,"SKB1",4)||u16(h+4)!=1||u32(h+8)!=r.size||u32(h+16)!=0)return false;uint16_t n=u16(h+6);if(!n||n>1500||20+16u*n>r.size)return false;uint32_t c=~0u;uint8_t b[512];for(uint32_t p=20;p<r.size;){size_t k=r.size-p>sizeof(b)?sizeof(b):r.size-p;if(!read(p,b,k))return false;c=crc(c,b,k);p+=k;if(tick)tick();}if(~c!=u32(h+12))return false;count=n;uint32_t end=20+16u*n;for(uint16_t i=0;i<n;++i){Entry e;if(!entry(i,e)||e.offset!=end){count=0;return false;}end+=e.meta+e.packed;if(tick&&i%16==0)tick();}if(end!=r.size){count=0;return false;}return true;}
 bool meta(uint16_t i,Meta& m)const{Entry e;if(!entry(i,e)||!read(e.offset,m.buf,e.meta))return false;size_t p=0;for(int f=0;f<6;f++){if(p>=e.meta)return false;m.field[f]=m.buf+p;const void* z=memchr(m.buf+p,0,e.meta-p);if(!z)return false;p=(const char*)z-m.buf+1;}return p==e.meta;}
 bool body(uint16_t i,char* out,size_t cap)const{Entry e;if(!entry(i,e)||cap<=e.raw)return false;static uint8_t p[4352];if(!read(e.offset+e.meta,p,e.packed))return false;size_t a=0,b=0;while(a<e.packed){uint8_t t=p[a++];if(t<128){size_t n=t+1;if(n>e.packed-a||n>e.raw-b)return false;memcpy(out+b,p+a,n);a+=n;b+=n;}else{size_t n=(t&127)+3;if(e.packed-a<2||n>e.raw-b)return false;size_t d=u16(p+a);a+=2;if(!d||d>b)return false;while(n--){out[b]=out[b-d];++b;}}}if(b!=e.raw||memchr(out,0,b)||~crc(~0u,(uint8_t*)out,b)!=e.checksum)return false;out[b]=0;return true;}
};
inline void fold(const char* s,char* out,size_t cap){size_t j=0;while(*s&&j+2<cap){unsigned char a=*s++;if(a==0xd0&&*s){unsigned char b=*s++;if(b==0x81){out[j++]=char(0xd0);out[j++]=char(0xb5);}else if(b>=0x90&&b<=0x9f){out[j++]=char(0xd0);out[j++]=char(b+32);}else if(b>=0xa0&&b<=0xaf){out[j++]=char(0xd1);out[j++]=char(b-32);}else{out[j++]=char(a);out[j++]=char(b);}}else if(a==0xd1&&(unsigned char)*s==0x91){++s;out[j++]=char(0xd0);out[j++]=char(0xb5);}else if(a<128){out[j++]=(a>='A'&&a<='Z')?a+32:((a>='a'&&a<='z')||(a>='0'&&a<='9')?a:' ');}else out[j++]=char(a);}out[j]=0;}
inline bool matches(const Meta& m,const char* query,const char* category){if(*category&&strcmp(category,m.field[2]))return false;char q[258];fold(query,q,sizeof(q));
 static char title[1027],tags[1027],cat[1027];fold(m.field[1],title,sizeof(title));fold(m.field[3],tags,sizeof(tags));fold(m.field[2],cat,sizeof(cat));char* p=q;while(*p){while(*p==' ')++p;if(!*p)break;char* end=p;while(*end&&*end!=' ')++end;char save=*end;*end=0;if(!strstr(title,p)&&!strstr(tags,p)&&!strstr(cat,p))return false;if(!save)break;p=end+1;}return true;}
}

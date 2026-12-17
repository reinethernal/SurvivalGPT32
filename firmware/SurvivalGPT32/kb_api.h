#pragma once
#include <LittleFS.h>
#include "knowledge.h"
#include "knowledge_builtin.h"
static kb::DB knowledge;
static File kbFile;
static const char* kbOrigin="builtin";
static String kbPath="/knowledge.skb";
static bool fsReady=false;
static kb::Meta kbMeta;
static char kbAnswer[4097];
static bool readBuiltin(void*,uint32_t off,void* out,size_t n){memcpy(out,KB_BUILTIN+off,n);return true;}
static bool readFile(void*,uint32_t off,void* out,size_t n){return kbFile.seek(off,SeekSet)&&kbFile.read((uint8_t*)out,n)==n;}
static void kbTick(){delay(1);}
static void kbInit(){if((fsReady=LittleFS.begin(false))){Preferences cfg;if(cfg.begin("survival",true)){String path=cfg.getString("kb-path","/knowledge.skb");cfg.end();if(path=="/kbA.skb"||path=="/kbB.skb")kbPath=path;}kbFile=LittleFS.open(kbPath,"r");if(kbFile&&!kbFile.isDirectory()&&kbFile.size()<=kb::MAX_FILE&&knowledge.open({nullptr,(uint32_t)kbFile.size(),readFile},kbTick)){kbOrigin="littlefs";return;}if(kbFile)kbFile.close();}knowledge.open({nullptr,sizeof(KB_BUILTIN),readBuiltin});}
static String kbSummary(const kb::Meta& m){return String("{\"id\":")+quote(m.field[0])+",\"title\":"+quote(m.field[1])+",\"category\":"+quote(m.field[2])+"}";}
static void kbRoutes(){
 server.on("/api/kb/status",HTTP_GET,[]{json(200,String("{\"count\":")+knowledge.count+",\"bytes\":"+knowledge.r.size+",\"origin\":"+quote(kbOrigin)+"}");});
 server.on("/api/kb/categories",HTTP_GET,[]{String seen[32],r="[";int n=0;for(uint16_t i=0;i<knowledge.count;i++){if(knowledge.meta(i,kbMeta)){const char* cat=kbMeta.field[2];bool found=false;for(int j=0;j<n;j++)if(seen[j]==cat)found=true;if(!found&&n<32){seen[n++]=cat;if(n>1)r+=',';r+=quote(cat);}}if(i%16==0)kbTick();}json(200,r+"]");});
 server.on("/api/kb/search",HTTP_GET,[]{String q=server.arg("q"),cat=server.arg("category");long cursor=server.arg("cursor").toInt();if(q.length()>255||cat.length()>96||cursor<0||cursor>knowledge.count){json(400,"{\"error\":\"invalid query\"}");return;}String r="{\"items\":[";int n=0;uint16_t i=cursor;for(;i<knowledge.count&&n<12;i++){if(knowledge.meta(i,kbMeta)&&kb::matches(kbMeta,q.c_str(),cat.c_str())){if(n++)r+=',';r+=kbSummary(kbMeta);}if(i%16==0)kbTick();}json(200,r+"],\"next\":"+(i<knowledge.count?String(i):String("null"))+"}");});
 server.on("/api/kb/card",HTTP_GET,[]{String id=server.arg("id");if(id.isEmpty()||id.length()>48){json(400,"{\"error\":\"invalid id\"}");return;}for(uint16_t i=0;i<knowledge.count;i++){if(knowledge.meta(i,kbMeta)&&id==kbMeta.field[0]){if(!knowledge.body(i,kbAnswer,sizeof(kbAnswer))){json(500,"{\"error\":\"corrupt card\"}");return;}String r=kbSummary(kbMeta);r.remove(r.length()-1);json(200,r+",\"tags\":"+quote(kbMeta.field[3])+",\"related\":"+quote(kbMeta.field[4])+",\"source\":"+quote(kbMeta.field[5])+",\"answer\":"+quote(kbAnswer)+"}");return;}if(i%16==0)kbTick();}json(404,"{\"error\":\"not found\"}");});
}

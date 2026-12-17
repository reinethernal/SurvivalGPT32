#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#include <esp_system.h>
#include "inference.h"
#include "web.h"
#include "lm.h"
static tiny_lm::State generator;
WebServer server(80);
const char* SSID="SurvivalGPT-32";
String quote(const char* s){String r="\"";while(*s){unsigned char c=*s++;if(c=='"'||c=='\\'){r+='\\';r+=(char)c;}else if(c<32){char v[7];snprintf(v,sizeof(v),"\\u%04x",c);r+=v;}else r+=(char)c;}r+='"';return r;}
String fields(int i){const Topic& t=topics[i];return String("\"id\":")+quote(t.id)+",\"title\":"+quote(t.title)+",\"answer\":"+quote(t.answer)+",\"source\":"+quote(t.source);}
void json(int code,const String& body){server.sendHeader("Cache-Control","no-store");server.sendHeader("X-Content-Type-Options","nosniff");server.send(code,"application/json; charset=utf-8",body);}
#include "kb_api.h"
#include "extra_api.h"
#include "ble_provision.h"
void setup(){Serial.begin(115200);delay(300);loadModel();kbInit();WiFi.mode(WIFI_OFF);
  Preferences nvs;if(nvs.begin("survival",false)){apChannel=nvs.getInt("ap-channel",6);if(apChannel<1||apChannel>11)apChannel=6;apPassword="survivalgpt32";nvs.putString("ap-pass",apPassword);nvs.putInt("ap-channel",apChannel);adminKey=nvs.getString("admin-key", "");if(adminKey.length()<16){char a[33];snprintf(a,sizeof(a),"%08lx%08lx%08lx%08lx",(unsigned long)esp_random(),(unsigned long)esp_random(),(unsigned long)esp_random(),(unsigned long)esp_random());adminKey=a;if(!nvs.putString("admin-key",adminKey))adminKey="";}nvs.end();}else{apPassword="survivalgpt32";apChannel=6;Serial.println("NVS failed; using default AP password");}
  Serial.printf("SSID: %s (hidden=no)\nPassword: %s\nAdmin key: %s\n",SSID,apPassword.c_str(),adminKey.c_str());
  const char* headers[]={"X-Survival-Client","X-Survival-Admin"};server.collectHeaders(headers,2);
  server.on("/",HTTP_GET,[]{server.sendHeader("Cache-Control","no-store");server.sendHeader("Content-Security-Policy","default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'");server.send_P(200,"text/html; charset=utf-8",PAGE);});
  server.on("/api/status",HTTP_GET,[]{json(200,String("{\"version\":\"1.3\",\"lm_parameters\":261420,\"parameters\":33130,\"heap\":")+ESP.getFreeHeap()+",\"flash\":"+ESP.getFlashChipSize()+",\"clients\":"+WiFi.softAPgetStationNum()+"}");});
  server.on("/api/topics",HTTP_GET,[]{String r="[";for(int i=0;i<model::C-1;++i){if(i)r+=',';r+=String("{\"id\":")+quote(topics[i].id)+",\"title\":"+quote(topics[i].title)+"}";}json(200,r+"]");});
  server.on("/api/topic",HTTP_GET,[]{for(int i=0;i<model::C-1;++i)if(server.arg("id")==topics[i].id){json(200,String("{")+fields(i)+"}");return;}json(404,"{\"error\":\"not found\"}");});
  server.on("/api/ask",HTTP_POST,[]{if(server.header("X-Survival-Client")!="1"){json(403,"{\"error\":\"client header required\"}");return;}String q=server.arg("q");q.trim();if(q.isEmpty()||q.length()>768){json(400,"{\"error\":\"invalid length\"}");return;}
    rag::Hit hits[rag::K];rag::search(knowledge,q.c_str(),hits,kbTick);
    if(hits[0].index>=0&&knowledge.meta(hits[0].index,kbMeta)&&knowledge.body(hits[0].index,kbAnswer,sizeof(kbAnswer))){
      String r=kbSummary(kbMeta);r.remove(r.length()-1);
      json(200,r+",\"answer\":"+quote(kbAnswer)+",\"source\":"+quote(kbMeta.field[5])+",\"score\":"+String(hits[0].score,4)+",\"accepted\":true}");return;}
    Prediction p=infer(q.c_str());int i=p.accepted?p.best:model::C-1;json(200,String("{")+fields(i)+",\"score\":"+String(p.score,4)+",\"accepted\":"+(p.accepted?"true":"false")+"}");});
  server.on("/api/generate",HTTP_POST,[]{
    if(server.header("X-Survival-Client")!="1"){json(403,"{\"error\":\"forbidden\"}");return;}
    String q=server.arg("q");if(q.length()>192){json(400,"{\"error\":\"invalid length\"}");return;}
    char out[193];unsigned long start=millis();if(!generator.generate(q.c_str(),out,sizeof(out))){json(400,"{\"error\":\"unsupported characters or length\"}");return;}
    json(200,String("{\"text\":")+quote(out)+",\"experimental\":true,\"elapsed_ms\":"+String(millis()-start)+"}");
  });
  kbRoutes();extraRoutes();server.onNotFound([]{json(404,"{\"error\":\"not found\"}");});
  // NimBLE must start before SoftAP on this board; SoftAP-then-BLE aborts in a reboot loop.
  bleInit();
  bool apOk=wifiBootAp();
  Serial.printf("Wi-Fi AP: %s (SSID visible, hidden=0)\n",apOk?"ON":"FAILED");
}
void loop(){if(wifiRunning)server.handleClient();bleLoop();extraLoop();delay(2);}

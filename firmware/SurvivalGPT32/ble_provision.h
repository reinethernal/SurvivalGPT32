#pragma once
#include <NimBLEDevice.h>
#include <freertos/FreeRTOS.h>
#include <freertos/queue.h>
#include <esp_wifi.h>
#include <vector>
// Authenticated, encrypted GATT. Default pairing PIN is 0000 (passkey 0).
static const char* BLE_SERVICE="9a9d0001-4d7b-4ce3-a851-98aa32890001";
static const char* BLE_CONFIG="9a9d0002-4d7b-4ce3-a851-98aa32890001";
static const char* BLE_STATUS="9a9d0003-4d7b-4ce3-a851-98aa32890001";
#include "radio_command.h"
static String apPassword;static int apChannel=6;static bool wifiRunning=false;static bool bleRunning=false;
static QueueHandle_t provisionQueue=nullptr;
static NimBLECharacteristic* provisionStatus=nullptr;
static TaskHandle_t provisionTask=nullptr;
static char bleBuffer[80];static size_t bleLen=0;

static bool stopWifi(){server.stop();WiFi.softAPdisconnect(true);bool ok=WiFi.mode(WIFI_OFF);wifiRunning=false;Serial.println("Wi-Fi AP stopped");return ok;}

class ProvisionServer:public NimBLEServerCallbacks {
 void onConnect(NimBLEServer* s, ble_gap_conn_desc* d) override {if(s->getConnectedCount()>1)s->disconnect(d->conn_handle);}
 void onDisconnect(NimBLEServer*) override {bleLen=0; if(bleRunning)NimBLEDevice::startAdvertising();}
};
class ProvisionWrite:public NimBLECharacteristicCallbacks {
 void onWrite(NimBLECharacteristic* c) override {
  auto val=c->getValue();
  for(char ch:val){
   if(ch=='\n'){
    bleBuffer[bleLen]=0; Provision p{}; bool ok=parseRadio(bleBuffer,p);Serial.printf("BLE cmd '%s' ok=%d\n",bleBuffer,(int)ok);bleLen=0;
    if(ok){provisionStatus->setValue("WAIT");if(xQueueSend(provisionQueue,&p,0)!=pdTRUE){Serial.println("BLE queue full");provisionStatus->setValue("ERR");}}else provisionStatus->setValue("ERR");
   }else if(ch>=32&&ch<=126&&bleLen<sizeof(bleBuffer)-1){bleBuffer[bleLen++]=ch;}else {bleLen=0;provisionStatus->setValue("ERR");}
  }
 }
};

static void setProvisionStatus(const char* s){if(provisionStatus){provisionStatus->setValue(s);Serial.printf("BLE status -> %s\n",s);}}

static void dropBlePeers(){
 NimBLEServer* s=NimBLEDevice::getServer();
 if(!s)return;
 std::vector<uint16_t> peers=s->getPeerDevices();
 for(uint16_t h:peers)s->disconnect(h);
}

static void bleStackStart(){
 if(bleRunning)return;
 NimBLEDevice::init("SurvivalGPT-32");
 NimBLEDevice::setSecurityAuth(true,true,true);
 NimBLEDevice::setSecurityIOCap(BLE_HS_IO_DISPLAY_ONLY);
 NimBLEDevice::setSecurityPasskey(0);
 auto srv=NimBLEDevice::createServer();srv->setCallbacks(new ProvisionServer());
 auto svc=srv->createService(BLE_SERVICE);
 auto cfg=svc->createCharacteristic(BLE_CONFIG,NIMBLE_PROPERTY::WRITE|NIMBLE_PROPERTY::WRITE_ENC|NIMBLE_PROPERTY::WRITE_AUTHEN);
 cfg->setCallbacks(new ProvisionWrite());
 provisionStatus=svc->createCharacteristic(BLE_STATUS,NIMBLE_PROPERTY::READ|NIMBLE_PROPERTY::READ_ENC|NIMBLE_PROPERTY::READ_AUTHEN);
 provisionStatus->setValue(wifiRunning?"ON":"READY");
 svc->start();
 auto adv=NimBLEDevice::getAdvertising();
 adv->addServiceUUID(BLE_SERVICE);adv->setScanResponse(true);
 bleRunning=true;adv->start();
 Serial.println("BLE stack up");
}

static void bleStackStop(){
 if(!bleRunning)return;
 Serial.println("BLE stack stop");
 NimBLEAdvertising* adv=NimBLEDevice::getAdvertising();
 if(adv)adv->stop();
 dropBlePeers();
 delay(80);
 NimBLEDevice::deinit(true);
 provisionStatus=nullptr;
 bleRunning=false;
 delay(200);
}

// SoftAP only. ssid_hidden=0 → SSID is visible in phone Wi-Fi lists.
static bool bringUpSoftAP(const String& pass,int channel){
 if(pass.length()<12){Serial.println("Wi-Fi rejected: short password");return false;}
 if(channel<1||channel>11)channel=6;
 Serial.printf("SoftAP bring-up SSID=%s hidden=0 ch=%d pass=%s heap=%u\n",SSID,channel,pass.c_str(),(unsigned)ESP.getFreeHeap());
 WiFi.persistent(false);
 // With NimBLE enabled, WiFi modem sleep is mandatory or the IDF aborts.
 if(wifiRunning){server.stop();WiFi.softAPdisconnect(true);delay(50);}
 if(!WiFi.mode(WIFI_AP)){Serial.println("WiFi.mode(WIFI_AP) failed");return false;}
 delay(100);
 // channel, ssid_hidden=0 (visible), max_connection=4
 bool ok=WiFi.softAP(SSID,pass.c_str(),channel,/*ssid_hidden*/0,4);
 if(!ok){Serial.println("softAP failed, retry ch6");ok=WiFi.softAP(SSID,pass.c_str(),6,0,4);}
 if(!ok){Serial.println("softAP failed");WiFi.mode(WIFI_OFF);wifiRunning=false;return false;}
 esp_wifi_set_ps(WIFI_PS_MIN_MODEM);
 WiFi.setSleep(true);
 delay(50);
 server.begin();
 wifiRunning=true;
 Serial.printf("SoftAP VISIBLE ssid=%s ip=%s ch=%d hidden=%d\n",SSID,WiFi.softAPIP().toString().c_str(),WiFi.channel(),0);
 return true;
}

static bool startWifi(const String& pass,int channel){
 // Keep NimBLE running: stopping/restarting BT after SoftAP crashes this ESP32.
 bool ok=bringUpSoftAP(pass,channel);
 if(ok&&provisionStatus)provisionStatus->setValue("ON");
 return ok;
}

static void provisionWorker(void* arg){
 Provision p=*static_cast<Provision*>(arg);
 delete static_cast<Provision*>(arg);
 bool ok=false;
 if(p.op==RadioOp::Status){setProvisionStatus(wifiRunning?"ON":"OFF");provisionTask=nullptr;vTaskDelete(nullptr);return;}
 if(up.kind.length()||sleepAt||rebootAt){setProvisionStatus("BUSY");provisionTask=nullptr;vTaskDelete(nullptr);return;}
 if(p.op==RadioOp::Off){ok=stopWifi();setProvisionStatus(ok?"OFF":"ERR");provisionTask=nullptr;vTaskDelete(nullptr);return;}
 if(p.op==RadioOp::On){ok=wifiRunning||startWifi(apPassword,apChannel);setProvisionStatus(ok?"ON":"ERR");provisionTask=nullptr;vTaskDelete(nullptr);return;}
 Preferences nvs;if(!nvs.begin("survival",false)){setProvisionStatus("ERR");provisionTask=nullptr;vTaskDelete(nullptr);return;}
 String old=apPassword;int oldChannel=apChannel;bool wasOn=wifiRunning;
 ok=startWifi(String(p.pass),p.channel);
 if(ok){ok=nvs.putString("ap-pass",p.pass)>0&&nvs.putInt("ap-channel",p.channel)==4;if(!ok){nvs.putString("ap-pass",old);nvs.putInt("ap-channel",oldChannel);}}
 nvs.end();
 if(ok){apPassword=p.pass;apChannel=p.channel;}else if(wasOn)startWifi(old,oldChannel);
 setProvisionStatus(ok?"ON":"ERR");
 provisionTask=nullptr;vTaskDelete(nullptr);
}

static void bleInit(){
 if(!provisionQueue)provisionQueue=xQueueCreate(1,sizeof(Provision));
 if(!provisionQueue)return;
 Serial.printf("BLE PIN: 0000 (BLE control always available)\n");
 bleStackStart();
}

// Call before bleInit(): WiFi SoftAP first coexists better with NimBLE.
static bool wifiBootAp(){
 if(apPassword.length()<12)apPassword="survivalgpt32";
 if(apChannel<1||apChannel>11)apChannel=6;
 return bringUpSoftAP(apPassword,apChannel);
}

static void bleLoop(){
 if(!provisionQueue)return;
 Provision p;
 if(xQueueReceive(provisionQueue,&p,0)!=pdTRUE)return;
 if(provisionTask){Serial.println("BLE provision busy");setProvisionStatus("BUSY");return;}
 Provision* heapCopy=new Provision(p);
 if(!heapCopy){setProvisionStatus("ERR");return;}
 if(xTaskCreatePinnedToCore(provisionWorker,"provWifi",16384,heapCopy,1,&provisionTask,0)!=pdPASS){
  delete heapCopy;provisionTask=nullptr;setProvisionStatus("ERR");
 }
}

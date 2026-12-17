#pragma once
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <ctype.h>
enum class RadioOp : uint8_t { Configure, On, Off, Status };
struct Provision { char pass[64]; uint8_t channel; RadioOp op; };
static bool parseRadio(const char* line, Provision& p){
 p=Provision{};
 if(!strcmp(line,"WIFI ON")){p.op=RadioOp::On;return true;}
 if(!strcmp(line,"WIFI OFF")){p.op=RadioOp::Off;return true;}
 if(!strcmp(line,"WIFI STATUS")){p.op=RadioOp::Status;return true;}
 unsigned channel=0;char extra=0;
 if(sscanf(line,"AP %u %63s %c",&channel,p.pass,&extra)!=2 || channel<1 || channel>11 || strlen(p.pass)<12)return false;
 for(size_t i=0;i<strlen(p.pass);i++)if(!isalnum((unsigned char)p.pass[i])&&p.pass[i]!='-'&&p.pass[i]!='_')return false;
 p.channel=channel;p.op=RadioOp::Configure;return true;
}

#include <cassert>
#include <iostream>
#include "../firmware/SurvivalGPT32/radio_command.h"
int main(){Provision p{};
 assert(parseRadio("WIFI ON",p)&&p.op==RadioOp::On);
 assert(parseRadio("WIFI OFF",p)&&p.op==RadioOp::Off);
 assert(parseRadio("WIFI STATUS",p)&&p.op==RadioOp::Status);
 assert(parseRadio("AP 11 abcdef123456_-",p)&&p.op==RadioOp::Configure&&p.channel==11&&!strcmp(p.pass,"abcdef123456_-"));
 for(auto s:{"WIFI", "WIFI OFF extra", "wifi on", "AP 0 abcdef123456", "AP 12 abcdef123456", "AP 1 short", "AP 1 abcdef12345!", "AP 1 abcdef123456 extra", ""}) assert(!parseRadio(s,p));
 std::cout<<"13 radio command checks passed\n";
}

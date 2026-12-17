#include <cmath>
#include <cstring>
#include <iostream>
namespace calc {
inline bool run(const char* type,double a,double b,double c,double& out){
 if(!strcmp(type,"power")){out=a*b;return true;}
 return false;
}
}
int main(){double o;calc::run("power",12,2,0,o);std::cout<<o<<"\n";return 0;}

#pragma once
#include <cmath>
#include <cstring>
namespace calc {
// Units are fixed by the UI and API. All inputs nonnegative; denominator strictly positive.
inline bool run(const char* type,double a,double b,double c,double& out){if(!std::isfinite(a)||!std::isfinite(b)||!std::isfinite(c)||a<0||b<0||c<0||a>1e9||b>1e9||c>1e9)return false;
 if(!strcmp(type,"power"))out=a*b; // V A -> W
 else if(!strcmp(type,"current")&&b>0)out=a/b; // W V -> A
 else if(!strcmp(type,"resistance")&&b>0)out=a/b; // V A -> ohm
 else if(!strcmp(type,"runtime")&&b>0&&c>0&&c<=100)out=a*c/100/b; // Wh W % -> h
 else if(!strcmp(type,"energy"))out=a*b; // W h -> Wh
 else if(!strcmp(type,"distance"))out=a*b; // km/h h -> km
 else if(!strcmp(type,"water"))out=a*b*c; // people days L/person/day
 else if(!strcmp(type,"fuel"))out=a*b/100; // km L/100km
 else if(!strcmp(type,"solar")&&c<=100)out=a*b*c/100; // W h % -> Wh
 else if(!strcmp(type,"pace")&&a>0)out=b/a; // km, minutes -> min/km
 else if(!strcmp(type,"back_azimuth")){out=std::fmod(a+180.0,360.0);if(out<0)out+=360.0;} // deg -> deg
 else if(!strcmp(type,"pack_weight"))out=a+b+c; // kg + kg + kg -> kg
 else if(!strcmp(type,"radio_horizon")&&a>=0)out=3.57*(std::sqrt(a)+std::sqrt(b)); // m, m antenna heights -> km approx
 else if(!strcmp(type,"water_group"))out=a*b*c; // people hours L/person/hour -> L (field estimate)
 else return false;return std::isfinite(out)&&out<=1e15;}
}

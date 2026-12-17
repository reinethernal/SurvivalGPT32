#include "../firmware/SurvivalGPT32/calculators.h"
#include <iostream>
int main(){double o;if(!calc::run("power",12,2,0,o))return 3;std::cout<<o;return 0;}

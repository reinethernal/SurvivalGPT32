#include "../firmware/SurvivalGPT32/lm.h"
#include <iostream>
#include <iomanip>
#include <string>
int main(int argc,char** argv){tiny_lm::State s;std::string q;std::getline(std::cin,q);if(argc>1&&std::string(argv[1])=="logits"){if(!s.prompt(q.c_str()))return 2;for(float x:s.logits)std::cout<<std::setprecision(9)<<x<<' ';return 0;}char out[193];if(!s.generate(q.c_str(),out,sizeof(out)))return 2;std::cout<<out<<'\n';}

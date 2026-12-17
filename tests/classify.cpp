#include <iostream>
#include <iomanip>
#include <string>
#include "../firmware/SurvivalGPT32/inference.h"
int main(){std::string q;while(std::getline(std::cin,q)){auto p=infer(q.c_str());std::cout<<topics[p.accepted?p.best:model::C-1].id<<'\t'<<std::fixed<<std::setprecision(5)<<p.score<<'\t'<<p.accepted<<'\n';}}

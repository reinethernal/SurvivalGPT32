#include "../firmware/SurvivalGPT32/rag.h"
#include "../firmware/SurvivalGPT32/calculators.h"
#include <fstream>
#include <iostream>
#include <vector>
#include <iomanip>
#include <cstring>
static bool readbytes(void* ctx,uint32_t off,void* out,size_t n){auto& b=*static_cast<std::vector<uint8_t>*>(ctx);memcpy(out,b.data()+off,n);return true;}
static std::string arg_utf8(const char* a){if(a&&a[0]=='@'){std::ifstream f(a+1,std::ios::binary);return std::string((std::istreambuf_iterator<char>(f)),{});}return a?a:"";}
int main(int argc,char** argv){if(argc<3)return 2;std::string mode=argv[1];if(mode=="calc"&&argc==6){double out;if(!calc::run(argv[2],std::stod(argv[3]),std::stod(argv[4]),std::stod(argv[5]),out))return 3;std::cout<<std::setprecision(14)<<out;return 0;}std::ifstream f(argv[2],std::ios::binary);std::vector<uint8_t> b((std::istreambuf_iterator<char>(f)),{});if(mode=="model")return runtime_model::validate(b.data(),b.size())?0:3;if(mode=="rag"&&argc==4){kb::DB db;if(!db.open({&b,(uint32_t)b.size(),readbytes}))return 3;std::string q=arg_utf8(argv[3]);rag::Hit hits[rag::K];rag::search(db,q.c_str(),hits);kb::Meta m;for(auto h:hits)if(h.index>=0&&db.meta(h.index,m))std::cout<<m.field[0]<<'\t'<<h.score<<'\n';return 0;}return 2;}

#define EXPERIMENT_AS_LIBRARY
#include "direct.cpp"
#include "boundary.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    check219::init();
    boundary::verify(argv[1]);
}

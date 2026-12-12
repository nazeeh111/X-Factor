#include "common.hpp"
int main(int argc, char**argv) {
    phase1(argc==1 ? 7 : std::stoi(argv[1]));
}

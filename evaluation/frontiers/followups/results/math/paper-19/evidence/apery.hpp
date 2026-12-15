#ifndef SMALL_GAP_APERY_HPP
#define SMALL_GAP_APERY_HPP

#include <algorithm>
#include <vector>

namespace small_gap {
enum Status { order, first_composite, second_composite, predecessor, valid };
struct Result {
    Status status;
    int L=0, D=0, E=0;
};

// Used only on bounded cases. In the application all parameters are below 200000.
inline Result evaluate(int m, int a, int b, int c) {
    if (m<2 || a<=m || b<=a || c<=b) return {order};
    if (a%m==0) return {first_composite};
    for (int w=b; w>=0; w-=a)
        if (w%m==0) return {second_composite};

    const int q=(c+m-1)/m;
    std::vector<int> best(m,c+m);
    for (int jb=0; jb<c+m; jb+=b)
        for (int w=jb; w<c+m; w+=a) {
            const int r=w%m;
            best[r]=std::min(best[r],w);
        }
    if (best[(c-1)%m] < c) return {predecessor};
    int L=0, D=0;
    for (int w: best) if (w<c+m) {
        ++D;
        L+=(c+m-1-w)/m;
    }
    return {valid,L,D,3*L-q*D+q*m-c};
}
}
#endif

// Separate finite verification by ordinary integer membership, with no residue representatives.
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <string>
#include <tuple>
#include <vector>

using namespace std;

struct Report {
    long long hits = 0, sum = 0, noncoprime = 0, multiples = 0;
    int score = 1000000000;
    int wm = 0, wa = 0, wb = 0, wc = 0, wl = 0, wd = 0;
    vector<unsigned char> attained = vector<unsigned char>(230000);

    void print(char id, int d) const {
        int high = 0;
        for (int c = 0; c < int(attained.size()); ++c) if (attained[c]) high = c;
        cout << id << ' ' << d << ' ' << hits << ' ' << sum << ' ' << noncoprime
             << ' ' << multiples << ' ' << count(attained.begin(), attained.end(), 1)
             << ' ' << high << ' ' << (hits ? to_string(score) : "NA")
             << ' ' << wm << ' ' << wa << ' ' << wb << ' ' << wc << ' ' << wl << ' ' << wd << endl;
    }

    // Compare witnesses in the order used for reporting, for reproducible ties.
    void observe(int m, int a, int b, int c, int L, int D, int E, bool A) {
        if (E < 0) {
            cerr << "negative " << m << ' ' << a << ' ' << b << ' ' << c << ' ' << E << endl;
            exit(1);
        }
        ++hits;
        sum += E;
        attained[c] = 1;
        if (E < score || (E == score &&
             (A ? tie(m,b,c) < tie(wm,wb,wc) :
                  make_tuple(b-m,m,c) < make_tuple(wb-wm,wm,wc)))) {
            score=E; wm=m; wa=a; wb=b; wc=c; wl=L; wd=D;
        }
    }
};

void check(int d) {
    Report records[2];
    for (int m=2; m<=2522; ++m) {
        int a = m+d;
        if (m >= 87*(d+23)) continue;
        // Up to the largest possible top interval endpoint in either box.
        int bound = (m<=44*d ? 45 : 88)*m;
        vector<unsigned char> pair(bound), full(bound);
        pair[0] = 1;
        for (int v=m; v<bound; ++v) pair[v] = pair[v-m] || (v>=a && pair[v-a]);
        // If a decomposes then a-m belongs to the two-generator monoid.
        if (pair[a-m]) continue;
        int bmax = m<=44*d ? 44*m-1 : m+d+23;
        for (int b=a+1; b<=bmax; ++b) {
            if (pair[b]) continue;
            // Test both defining sets of inequalities at each depth directly.
            int box[88] = {}, hi=0;
            for (int q=2; q<=87; ++q) {
                if (q*m <= b) continue;
                if (q<=44 && m<=d*q) box[q]=1;
                if (d*q<m && m<(b-m)*q && b-a<=23) box[q]=2;
                if (box[q]) hi=q;
            }
            if (!hi) continue;
            int end = (hi+1)*m;
            if (end>bound) exit(2);
            copy_n(pair.begin(),b,full.begin());
            // A combination either uses no b or is b plus a smaller combination.
            for (int v=b; v<end; ++v) full[v]=pair[v] | full[v-b];
            bool common = gcd(gcd(a,b),m)>1;
            int cursor=0, left=0, window=0;
            for (int q=2; q<=hi; ++q) {
                if (!box[q]) continue;
                int first=max(b+1,(q-1)*m+1);
                int last=q*m;
                if (cursor != first-1) {
                    cursor=first-1;
                    left=accumulate(full.begin(),full.begin()+cursor,0);
                    window=accumulate(full.begin()+cursor,full.begin()+cursor+m,0);
                }
                Report& result=records[box[q]-1];
                auto initial=result.hits;
                for (int c=first; c<=last; ++c) {
                    int old=full[c-1];
                    left+=old;
                    window+=int(full[c+m-1])-old;
                    if (!old) result.observe(m,a,b,c,left,window,3*left+q*(m-window)-c,box[q]==1);
                }
                cursor=last;
                result.multiples+=!full[last-1];
                if (common) result.noncoprime+=result.hits-initial;
            }
        }
    }
    records[0].print('A',d);
    records[1].print('B',d);
}

int main(int argc,char **argv) {
    cout << "box d eligible sumE gcdGT1 aligned conductors maxC minE m a b c L D" << endl;
    if (argc==1) for (int d=1;d<=6;++d) check(d);
    else if (argc==2 && stoi(argv[1])>=1 && stoi(argv[1])<=6) check(stoi(argv[1]));
    else return 2;
}

    bool budget(int bound) {
        unsigned must[5]{}, can[5]{};
        int sum=0, base[5]{};
        for (int a=0;a<M;++a) {
            if (lo[a]>hi[a]) return false;
            sum+=max(0,lo[a]-4);
            for (int k=1;k<=4;++k) {
                if (lo[a]>=k) must[k]|=1u<<a;
                if (hi[a]>=k && width[a]>=k) can[k]|=1u<<a;
            }
        }
        for (int k=1;k<=4;++k) {
            if (!test[k].ok[can[k]]) return false;
            must[k]|=test[k].essential[can[k]];
            base[k]=test[k].cost(must[k],can[k]);
            sum+=base[k];
        }
        if (sum>bound) return false;
        for (int a=0;a<M;++a) {
            unsigned bit=1u<<a;
            int l=lo[a], h=hi[a], amount=sum;
            for (int k=lo[a]+1;k<=min(4,hi[a]);++k) {
                if (must[k]&bit) l=k;
                amount+=test[k].cost(must[k]|bit,can[k])-base[k];
                if (amount>bound) {
                    h=k-1;
                    break;
                }
            }
            if (h>4) h=min(h,max(4,lo[a])+bound-amount);
            if (l>h) return false;
            if (l!=lo[a] || h!=hi[a]) {
                lo[a]=l; hi[a]=h;
                dirty|=bit;
            }
        }
        return true;
    }

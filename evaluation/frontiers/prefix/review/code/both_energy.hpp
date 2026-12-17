struct LocalCharge{
    int t,h,full[joint::K],discount[joint::K],double_discount[joint::K];
};
const vector<LocalCharge>& charges(uint64_t key){
    static map<uint64_t,vector<LocalCharge>> memo;
    auto it=memo.try_emplace(key);
    auto& list=it.first->second;
    if(!it.second)return list;
    unsigned a=key>>48,ban=(key>>32)&65535,occupied=(key>>16)&65535;
    int n=key&65535;
    auto& possible=entry(a,ban).list[n];
    ensure(!possible.empty(),"empty canonical row");
    map<pair<int,int>,LocalCharge> minima;
    for(auto v:possible){
        int u[joint::K],w[joint::K],z[joint::K];
        joint::bound(a,v.mask,ban,occupied,u,w,z);
        auto j=minima.try_emplace({v.t,v.e});
        auto& cell=j.first->second;
        cell.t=v.t;cell.h=v.e;
        for(int r=0;r<joint::K;r++){
            if(j.second){cell.full[r]=u[r];cell.discount[r]=u[r]-w[r];cell.double_discount[r]=u[r]-z[r];}
            else{cell.full[r]=min(cell.full[r],u[r]);cell.discount[r]=min(cell.discount[r],u[r]-w[r]);cell.double_discount[r]=min(cell.double_discount[r],u[r]-z[r]);}
        }
    }
    for(auto& item:minima)list.push_back(item.second);
    return list;
}
struct Energy {
    int minimum[14][57];
    void compute(const array<uint64_t,8>& keys){
        struct Line { short v[3][joint::K]; };
        Line layer[2][14][57];
        auto clear=[](Line (&rows)[14][57]){
            for(auto& row:rows)for(auto& cell:row)for(auto& a:cell.v)for(auto& x:a)x=999;
        };
        clear(layer[0]);
        layer[0][0][0]={};
        for(int f=0;f<8;f++){
            auto& cur=layer[f%2];auto& next=layer[1-f%2];
            clear(next);
            const auto& options=charges(keys[f]);
            for(int t=0;t<=min(13,8*f);t++)for(int h=0;h<=7*f;h++){
                auto& s=cur[t][h];
                if(s.v[0][0]==999)continue;
                for(const auto& u:options)if(u.t+t<=13){
                    auto& r=next[u.t+t][u.h+h];
                    for(int k=0;k<joint::K;k++){
                        r.v[0][k]=min<int>(r.v[0][k],s.v[0][k]+u.full[k]);
                        r.v[1][k]=min<int>({r.v[1][k],s.v[0][k]+u.discount[k],s.v[1][k]+u.full[k]});
                        r.v[2][k]=min<int>({r.v[2][k],s.v[0][k]+u.double_discount[k],s.v[1][k]+u.discount[k],s.v[2][k]+u.full[k]});
                    }
                }
            }
        }
        for(int t=0;t<=13;t++)for(int h=0;h<=56;h++){
            int need=98;
            for(int k=0;k<joint::K;k++){
                int u=layer[0][t][h].v[2][k]-2*joint::lam[k],g=5-joint::mu[k]-joint::nu[k];
                if(u+g>220)need=999;
                need=max(need,(220*(g-1)+u+2*g-1)/(2*g));
            }
            minimum[t][h]=need;
        }
    }
};
const Energy& boundRows(const U a[8],const U blocked[8],const U used[8],const vector<Row> rows[8]){
    static map<array<uint64_t,8>,Energy> cache;
    array<uint64_t,8> key;
    for(int i=0;i<8;i++){
        auto& s=joint::orient[a[i]];
        if(s.best<0)s.compute(a[i]);
        int n=pop(rows[i].front().mask);
        ensure(n<=8,"wrong size");
        key[i]=(uint64_t(s.best)<<48)|(uint64_t(s.transform(blocked[i]))<<32)|(uint64_t(s.transform(used[i]))<<16)|n;
    }
    sort(key.begin(),key.end());
    if(cache.size()>24000)cache.clear();
    auto it=cache.try_emplace(key);
    if(it.second)it.first->second.compute(key);
    return it.first->second;
}

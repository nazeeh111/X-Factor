struct Answer {
    int L=-1,D=-1,E=0;
};
Answer direct(int m,int a,int b,int c) {
    if(!(1<m && m<a && a<b && b<c)) return {};
    vector<char> in(c+m),sum(c+m);
    in[0]=1;
    for(int g:{m,a,b})
        for(int t=g;t<c;t++) in[t]|=in[t-g];
    if(in[c-1]) return {};
    int L=count(in.begin(),in.end(),1);
    for(int t=c;t<c+m;t++) in[t]=1;
    for(int i=1;i<c+m;i++) if(in[i])
        for(int j=1;j+i<c+m;j++) if(in[j]) sum[i+j]=1;
    vector<int> left;
    for(int i=1;i<c;i++) if(in[i]&&!sum[i]) left.push_back(i);
    if(left!=vector<int>{m,a,b}) return {};
    int D=count(sum.begin()+c,sum.end(),1);
    int q=(c+m-1)/m;
    return {L,D,3*L-q*D+q*m-c};
}


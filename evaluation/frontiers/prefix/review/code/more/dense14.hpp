struct Dense14 {
    M evenNodes=0,oddNodes=0,rooted=0;
    int degree=2,maximum=21;
    void odd(M chosen,M avail,M once,M twice,M seen,M paired,int left,int e){
        ++oddNodes;
        if(!left){
            if(e<14||!q6.ok(chosen))return;
            check(card(chosen)==28&&q6.count(chosen)==e,"28-vertex graph");
            rooted++;
            p6.classes[28].insert(q6.canonical(chosen));
            return;
        }
        while(card(avail)>=left){
            if(e+min(left,card(avail&seen))+min(left,card(avail&paired))<14)return;
            int x=take(avail);
            M near=q6.adj[x]&chosen;
            if(near&twice)continue;
            odd(chosen|one<M>(x),avail,once|near,twice|(once&near),seen,paired,left-1,e+card(near));
        }
    }
    void even(M chosen,M unused,M avail,M seen,M paired){
        ++evenNodes;
        int n=card(chosen);
        if(n+card(unused)<14 || min(maximum,n+card(unused))+card(avail)<28)return;
        if(n>=14&&n+card(avail)>=28){
            M root=one<M>(1);
            check(bool(avail&root),"lost rooted vertex");
            odd(chosen|root,avail^root,chosen&q6.adj[1],0,seen,paired,27-n,degree);
        }
        if(n==maximum)return;
        while(unused){
            int q=take(unused);
            M nb=q6.adj[q];
            even(chosen|one<M>(q),unused,avail&~(nb&(degree==2?paired:seen)),seen|nb,paired|(seen&nb));
        }
    }
    void run(){
        // A minority with maximum occupied degree one must have
        // exactly fourteen vertices, all incident. Maximum degree
        // two requires at least seven occupied minority vertices.
        maximum=14;degree=1;
        even(one<M>(0),q6.even&~q6.adj[1],~q6.even,q6.adj[0],0);
        maximum=21;degree=2;
        M s=one<M>(0)|one<M>(3);
        even(s,q6.even&~q6.adj[1],~q6.even,q6.adj[0]|q6.adj[3],q6.adj[0]&q6.adj[3]);
        int maxE=0,hist[28]={};
        for(M x:p6.classes[28]){
            int e=q6.count(x);
            check(e>=14&&card(x)==28&&q6.ok(x),"bad 28 representative");
            ++hist[e];maxE=max(maxE,e);
        }
        cout<<"Q6 v=28 e>=14 even="<<evenNodes<<" odd="<<oddNodes<<" rooted="<<rooted
            <<" representatives="<<p6.classes[28].size()<<" maximum edges="<<maxE<<" distribution";
        for(int e=14;e<=maxE;e++)cout<<" e"<<e<<"="<<hist[e];
        cout<<" cpu="<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
};

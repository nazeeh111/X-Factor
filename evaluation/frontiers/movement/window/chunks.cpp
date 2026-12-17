// Reuse only completed subtrees. The untrusted result is checked as a whole by the reverse program.
#include "cut.cpp"
#include <atomic>
#include <cstdio>
#include <mutex>
#include <thread>
using namespace proof;

int main(int argc,char** argv) {
    try {
        require(argc==6,"Usage: chunks input.txt bound depth threads folder");
        auto integer=[](const string& s,int low,int high) {
            int n=stoi(s);
            require(to_string(n)==s && low<=n && n<=high,"Invalid parameter");
            return n;
        };
        int bound=integer(argv[2],26,37);
        int depth=integer(argv[3],1,14);
        int n=integer(argv[4],1,12);
        string folder=argv[5];
        Data input(argv[1]);
        const int cap=bound-22;
        Solver head(input,cap);
        head.frontier=depth;
        head.search(Box(cap,H),bound);
        require(head.open==0,"Unresolved prefix");
        const int parts=int(head.tasks.size());
        require(head.nodes==2*(head.closed+parts)-1 &&
                count(head.trace.begin(),head.trace.end(),'?')==parts,"Incomplete frontier");
        auto record=[&](const string& path,const string& data) {
            string tmp=path+".part";
            ofstream out(tmp);
            out<<data<<'\n';
            out.close();
            require(bool(out) && rename(tmp.c_str(),path.c_str())==0,"Cannot publish part");
        };
        auto same=[&](const string& path) {
            string value,extra;
            ifstream f(path);
            require(bool(f>>value) && !(f>>extra),"Invalid fragment "+path);
            require(value.find_first_of("!?")==string::npos,"Incomplete fragment");
            return value;
        };
        const string skeleton=folder+"/prefix";
        if (ifstream(skeleton)) {
            ifstream saved(skeleton);
            string value,extra;
            require(bool(saved>>value) && !(saved>>extra) && value==head.trace,"Changed frontier");
        } else record(skeleton,head.trace);
        cout<<"Tasks "<<parts<<" prefix nodes "<<head.nodes<<" CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;
        auto file=[&](int i) {return folder+"/"+to_string(i)+".tree";};
        atomic<int> next(parts),finished(0),skipped(0);
        mutex io;
        string problem;
        auto run=[&]() {
            try {
                Solver s(input,cap);
                int i;
                while ((i=--next)>=0) {
                    if (ifstream(file(i))) {
                        (void)same(file(i));
                        ++skipped;
                    } else {
                        auto& task=head.tasks.at(i);
                        s.trace.clear();
                        s.nodes=s.closed=s.open=s.calls=s.time_splits=0;
                        s.search(task.box,bound,depth,task.timed);
                        require(s.nodes==2*(s.closed+s.open)-1,"Incomplete recursion");
                        if (s.open) {
                            record(file(i)+".open",s.trace);
                            throw runtime_error("Unresolved part "+to_string(i));
                        }
                        record(file(i),s.trace);
                    }
                    int complete=++finished;
                    if (complete%8==0 || complete==parts) {
                        lock_guard<mutex> guard(io);
                        cout<<"Completed "<<complete<<"/"<<parts<<" process CPU "
                            <<double(clock())/CLOCKS_PER_SEC<<endl;
                    }
                }
            } catch (const exception& e) {
                next=-1;
                lock_guard<mutex> guard(io);
                problem=e.what();
            }
        };
        vector<thread> pool;
        for (int i=0;i<n;++i) pool.emplace_back(run);
        for (auto& worker:pool) worker.join();
        require(problem.empty(),problem);
        require(finished==parts,"Unfinished");
        int cursor=0;
        string joined;
        for (char c:head.trace) {
            if (c=='?') joined+=same(file(cursor++));
            else joined+=c;
        }
        require(cursor==parts,"Wrong part count");
        record(folder+"/joined.tree",joined);
        cout<<"Unverified assembly only. Reused "<<skipped<<" of "<<parts
            <<" subtrees. Bytes "<<joined.size()+1<<" CPU "<<double(clock())/CLOCKS_PER_SEC<<endl;
        return 0;
    } catch (const exception& e) {
        cerr<<e.what()<<endl;
        return 1;
    }
}

#define COMPARE_ONLY
#include "parity.cpp"
// Independent root-by-maximum-degree traversal from the older code.
// Compare against every generated label, not just total multiplicities.
int main(){
    Parity<6> all(q6,28);
    all.run();
    for(int n=28;n<=32;n++){
        string name="dense-six-"+to_string(n)+".bin";
        ifstream in(name,ios::binary);M count;
        check(bool(in.read((char*)&count,8)),"input");
        M dense=0,verified=0;
        for(M x:all.classes[n]){
            int e=q6.count(x);
            if(n==28&&e<14)continue;
            M y=0;
            check(bool(in.read((char*)&y,8))&&x==y,"changed class");
            ++verified;
            if(e>=19)dense++;
        }
        check(in.peek()==char_traits<char>::eof()&&verified==count,"count or file");
        if(n==28)check(dense==9615,"prior class total");
        cout<<"Q6 compared n="<<n<<" members="<<verified<<" dense="<<dense<<endl;
    }
}

// Independently count selected vertices, components and directions of
// every generated Q7 input and compare with its generation bin.
#define EXPERIMENT_AS_LIBRARY
#include "direct.cpp"
namespace verify_inputs {
using namespace ind;
Word total=0,files=0;
void audit_file(string name,int a,int e){
    ifstream file(name,ios::binary);
    Word count;ensure(bool(file.read((char*)&count,8))&&count<5000000,"input size");
    vector<Mask> data(count);
    if(count)ensure(bool(file.read((char*)data.data(),count*16)),"file truncated");
    ensure(file.peek()==char_traits<char>::eof(),"trailing data");
    for(auto s:data){
        Graph g;
        ensure(g.inspect(s,0,7)&&g.vertices==a&&(e<0||g.edges==e),"wrong Q7 instance");
        ensure(is_sorted(g.uses,g.uses+7)&&g.uses[7]==0,"incorrect axis ordering");
    }
    sort(data.begin(),data.end());
    ensure(adjacent_find(data.begin(),data.end())==data.end(),"duplicate label");
    total+=count;++files;
    cout<<name<<" labelled and distinct="<<count<<endl;
}
}
int main(){
    using namespace verify_inputs;
    for(int n=64;n>=57;n--)audit_file("q7-"+to_string(n)+".bin",n,-1);
    for(int n=55;n<=56;n++)for(int e=99-n;e<n;e++)audit_file("m"+to_string(n)+"-"+to_string(e)+".bin",n,e);
    ensure(total==6182936&&files==32,"coverage");
    cout<<"Q7 files="<<files<<" records="<<total<<endl;
}

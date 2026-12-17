// Classify first sides by the sum of local maxima on the mate.
#define TILE_LIBRARY
#include "more/blocks.cpp"
#undef TILE_LIBRARY
#include <map>
namespace tile {
void splitFile(const string& name,int nA,int e0){
    ifstream file("batch/"+name+".bin",ios::binary);Word n;
    ensure(bool(file.read((char*)&n,8)),"input");
    map<int,vector<Mask>> parts;
    map<pair<int,int>,int> caps;
    for(Word i=0;i<n;i++){
        Mask a;ensure(bool(file.read((char*)&a,16))&&size128(a)==nA&&q7.count(a)==e0,"record");
        int extra=loss(a)+nA-55;
        int weak=0;
        for(int k=0;k<3;k++)weak+=q7.used(a,k);
        parts[extra].push_back(a);
        caps[{extra,weak}]++;
    }
    ensure(file.peek()==char_traits<char>::eof(),"trailing bytes");
    for(const auto& pair:parts){
        string out="bands/"+name+"-"+to_string(pair.first)+".bin";
        storeMasks(out.c_str(),pair.second);
        cout<<name<<" extra="<<pair.first<<" count="<<pair.second.size()<<" weak";
        for(const auto& item:caps)if(item.first.first==pair.first)cout<<" "<<item.first.second<<"="<<item.second;
        cout<<endl;
    }
}
}
int main(){
    tile::init();
    for(string prefix:{"x","y","r"})for(int e=49;e<=(prefix=="x"?51:52);e++)
        tile::splitFile(prefix+to_string(e),prefix=="x"?55:56,e);
}

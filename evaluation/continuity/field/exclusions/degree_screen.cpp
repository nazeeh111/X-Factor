// SPDX-License-Identifier: MIT
// Independently written degree-only covering-replacement screen.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using U=unsigned __int128;
using G=std::array<U,85>;
int pop(U a){return __builtin_popcountll((unsigned long long)a)+__builtin_popcountll((unsigned long long)(a>>64));}
void add(G&g,int a,int b,int c){g[a]|=(U(1)<<b)|(U(1)<<c);g[b]|=(U(1)<<a)|(U(1)<<c);g[c]|=(U(1)<<a)|(U(1)<<b);}
int main(int argc,char**argv){
 if(argc!=4)return 2;
 std::ifstream f(argv[1]);if(!f)return 7;std::string line;std::vector<U>rows;
 while(std::getline(f,line)){std::istringstream s(line);int x,n=0;U m=0;
  while(s>>x){if(x<1||x>85||(m&(U(1)<<(x-1))))return 3;m|=U(1)<<(x-1);++n;}
  if(!s.eof())return 8;
  if(n){if(n!=24)return 4;rows.push_back(m);}}
 if(rows.empty()||rows.size()>100)return 5;
 auto sorted=rows;std::sort(sorted.begin(),sorted.end());if(std::adjacent_find(sorted.begin(),sorted.end())!=sorted.end())return 6;
 G missing{};std::vector<G>private_graph(rows.size());
 for(int a=0;a<85;++a)for(int b=a+1;b<85;++b)for(int c=b+1;c<85;++c){
  U t=(U(1)<<a)|(U(1)<<b)|(U(1)<<c);int owners=0,last=-1;
  for(int i=0;i<(int)rows.size();++i)if((rows[i]&t)==t){++owners;last=i;}
  if(!owners)add(missing,a,b,c);if(owners==1)add(private_graph[last],a,b,c);
 }
 const int maxcut=std::stoi(argv[2]),offset=std::stoi(argv[3]);
 if(maxcut<1||maxcut>5||(offset!=0&&offset!=1))return 9;
 std::vector<int>selected;
 for(int cut=1;cut<=maxcut;++cut){
  unsigned long long tested=0,rejected=0;int minimum=100000;int capacity=24*(cut-offset);
  auto visit=[&](auto&&self,int first,int left,G g)->void{
   if(!left){int bound=0;for(U n:g)bound+=(pop(n)+22)/23;++tested;minimum=std::min(minimum,bound);
    if(bound>capacity)++rejected;else{std::cout<<"SURVIVE "<<cut<<' '<<bound;for(int i:selected)std::cout<<' '<<i+1;std::cout<<'\n';}return;}
   for(int i=first;i<=(int)rows.size()-left;++i){G next=g;for(int p=0;p<85;++p)next[p]|=private_graph[i][p];selected.push_back(i);self(self,i+1,left-1,next);selected.pop_back();}
  };visit(visit,0,cut,missing);
  std::cout<<"TOTAL "<<cut<<' '<<tested<<' '<<rejected<<' '<<minimum<<' '<<capacity<<'\n';
 }
}

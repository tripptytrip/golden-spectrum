// Every prime to 10^9. The three panels have identical reductions at three.
#ifdef NDEBUG
#error Assertions required
#endif
#include "inputs/columns.hpp"
#include <fstream>
#include <iostream>
#include <string>
using namespace std;
using namespace gs;
constexpr int cuts[]={10000000,100000000,1000000000};
constexpr int masks[3][9]={
    {0,1,2,4,8,224,208,176,112},
    {0,30,13,11,7,224,208,176,112},
    {0,16,2,4,8,224,208,176,112}
};
struct Bin {int n[3]={},first=0;};
Bin bins[3][19683];
int main(int argc,char**argv){
    assert(argc==2);
    string dest=argv[1];
    ofstream runs(dest+"/single.txt"),early(dest+"/first.txt"),out(dest+"/escapes.txt");
    assert(runs && early && out);
    Sieve f=sieve(cuts[2]);
    vector<int> qs;
    vector<Pair> g;
    for(int q=921;g.size()<9;q+=2)if(!f[q/2]&&(q%5==1||q%5==4)){
        qs.push_back(q);
        for(int y=1;g.size()<qs.size();y++){
            assert(y<200);
            for(int x=1;x<500;x++)if(abs(x*x-5*y*y)==q){g.push_back({x,y});break;}
        }
    }
    for(int q:qs)cout<<q<<(q==qs.back()?'\n':' ');
    int n[3]={},k[3]={};
    for(int p=11;p<=cuts[2];p+=2){
        if(f[p/2] || (p%5!=1 && p%5!=4) || find(qs.begin(),qs.end(),p)!=qs.end()) continue;
        int h=period(p,f);
        Pair shift=power({(p+1)/2,(p+1)/2},4LL*h,p);
        if(shift==one)continue;
        const Pair rev=bar(shift,p);
        auto read=[&](Pair v){return v==one?0:v==rev?1:v==shift?2:3;};
        Pair a=power(eps,2LL*h,p),step[8];
        for(int i=0;i<9;i++){
            auto t=power(ratio(g[i],p),6LL*h,p);
            a=mul(a,t,p);
            if(i<8)step[i]=bar(mul(t,t,p),p);
        }
        if(read(a)==3)continue;
        auto check=[&](int mask){
            auto x=a;
            while(mask){x=mul(x,step[__builtin_ctz(unsigned(mask))],p);mask&=mask-1;}
            return read(x);
        };
        int u[9]={read(a)};
        int j=5;
        for(;j<9;j++)if((u[j]=check(masks[0][j]))==3)break;
        if(j!=9)continue;
        int rem=(u[5]+u[6]+u[7]+u[8]+3-u[0])%3;
        for(int b=0;b<3;b++){
            for(j=1;j<5;j++)if((u[j]=check(masks[b][j]))==3)break;
            if(j!=5)continue;
            int code=0;
            for(int v:u)code=code*3+v;
            Bin& z=bins[b][code];
            if(!z.first)z.first=p;
            for(j=0;j<3;j++)z.n[j]+=p<=cuts[j];
            if(++n[b]<=1000)early<<b<<" "<<p<<" "<<code<<"\n";
            if(rem){k[b]++;out<<b<<" "<<p<<" "<<code<<"\n";}
        }
    }
    for(int b=0;b<3;b++){
        cout<<b<<" "<<n[b]<<" covered, "<<k[b]<<" outside\n";
        for(int x=0;x<19683;x++)if(auto& v=bins[b][x];v.first)
            runs<<b<<" "<<x<<" "<<v.first<<" "<<v.n[0]<<" "<<v.n[1]<<" "<<v.n[2]<<"\n";
    }
    assert(!k[2]&&runs&&early&&out);
}

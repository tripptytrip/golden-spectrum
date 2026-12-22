// Fresh four-hit panels and a separate later interval for validation.
#ifdef NDEBUG
#error Compile with checks
#endif
#include "inputs/columns.hpp"
#include <iostream>
#include <map>
#include <string>
using namespace std;
using namespace gs;
constexpr Pair G[]={{14,1},{18,5},{16,3},{4,7},{22,7},{2,7},{16,1}};
constexpr int Q[]={191,199,211,229,239,241,251};
int main(int argc,char**argv){
    assert(argc==2 && (string(argv[1])=="early"||string(argv[1])=="later"));
    const bool early=string(argv[1])=="early";
    const int hi=early?300000000:350000000;
    auto f=sieve(hi);
    for(int i=0;i<7;i++)assert(abs(G[i].a*G[i].a-5*G[i].b*G[i].b)==Q[i]);
    map<string,int> reps[8];
    int obs[8]={},total=early?1:0;
    for(int p=early?3:300000001;p<=hi;p+=2){
        if(f[p/2])continue;
        ++total;
        if(p%5!=1 && p%5!=4)continue;
        int h=period(p,f);
        Pair c=power({(p+1)/2,(p+1)/2},4LL*h,p);
        if(c==one)continue;
        if(early && 12%((p-1)/h)==0)continue;
        Pair prod[128]={power(eps,2LL*h,p)};
        for(int k=0;k<7;k++){
            if(p==Q[k])break;
            Pair a=power(ratio(G[k],p),6LL*h,p);
            for(int j=0;j<(1<<k);j++){
                prod[j+(1<<k)]=mul(prod[j],bar(a,p),p);
                prod[j]=mul(prod[j],a,p);
            }
            if(k<4)continue;
            int want=early?4:(1<<k);
            int ids[64],n=0;
            for(int j=0;j<(1<<k);j++){
                int hit=prod[j]==one ? 0:prod[j]==bar(c,p) ? 1:prod[j]==c ? 2:3;
                if(hit!=3){
                    if(n==want){n++;break;}
                    ids[n++]=3*j+hit;
                }else if(!early)break;
            }
            if(n==want){
                string word(3<<k,'0');
                for(int j=0;j<n;j++)word[ids[j]]='1';
                reps[k+1].try_emplace(word,p);
                obs[k+1]++;
            }
        }
    }
    for(int d=5;d<=7;d++){
        cerr<<d<<' '<<total<<' '<<obs[d]<<' '<<reps[d].size()<<'\n';
        for(auto& [word,p]:reps[d])cout<<d<<' '<<p<<' '<<word<<'\n';
    }
}

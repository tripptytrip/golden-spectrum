// Illustration only. Search specifically for the one missing rectangle entry.
#ifdef NDEBUG
#error Enable checks
#endif
#include "inputs/columns.hpp"
#include <iostream>
#include <string>
using namespace gs;
int main(int argc,char **argv){
    assert(argc==2);
    int limit=std::stoi(argv[1]);
    assert(limit>300000000 && limit<=1200000000);
    constexpr Pair G[]={{14,1},{18,5},{16,3},{4,7},{22,7}};
    const auto f=sieve(limit);
    for(int p=300000001;p<=limit;p+=2){
        if(f[p/2] || (p%5!=1 && p%5!=4))continue;
        int h=period(p,f);
        if(12%((p-1)/h)==0)continue;
        Pair c=power({(p+1)/2,(p+1)/2},4LL*h,p);
        if(c==one)continue;
        auto a0=power(ratio(G[0],p),6LL*h,p);
        // Address 0 has value c and address 1 has value 1.
        if(!(mul(a0,a0,p)==c))continue;
        Pair prod[32]={power(eps,2LL*h,p)};
        for(int k=0;k<5;k++){
            Pair a=k?power(ratio(G[k],p),6LL*h,p):a0;
            for(int j=0;j<(1<<k);j++){
                prod[j+(1<<k)]=mul(prod[j],bar(a,p),p);
                prod[j]=mul(prod[j],a,p);
            }
        }
        std::string answer(48,'0');
        for(int j=0;j<16;j++){
            int u=prod[j]==one?0:prod[j]==bar(c,p)?1:prod[j]==c?2:3;
            if(u!=3)answer[j*3+u]='1';
        }
        std::string want(48,'0');
        for(int id:{3,4,20,24})want[id-1]='1';
        if(answer==want){
            std::cout<<p<<'\n';
            return 0;
        }
    }
    return 1;
}

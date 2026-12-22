#include "inputs/columns.hpp"
#include <iostream>
#include <string>
using namespace gs;
using namespace std;
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    int upper=stoi(argv[1]);
    auto f=sieve(upper);
    for(int p=11;p<=upper;p+=2){
        if(f[p/2]||(p%5!=1&&p%5!=4)||p<=89)continue;
        int d=period(p,f);
        if(12%((p-1)/d)==0)continue;
        Pair c=power(Pair{(p+1)/2,(p+1)/2},4LL*d,p);
        if(c==one)continue;
        Pair w[512]={power(eps,2LL*d,p)};
        for(int k=0;k<8;k++){
            Pair a=power(ratio(gens[k],p),6LL*d,p);
            for(int j=0;j<(1<<k);j++){
                w[j+(1<<k)]=mul(w[j],bar(a,p),p);
                w[j]=mul(w[j],a,p);
            }
            if(k<4)continue;
            int ids[4],n=0;
            for(int j=0;j<(1<<k);j++){
                int hit=w[j]==one ? 0:w[j]==bar(c,p) ? 1:w[j]==c ? 2:3;
                if(hit!=3){
                    if(n==4){n++;break;}
                    ids[n++]=3*j+hit;
                }
            }
            if(n==4){
                cout<<k+1<<' '<<p;
                for(int i:ids)cout<<' '<<i;
                cout<<'\n';
            }
        }
    }
}

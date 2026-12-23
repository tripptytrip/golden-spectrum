// Optional independent-catalogue check on the same eight factors and cutoff
// as GS57. The columns.hpp membership test is unchanged from that study.
#ifdef NDEBUG
#error Assertions required
#endif
#include "inputs/columns.hpp"
#include <iostream>
#include <fstream>
#include <string>
using namespace std;
using namespace gs;

int main(int argc,char** argv){
    assert(argc==2);
    const int limit=150000000;
    const int qs[8]={491,499,509,521,541,569,571,599};
    const int mask[8]={37,99,0,17,77,43,23,15};
    const int orientation[8]={-1,-1,1,-1,1,1,1,-1};
    const int two[8]={37,99,0,110,50,43,23,15};
    const int unit[8]={90,99,127,17,77,43,23,15};
    const int nine[7][8]={
        {90,28,0,17,50,43,23,112},
        {90,28,127,110,77,84,23,112},
        {90,99,0,110,77,43,104,112},
        {90,99,127,17,77,43,23,112},
        {37,28,0,110,77,43,23,15},
        {37,28,127,110,50,43,23,112},
        {37,99,0,110,77,84,23,112}
    };
    Pair G[8];
    for(int i=0;i<8;i++){
        bool done=false;
        for(int y=1;!done;y++){
            assert(y<160);
            for(int x=1;x<400;x++)if(abs(x*x-5*y*y)==qs[i]){G[i]={x,y};done=true;break;}
        }
    }
    const auto f=sieve(limit);
    ofstream out(argv[1]);assert(out);
    int full=0,partial=0,partial2=0;
    for(int p=3;p<=limit;p+=2){
        if(f[p/2] || (p%5!=1&&p%5!=4) || find(begin(qs),end(qs),p)!=end(qs))continue;
        int h=period(p,f);
        Pair c=power({(p+1)/2,(p+1)/2},4LL*h,p);
        if(c==one)continue;
        Pair a=power(eps,2LL*h,p),step[7];
        for(int i=0;i<8;i++){
            Pair t=power(ratio(G[i],p),6LL*h,p);
            a=mul(a,t,p);
            if(i<7)step[i]=bar(mul(t,t,p),p);
        }
        auto read=[&](int m){
            Pair x=a;
            while(m){x=mul(x,step[__builtin_ctz(unsigned(m))],p);m&=m-1;}
            return x==one ? 0 : x==bar(c,p) ? 1 : x==c ? 2 : -1;
        };
        auto covers=[&](const int *panel){
            for(int i=0;i<8;i++)if(read(panel[i])<0)return false;
            return true;
        };
        bool c1=covers(unit),c2=covers(two),c3=covers(mask);
        int c9=-1;
        if(!c1)for(int i=0;i<7;i++)if(covers(nine[i])){c9=i;break;}
        if(!c1&&!c2&&!c3&&c9<0)continue;
        int hits=0;
        string word;
        for(int m=0;m<128;m++){
            int r=read(m);
            word+=(r<0?'-':char(48+r));
            hits+=r>=0;
        }
        assert(c1==(hits==128));
        if(c1)full++;
        if(c2&&!c1){
            assert(hits==64);
            if(++partial2==1)out<<"Control "<<p<<" "<<h<<" "<<word<<"\n";
        }
        if(c9>=0)out<<"Nine "<<c9<<" "<<p<<" "<<h<<" "<<word<<"\n";
        if(c3){
            int u[8],s=0;
            for(int i=0;i<8;i++){
                u[i]=(3+orientation[i]*read(mask[i]))%3;
                s+=(i+1)*u[i];
            }
            assert((s%3==0)==c1);
            if(c1)continue;
            assert(hits==43);
            partial++;
            out<<p<<" "<<h<<" "<<s%3<<" ";
            for(int v:u)out<<v;
            out<<" "<<word<<" "<<hits<<"\n";
        }
    }
    out<<"Through "<<limit<<" full "<<full<<" partial "<<partial<<" control "<<partial2<<"\n";
    cout<<"Through "<<limit<<" full "<<full<<" partial "<<partial<<" control "<<partial2<<"\n";
    assert(out);
}

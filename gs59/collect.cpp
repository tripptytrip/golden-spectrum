// Keep the first response and each subsequent affine rank increase.
// The reference includes the anchor and every single flip.
#ifdef NDEBUG
#error Assertions required
#endif
#include "inputs/columns.hpp"
#include <fstream>
#include <iostream>
#include <string>
using namespace std;
using namespace gs;
constexpr int limit=5000000;
int main(int argc,char**argv){
    assert(argc==2);
    const auto f=sieve(limit);
    int q=919;
    for(int size:{-9,5,9,41,401}){
        int d=abs(size);
        vector<Pair> g;
        vector<int> qs;
        for(int i=0;i<d;i++){
            do{q+=2;}while(f[q/2] || (q%5!=1&&q%5!=4));
            qs.push_back(q);
            for(int y=1;int(g.size())==i;y++){
                assert(y<300);
                for(int x=1;x<1000;x++)if(abs(x*x-5*y*y)==q){g.push_back({x,y});break;}
            }
        }
        if(size<0)continue;
        ofstream out(string(argv[1])+"/primes"+to_string(d)+".txt");
        assert(out);
        for(int x:qs)out<<x<<(x==qs.back()?'\n':' ');
        vector<vector<int>> piv(d);
        vector<int> start;
        int rank=0,covered=0,last=0;
        for(int p=11;p<=limit && rank<d;p+=2){
            if(f[p/2]||(p%5!=1&&p%5!=4)||binary_search(qs.begin(),qs.end(),p))continue;
            int h=period(p,f);
            auto shift=power({(p+1)/2,(p+1)/2},4LL*h,p);
            if(shift==one)continue;
            auto rev=bar(shift,p);
            auto answer=[&](Pair x){return x==one?0:x==rev?1:x==shift?2:3;};
            auto a=power(eps,2LL*h,p);
            vector<int> w;
            for(auto v:g){
                auto t=power(ratio(v,p),6LL*h,p);
                int c=answer(bar(mul(t,t,p),p));
                if(c==3)break;
                a=mul(t,a,p);
                w.push_back(c);
            }
            if(int(w.size())<d||answer(a)==3)continue;
            assert(accumulate(w.begin(),w.end(),0)%3==answer(a));
            covered++;
            if(!rank&&!start.empty())assert(start.size()==w.size());
            if(start.empty()) start=w;
            else{
                vector<int> z(d);
                bool added=false;
                for(int i=0;i<d;i++)z[i]=(w[i]+3-start[i])%3;
                for(int i=0;i<d;i++)if(z[i]){
                    int c=z[i];
                    if(piv[i].empty()){
                        for(int j=i;j<d;j++)z[j]=(z[j]*c)%3;
                        piv[i]=z;
                        added=true;
                        break;
                    }
                    for(int j=i;j<d;j++)z[j]=(z[j]+(3-c)*piv[i][j])%3;
                }
                if(!added)continue;
                rank++;
            }
            out<<p<<" "<<covered<<" ";
            for(int x:w)out<<x;
            out<<"\n";
            last=p;
        }
        cout<<"d="<<d<<" rank="<<rank<<" through "<<last<<", "<<covered<<" eligible, "<<rank+1<<" kept"<<endl;
        assert(rank==d&&out);
    }
}

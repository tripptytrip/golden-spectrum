// All distinct full choices through three bounds. No prior assignment of a
// prime to a word is required. The coefficient encoding is checked on every row.
#ifdef NDEBUG
#error Rebuild with assertions
#endif
#include "inputs/columns.hpp"
#include <sstream>
#include <string>
#include <fstream>
#include <iostream>
#include <map>
using namespace gs;
using namespace std;
constexpr int cut[3]={10000000,50000000,150000000};
struct Record{ int first=0; int times[3]={}; };
struct Catalog {
    int d,n,m=1;
    vector<Record> words;
    vector<int> Q;
    vector<Pair> G;
    map<array<int,4>,int> four;
    explicit Catalog(int r, int &q,const Sieve &f) : d(r), n(1<<(r-1)){
        for(int i=0;i<d;i++){
            do{q+=2;}while(f[q/2]||(q%5!=1&&q%5!=4));
            Q.push_back(q);m*=3;
            for(int b=1;int(G.size())==i;b++){
                assert(b<160);
                for(int a=1;a<400;a++)if(abs(a*a-5*b*b)==q){
                    G.push_back({a,b});break;
                }
            }
        }
        words.resize(m);
    }
    void scan(int p,int h,Pair c,Pair unit){
        if(find(Q.begin(),Q.end(),p)!=Q.end())return;
        Pair prod[128]={unit};
        for(int i=0;i<d;i++){
            Pair t=power(ratio(G[i],p),6LL*h,p);
            int width=1<<i;
            for(int j=0;j<width;j++){
                if(i+1<d)prod[j+width]=mul(prod[j],bar(t,p),p);
                prod[j]=mul(prod[j],t,p);
            }
        }
        int hit[128],yes=0;
        array<int,4> row{};
        for(int x=0;x<n;x++){
            int u=prod[x]==one?0:prod[x]==bar(c,p)?1:prod[x]==c?2:-1;
            hit[x]=u;
            if(u<0){if(d>5)return;continue;}
            if(yes<4)row[yes]=3*x+u;
            ++yes;
        }
        if(d==5&&yes==4)four.try_emplace(row,p);
        if(yes!=n)return;
        // Sign evaluation at zero is the sum of the coefficients.
        // A bit flip changes that sum by -2*w_i = w_i mod 3.
        int w[8]={},sum=0,id=0;
        for(int i=0;i<d-1;i++){
            w[i]=(hit[1<<i]-hit[0]+3)%3;sum+=w[i];id=3*id+w[i];
        }
        w[d-1]=(hit[0]-sum+3*d)%3;id=3*id+w[d-1];
        for(int x=0;x<n;x++){
            int y=0;
            for(int i=0;i<d;i++)y+=(x>>i&1)?-w[i]:w[i];
            assert((y-hit[x])%3==0);
        }
        Record &R=words.at(id);
        if(!R.first)R.first=p;
        for(int i=0;i<3;i++)R.times[i]+=(p<=cut[i]);
    }
    void report(ostream& out,ostream& short_sets) const{
        cout<<d<<" factors";
        for(int q:Q)cout<<" "<<q;
        cout<<endl;
        for(int j=0;j<m;j++){
            const Record& r=words[j];
            out<<d<<","<<j<<","<<r.first;
            for(int t:r.times)out<<","<<t;
            out<<"\n";
        }
        for(const auto&[v,p]:four){
            short_sets<<p;
            for(int x:v)short_sets<<" "<<x;
            short_sets<<"\n";
        }
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    string dest=argv[1];
    ofstream out(dest+"/words.csv"),short_sets(dest+"/four.txt");
    assert(out&&short_sets);
    out<<"d,code,first,at10m,at50m,at150m\n";
    auto f=sieve(cut[2]);
    int q=251;
    vector<Catalog> books;
    for(int i=5;i<=8;i++)books.emplace_back(i,q,f);
    for(int p=3;p<=cut[2];p+=2){
        if(f[p/2]||(p%5!=1&&p%5!=4))continue;
        int h=period(p,f);
        Pair c=power({(p+1)/2,(p+1)/2},4LL*h,p);
        if(c==one)continue; // Only multiples of three can then occur.
        Pair unit=power(eps,2LL*h,p);
        for(auto& B:books)B.scan(p,h,c,unit);
    }
    for(auto& B:books)B.report(out,short_sets);
    assert(out&&short_sets);
}

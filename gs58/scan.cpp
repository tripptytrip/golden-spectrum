// GS58. A single sieve, four catalogues, one five-block projection each.
// Record only nonempty columns with one hit at every reached group.
// Every other column fails all of the conditions to be tested.
#ifdef NDEBUG
#error Keep assertions enabled
#endif
#include "inputs/columns.hpp"
#include <fstream>
#include <iostream>
#include <string>
#include <map>
using namespace gs;
using namespace std;

constexpr int cuts[]={10000000,50000000,250000000};
struct Record {
    int first=0, count[3]={};
};
struct Book{
    char name;
    vector<int> factors;
    vector<Pair> gens;
    map<uint32_t,Record> observed;
    explicit Book(char id,int d,int& q,const Sieve& f):name(id){
        for(int i=0;i<d;i++){
            do{q+=2;}while(f[q/2] || (q%5!=1 && q%5!=4));
            factors.push_back(q);
            for(int y=1;int(gens.size())==i;y++){
                assert(y<128);
                for(int x=1;x<350;x++) if(abs(x*x-5*y*y)==q){
                    gens.push_back({x,y});
                    break;
                }
            }
        }
    }
    static string decode(uint32_t pattern){
        string s;
        for(int j=0;j<16;j++) s += "012-"[(pattern>>(2*j))&3];
        return s;
    }
    void scan(int p,int h,Pair shift,Pair unit,ostream& rare){
        if(find(factors.begin(),factors.end(),p)!=factors.end()) return;
        for(int i=4;i<int(gens.size());i++)
            unit=mul(unit,power(ratio(gens[i],p),6LL*h,p),p);
        Pair row[16]={unit};
        for(int i=0;i<4;i++){
            Pair t=power(ratio(gens[i],p),6LL*h,p);
            for(int x=0;x<(1<<i);x++){
                row[x+(1<<i)]=mul(row[x],bar(t,p),p);
                row[x]=mul(row[x],t,p);
            }
        }
        int mask=0, hits=0;
        uint32_t code=0;
        for(int x=0;x<16;x++){
            int u=row[x]==one?0:row[x]==bar(shift,p)?1:row[x]==shift?2:3;
            if(u!=3){mask|=1<<x;++hits;}
            code|=uint32_t(u)<<(2*x);
        }
        if(!hits)return;
        auto& r=observed[code];
        if(!r.first) r.first=p;
        for(int i=0;i<3;i++) r.count[i]+=p<=cuts[i];
        if(hits==5)for(int z=0;z<16;z++){
            int neighbours=0;
            for(int b:{1,2,4,8,15})neighbours|=1<<(z^b);
            if(mask==neighbours)rare<<name<<" "<<p<<" "<<z<<" "<<decode(code)<<"\n";
        }
    }
    void dump(ostream& out)const{
        cout<<name;
        for(int q:factors)cout<<" "<<q;
        cout<<"\n";
        for(const auto&[code,r]:observed){
            out<<name<<" "<<decode(code)<<" "<<r.first;
            for(int f:r.count)out<<" "<<f;
            out<<"\n";
        }
    }
};
int main(int argc,char**argv){
    assert(argc==2);
    string dir=argv[1];
    ofstream out(dir+"/patterns.txt"), rare(dir+"/five.txt");
    assert(out && rare);
    auto f=sieve(cuts[2]);
    int q=599;
    vector<Book> books;
    for(int d:{5,5,6,7})books.emplace_back('A'+books.size(),d,q,f);
    for(int p=3;p<=cuts[2];p+=2){
        if(f[p/2] || (p%5!=1 && p%5!=4)) continue;
        int h=period(p,f);
        Pair shift=power({(p+1)/2,(p+1)/2},4LL*h,p);
        if(shift==one)continue; // every group is wholly accepted or wholly missed
        Pair unit=power(eps,2LL*h,p);
        for(auto& book:books)book.scan(p,h,shift,unit,rare);
    }
    for(auto& book:books)book.dump(out);
    assert(out&&rare);
}

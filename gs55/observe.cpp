// Forward computation alone sees the generators. All rows are observed
// through 91,099. Later records use a filter on the yes count only.
#ifdef NDEBUG
#error Checks must be enabled
#endif
#include "inputs/columns.hpp"
#include <iostream>
#include <string>
using namespace std;
using namespace gs;

constexpr Pair other[]={{11,2},{4,5},{16,5},{12,1},{13,2},{14,3},{1,6},{19,6}};

string observe(int p,int r,const Sieve& f){
    constexpr int total=512;
    int N=1<<(r-1);
    string bits(3*N,'0');
    if(r==10){
        Column c;
        column(p,f,c);
        for(int j=0;j<c.n;j++) for(int k=0;k<(c.common?3:1);k++)
            bits[c.ids[j]+k]='1';
        assert(count(bits.begin(),bits.end(),'1')==c.count());
        return bits;
    }
    assert(r==8);
    if(p%5!=1 && p%5!=4) return bits;
    for(auto [a,b]:other) if((a*a-5*b*b)%p==0)return bits;
    int d=period(p,f);
    Pair c=power(Pair{(p+1)/2,(p+1)/2},4LL*d,p);
    Pair products[total]={power(eps,2LL*d,p)};
    for(int k=0;k<r;k++){
        Pair t=power(ratio(other[k],p),6LL*d,p);
        for(int j=0;j<(1<<k);j++){
            if(k<r-1)products[j+(1<<k)]=mul(products[j],bar(t,p),p);
            products[j]=mul(products[j],t,p);
        }
    }
    for(int x=0;x<N;x++){
        bits[3*x]='0'+(products[x]==one);
        bits[3*x+1]='0'+(products[x]==bar(c,p));
        bits[3*x+2]='0'+(products[x]==c);
    }
    return bits;
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==2);
    const int r=stoi(argv[1]),N=1<<(r-1);
    assert(r==8 || r==10);
    const auto f=sieve(22000000);
    for (auto [a,b]:{pair{2,91099},pair{91100,5000000},pair{21000001,22000000}}){
        int total=0,third=0,thin=0,printed=0;
        for(int p=a;p<=b;p++){
            if(p!=2 && (!(p&1)||f[p/2]))continue;
            total++;
            string Y=observe(p,r,f);
            int w=count(Y.begin(),Y.end(),'1');
            bool sparse=(w*2<N && w%3!=0);
            third+=w==N;
            thin+=sparse;
            if(p<=91099 || (p<=5000000 ? sparse : w==N)){
                cout<<p<<' '<<Y<<'\n';
                printed++;
            }
        }
        cerr<<r<<' '<<a<<' '<<b<<' '<<total<<' '<<third<<' '<<thin<<' '<<printed<<'\n';
    }
}

// Direct occurrence counts for GS13 using the split quadratic ring.
#include <fstream>
#include <sstream>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
using namespace std;
using Z = int64_t;
struct Quad {
    Z x, y;
    bool operator==(const Quad&) const = default;
};
constexpr Quad one{1,0};
Quad mul(Quad a,Quad b,Z p) {
    return {(a.x*b.x+5*a.y*b.y)%p,(a.x*b.y+a.y*b.x)%p};
}
Quad power(Quad a,Z n,Z p) {
    Quad x=one;
    for (;n;n>>=1,a=mul(a,a,p)) if (n&1) x=mul(x,a,p);
    return x;
}
Z inv(Z a,Z p) {
    Z u=p,b=(a%p+p)%p,x=0,y=1;
    while (b) {
        Z q=u/b;
        u-=q*b; swap(u,b);
        x-=q*y; swap(x,y);
    }
    assert(u==1);
    return (x%p+p)%p;
}
Quad ratio(Quad a,Z p) {
    Z z=inv(a.x*a.x-5*a.y*a.y,p);
    auto b=mul(a,a,p);
    return {(z*b.x)%p,(z*b.y)%p};
}
// Least odd prime divisor if composite, zero if prime. The published
// maximum is 10^9. All factors stored here are at most sqrt(10^9).
vector<uint16_t> sieve(int limit) {
    vector<uint16_t> f(limit/2+1);
    for (int j=3;j*j<=limit;j+=2) if (!f[j/2])
        for(int k=j*j;k<=limit;k+=2*j) if(!f[k/2]) f[k/2]=j;
    return f;
}
constexpr int R=10, cap=128;
constexpr int primes[]={11,19,29,31,41,59,61,71,79,89};
constexpr Quad starts[]={{3,2},{1,2},{7,2},{6,1},{11,4},{8,1},{9,2},{3,4},{1,4},{13,4}};
Quad bar(Quad x,int p){return {x.x,(p-x.y)%p};}
struct Counts{
    Z total=0, hits[R][cap+1][3]={};
    void add(const Counts &b){
        total+=b.total;
        for(int i=0;i<R;i++)for(int j=0;j<=cap;j++)for(int a=0;a<3;a++)
            hits[i][j][a]+=b.hits[i][j][a];
    }
};
void visit(int p,const vector<uint16_t>&f,Counts& c){
    ++c.total;
    if(p%3!=1 || (p%5!=1 && p%5!=4))return;
    const Quad eps{2,1}, phi{(p+1)/2,(p+1)/2};
    auto unit=power(eps,4,p);
    int d=(p-1)/gcd(p-1,12);
    for (int b=d;b>1;) {
        int l=b%2==0?2:(f[b/2]?f[b/2]:b);
        while (d%l==0 && power(unit,d/l,p)==one) d/=l;
        do {b/=l;} while (b%l==0);
    }
    Quad shift=power(phi,4LL*d,p);
    if(shift==one)return;
    Quad offset=power(eps,2LL*d,p);
    Quad goal[]={offset,mul(offset,bar(shift,p),p),mul(offset,shift,p)};
    int index=(p-1)/d, m=index/gcd(index,36);
    Quad v[1<<(R-1)];
    v[0]=one;
    for(int i=0;i<R && primes[i]!=p;i++){
        if(i>=m && p>1000000)break;
        Quad y=power(ratio(starts[i],p),6LL*d,p), z=bar(y,p);
        int last=-1, count=0;
        for(int j=0;j<(1<<i);j++){
            if(i+1<R)v[j+(1<<i)]=mul(v[j],z,p);
            v[j]=mul(v[j],y,p);
            if(count<2)for(int a=0;a<3;a++) if(v[j]==goal[a]){++count;last=a;}
        }
        if(count==1){
            assert(m>=i+1);
            ++c.hits[i][min(m,cap)][last];
        }
    }
}
int main(int argc,char **argv){
    int bound=argc==1?1000000000:stoi(argv[1]);
    if(bound<10000 || bound>1000000000)return 2;
    for(int i=0;i<R;i++){
        auto [a,b]=starts[i];
        assert(abs(a*a-5*b*b)==primes[i] && (a+b)%2==1);
    }
    auto f=sieve(bound);
    Counts all;
    all.total=1;
    cout<<"limit,primes,r,modulus_or_cap,unit0,unit1,unit2\n";
    int lo=3;
    for(int n=10000;;n*=10){
        int hi=min(n,bound);
        #pragma omp parallel
        {
            Counts c;
            #pragma omp for schedule(dynamic,16384)
            for(int p=lo;p<=hi;p+=2) if(!f[p/2])visit(p,f,c);
            #pragma omp critical
            all.add(c);
        }
        for(int i=0;i<R;i++)for(int j=1;j<=cap;j++){
            auto t=all.hits[i][j];
            if(t[0]+t[1]+t[2])cout<<hi<<','<<all.total<<','<<i+1<<','<<j<<','<<t[0]<<','<<t[1]<<','<<t[2]<<'\n';
        }
        cout.flush();
        if(hi==bound)break;
        lo=hi+1;
    }
}

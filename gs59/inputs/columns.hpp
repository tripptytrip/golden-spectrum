// Recurrence membership on the GS14 catalogue. Arithmetic adapted from GS13.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <vector>
namespace gs {
using i64 = std::int64_t;
struct Pair {
    i64 a,b;
    bool operator==(const Pair&) const = default;
};
constexpr Pair one{1,0}, eps{2,1};
constexpr Pair gens[]={{3,2},{1,2},{7,2},{6,1},{11,4},{8,1},{9,2},{3,4},{1,4},{13,4}};
constexpr int base[]={11,19,29,31,41,59,61,71,79,89};

inline Pair mul(Pair x,Pair y,int p){
    return {(x.a*y.a+5*x.b*y.b)%p,(x.a*y.b+x.b*y.a)%p};
}
inline Pair bar(Pair a,int p){return {a.a,a.b?p-a.b:0};}
inline Pair power(Pair x,i64 k,int p){
    Pair a=one;
    for(;k;k>>=1,x=mul(x,x,p)) if(k&1) a=mul(a,x,p);
    return a;
}
inline i64 inverse(i64 a,int p){
    i64 h=p,k=(a%p+p)%p,x=0,y=1;
    while(k){ i64 q=h/k; h-=q*k;std::swap(h,k);x-=q*y;std::swap(x,y); }
    assert(h==1);
    return (x%p+p)%p;
}
inline Pair ratio(Pair t,int p){
    auto s=mul(t,t,p);
    i64 a=inverse(t.a*t.a-5*t.b*t.b,p);
    return {s.a*a%p,s.b*a%p};
}
// Smallest odd prime divisor for odd composites. A zero entry above 1 denotes a prime.
using Sieve=std::vector<std::uint16_t>;
inline Sieve sieve(int n){
    Sieve f(n/2+1,0);
    for(int j=3;j*j<=n;j+=2)if(!f[j/2])
        for(int k=j*j;k<=n;k+=2*j)if(!f[k/2]) f[k/2]=j;
    return f;
}
inline int period(int p,const Sieve &f){
    int d=(p-1)/std::gcd(p-1,12);
    const auto h=power(eps,4,p);
    for(int b=d;b>1;){
        int q=b%2==0?2:(f[b/2]?f[b/2]:b);
        while(d%q==0 && power(h,d/q,p)==one)d/=q;
        do {b/=q;}while(b%q==0);
    }
    return d;
}
struct Column {
    // If common, hits lists the first row of every positive triple.
    int n=0, d=0;
    bool common=false;
    int ids[512];
    int count() const {return n*(common?3:1);}
    int first() const {return n?ids[0]:-1;}
};
inline void column(int p,const Sieve &f,Column &c){
    c.n=0;c.d=0;c.common=false;
    if((p%5!=1 && p%5!=4) || (p<=89 && std::find(std::begin(base),std::end(base),p)!=std::end(base)))return;
    int d=period(p,f);
    c.d=d;
    int index=(p-1)/d;
    const Pair phi{(p+1)/2,(p+1)/2};
    Pair shift=power(phi,4LL*d,p);
    c.common=shift==one;
    Pair target[]={one,bar(shift,p),shift};
    Pair signs[512];
    Pair initial=power(eps,2LL*d,p);
    if(12%index==0){
        // Sign changes have exponent 12d. All are invisible in this case.
        if(6%index!=0) {
            Pair g=one;
            for(Pair v:gens)g=mul(g,v,p);
            initial=mul(initial,power(ratio(g,p),6LL*d,p),p);
        }
        for(int u=0;u<(c.common?1:3);u++)if(initial==target[u]){
            for(int j=0;j<512;j++)c.ids[c.n++]=3*j+u;
            return;
        }
        return;
    }
    Pair step[9];
    for(int i=0;i<10;i++){
        Pair v=power(ratio(gens[i],p),6LL*d,p);
        initial=mul(initial,v,p);
        if(i<9)step[i]=bar(mul(v,v,p),p);
    }
    signs[0]=initial;
    for(int i=0;i<9;i++){
        const int len=1<<i;
        if(step[i]==one)std::copy_n(signs,len,signs+len);
        else for(int j=0;j<len;j++)signs[j+len]=mul(signs[j],step[i],p);
    }
    for(int j=0;j<512;j++){
        if(signs[j]==one)c.ids[c.n++]=3*j;
        else if(!c.common){
            if(signs[j]==target[1])c.ids[c.n++]=3*j+1;
            else if(signs[j]==target[2])c.ids[c.n++]=3*j+2;
        }
    }
}
}

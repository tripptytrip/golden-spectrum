// Find one actual prime for each predicted word, without inspecting the
// 512 bits of any withheld column. A restricted prime search is enough.
// This routine does NOT certify that a witness is the first occurrence.
#ifdef NDEBUG
#error Checks required
#endif
#include <array>
#include <cassert>
#include <iostream>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;
using U=uint64_t;
using I=int64_t;
U p;
struct Pair{U x,y;bool operator==(const Pair&)const=default;};
constexpr Pair one{1,0};
Pair mul(Pair v,Pair w){
    return {(v.x*w.x%p+5*(v.y*w.y%p))%p,(v.x*w.y%p+v.y*w.x%p)%p};
}
Pair power(Pair a,U k){
    Pair b=one;
    while(k){
        if(k&1)b=mul(b,a);
        a=mul(a,a); k>>=1;
    }
    return b;
}
U inv(U x){
    I a=p,b=x,r=0,s=1;
    while(b){
        I t=a/b; a-=t*b; swap(a,b); r-=t*s; swap(r,s);
    }
    assert(a==1);
    return (r+I(p))%I(p);
}
Pair ratio(Pair g){
    auto a=mul(g,g);
    U f=inv((g.x*g.x+p-5*g.y*g.y%p)%p);
    return {a.x*f%p,a.y*f%p};
}
constexpr Pair G[2][10]={
    {{3,2},{1,2},{7,2},{6,1},{11,4},{8,1},{9,2},{3,4},{1,4},{13,4}},
    {{11,2},{4,5},{16,5},{12,1},{13,2},{14,3},{1,6},{19,6}}
};
int main(int argc,char**argv){
    assert(argc==2);
    U L=stoull(argv[1]);
    assert(1000<=L && L<=4250000000ULL);
    // Sieve p=18k+1 and prepare small factors of h=k or k/2.
    U M=L/18;
    vector<bool> bad(M+1);
    vector<uint16_t> small(M/2+1);
    vector<bool> comp(65536);
    for(U q=2;q*q<=L;q++)if(!comp[q]){
        for(U j=q*q;j<65536;j+=q)comp[j]=true;
        if(q>2)for(U j=q*q;j<=M;j+=2*q)if(!small[j/2])small[j/2]=q;
        if(q<5)continue;
        U b=1;while(b*q%18!=1)b++;
        for(U j=(b*q-1)/18;j<=M;j+=q)if(18*j+1>q)bad[j]=true;
    }
    int left[2]={59049,6561};
    vector<U> answers[2]={vector<U>(left[0]),vector<U>(left[1])};
    U next=250000000;
    // Candidates satisfy h=ord(phi^12) and have a nontrivial member shift.
    for(U k=11;k<=M && (left[0]||left[1]);k++){
        p=18*k+1;
        if(p>next){cerr<<next<<" remaining "<<left[0]<<" "<<left[1]<<endl;next+=250000000;}
        if(p>L||bad[k]||(p%5!=1 && p%5!=4))continue;
        U h=k%2?k:k/2;
        const Pair phi{(p+1)/2,(p+1)/2};
        Pair C=power(phi,4*h);
        if(C==one || mul(mul(C,C),C)!=one)continue;
        bool good=true;
        for(U v=h;v>1;){
            U q=v%2==0?2:(small[v/2]?small[v/2]:v);
            if(power(phi,12*(h/q))==one){good=false;break;}
            do{ v/=q; }while(v%q==0);
        }
        if(!good)continue;
        for(int j=0;j<2;j++)if(left[j]){
            int r=j?8:10;
            auto A=power(phi,6*h);
            int code=0;
            for(int i=0;i<r;i++){
                Pair t=power(ratio(G[j][i]),6*h);
                A=mul(A,t);
                Pair z=mul(t,t);
                assert(z==one || z==C || z==mul(C,C));
                code=3*code+(z==one?0:z==C?1:2);
            }
            if(mul(mul(A,A),A)==one && !answers[j][code]){
                answers[j][code]=p;
                if(!--left[j])cerr<<r<<" complete at "<<p<<endl;
            }
        }
    }
    for(int j=0;j<2;j++)for(U code=0;code<answers[j].size();code++)
        if(answers[j][code])cout<<(j?8:10)<<' '<<code<<' '<<answers[j][code]<<'\n';
    return (left[0]||left[1])?1:0;
}

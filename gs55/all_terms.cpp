// Independent verifier from actual recurrence terms. Inputs are the first
// two terms at every source and a prime per ternary word. No GS35 code.
#ifdef NDEBUG
#error Enable checks
#endif
#include <cassert>
#include <array>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <cstdint>
#include <set>
#include <algorithm>
using namespace std;
using U=uint64_t;
struct Term {
    vector<U> v;
    void read(ifstream& f){
        string s;f>>s;assert(!s.empty());
        unsigned len=(s.size()-1)%9+1;
        for(unsigned i=0;i<s.size();len=9){
            v.push_back(stoul(s.substr(i,len)));i+=len;
        }
    }
    U mod(U p)const{
        U a=0;for(U b:v)a=(a*1000000000+b)%p;return a;
    }
};
// Does (a+b sqrt(5))^h have equal conjugates? Both coefficients stay
// below p <= 1.2e9. Intermediate values are below 6 p^2 < 2^63.
inline bool scalar(U a,U b,U h,U p){
    U x=1,y=0;
    while(h){
        if(h&1){
            U t=(x*a+5*y*b)%p;
            y=(x*b+y*a)%p;x=t;
        }
        h>>=1;
        if(!h)break;
        U t=(a*a+5*b*b)%p;
        b=(2*a*b)%p;a=t;
    }
    return !y;
}

int main(int argc,char**argv){
    assert(argc==3);
    const int r=stoi(argv[1]);
    assert(r==10||r==8);
    ifstream starts(argv[2]);
    int n;
    starts>>n;assert(n==(3<<(r-1)));
    vector<Term> terms(n*2);
    for(auto& t:terms)t.read(starts);
    vector<U> primes;
    for(U a=2;a<=35000;a++){
        bool prime=true;
        for(U q:primes){if(q*q>a)break;if(a%q==0){prime=false;break;}}
        if(prime)primes.push_back(a);
    }
    U p,largest=0;
    set<U> witnesses;
    int d,code,count=0,total=1;
    for(int i=0;i<r;i++)total*=3;
    while(cin>>d>>code>>p){
        if(d!=r)continue;
        assert(code==count && code<total && p>=11 && p<=1200000000ULL);
        assert(witnesses.insert(p).second);
        largest=max(largest,p);
        for(U q:primes){
            if(q*q>p)break;
            assert(p%q!=0);
        }
        assert(p%5==1||p%5==4);
        // Projective order of the recurrence (9+4 sqrt(5) is one root).
        U h=p-1,v=h;
        assert(scalar(9,4,h,p));
        for(U q:primes){
            if(q*q>v)break;
            if(v%q)continue;
            do{v/=q;}while(v%q==0);
            while(h%q==0 && scalar(9,4,h/q,p))h/=q;
        }
        if(v>1 && scalar(9,4,h/v,p))h/=v;
        array<int,10> w{};
        for(int i=r;i--;){w[i]=code%3;code/=3;}
        for(int j=0;j<n/3;j++){
            int a=3*r;
            for(int i=0;i<r;i++)a+=(j>>i&1)?-w[i]:w[i];
            for(int u=0;u<3;u++){
                int idx=2*(3*j+u);
                U first=terms[idx].mod(p),second=terms[idx+1].mod(p);
                U x=(second+9*p-9*first)%p,y=4*(p-first)%p;
                bool hit=scalar(x,y,h,p);
                assert(hit==(a%3==u));
            }
        }
        count++;
    }
    assert(count==total);
    cout<<r<<" factors. All "<<count<<" words verified on "<<n<<" rows. "
        <<1LL*count*n<<" entries. Largest witness "<<largest<<".\n";
}

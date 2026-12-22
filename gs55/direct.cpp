// Projective recurrence check, extended from GS54. No factor data,
// coordinate formula or membership code from the forward scanner.
#ifdef NDEBUG
#error Checks required
#endif
#include <cassert>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <set>
using namespace std;
struct Term {
    vector<int> digits;
    void read(ifstream& f){
        string s; f>>s; assert(s.size()>0);
        int n=(s.size()-1)%9+1;
        for(size_t j=0;j<s.size();n=9){
            digits.push_back(stoi(s.substr(j,n))); j+=n;
        }
    }
    int reduce(int p)const{
        long long r=0; for(int t:digits)r=(r*1000000000LL+t)%p;
        return int(r);
    }
};
int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    assert(argc==2);
    ifstream src(argv[1]);
    int size;src>>size; assert(size==1536||size==384);
    vector<Term> terms(size*2);
    for(auto& v:terms)v.read(src);
    int p,last=1,tot[3]={};
    string bits;
    vector<int> seen;
    set<string> done;
    while(cin>>p>>bits){
        assert(p>last && p<=22000000 && int(bits.size())==size);
        last=p;
        if(p>21000000 && !done.insert(bits).second)continue;
        tot[p<=91099 ? 0 : (p<=5000000 ? 1 : 2)]++;
        if(int(seen.size())<p)seen.resize(p);
        auto mul=[&](int x,int y){return int(1LL*x*y%p);};
        auto inv=[&](int x){
            int a=1,b=x;
            for(int k=p-2;k>0;k/=2){
                if(k%2)a=mul(a,b);
                b=mul(b,b);
            }
            assert(mul(a,x)==1);
            return a;
        };
        int r=0,s=1,j=1;
        constexpr int B=1024;
        int R[B],S[B],P[B+1];
        while(s){
            int n=0; P[0]=1;
            while(s && n<B){
                R[n]=r; S[n]=s; P[n+1]=mul(P[n],s); n++;
                int z=(r+18*s)%p;
                r=p-s; s=z; j++;
                assert(j<=p+1);
            }
            int v=inv(P[n]);
            while(n){
                --n;
                int slope=mul(mul(P[n],v),R[n]?p-R[n]:0);
                assert(seen[slope]!=p);
                seen[slope]=p;
                v=mul(v,S[n]);
            }
        }
        assert(r!=0);
        for(int i=0;i<size;i++){
            int a=terms[2*i].reduce(p),b=terms[2*i+1].reduce(p);
            bool hit=a==0 || seen[mul(b,inv(a))]==p;
            assert(bits[i]=='0'+int(hit));
        }
    }
    cout<<size<<" sources. Prime columns checked through 91099, further sparse, distinct held out: "
        <<tot[0]<<' '<<tot[1]<<' '<<tot[2]<<". Individual answers: "<<1LL*size*(tot[0]+tot[1]+tot[2])<<".\n";
}

// Independent membership check using u[j+2] = 18 u[j+1] - u[j].
// Input is one prime, followed by 1,536 initial pairs reduced modulo it.
// No sign, member, coordinate formula, or Golden Spectrum scanner is used.
#ifdef NDEBUG
#error Use the checks
#endif
#include <cassert>
#include <iostream>
#include <vector>
#include <algorithm>

int main(){
    using namespace std;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int p;
    vector<int> visited;
    while(cin>>p){
        assert(5<p && p<=21000000);
        if(int(visited.size())<p)visited.resize(p);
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
        // The jth term is r*u[0]+s*u[1]. Walk the whole projective orbit.
        // Invert a batch of nonzero s in one backwards product pass.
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
                assert(visited[slope]!=p);
                visited[slope]=p;
                v=mul(v,S[n]);
            }
        }
        assert(r!=0);
        cout<<p<<' '<<j<<' ';
        for(int k=0;k<1536;k++){
            int a,b;
            cin>>a>>b;
            assert(cin.good() && 0<=a && a<p && 0<=b && b<p);
            cout<<(a==0 || visited[mul(b,inv(a))]==p);
        }
        cout<<'\n';
    }
}

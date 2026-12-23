// Targeted catalogue design for GS68. Fixed primes and phases, tiny tables.
// Check candidate quadratic norms against the six prescribed residue lists.
// None of these data are used by the anonymous decoder.
#include <cassert>
#include <iostream>
#include <vector>
#include <array>
using namespace std;
using LL = long long;
struct Setting { int p,h,root,phase; };
constexpr Setting test[]={
    {811,45,754,680}, {919,17,286,474}, {21871,135,19733,20340},
    {2659879,5473,444498,1883157}, {18445159,12651,1953352,17503145},
    {101419939,23187,82749144,20173791}
};
LL power(LL x,int d,int p){
    LL ans=1;
    for(;d;d>>=1,x=x*x%p)if(d&1)ans=ans*x%p;
    return ans;
}
bool prime(LL n){
    for(LL j=2;j*j<=n;j++)if(n%j==0)return false;
    return n>1;
}
int main(){
    int z[6][729];
    for(int j=0;j<6;j++){
        auto [p,h,r,c]=test[j];
        for(int i=0;i<729;i++)z[j][i]=power(c,i,p);
    }
    vector<LL> chosen;
    for(int x=3; x<=220000; x++)for(int y=1+(x&1); 3*y<=x; y+=2){
        LL q=LL(x)*x-5LL*y*y;
        if(q%3==0 || q%5==0 || q%7==0 || q%11==0 || q%13==0 || q%19==0)continue;
        int i=0,m=1;
        bool ok=true;
        // Each retained extension must pass one of three forward equalities.
        for(int j=0;j<6;j++){
            auto [p,h,r,c]=test[j];
            LL a=(x+LL(y)*r)%p,b=(x+p-LL(y)*r%p)%p;
            if(!a||!b){ok=false;break;}
            LL u=power(a,6*h,p),v=power(b,6*h,p);
            int limit=i+3*m;
            for(;i<limit;i+=m)if(u==v*z[j][i]%p)break;
            if(i==limit){ok=false;break;}
            m*=3;
        }
        if(!ok||!prime(q))continue;
        for(auto n:chosen)if(q==n)ok=false;
        if(!ok)continue;
        chosen.push_back(q);
        cout<<q<<" "<<x<<" "<<y<<" "<<i<<endl;
        if(chosen.size()==18)return 0;
    }
    return 1;
}

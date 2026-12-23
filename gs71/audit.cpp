// Check scalar recurrence terms on two complete intervals per member.
// Neither ring arithmetic nor a candidate matching rule enters this program.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
int main(){
    string name;
    int p,T,d,n,blocks=0;
    while(cin>>name>>p>>T>>d>>n){
        assert((d==2||d==6)&&p<=250000 && n>0);
        array<int64_t,6> c{},s{};
        for(int i=0;i<d;i++)cin>>c[i];
        array<int,3> counts{};
        for(int r=0;r<n;r++){
            int goal;
            cin>>goal;
            assert(0<=goal&&goal<3*T);
            for(int u=0;u<3;u++){
                for(int i=0;i<d;i++)cin>>s[i];
                assert(cin);
                for(int j=0;j<2*T;j++){
                    if(j>=d){
                        int64_t z=0;
                        for(int i=0;i<d;i++)z+=c[i]*s[d-1-i];
                        for(int i=1;i<d;i++)s[i-1]=s[i];
                        s[d-1]=z%p;
                    }
                    bool hit=(s[j<d?j:d-1]==0);
                    assert(hit==(3*(j%T)+u==goal));
                    if(hit && j<T)counts[u]++;
                }
            }
        }
        cout<<name<<" "<<p<<" "<<T<<" "<<n<<" "<<6LL*n*T;
        for(int k:counts)cout<<" "<<k;
        cout<<"\n";
        blocks++;
    }
    assert(cin.eof()&&blocks==48);
}

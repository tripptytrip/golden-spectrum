// Regenerate the early one-third columns and the reserved primes from GS35.
// This handles only the observation stage. The decoder sees integer counts.
#include "inputs/columns.hpp"
#include <iostream>
using namespace std;
int main(){
    ios::sync_with_stdio(false);
    constexpr int limit=21000000;
    const auto sieve=gs::sieve(limit);
    for (auto range: {pair{2,12421},pair{20000001,limit}}){
        int total=0,hit=0;
        for(int p=range.first;p<=range.second;p++){
            if(p!=2&&(!(p&1)||sieve[p/2]))continue;
            total++;
            gs::Column c;
            gs::column(p,sieve,c);
            if(c.count()!=512)continue;
            assert(c.n==512 && !c.common);
            cout<<p<<' ';
            for(int j=0;j<512;j++){
                assert(c.ids[j]/3==j);
                cout<<c.ids[j]%3;
            }
            cout<<'\n';
            hit++;
        }
        cerr<<range.first<<" to "<<range.second<<" inclusive. Primes "<<total
            <<", one-third responses "<<hit<<".\n";
    }
}

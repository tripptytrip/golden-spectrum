// Candidate four-column relations. Compress the first 24 ternary differences
// to screen pairs. The Python reader checks every match on all 402 tests.
#include <iostream>
#include <algorithm>
#include <string>
#include <vector>
#include <cassert>
#include <cstdint>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using U=uint64_t;
constexpr unsigned WIDTH=24;
int main(){
    string s;
    vector<string> rows;
    while(cin>>s){assert(s.size()>WIDTH && s[0]=='0');rows.push_back(s);}
    unsigned n=rows.size();
    assert(n==4533);
    vector<U> pairs;
    pairs.reserve(U(n)*(n-1));
    for(unsigned i=1;i<n;i++)for(unsigned j=0;j<i;j++){
        for(int t=0;t<=1;t++){
            U code=0, opposite=0;
            for(unsigned k=1;k<=WIDTH;k++){
                int v=((rows[i][k]-'0')+(1-2*t)*(rows[j][k]-'0')+3)%3;
                code=code*3+v;opposite=opposite*3+(v==0?0:3-v);
            }
            U id=i*(i-1)+2*j+t;
            assert(id<(1U<<25));
            pairs.push_back((min(code,opposite)<<25)|id);
        }
    }
    sort(pairs.begin(),pairs.end());
    constexpr U mask=(1U<<25)-1;
    for(size_t i=0;i<pairs.size();i++)
        for(size_t j=i+1;j<pairs.size() && (pairs[j]>>25)==(pairs[i]>>25);j++)
            cout<<(pairs[i]&mask)<<" "<<(pairs[j]&mask)<<"\n";
}

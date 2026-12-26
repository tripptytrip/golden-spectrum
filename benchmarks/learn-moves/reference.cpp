// Slow independent per-button recount of the same random stream for the sampler check.
#include <iostream>
#include <random>
#include <vector>
#include <cstdint>
int main() {
    int n, q, checkpoints;
    std::uint64_t seed;
    if (!(std::cin >> n >> q >> seed >> checkpoints) || n<3 || n>128 || checkpoints<1 || checkpoints>8) return 1;
    int k=2*n;
    std::vector<int> time(checkpoints),wire(k);
    for (int& t : time) if (!(std::cin>>t) || t<1 || t>5000) return 2;
    for (int& a : wire) if (!(std::cin>>a) || a<0 || a>=k) return 3;
    std::mt19937_64 engine(seed);
    std::vector<int> sole(k),mask(k),flip(k);
    std::vector<std::vector<int>> sums(k,std::vector<int>(k));
    int rounds=0,cost=0;
    for (int t : time) {
        while (rounds<t) {
            ++rounds;
            std::uint64_t x=0;
            for (int j=0;j<k;++j) {
                if (j%64==0) x=engine();
                mask[j]=x%2;
                x/=2;
                cost+=mask[j];
                flip[j]=0;
            }
            // Checked test seeds have no rejected draws.
            auto u=engine(),v=engine(),c=engine();
            if (u<128 || v<128) return 4;
            int a=u%n,b=v%(n-1);
            b+=b>=a;
            bool together=int(c%4)<q;
            flip[a]=(c/4)%2;
            flip[a+n]=(c/8)%2;
            flip[b]=together ? flip[a] : 1-flip[a];
            flip[b+n]=together ? flip[a+n] : 1-flip[a+n];
            int hits=0,where=0;
            for (int j=0;j<k;++j) {
                if (flip[j] && mask[wire[j]]) {++hits; where=wire[j];}
            }
            if (hits==1) {
                sole[where]++;
                for (int j=0;j<k;++j) sums[where][j]+=1-2*mask[j];
            }
        }
        std::cout<<t<<" "<<cost;
        for (int x:sole) std::cout<<" "<<x;
        for (int i=0;i<k;++i) for (int j=i+1;j<k;++j)
            std::cout<<" "<<sums[i][j]+sums[j][i];
        std::cout<<'\n';
    }
}

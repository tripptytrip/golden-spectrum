// Walk every sequence, including the negative witnesses, to its starting pair.
#ifdef NDEBUG
#error Enable checks
#endif
#include <iostream>
#include <fstream>
#include <string>
#include <array>
#include <cassert>
using I=long long;
I residue(const std::string& s,I p){
    I a=0;
    for(auto c:s){ assert(c>='0'&&c<='9');a=(10*a+c-'0')%p;}
    return a;
}
int main(int argc,char **argv){
    assert(argc==2);
    std::ifstream input(argv[1]);
    int count;
    input>>count;
    assert(count==48);
    std::array<std::string,48> left,right;
    for(int i=0;i<count;i++){input>>left[i]>>right[i];assert(input);}
    int a,b,c,e,total=0;
    I p;
    std::cout<<"a,b,c,e,prime,period,first_zero_0,first_zero_1,first_zero_6,first_zero_7\n";
    while(std::cin>>a>>b>>c>>e>>p){
        assert(p>5 && p<=1200000000 && (a+e-b-c)%3==0);
        for(I i=2;i*i<=p;i++)assert(p%i);
        std::array<int,4> want{a,3+b,18+c,21+e};
        std::array<int,4> at{};
        int found=0;
        I period=0;
        for(int i=0;i<count;i++){
            const I x=residue(left[i],p),y=residue(right[i],p);
            I u=x,v=y,j=0,hit=-1;
            do{
                if(!u&&hit<0)hit=j;
                I t=(18*v+p-u)%p;
                u=v;v=t;
                j++; assert(j<=p+1);
            }while(u!=x||v!=y);
            if(!i)period=j;
            assert(period==j);
            if(hit>=0){
                assert(found<4&&want[found]==i);
                at[found++]=int(hit);
            }
        }
        assert(found==4);
        std::cout<<a<<','<<b<<','<<c<<','<<e<<','<<p<<','<<period;
        for(int j:at)std::cout<<','<<j;
        std::cout<<std::endl;
        total++;
    }
    assert(total==27);
}

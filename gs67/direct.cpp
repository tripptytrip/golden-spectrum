// Independent recurrence walk. No modular membership formula or period input.
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif

int main(){
    int p;
    while (std::cin>>p) {
        std::string word;
        int length=0;
        for (int group=0;group<128;group++) {
            char label='-';
            for (int u=0;u<3;u++){
                int a,b;
                std::cin>>a>>b;
                assert(std::cin && a>=0 && a<p && b>=0 && b<p && (a||b));
                int x=a,y=b,step=0;
                bool hit=false;
                do {
                    hit |= x==0;
                    int z=int((18LL*y+p-x)%p);
                    x=y;y=z;
                    step++;
                    assert(step<=2LL*p+2);
                } while (!((x==a && y==b) || ((x+a)%p==0 && (y+b)%p==0)));
                if(!length)length=step;
                assert(step==length);
                if(hit){assert(label=='-');label=char('0'+u);}
            }
            word+=label;
        }
        std::cout<<p<<" "<<length<<" "<<word<<"\n";
    }
}

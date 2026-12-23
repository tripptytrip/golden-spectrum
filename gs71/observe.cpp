// Forward integer arithmetic only. Emit each 3*j+u for the reference audit.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using I=int64_t;
using Row=array<int,9>;
struct V { I x,y,z; };
bool prime(int p){
    for(int i=2;i*i<=p;i++) if(p%i==0) return false;
    return p>=2;
}

struct Experiment {
    int d,a,b,disc,p;
    Row t,norm;
    V one() const {return {1,d==1,0};}
    V step(V u) const {
        if(d==1)return {u.x*a%p,u.y*b%p,0};
        if(d==2)return {u.y,(u.x+a*u.y)%p,0};
        return {u.z,(u.x+b*u.z)%p,(u.y+a*u.z)%p};
    }
    V mul(V u,V v) const {
        if(d==1)return {u.x*v.x%p,u.y*v.y%p,0};
        V w=step(u),r=step(w);
        return {(u.x*v.x+w.x*v.y+r.x*v.z)%p,
                (u.y*v.x+w.y*v.y+r.y*v.z)%p,
                (u.z*v.x+w.z*v.y+r.z*v.z)%p};
    }
    V start(const Row& s) const {
        V z=one();
        for(int i=0;i<9;i++){
            I k=t[i];
            V g;
            if(d==1)g=s[i]>0?V{k,1,0}:V{1,k,0};
            else if(s[i]>0)g={k,p-1,0};
            else if(d==2)g={k-a,1,0};
            else g={k*k-a*k-b,k-a,1};
            for(int j=0;j<abs(s[i]);j++) z=mul(z,g);
        }
        V x=step(mul(z,z));
        return mul(mul(x,x),x);
    }
    bool hit(V v) const {
        if(d==1)return v.x==v.y;
        if(d==2)return (2*v.x+a*v.y)%p==0;
        I y=v.y,z=v.z;
        // det[1,v,v^2], expanded. p <= 250000 and a,b <= 1.
        return (y*(y*y+2*a*y*z+(a*a-b)*z*z)-(a*b+1)*z*z*z)%p==0;
    }
    bool shape() const {
        if(d==1)return a%p && b%p;
        if(d==2){
            for(I i=1;i<=p/2;i++) if(i*i%p==disc) return true;
            return false;
        }
        int roots=0;
        for(I i=1;i<p;i++)
            if((((i-a)*i-b)*i-1)%p==0) roots++;
        return roots==1;
    }
    int interval() const {
        V v=one();
        for(int i=1;i<=p+1;i++){
            for(int j=0;j<6;j++) v=step(v);
            if(d==2?v.y==0:hit(v))return i;
        }
        assert(false);
        return 0;
    }
    int position(const Row &s,int T) const {
        V v=start(s);
        int first=-1;
        for(int k=0;k<3*T;k++){
            if(hit(v)){
                if(first>=0)return -2;
                first=k;
            }
            v=step(step(v));
        }
        return first;
    }
    void scan(const string& name,const vector<Row>& rows,bool repeat){
        int found=0,seen=0,good=0,sizeOK=0,right=0,longT=0;
        for(p=repeat?150001:60001;p<=250000 && found<6;p+=2){
            if(!prime(p))continue;
            seen++;
            bool unit=disc%p!=0;
            for(int q:norm)if(q%p==0)unit=false;
            if(!unit)continue;
            good++;
            if(repeat && (p+(d==3?1:-1))%18)continue;
            sizeOK++;
            if(!shape())continue;
            right++;
            int T=interval();
            if(T<8000)continue;
            longT++;
            vector<int> readings;
            for(auto &row:rows){
                int k=position(row,T);
                if(k<0)break;
                readings.push_back(k);
            }
            if(readings.size()<256)continue;
            // Extra positions never select the sample.
            assert(readings.size()==rows.size());
            int used=0;
            for(int i=0;i<256;i++)used|=1<<(readings[i]%3);
            if(repeat && used!=7)continue;
            cout<<name<<" "<<p<<" "<<T;
            for(int k:readings)cout<<" "<<k;
            cout<<endl;
            found++;
        }
        cerr<<name<<" "<<seen<<" "<<good<<" "<<sizeOK<<" "<<right<<" "<<longT<<" "<<found<<endl;
    }
};

int main(int argc,char** argv){
    bool repeat=argc==2 && string(argv[1])=="--repeat";
    assert(argc==1||repeat);
    int n,names;
    cin>>n>>names;
    assert(n==321 && names==7);
    vector<Row> rows(n);
    for(auto &s:rows)for(int &x:s)cin>>x;
    for(int i=0;i<names;i++){
        Experiment m;
        string name;
        cin>>name>>m.d>>m.a>>m.b>>m.disc;
        for(auto &x:m.t)cin>>x;
        for(auto &x:m.norm)cin>>x;
        assert(cin);
        m.scan(name,rows,repeat);
    }
}

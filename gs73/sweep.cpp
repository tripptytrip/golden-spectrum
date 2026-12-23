// Direct census of all monic feedback rules and all scalar outputs at an invertible zero.
// beta^d = f[0] + ... + f[d-1] beta^(d-1).  Columns run in increasing powers.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <fstream>
#include <map>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
constexpr int M=6;
using Vec=array<int,M>;
using Key=array<int,6>;
int p,d;

int dot(const Vec &a,const Vec &b){
    int z=0;
    for(int i=0;i<d;i++)z+=a[i]*b[i];
    return z%p;
}
Vec step(Vec x,const Vec &f){
    int c=x[d-1];
    for(int i=d-1;i>=0;i--)x[i]=((i?x[i-1]:0)+c*f[i])%p;
    return x;
}
Vec mul(Vec a,const Vec &b,const Vec &f){
    Vec z{};
    for(int i=0;i<d;i++){
        for(int j=0;j<d;j++)z[j]+=b[i]*a[j];
        a=step(a,f);
    }
    for(int &t:z)t%=p;
    return z;
}
template<class Row> int dimension(vector<Row> rows, int n){
    int r=0;
    for(int i=0;i<n && r<(int)rows.size();i++){
        int k=r;
        while(k<(int)rows.size() && !rows[k][i])k++;
        if(k==(int)rows.size())continue;
        swap(rows[k],rows[r]);
        for(int j=r+1;j<(int)rows.size();j++){
            int a=rows[j][i];
            if(!a)continue;
            for(int l=i;l<n;l++)rows[j][l]=(rows[j][l]*rows[r][i]-a*rows[r][l]+p*p)%p;
        }
        r++;
    }
    return r;
}
bool unit(Vec x,const Vec& f){
    vector<Vec> powers;
    for(int i=0;i<d;i++){
        powers.push_back(x);
        x=step(x,f);
    }
    return dimension(powers,d)==d;
}
int hankel(const Vec& u,const Vec& f){
    array<int,2*M> terms{};
    for(int i=0;i<d;i++)terms[i]=u[i];
    for(int i=d;i<2*d-1;i++){
        for(int j=0;j<d;j++)terms[i]+=f[j]*terms[i-d+j];
        terms[i]%=p;
    }
    vector<Vec> h(d);
    for(int i=0;i<d;i++)for(int j=0;j<d;j++)h[i][j]=terms[i+j];
    return dimension(h,d);
}

map<Key,array<long long,5>> counts;
ofstream tables,answers;
void scan(){
    vector<Vec> pol,projective;
    int total=1;
    for(int i=0;i<d;i++)total*=p;
    for(int k=1;k<total;k++){
        int j=k;
        Vec x{};
        for(int i=0;i<d;i++){x[i]=j%p;j/=p;}
        if(x[0])pol.push_back(x);
        if(*find_if(x.begin(),x.end(),[](int a){return a!=0;})==1)projective.push_back(x);
    }
    for(auto &f:pol){
        vector<Vec> units;
        for(auto &x:projective)if(unit(x,f))units.push_back(x);
        for(auto &u:projective)if(!u[0]){
            vector<Vec> hits;
            for(auto &x:units)if(!dot(x,u))hits.push_back(x);
            assert(!hits.empty() && hits[0][0]==1);
            int n=hits.size(), r=hankel(u,f);
            vector<vector<int>> a(n,vector<int>(n));
            long long missed=0;
            for(int i=0;i<n;i++)for(int k=0;k<n;k++){
                a[i][k]=dot(mul(hits[i],hits[k],f),u);
                if(a[i][k])missed++;
            }
            for(int i=0;i<n;i++){
                if(i)tables << " ";
                for(int v:a[i])tables << (v ? '1':'0');
            }
            tables << "\n";
            answers << p << " " << d << " " << r << " " << n << "\n";
            int h=dimension(hits,d),rank=dimension(a,n);
            assert(rank==r-2);
            auto &row=counts[{p,d,r,h,rank,(int)(missed==0)}];
            row[0]++;row[1]+=n;row[2]+=n*n;row[3]+=missed;
            if(r==3 && d==3 && missed!=(n-1)*(n-1))row[4]++;
            if(p>=3 || r>=3){
                assert(h==d-1 && rank==r-2);
                assert((missed==0)==(r==2));
                assert(!row[4]);
            }
        }
    }
}

int main(int argc,char** argv){
    assert(argc==3);
    tables.open(argv[1]);
    answers.open(argv[2]);
    assert(tables && answers);
    for(auto [prime,bound]:{pair{2,6},pair{3,4},pair{5,4},pair{7,3}}){
        p=prime;
        for(d=2;d<=bound;d++)scan();
    }
    cout<<"p degree rank hit_span defect_rank closes tables hit_rows cells nonzero cubic_errors\n";
    for(auto &[k,v]:counts){
        for(int a:k)cout<<a<<" ";
        for(int i=0;i<5;i++)cout<<v[i]<<(i==4?'\n':' ');
    }
}

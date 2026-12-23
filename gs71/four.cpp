// Test all signed four-group sums up to global negation.
// For i>j>k>l, index (k,l) pairs already seen and ask about each (i,j).
// Each mode opens only its own view of the observations.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif

struct Pair { int next; int16_t k,l; };   // sign of (l+1) gives its coefficient
struct Bins { int id[3]; int len; };
int mod(int x,int m){ x%=m; return x<0?x+m:x; }
struct Screen {
    int n,m,skip,tol,width=1,height=1;
    bool marks;
    vector<vector<int>> row;
    vector<int> L,head;
    vector<Pair> pairs;
    vector<uint64_t> pass;
    vector<vector<int>> weight;
    string links;
    ofstream out;
    Screen(string mode,string file,string target):out(target) {
        assert(out && (mode=="marks"||mode=="times"||mode=="ordered"));
        marks=mode=="marks";
        tol=mode=="times"?4:0;
        ifstream data(file);
        string s;
        while(getline(data,s)){
            istringstream in(s);
            int t,v; in>>t;assert(t>0);
            L.push_back(marks?3:3*t);
            auto& r=row.emplace_back();
            while(in>>v){
                assert(v>=0&&v<(marks?3:(tol?t:3*t)));
                r.push_back(marks?v:(tol?6*v+5:2*v+3));
            }
            assert(r.size()==row.front().size());
        }
        n=row.at(0).size();m=row.size();assert(n==4533||n==256);
        pass.assign(m,0);
        if(n==256)weight.assign(m,vector<int>(n*n,0));
        links=target+".edges";
        if(marks){
            skip=n==256?7:16;
            assert(m>skip);
            for(int a:row[0])assert(a==0);
            for(int r=1;r<skip;r++)width*=3;
        } else {
            skip=min(2,m);
            width=min(5100,L[0]/(tol+1));height=m==1?1:min(5100,L[1]/(tol+1));
            assert(width>=1 && height>=1);
        }
        head.assign(width*height,-1);pairs.reserve(n*(n-1));
    }
    // A time gives 6j+5, within two units of 6j+2u+3.
    // The half-sum of a signed pair is an integer modulo 3T.
    int half(int r,int i,int j,int s) const{
        return mod((row[r][i]+s*row[r][j])/2,L[r]);
    }
    int ternary(int i,int j,int s,int a) const{
        int x=0;
        for(int r=1;r<skip;r++)x=3*x+mod(a*(row[r][i]+s*row[r][j]),3);
        return x;
    }
    static int bin(int x,int b,int period){
        return int(int64_t(x)*b/period);
    }
    Bins neighbours(int x,int b,int period) const{
        Bins h{{bin(x,b,period)},1};
        if(tol)for(int a:{-tol,tol}){
            int z=bin(mod(x+a,period),b,period);
            if(z!=h.id[0]&&(h.len==1||z!=h.id[1]))h.id[h.len++]=z;
        }
        return h;
    }
    void put(int k,int l,int sign){
        int code=marks?ternary(k,l,sign,1):
            bin(half(0,k,l,sign),width,L[0])*height+(m==1?0:bin(half(1,k,l,sign),height,L[1]));
        pairs.push_back({head[code],int16_t(k),int16_t(sign*(l+1))});
        head[code]=int(pairs.size())-1;
    }
    void check(int id,int i,int j,int s,int a){
        for(;id!=-1;id=pairs[id].next){
            auto h=pairs[id];
            int k=h.k,l=abs(h.l)-1,b=h.l>0?a:-a;
            // Candidate equation i + s*j - a*k - b*l = 0.
            int r=marks?skip:0;
            for(;r<m;r++){
                const auto& x=row[r];
                int v=x[i]+s*x[j]-a*x[k]-b*x[l];
                if(marks){if(v%3)break;}
                else {
                    assert(v%2==0);
                    int z=mod(v/2,L[r]);
                    if(min(z,L[r]-z)>tol)break;
                }
            }
            if(r>=skip){
                pass[r-1]++;
                if(n==256){
                    auto& g=weight[r-1];
                    g[i*n+j]++;g[i*n+k]++;g[i*n+l]++;
                    g[j*n+k]++;g[j*n+l]++;g[k*n+l]++;
                }
            }
            if(r==m)out<<i<<" "<<j<<" "<<k<<" "<<l<<" "<<s<<" "<<-a<<" "<<-b<<"\n";
        }
    }
    void go(){
        for(int j=2;j<n-1;j++){
            for(int l=0;l<j-1;l++)for(int s:{-1,1})put(j-1,l,s);
            for(int i=j+1;i<n;i++)for(int s:{-1,1})for(int a:{-1,1}){
                if(marks)check(head[ternary(i,j,s,a)],i,j,s,a);
                else {
                    auto x=neighbours(mod(a*half(0,i,j,s),L[0]),width,L[0]);
                    auto y=m==1?Bins{{0},1}:neighbours(mod(a*half(1,i,j,s),L[1]),height,L[1]);
                    for(int u=0;u<x.len;u++)for(int v=0;v<y.len;v++)
                        check(head[x.id[u]*height+y.id[v]],i,j,s,a);
                }
            }
        }
        for(int r=m-2;r>=skip-1;r--)pass[r]+=pass[r+1];
        if(n==256){
            ofstream f(links);
            for(int r=m-2;r>=skip-1;r--)
                for(int i=0;i<n*n;i++)weight[r][i]+=weight[r+1][i];
            for(int r=skip-1;r<m;r++){
                vector<int> edge;
                for(int i=0;i<n*n;i++)if(weight[r][i]>=127)edge.push_back(i);
                cout<<r+1<<" "<<pass[r]<<" "<<edge.size()<<"\n";
                if(edge.size()==1152){
                    f<<r+1;
                    for(int i:edge)f<<" "<<i;
                    f<<"\n";
                }
            }
            assert(f);
        }else for(int r=skip-1;r<m;r++)cout<<r+1<<" "<<pass[r]<<"\n";
        assert(out);
    }
};
int main(int argc,char** argv){
    assert(argc==4);
    Screen(argv[1],argv[2],argv[3]).go();
}

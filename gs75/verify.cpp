// Standalone proof reader. Requires no search or matching code.
// The orbit list is generated and its coverage checked by symmetry.py.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Compile without NDEBUG
#endif
using namespace std;
using Masks=array<unsigned,13>;
constexpr unsigned full=8191;
const string blocks[]={"BEHM","DGKM","BDIJ","CDEF","ADHL","CGHI","BCKL",
                       "FHJK","FILM","ACJM","EGJL","ABFG","AEIK"};
unsigned asSet(const string &s){
    unsigned out=0;
    for(char c:s){assert(c>='A' && c<='M');out|=1u<<(c-'A');}
    assert(popcount(out)==int(s.size()));
    return out;
}
unsigned point[13],lineBits[13];
vector<Masks> delta(1);
vector<unsigned> masks[4];
ifstream proof;
long long starts=0,nodes=0,total=0,checked=0;
int maxLight=0;
void readAlternatives(const char *filename){
    ifstream src(filename);string word;
    while(src>>word){
        assert(word.size()==26 && asSet(word.substr(0,13))==full && asSet(word.substr(13))==full);
        Masks d{};
        bool different=false;
        for(int j=0;j<13;++j){
            unsigned alt=0;
            for(int i=0;i<13;++i){
                bool value=(point[word[i]-'A']>>(word[13+j]-'A'))&1;
                if(value)alt|=(1u<<i);
                if(value!=bool((point[i]>>j)&1))d[i]|=(1u<<j);
            }
            assert(popcount(alt)==4);
            different|=find(begin(lineBits),end(lineBits),alt)==end(lineBits);
        }
        assert(different);
        delta.push_back(d);
    }
    assert(src.eof() && delta.size()>1);
}
// Masks in still-free rows are all ones, requiring a rival to agree there
// even on cells which will never actually be selected.
void verifyNode(Masks &now,unsigned remaining,int triple){
    char row;
    assert(remaining && (proof>>row) && row>='A' && row<='M');
    int i=row-'A';
    assert((remaining>>i)&1);
    ++nodes;
    vector<unsigned> exclusions;
    for(unsigned m:masks[i==triple?3:2]){
        ++total;
        bool covered=false;
        for(unsigned s:exclusions)if(!(s&m)){covered=true;break;}
        if(covered)continue;
        now[i]=m;
        unsigned ref;
        assert((proof>>ref) && ref<delta.size());
        if(ref==0)verifyNode(now,remaining^(1u<<i),triple);
        else{
            const Masks &d=delta[ref];
            for(int j=0;j<13;++j)assert(!(d[j]&now[j]));
            exclusions.push_back(d[i]);
            ++checked;
        }
    }
    now[i]=full;
}
// With fixed columns a directed cycle can move the light labels. Test for
// a cycle by deleting vertices of indegree zero, independently of search.cpp.
bool acyclic(unsigned u,const Masks &obs){
    while(u){
        unsigned nonSources=0;
        for(int i=0;i<13;i++)if(u>>i&1)
            for(int j=0;j<13;j++)if(i!=j && !((point[i]^point[j])&obs[i]))nonSources|=1u<<j;
        if((nonSources&u)==u)return false;
        u&=nonSources;
    }
    return true;
}
void starters(const string &s,int z,int pattern,int pos,Masks &obs,unsigned u){
    if(pos<int(s.size())){
        int i=s[pos]-'A';
        if(i==z)starters(s,z,pattern,pos+1,obs,u);
        else for(int j=0;j<13;j++)if((point[i]^point[z])>>j&1){
            obs[i]=1u<<j;
            starters(s,z,pattern,pos+1,obs,u);
        }
        return;
    }
    if(!acyclic(u,obs))return;
    auto start=[&](int t){
        int n=0;
        for(int i=0;i<13;i++)n+=(u>>i&1)?popcount(obs[i]):2+(i==t);
        assert(n==19);++starts;
        verifyNode(obs,full^u,t);
    };
    if(pattern==0)start(-1);
    if(pattern==1){
        for(int j=0;j<13;j++){obs[z]=1u<<j;start(-1);}
        obs[z]=0;
    }
    if(pattern==2)for(int i=0;i<13;i++)if(!(u>>i&1))start(i);
}
int main(int argc,char**argv){
    assert(argc==4);
    for(int j=0;j<13;j++){
        lineBits[j]=asSet(blocks[j]);
        for(int i=0;i<13;i++)if(lineBits[j]>>i&1)point[i]|=1u<<j;
    }
    // Does any set of eight light rows admit successive singleton tests?
    // A first removed row must be alone on the yes or the no side of its test.
    bool peel[8192]={true};
    for(unsigned m=1;m<=full;m++){
        if(popcount(m)<=3)masks[popcount(m)].push_back(m);
        for(unsigned b:lineBits)for(unsigned x:{m&b,m&~b})
            if(popcount(x)==1 && peel[m^x])peel[m]=true;
        if(peel[m])maxLight=max(maxLight,popcount(m));
    }
    assert(maxLight==7);
    readAlternatives(argv[2]);
    proof.open(argv[3]);
    ifstream reps(argv[1]);
    string s;char c;int w,cover6=0,cover7=0;
    while(reps>>s>>c>>w){
        assert(is_sorted(s.begin(),s.end()) && (s.size()==6||s.size()==7));
        unsigned u=asSet(s);
        assert(s.find(c)!=string::npos);
        (s.size()==6?cover6:cover7)+=w;
        for(int pat=0;pat<=2;pat++){
            if((s.size()==6)!=(pat==0))continue;
            Masks obs;obs.fill(full);obs[c-'A']=0;
            long long old=starts;
            starters(s,c-'A',pat,0,obs,u);
            cout<<s<<" "<<c<<" "<<pat<<" "<<starts-old<<"\n";
        }
    }
    assert(reps.eof() && cover6==1716*6 && cover7==1716*7);
    proof>>ws;
    assert(proof.eof() && checked);
    cout<<"largest peelable set "<<maxLight<<"\n";
    cout<<"starts "<<starts<<" nodes "<<nodes<<" masks "<<total
        <<" citations "<<checked<<" distinct rivals "<<delta.size()-1<<"\n";
    cout<<"All 19-answer branches excluded.\n";
}

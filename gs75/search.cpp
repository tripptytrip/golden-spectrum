// GS75. Build an exhaustive branching certificate for all 19-cell samples.
// This program is a witness finder. verify.cpp checks the resulting certificate.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Assertions must be enabled
#endif
constexpr int N=13, all=(1<<N)-1;
using Row=array<int,N>;
constexpr int L[]={4242,5192,778,60,2185,452,3078,1696,6432,4613,2640,99,1297};
Row P{},mark{},idPerm,solution,edges;
bool isLine[8192];
vector<int> weight[14];
#define EACH(i,bits) for(int _##i=(bits),i; _##i && (i=__builtin_ctz(_##i),true); _##i&=_##i-1)
int pop(int x){return __builtin_popcount(x);}
struct Move{ Row columns, rows; };
vector<Move> choices[8192];

// This small list of column permutations is a heuristic. Every use is checked.
void makeMoves(int exposed){
    auto &v=choices[exposed];
    if(!v.empty())return;
    vector<pair<int,int>> pairs;
    for(int j=0;j<N;j++)for(int k=0;k<j;k++)
        if(((L[j]^L[k])&~exposed)==0)pairs.emplace_back(j,k);
    v.push_back({idPerm,P});
    set<Row> done{idPerm};
    for(unsigned i=0;i<v.size() && v.size()<200;i++){
        for(auto [a,b]:pairs){
            Move next=v[i];
            swap(next.columns[a],next.columns[b]);
            if(!done.insert(next.columns).second)continue;
            for(int &r:next.rows)if(((r>>a)^(r>>b))&1)r^=(1<<a)|(1<<b);
            v.push_back(next);
            if(v.size()==200)break;
        }
    }
}
bool changes(const Row &pi){
    for(int m:L){
        int s=0;
        EACH(i,m)s|=1<<pi[i];
        if(!isLine[s])return true;
    }
    return false;
}
bool cycle(int exposed){
    int unused=exposed;
    while(unused){
        int i=__builtin_ctz(unused),path=0;
        while(true){
            path|=1<<i;
            int v=edges[i]&unused&~(1<<i);
            if(!v){
                // Remove only a sink. Other paths can still run into this one.
                unused^=1<<i;
                break;
            }
            i=__builtin_ctz(v);
            if(path>>i&1){
                solution=idPerm;
                int a=i;
                do{
                    int j=__builtin_ctz(edges[a]&unused&~(1<<a));
                    solution[a]=j;a=j;
                }while(a!=i);
                return true;
            }
        }
    }
    return false;
}
void anchored(int U){
    EACH(i,U){
        int v=U;
        EACH(j,mark[i])v&=(P[i]>>j&1)?L[j]:~L[j];
        edges[i]=v;
    }
}
bool matchRows(int rem,int holes,bool changed){
    if(!rem)return changed && changes(solution);
    int best=14,x=0,options=0;
    EACH(i,rem){
        int v=edges[i]&holes,n=pop(v);
        if(!n)return false;
        if(n<best){best=n;x=i;options=v;if(n==1)break;}
    }
    int bit=1<<x;
    EACH(j,options&~bit){
        solution[x]=j;
        if(matchRows(rem^bit,holes^(1<<j),true))return true;
    }
    if(options&bit){
        solution[x]=x;
        if(matchRows(rem^bit,holes^bit,changed))return true;
    }
    return false;
}
Move witness;
// Two further column and row labellings found by filling lines, then
// mapping a frame. Their validity is checked exactly like all other witnesses.
const string extra[]={"ABCFDEKJLGHMICHADFGJKILBME","ABCFDEMJLKHGICIADFGJHKLBME"};
bool findRival(int exposed){
    anchored(exposed);
    if(cycle(exposed)){
        if(changes(solution)){witness={idPerm,solution};return true;}
        solution=idPerm;
        if(matchRows(exposed,exposed,false)){witness={idPerm,solution};return true;}
    }
    makeMoves(exposed);
    solution=idPerm;
    for(auto &m:choices[exposed]){
        if(m.columns==idPerm)continue;
        bool impossible=false;
        EACH(i,exposed){
            int allowed=0;
            EACH(j,exposed)if(!((P[i]^m.rows[j])&mark[i]))allowed|=1<<j;
            if(!allowed){impossible=true;break;}
            edges[i]=allowed;
        }
        if(!impossible && matchRows(exposed,exposed,false)){
            witness={m.columns,solution};return true;
        }
    }
    if(exposed==all)for(auto &s:extra){
        bool ok=true;Row pi{},tau{};
        for(int i=0;i<N;i++){pi[i]=s[i]-'A';tau[i]=s[i+N]-'A';}
        for(int i=0;i<N;i++)EACH(j,mark[i])
            if(((P[i]>>j)^(P[pi[i]]>>tau[j]))&1)ok=false;
        if(ok){witness={tau,pi};return true;}
    }
    return false;
}
map<string,int> ids;
ofstream library,tree;
long long starts=0,branches=0,hits=0,trials=0;
int storeMove(int exposed,int x){
    auto &a=witness.rows;auto &b=witness.columns;
    string key;int difference=0;
    assert(changes(a));
    for(int i=0;i<N;i++){
        key+=char('A'+a[i]);
        for(int j=0;j<N;j++)if(((P[i]>>j)^(P[a[i]]>>b[j]))&1){
            assert((exposed>>i&1) && !(mark[i]>>j&1));
            if(i==x)difference|=1<<j;
        }
    }
    for(int i:b)key+=char('A'+i);
    auto [it,added]=ids.emplace(key,int(ids.size())+1);
    if(added)library<<key<<'\n';
    tree<<it->second<<' ';
    hits++;
    return difference;
}
int choose(int left,int triple){
    int best=-1,x=-1;
    EACH(i,left){
        if(i==triple && pop(left)>1)continue;
        int c=0;
        for(int j=0;j<N;j++)for(int k=0;k<j;k++)
            if(!((L[j]^L[k])&(left^(1<<i))))c++;
        if(c>best){best=c;x=i;}
    }
    return x;
}
// At each node, choose one row. A rival applies to ANY mark set on
// that row disjoint from its difference, so reuse it wherever possible.
void expand(int U,int triple){
    if(U==all){
        cerr<<"Unsettled leaf";for(int x:mark)cerr<<" "<<x;
        cerr<<endl;exit(2);
    }
    int i=choose(all^U,triple);
    tree<<char('A'+i)<<' ';
    branches++;
    int next=U|(1<<i);
    vector<int> differences;
    for(int m:weight[i==triple?3:2]){
        trials++;
        bool covered=false;
        for(int r:differences)if(!(r&m)){covered=true;break;}
        if(covered)continue;
        mark[i]=m;
        if(findRival(next))differences.push_back(storeMove(next,i));
        else{tree<<"0 ";expand(next,triple);}
    }
    mark[i]=0;
}
void roots(int U,int z,int todo,int mode){
    if(!todo){
        anchored(U);
        if(cycle(U))return; // at most seven light rows
        if(mode==0){starts++;expand(U,-1);}
        if(mode==1){
            for(int i=0;i<N;i++){mark[z]=1<<i;starts++;expand(U,-1);}
            mark[z]=0;
        }
        if(mode==2) {EACH(i,all^U){starts++;expand(U,i);}}
        return;
    }
    int i=__builtin_ctz(todo);
    EACH(j,P[i]^P[z]){
        mark[i]=1<<j;
        roots(U,z,todo^(1<<i),mode);
    }
    mark[i]=0;
}
int main(int argc,char**argv){
    assert(argc==4);
    for(int j=0;j<N;j++){
        isLine[L[j]]=true;
        EACH(i,L[j])P[i]|=1<<j;
    }
    iota(idPerm.begin(),idPerm.end(),0);
    for(int m=1;m<=all;m++)weight[pop(m)].push_back(m);
    ifstream orbits(argv[1]);
    library.open(argv[2]);tree.open(argv[3]);
    assert(orbits && library && tree);
    string name;char letter;int size;
    while(orbits>>name>>letter>>size){
        int U=0,z=letter-'A';
        for(char i:name)U|=1<<(i-'A');
        for(int mode=0;mode<3;mode++)if((mode==0)==(pop(U)==6)){
            roots(U,z,U^(1<<z),mode);
            tree<<'\n';
        }
    }
    assert(tree && library && ids.size()>0);
    cout<<"starts "<<starts<<" nodes "<<branches<<" masks "<<trials
        <<" citations "<<hits<<" distinct rivals "<<ids.size()<<endl;
}

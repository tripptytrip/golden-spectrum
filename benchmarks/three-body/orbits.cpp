// g++ -std=c++17 -O3 -ffp-contract=off -fopenmp orbits.cpp -o /tmp/orbits
// Prints the reference path and first encounter times on a grid of ticks.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr double T = 6.32591398, radius = .6;
struct Vec {
    double x, y;
    Vec operator+(Vec b) const {return {x+b.x,y+b.y};}
    Vec operator-(Vec b) const {return {x-b.x,y-b.y};}
    Vec operator*(double s) const {return {x*s,y*s};}
    double sq() const {return x*x+y*y;}
    double norm() const {return std::sqrt(sq());}
};
using Triple = std::array<Vec,3>;
struct State { Triple q, v; };

State start() {
    // Simó's rounded data, Chenciner & Montgomery, Fig. 1.
    Vec a{.97000436,-.24308753}, c{-.93240737,-.86473146};
    return {{a,a*(-1),Vec{0,0}}, {c*(-.5),c*(-.5),c}};
}
Triple gravity(const Triple& x) {
    Triple g{};
    for (int i=0;i<2;i++) for (int j=i+1;j<3;j++) {
        Vec d=x[j]-x[i];
        double z=d.sq();
        Vec a=d*(1/(z*std::sqrt(z)));
        g[i]=g[i]+a;
        g[j]=g[j]-a;
    }
    return g;
}
Triple plus(const Triple& a,const Triple& b,double factor) {
    Triple x;
    for (int i=0;i<3;i++) x[i]=a[i]+b[i]*factor;
    return x;
}
void step(State& s,double h) {
    // Classical RK4 on (positions, velocities).
    auto a=gravity(s.q);
    auto v2=plus(s.v,a,h*.5), b=gravity(plus(s.q,s.v,h*.5));
    auto v3=plus(s.v,b,h*.5), c=gravity(plus(s.q,v2,h*.5));
    auto v4=plus(s.v,c,h), d=gravity(plus(s.q,v3,h));
    for(int i=0;i<3;i++) {
        s.q[i]=s.q[i]+(s.v[i]+(v2[i]+v3[i])*2+v4[i])*(h/6);
        s.v[i]=s.v[i]+(a[i]+(b[i]+c[i])*2+d[i])*(h/6);
    }
}
double closest(const State& s) {
    auto& q=s.q;
    return std::min({(q[0]-q[1]).sq(),(q[0]-q[2]).sq(),(q[1]-q[2]).sq()});
}
double energy(const State& s) {
    double e=0;
    for(int i=0;i<3;i++) {
        e+=.5*s.v[i].sq();
        for(int j=0;j<i;j++) e-=1/(s.q[i]-s.q[j]).norm();
    }
    return e;
}
double angular(const State& s) {
    double l=0;
    for(int i=0;i<3;i++) l+=s.q[i].x*s.v[i].y-s.q[i].y*s.v[i].x;
    return l;
}
State vary(State s,int id) {
    Vec e=s.q[1]-s.q[0];
    e=e*(1/e.norm());
    Vec f{-e.y,e.x};
    double z[4];
    for(int j=3;j>=0;j--) {z[j]=.02*(2*(id%4)-3); id/=4;}
    Vec u=(e*z[0]+f*z[1])*(1/std::sqrt(2.));
    Vec w=(e*z[2]+f*z[3])*(1/std::sqrt(6.));
    s.v[0]=s.v[0]-u-w;
    s.v[1]=s.v[1]+u-w;
    s.v[2]=s.v[2]+w*2;
    return s;
}
void print(const State& s) {
    for (Vec x:s.q) std::cout<<" "<<x.x<<" "<<x.y;
    for (Vec v:s.v) std::cout<<" "<<v.x<<" "<<v.y;
    std::cout<<"\n";
}
struct Result { int tick=0; double err=0, spin=0, margin=10; };
Result run(State s,int n) {
    const double e0=energy(s), l0=angular(s);
    Result r;
    for(int k=0;k<=2*n;k++) {
        if(k) step(s,T/n);
        double d=closest(s);
        if(!std::isfinite(d)) throw std::runtime_error("nonfinite separation");
        r.margin=std::min(r.margin,std::sqrt(d)-radius);
        if(k%64==0 || d<=radius*radius) {
            r.err=std::max(r.err,std::abs(energy(s)-e0));
            r.spin=std::max(r.spin,std::abs(angular(s)-l0));
        }
        if(d<=radius*radius) {r.tick=k; break;}
    }
    return r;
}

int main(int argc, char** argv) {
    int n=argc>1?std::stoi(argv[1]):6144;
    if(n<=0 || n%384) return 1;
    std::cout<<std::setprecision(17);
    std::array<State,48> phase;
    State s=start();
    for(int i=0;i<=n;i++) {
        if(i<n && i%(n/48)==0) phase[i/(n/48)]=s;
        if(i%(n/384)==0) print(s);
        if(i<n) step(s,T/n);
    }
    std::vector<Result> out(48*256);
    #pragma omp parallel for schedule(dynamic,16)
    for(int i=0;i<48*256;i++) out[i]=run(vary(phase[i/256],i%256),n);
    for(auto r:out)
        std::cout<<r.tick<<" "<<r.err<<" "<<r.spin<<" "<<r.margin<<"\n";
}

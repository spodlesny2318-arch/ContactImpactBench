#include <boost/numeric/odeint.hpp>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <algorithm>
using Y=std::array<double,9>;
using namespace boost::numeric::odeint;
constexpr double pi=3.14159265358979323846;
struct P{double m,R,I,p,mu,cn,kt,ct; int law,closure;}; // closure 0 D, 1 K, 2 intentionally wrong K
struct W{double N,Fx,Fy,M,zx,zy,gx,gy,D;};
// positive magnitudes, analytical Hertz disk (alpha=.5); epsilon=1/q
std::array<double,2> hertz(double q){
 if(q<.05){double x=q*q;return {1-x*(.1+x*(3./280+x*(1./336+x*(5./4224+x*21./36608)))),q*(.2+x*(1./70+x*(1./280+x*(5./3696+x*(35./54912+x*63./183040)))))};}
 long double e=1.L/q, Q,T;
 if(q>=1){Q=3*pi/32*e*(4-e*e);T=(3*pow(e,4)-8*e*e+8)/8;}
 else {auto a=asin(1.L/e), b=sqrt(e*e-1);Q=3/(16*e)*(e*e*(4-e*e)*a+(e*e+2)*b);T=((3*pow(e,4)-8*e*e+8)*a+(6-3*e*e)*b)/(4*pi);}
 return {(double)Q,(double)(T*3*pi/16)};
}
W loads(P const&p,Y const&y){double d=std::max(0.,y[0]),sx=y[1]-p.R*y[5],sy=y[2]+p.R*y[4],a=sqrt(2*p.R*d),s=hypot(sx,sy),w=y[6];W r{};
 r.N=std::max(0.,pi*p.p*d*(2*p.R-(p.law?d:0.))-p.cn*d*y[3]);
 if(!p.closure){if(r.N>0 && p.mu>0){if(s==0){if(a*abs(w)==0)throw std::runtime_error("rest");r.M=-copysign(p.mu*r.N*a*3*pi/16,w);}else{auto h=hertz(a*abs(w)/s);r.Fx=-p.mu*r.N*h[0]*sx/s;r.Fy=-p.mu*r.N*h[0]*sy/s;r.M=-copysign(p.mu*r.N*a*h[1],w);}}r.gx=sx;r.gy=sy;r.D=-r.Fx*sx-r.Fy*sy-r.M*w;}
 else{double chi=2*a/3,u=chi*w,den=sqrt(s*s+u*u+1e-6),cap=p.mu*r.N*sqrt(s*s+1e-6)/den;r.Fx=-p.kt*y[7]-p.ct*sx;r.Fy=-p.kt*y[8]-p.ct*sy;double fn=hypot(r.Fx,r.Fy);if(fn>cap){r.Fx*=cap/fn;r.Fy*=cap/fn;}r.M=(p.closure==2?0.5:1.0)*(-chi*p.mu*r.N*u/den);r.zx=-(r.Fx+p.kt*y[7])/p.ct;r.zy=-(r.Fy+p.kt*y[8])/p.ct;r.gx=sx-r.zx;r.gy=sy-r.zy;}
 return r;}
int main(int argc,char**argv){if(argc!=19){std::cerr<<argc<<" args\n";return 2;}try{P p{atof(argv[2]),atof(argv[3]),atof(argv[4]),atof(argv[5]),atof(argv[6]),atof(argv[7]),atof(argv[8]),atof(argv[9]),atoi(argv[10]),atoi(argv[11])};Y y{0,atof(argv[12]),atof(argv[13]),atof(argv[14]),atof(argv[15]),atof(argv[16]),atof(argv[17]),0,0};double H=atof(argv[18]);
 auto rhs=[&](Y const&x,Y &dx,double){auto r=loads(p,x);dx={-x[3],r.Fx/p.m,r.Fy/p.m,r.N/p.m,p.R*r.Fy/p.I,-p.R*r.Fx/p.I,r.M/p.I,0,0};if(p.closure){dx[7]=-x[6]*x[8]+r.zx;dx[8]=x[6]*x[7]+r.zy;}};
 std::ofstream o(argv[1]);o<<std::setprecision(17)<<"t,mode,event,delta,vx,vy,vz,w1,w2,w3,x1,x2,z1,z2,g1,g2,N,Fx,Fy,M,D_event,D_patch\n";
 auto emit=[&](double t,Y x,std::string mode,std::string ev,double budget){W r{};if(mode=="contact")r=loads(p,x);o<<t<<','<<mode<<','<<ev;for(auto z:x)o<<','<<z;o<<','<<r.zx<<','<<r.zy<<','<<r.gx<<','<<r.gy<<','<<r.N<<','<<r.Fx<<','<<r.Fy<<','<<r.M<<','<<budget<<','<<r.D<<'\n';};
 emit(0,y,"contact","",0);auto st=make_dense_output(1e-12,1e-11,runge_kutta_dopri5<Y>());st.initialize(y,0.,1e-6);double next=H;int steps=0;
 while(st.current_time()<.05){st.do_step(rhs);++steps;auto a=st.previous_time(),b=st.current_time();auto xb=st.current_state();bool ev=xb[0]<=0 && xb[3]>0;double end=b;Y xe{};if(ev){double l=a,r=b;while(r-l>1e-13){double c=(l+r)/2;st.calc_state(c,xe);if(xe[0]>0)l=c;else r=c;}end=(l+r)/2;st.calc_state(end,xe);xe[0]=0;}
 while(next<end){Y x;st.calc_state(next,x);if(x[0]<0)throw std::runtime_error("negative contact");emit(next,x,"contact","",0);next+=H;}
 if(ev){emit(end,xe,"contact","pre",0);double budget=p.closure?.5*p.kt*(xe[7]*xe[7]+xe[8]*xe[8]):0;xe[7]=xe[8]=0;emit(end,xe,"free","post",budget);emit(end+H,xe,"free","",0);std::cout<<steps<<'\n';return 0;}}
 throw std::runtime_error("no event");}catch(std::exception const&e){std::cerr<<e.what()<<'\n';return 1;}}

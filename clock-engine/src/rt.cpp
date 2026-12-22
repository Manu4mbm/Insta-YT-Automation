// Clockwork-city ray tracer (Embree 4, CPU): animated instances, enamel/brass materials, guided filter, post DoF, motion blur, bokeh lamps
#include <embree4/rtcore.h>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <cstring>
#include <algorithm>
#include <omp.h>
using namespace std; typedef uint32_t u32; typedef uint8_t u8;
struct V{float x,y,z;V(float a=0,float b=0,float c=0):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));} static inline V norm(V a){return a*(1.f/(len(a)+1e-20f));}
static inline V mix(V a,V b,float t){return a*(1-t)+b*t;} static inline float mixf(float a,float b,float t){return a*(1-t)+b*t;}
static inline float cl(float x,float a=0,float b=1){return x<a?a:(x>b?b:x);} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float lum(V c){return .2126f*c.x+.7152f*c.y+.0722f*c.z;}
static inline u32 hsh(u32 x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
struct Rng{u32 s;Rng(u32 a):s(hsh(a)|1){} float f(){s^=s<<13;s^=s>>17;s^=s<<5;return (s>>8)*(1.f/16777216.f);}};
template<class T> vector<T> rd(const string&p,bool must=true){FILE*f=fopen(p.c_str(),"rb");if(!f){if(must){fprintf(stderr,"no %s\n",p.c_str());exit(1);}return {};}fseek(f,0,SEEK_END);size_t n=ftell(f);fseek(f,0,SEEK_SET);vector<T> v(n/sizeof(T));if(fread(v.data(),1,n,f)!=n)exit(1);fclose(f);return v;}
enum{PINK,WHITE,OCHRE,CREAM,RED,TEAL,COBALT,WOOD,DARKW,LITW,COPPER,IRON,GROUND,ROAD,HOUSE,ROOF,BRASS,GOLD,WATER,LEAF,TRUNK,GLASS,GREENW,ROCK,LAMP,PAPER,TURQ,LAKE,PULSE,STONE,SKIN,CLOTH,HILL,MAPB,NM};
struct Tex{int n;vector<vector<float>> m;
 void build(int N,int base,int oct,float gain,u32 seed){n=N;vector<float> t(N*N,0.f);float amp=1;for(int o=0;o<oct;o++){int f=base<<o;if(f>N/2)break;vector<float> g(f*f);Rng r(seed*977+o*131+7);for(auto&x:g)x=r.f()*2-1;
   #pragma omp parallel for
   for(int y=0;y<N;y++)for(int x=0;x<N;x++){float u=(float)x*f/N,v=(float)y*f/N;int i=u,j=v;u-=i;v-=j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);int i1=(i+1)%f,j1=(j+1)%f;t[y*N+x]+=amp*((g[j*f+i]*(1-u)+g[j*f+i1]*u)*(1-v)+(g[j1*f+i]*(1-u)+g[j1*f+i1]*u)*v);}
   amp*=gain;}
  double s=0,s2=0;for(auto x:t){s+=x;s2+=x*x;}s/=t.size();float sd=sqrt(s2/t.size()-s*s);for(auto&x:t)x=cl(.5f+(x-s)/sd*.18f);
  m.push_back(t);while(N>4){int h=N/2;vector<float> q(h*h);auto&p=m.back();for(int y=0;y<h;y++)for(int x=0;x<h;x++)q[y*h+x]=.25f*(p[2*y*N+2*x]+p[2*y*N+2*x+1]+p[(2*y+1)*N+2*x]+p[(2*y+1)*N+2*x+1]);m.push_back(q);N=h;}}
 inline float at(float u,float v,float px)const{float l=log2f(max(px*n,1e-6f));int L=l<0?0:(l>(int)m.size()-1?(int)m.size()-1:(int)l);int N=n>>L;const float*p=m[L].data();u=(u-floorf(u))*N-.5f;v=(v-floorf(v))*N-.5f;int i=(int)floorf(u),j=(int)floorf(v);float a=u-i,b=v-j;i&=N-1;j&=N-1;int i1=(i+1)&(N-1),j1=(j+1)&(N-1);
  return (p[j*N+i]*(1-a)+p[j*N+i1]*a)*(1-b)+(p[j1*N+i]*(1-a)+p[j1*N+i1]*a)*b;}};
static Tex A,B,C_;
struct Proto{vector<V> p,n;vector<u8> m;vector<float> a;RTCScene sc;};
static vector<Proto> pr; struct Inst{int proto;float tint;int anim;int fl;float M[12];}; static vector<Inst> in; static vector<float> anim; static int nA=0,nF=0;
static RTCDevice dev; static RTCScene world; static vector<RTCGeometry> ig;
static vector<float> lamps,pts; static int nP=0; // lamps: x y z r g b size ton
static const int K=80; struct Fr{float v[K];}; static vector<Fr> F;
static vector<float> LT; static int nL=0; // per frame x nL x 8: pos3 col3 rad pad
struct Env{V kd,kc;float ks;V rd,rc;V au,ah;float fog;V fc;float star,time,lit,pulse,city;V kp;float kr;float dusk,cont,wat;V soft1,soft2;float hz;} E;
struct Hit{float t;u32 prim,inst;float u,v;V ng;};
static inline bool isect(V o,V d,float tn,float tf,Hit&h){RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=-1;r.ray.flags=0;r.ray.time=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;rtcIntersect1(world,&r);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;h.t=r.ray.tfar;h.prim=r.hit.primID;h.inst=r.hit.instID[0];h.u=r.hit.u;h.v=r.hit.v;h.ng=V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z);return true;}
static inline bool occl(V o,V d,float tn,float tf){RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=1;r.flags=0;r.time=0;rtcOccluded1(world,&r);return r.tfar<0;}
static const float* curM(const Inst&q,int f){return q.anim<0?q.M:&anim[((size_t)min(max(f,0),nF-1)*nA+q.anim)*13];}
static inline V xf(const float*M,V p){return V(M[0]*p.x+M[3]*p.y+M[6]*p.z+M[9],M[1]*p.x+M[4]*p.y+M[7]*p.z+M[10],M[2]*p.x+M[5]*p.y+M[8]*p.z+M[11]);}
static inline V xn(const float*M,V n){return V(M[0]*n.x+M[3]*n.y+M[6]*n.z,M[1]*n.x+M[4]*n.y+M[7]*n.z,M[2]*n.x+M[5]*n.y+M[8]*n.z);}
// ---- sky / studio environment
static V sky(V d,bool prim){float mu=d.z;V c=mix(E.ah,E.au,powf(cl(mu),.5f));
 // dusk band
 float az=atan2f(d.y,d.x);float band=expf(-max(mu,0.f)*9);float warm=.55f+.45f*cosf(az-E.hz);c=c+V(1.0f,.36f,.13f)*(E.dusk*band*warm*.55f)+V(.35f,.12f,.28f)*(E.dusk*expf(-max(mu,0.f)*4)*.22f);
 if(mu<0)c=c*mixf(1,.25f,cl(-mu*5));
 if(prim){if(mu>.0f){float k=1.f/(mu+.14f);float u=d.x*k*.09f+E.time*.0012f,v=d.y*k*.09f;float px=.0012f*k;float n=.6f*A.at(u,v*2.1f,px)+.4f*C_.at(u*2.1f+.3f,v*4.f,px*2);float dn=ss(.50f,.80f,n)*ss(.0f,.10f,mu);V cc=mix(E.au*.6f,V(1.0f,.42f,.22f)*(E.dusk*.30f*(.4f+warm)),band*.9f+.08f);c=mix(c,cc,dn*.75f);
   if(E.star>0){float a=atan2f(d.y,d.x)*300,b=mu*380;int i=floorf(a),j=floorf(b);u32 h=hsh(i*7919+j*104729);if((h&1023)<16){float fx=a-i-.5f,fy=b-j-.5f;float q=expf(-(fx*fx+fy*fy)*12);float mg=((h>>10)&255)/255.f;float tw=.7f+.3f*sinf(E.time*3+(h&63));c=c+V(.95f,.95f,1.1f)*(E.star*q*tw*(.08f+1.3f*mg*mg*mg)*ss(.03f,.25f,mu)*(1-dn));}}}}
 else{ // softboxes for metal
  float w1=dot(d,norm(V(.75f,-.45f,.55f))),w2=dot(d,norm(V(-.8f,.25f,.42f))),w3=dot(d,norm(V(-.1f,-.9f,.35f)));
  c=c+E.soft1*(ss(.80f,.93f,w1)*1.0f+.18f*ss(.2f,.9f,w1))+E.soft2*(ss(.84f,.94f,w2)+.15f*ss(.2f,.9f,w2))+E.soft1*(.35f*ss(.90f,.96f,w3));
  float st=ss(.93f,.985f,1-fabsf(d.z-.62f)*1.0f);c=c+E.soft2*(.25f*st);}
 return c;}
struct Surf{V p,n,ng;V alb;V em;V f0;float rough;float spec;int mat;float trans;};
static const V AV[NM]={V(.55f,.19f,.12f),V(.74f,.67f,.58f),V(.61f,.42f,.21f),V(.70f,.60f,.46f),V(.42f,.04f,.03f),V(.01f,.20f,.20f),V(.015f,.05f,.28f),V(.09f,.045f,.022f),V(.02f,.02f,.03f),V(.3f,.2f,.1f),V(.55f,.25f,.13f),V(.1f,.1f,.11f),V(.04f,.045f,.055f),V(.5f,.33f,.13f),V(.35f,.18f,.13f),V(.30f,.17f,.13f),V(.55f,.36f,.14f),V(.75f,.50f,.18f),V(.01f,.04f,.06f),V(.04f,.09f,.03f),V(.1f,.06f,.03f),V(.2f,.2f,.2f),V(.02f,.2f,.1f),V(.22f,.15f,.10f),V(1,.7f,.4f),V(.8f,.5f,.2f),V(.05f,.42f,.42f),V(.01f,.05f,.08f),V(1,.7f,.3f),V(.42f,.32f,.24f),V(.3f,.18f,.1f),V(.6f,.2f,.1f),V(.16f,.11f,.075f),V(.05f,.05f,.06f)};
static V emis(int m,float tint,const Inst&q,int f){return V();}
static float instGlow(const Inst&q,int f){return q.anim<0?E.lit:anim[((size_t)f*nA+q.anim)*13+12];}
static void surf(const Hit&h,V o,V d,float px,int f,Surf&s,bool simple){Inst&q=in[h.inst];Proto&P=pr[q.proto];u32 i=h.prim*3;float w=1-h.u-h.v;const float*M=curM(q,f);
 V lp=P.p[i]*w+P.p[i+1]*h.u+P.p[i+2]*h.v;V ln=P.n[i]*w+P.n[i+1]*h.u+P.n[i+2]*h.v;float at=P.a.empty()?0:P.a[i]*w+P.a[i+1]*h.u+P.a[i+2]*h.v;
 s.p=o+d*h.t;s.mat=P.m[h.prim];s.n=norm(xn(M,ln));s.ng=norm(xn(M,cross(P.p[i+1]-P.p[i],P.p[i+2]-P.p[i])));if(dot(s.ng,s.n)<0)s.ng=s.ng*-1;if(dot(s.ng,d)>0){s.ng=s.ng*-1;s.n=s.n*-1;}if(dot(s.n,d)>.12f)s.n=norm(s.n-d*(dot(s.n,d)));
 s.em=V();s.f0=V();s.rough=.5f;s.spec=0;s.trans=0;s.alb=AV[s.mat];float gl=instGlow(q,f);float sc=len(V(M[0],M[1],M[2]));px/=max(sc,1e-4f);
 bool wall=fabsf(ln.z)<.7f;V tg=wall?norm(V(-ln.y,ln.x,1e-5f)):V(1,0,0);float hh=wall?(lp.x*tg.x+lp.y*tg.y):lp.x,vv=wall?lp.z:lp.y;float bump=0,bf=1;
 auto a=[&](float k,float ox=0){return A.at(hh*k+ox,vv*k+ox*.7f,px*k);};auto b=[&](float k,float ox=0){return B.at(hh*k+ox,vv*k+ox*.7f,px*k);};auto c=[&](float k,float ox=0){return C_.at(hh*k+ox,vv*k+ox*.7f,px*k);};
 switch(s.mat){
 case PINK:{if(simple)break;float n1=c(.11f),n2=b(.6f),st=wall?A.at(hh*.5f,vv*.05f,px*.5f):.5f;s.alb=mix(V(.50f,.150f,.105f),V(.68f,.270f,.200f),ss(.3f,.7f,n1))*(.84f+.32f*n2)*mixf(1,.72f,ss(.58f,.82f,st)*.8f);s.spec=.02f;s.rough=.45f;bump=.10f;bf=1.6f;break;}
 case WHITE:{if(simple)break;float n2=b(.7f),st=wall?A.at(hh*.6f,vv*.06f,px*.6f):.4f;s.alb=mix(V(.70f,.62f,.53f),V(.80f,.74f,.66f),n2)*mixf(1,.75f,ss(.6f,.85f,st)*.7f);s.spec=.03f;s.rough=.35f;break;}
 case OCHRE:{if(simple)break;float n1=c(.09f),n2=b(.5f),st=wall?A.at(hh*.4f,vv*.04f,px*.4f):.5f;s.alb=mix(V(.53f,.335f,.155f),V(.68f,.49f,.265f),ss(.3f,.7f,n1))*(.82f+.36f*n2)*mixf(1,.62f,ss(.56f,.8f,st)*.8f);bump=.12f;bf=1.2f;break;}
 case CREAM:{if(simple)break;float n1=c(.1f),n2=b(.6f);s.alb=mix(V(.66f,.54f,.38f),V(.78f,.69f,.54f),n1)*(.86f+.28f*n2);s.spec=.03f;s.rough=.3f;break;}
 case RED:s.alb=V(.42f,.03f,.02f)*(.8f+.4f*c(.5f));s.spec=.05f;s.rough=.10f;break;
 case TEAL:s.alb=mix(V(.004f,.13f,.135f),V(.01f,.24f,.22f),c(.35f));s.spec=.06f;s.rough=.08f;break;
 case COBALT:s.alb=mix(V(.008f,.03f,.20f),V(.02f,.075f,.38f),c(.35f));s.spec=.06f;s.rough=.08f;break;
 case TURQ:s.alb=mix(V(.02f,.30f,.33f),V(.06f,.50f,.48f),c(.35f));s.spec=.06f;s.rough=.08f;break;
 case WOOD:{float g=A.at(hh*.22f,vv*1.9f,px*1.9f),g2=B.at(hh*.5f,vv*5.f,px*5.f);s.alb=mix(V(.055f,.025f,.012f),V(.16f,.075f,.034f),ss(.3f,.7f,g))*(.7f+.6f*g2);s.spec=.045f;s.rough=.18f;break;}
 case DARKW:s.alb=V(.012f,.010f,.012f);s.spec=.04f;s.rough=.05f;break;
 case GREENW:{s.alb=V(.01f,.10f,.05f);s.spec=.05f;s.rough=.05f;float r=(hsh((u32)(q.tint*1e6f)+(u32)(floorf(lp.x*2)*31+floorf(lp.z*1.5f)*977+5000))&255)/255.f;s.em=mix(V(.10f,.85f,.38f),V(1.f,.62f,.22f),r>.45f?1.f:0.f)*(gl*(.35f+.8f*r));break;}
 case LITW:{float r=simple?.5f:cl(1.6f*A.at(hh*.045f+q.tint*3.1f,lp.z*.05f+q.tint,px*.05f)-.3f);s.alb=V(.08f,.05f,.03f);s.em=mix(V(1.f,.38f,.085f),V(1.f,.56f,.20f),r)*(gl*(.45f+.95f*r));break;}
 case COPPER:case BRASS:case GOLD:case IRON:case ROAD:{V m=s.mat==COPPER?V(.80f,.36f,.19f):s.mat==BRASS?V(.80f,.53f,.20f):s.mat==GOLD?V(1.0f,.69f,.27f):s.mat==IRON?V(.30f,.31f,.34f):V(.80f,.53f,.20f);float n=simple?.5f:c(.8f),n2=simple?.5f:B.at(hh*1.7f,vv*1.7f,px*1.7f);float pat=ss(.52f,.75f,n)*(s.mat==GOLD?.25f:.8f);s.f0=m*mixf(1.f,.45f,pat*.7f)*(.85f+.3f*n2);s.rough=(s.mat==GOLD?.10f:.20f)+.16f*pat;s.alb=m*(.10f+.10f*pat);bump=s.mat==GOLD?0.f:.03f;bf=2.2f;
   if(s.mat==ROAD){float x=E.pulse-at;float g=x>0?expf(-x*.022f)*1.0f+.12f:expf(x*2.5f);s.em=V(1.f,.60f,.22f)*(g*2.1f);}break;}
 case GROUND:{float n1=A.at(lp.x*.012f,lp.y*.012f,px*.012f),n2=b(.12f),n3=B.at(lp.x*.9f,lp.y*.9f,px*.9f);s.alb=mix(V(.020f,.026f,.036f),V(.050f,.046f,.046f),n1)*(.7f+.6f*n3);s.spec=.05f;s.rough=.22f+.2f*n2;
   if(!simple){float hv=A.at(lp.x*.0045f+.2f,lp.y*.0045f+.1f,px*.0045f)*22;float e=.35f;float hx=A.at((lp.x+e)*.0045f+.2f,lp.y*.0045f+.1f,px*.0045f)*22,hy=A.at(lp.x*.0045f+.2f,(lp.y+e)*.0045f+.1f,px*.0045f)*22;float g=sqrtf((hx-hv)*(hx-hv)+(hy-hv)*(hy-hv))/e;float dd=fabsf(hv-roundf(hv))/max(g,1e-4f);float wd=.10f;float k=ss(wd+px*1.2f,wd*.5f,dd)*min(1.f,wd/(px*.7f+1e-6f));s.f0=V(.7f,.45f,.17f)*k*.9f;s.alb=mix(s.alb,V(.10f,.065f,.025f),k);}break;}
 case MAPB:{float n1=A.at(lp.x*.012f,lp.y*.012f,px*.012f),n3=B.at(lp.x*.3f,lp.y*.3f,px*.3f);s.alb=mix(V(.022f,.028f,.040f),V(.055f,.050f,.050f),n1)*(.7f+.6f*n3);s.spec=.05f;s.rough=.25f;break;}
 case STONE:{float n1=c(.13f),n2=b(.8f);s.alb=mix(V(.30f,.17f,.12f),V(.46f,.30f,.21f),n1)*(.75f+.5f*n2);float fu=lp.x*.55f,fv=lp.y*.55f;fu-=floorf(fu);fv-=floorf(fv);float e=min(min(fu,1-fu),min(fv,1-fv))/.55f;s.alb=s.alb*mixf(1,ss(0,.06f,e)*.5f+.5f,ss(.4f,.08f,px));s.spec=.05f;s.rough=.18f;break;}
 case HOUSE:{u32 z=hsh((u32)(q.tint*16777215.f));float r=(z&255)/255.f,r2=((z>>8)&255)/255.f;V k=r<.50f?mix(V(.44f,.155f,.10f),V(.56f,.23f,.155f),r2):r<.70f?mix(V(.48f,.27f,.15f),V(.58f,.37f,.22f),r2):r<.84f?V(.42f,.33f,.26f):r<.93f?V(.07f,.20f,.24f):V(.09f,.12f,.27f);s.alb=k*(.65f+.6f*(simple?.5f:b(.35f)));s.spec=.02f;s.rough=.4f;
   if(wall){float u=hh/1.25f,v=lp.z/1.5f;int iu=floorf(u),iv=floorf(v);float fu=u-iu,fv=v-iv;float wx=.5f-fabsf(fu-.5f),wy=.5f-fabsf(fv-.52f);float aa=max(px/1.25f,.02f);float in_=ss(.30f-aa,.30f+aa,wx+.02f)*ss(.24f-aa,.24f+aa,wy+.02f);if(lp.z<.35f)in_=0;u32 y=hsh(z+iu*131+iv*7177+(fabsf(ln.x)>.5f?9:0)+(ln.x+ln.y>0?77:0));float lr=(y&255)/255.f;float on=lr<.30f?1.f:0.f;float cv=1;if(px>.5f){in_=mixf(in_,.18f,ss(.5f,1.2f,px));on=mixf(on,.30f,ss(.6f,1.6f,px));}V wc=mix(V(1.f,.45f,.13f),V(1.f,.70f,.36f),((y>>8)&255)/255.f);s.alb=mix(s.alb,V(.015f,.012f,.012f),in_);s.em=wc*(in_*on*cv*E.city*(.8f+1.8f*((y>>16)&255)/255.f));
    if(iv==0&&q.fl&4){float g=ss(.22f,.24f,wx)*(fv<.75f);s.em=s.em+V(1.f,.5f,.16f)*(g*E.city*1.2f);}}break;}
 case ROOF:{u32 z=hsh((u32)(q.tint*16777215.f)+5);float r=(z&255)/255.f;V k=r<.42f?V(.33f,.14f,.10f):r<.62f?V(.30f,.21f,.15f):r<.78f?V(.06f,.16f,.19f):r<.88f?V(.05f,.08f,.18f):V(.36f,.30f,.25f);s.alb=k*(.6f+.7f*(simple?.5f:b(.4f)));s.spec=.035f;s.rough=.3f;break;}
 case WATER:case LAKE:s.alb=V(.004f,.012f,.016f);break;
 case LEAF:{u32 z=hsh(h.prim/2+(u32)(q.tint*1e5f));s.alb=mix(V(.022f,.060f,.022f),V(.075f,.12f,.03f),(z&255)/255.f*.7f+.3f*q.tint);s.trans=.4f;break;}
 case TRUNK:break;
 case ROCK:{float n1=c(.06f),n2=b(.35f);s.alb=mix(V(.13f,.085f,.055f),V(.30f,.205f,.135f),n1*.5f+n2*.5f);bump=.6f;bf=.5f;break;}
 case HILL:{float sl=1-ln.z;float n1=C_.at(lp.x*.03f,lp.y*.03f,px*.03f),n2=B.at(lp.x*.22f,lp.y*.22f,px*.22f),n3=B.at(lp.x*1.1f,lp.y*1.1f,px*1.1f);V dry=mix(V(.17f,.105f,.055f),V(.25f,.165f,.090f),n2),gr=mix(V(.045f,.062f,.026f),V(.09f,.10f,.04f),n3),rk=mix(V(.13f,.095f,.075f),V(.27f,.20f,.15f),n2);V k=mix(dry,gr,ss(.36f,.70f,n1*.55f+n2*.45f)*.72f);k=mix(k,rk,ss(.12f,.30f,sl+(n2-.5f)*.2f));s.alb=k*(.65f+.7f*n3);bump=.5f;bf=.4f;break;}
 case LAMP:{s.em=V(1.f,.60f,.24f)*(5.f*max(gl,.0f));break;}
 case PULSE:{s.em=V(1.f,.66f,.30f)*(9.f*gl);break;}
 case PAPER:{u32 z=hsh((u32)(q.tint*16777215.f));float r=(z&255)/255.f;V k=q.fl&8?(r<.2f?V(.75f,.05f,.04f):r<.4f?V(.80f,.42f,.03f):r<.6f?V(.04f,.35f,.40f):r<.8f?V(.65f,.05f,.28f):V(.75f,.65f,.1f)):V(.9f,.45f,.12f);s.alb=k*.8f;s.em=q.fl&8?k*(.22f*gl):V(1.f,.40f,.09f)*(gl*(1.4f+2.2f*expf(-max(0.f,lp.z)*1.6f)));s.trans=.6f;break;}
 case GLASS:s.alb=V(.0f,.0f,.0f);s.spec=.05f;s.rough=.01f;break;
 case CLOTH:{u32 z=hsh((u32)(q.tint*16777215.f)+(h.prim/64)*7);float r=(z&255)/255.f;s.alb=r<.3f?V(.6f,.04f,.03f):r<.5f?V(.7f,.32f,.03f):r<.7f?V(.03f,.15f,.4f):r<.85f?V(.6f,.05f,.25f):V(.7f,.62f,.5f);break;}
 case SKIN:break;
 }
 if(!simple&&bump>0&&px*bf<.4f){float e=max(.03f,px);float k=bump*.05f/e*ss(.5f,.05f,px*bf);float h0=b(bf),h1=B.at((hh+e)*bf,vv*bf,px*bf),h2=B.at(hh*bf,(vv+e)*bf,px*bf);V t1=norm(xn(M,wall?tg:V(1,0,0))),t2=norm(xn(M,wall?V(0,0,1):V(0,1,0)));s.n=norm(s.n-t1*((h1-h0)*k)-t2*((h2-h0)*k));}
}
static inline float gobo(V p){float dx=p.x-E.kp.x,dy=p.y-E.kp.y;float r=sqrtf(dx*dx+dy*dy)/E.kr;return mixf(1.f,E.kp.z,ss(.75f,1.7f,r));}
static inline V ambient(V n){return mix(E.ah,E.au,.5f+.5f*n.z);}
static V approx(const Surf&s,V d){ // cheap radiance of secondary hit
 float g=gobo(s.p);V L=ambient(s.n)*1.6f+E.kc*(max(dot(s.n,E.kd),0.f)*.45f*g)+E.rc*(max(dot(s.n,E.rd),0.f)*.4f);return s.alb*L+s.f0*(ambient(s.n)*2.2f+E.kc*(.10f*g))+s.em;}
static inline V fogc(V c,float t,float z){float f=1-expf(-t*E.fog*expf(-max(z,0.f)*.012f));return mix(c,E.fc,f);}
struct Out{V alb,D,A,S,F,R;V n;float z;V wp;int inst;float fog;int mat;};
static float ripple(float x,float y,float px){float t=E.time;float r=sqrtf(x*x+y*y);float w=A.at(x*.030f+t*.012f,y*.030f+t*.007f,px*.03f)*1.3f+B.at(x*.12f-t*.02f,y*.12f+t*.016f,px*.12f)*.35f+B.at(x*.45f+t*.04f,y*.45f,px*.45f)*.07f;w+=E.wat*.10f*sinf(r*.9f-t*4.5f)*expf(-r*.02f);return w;}
static void shade(V o,V d,float pxa,int f,int si,int spp,float o1,float o2,Rng&r,Out&u){Hit h;u=Out();u.z=1e6;u.inst=-1;u.fog=0;u.n=d*-1;u.wp=o+d*3000;if(!isect(o,d,.05f,20000,h)){u.R=sky(d,true);return;}
 float ca=max(.15f,fabsf(dot(norm(h.ng),d)));Surf s;surf(h,o,d,h.t*pxa/sqrtf(ca),f,s,false);u.z=h.t;u.wp=s.p;u.inst=h.inst;u.n=s.n;u.mat=s.mat;u.fog=1-expf(-h.t*E.fog*expf(-max(s.p.z,0.f)*.012f));float T=1-u.fog;u.R=E.fc*u.fog;
 float g=gobo(s.p);auto R2=[&](int k,float a){float v=a+k*.754877666f;return v-floorf(v);};auto R3=[&](int k,float a){float v=a+k*.569840296f;return v-floorf(v);};
 if(s.mat==WATER||s.mat==LAKE){float px=h.t*pxa/max(.06f,-d.z);float e=.18f;float w0=ripple(s.p.x,s.p.y,px),wx=ripple(s.p.x+e,s.p.y,px),wy=ripple(s.p.x,s.p.y+e,px);float k=.16f/(1+h.t*.002f);V n=norm(V(-(wx-w0)/e*k,-(wy-w0)/e*k,1));V rd=d-n*(2*dot(d,n));if(rd.z<.01f)rd.z=.01f;rd=norm(rd);float fr=.03f+.97f*powf(1-cl(-dot(d,n)),5);fr=cl(fr*1.15f+.05f);Hit q;V rc;if(isect(s.p+V(0,0,.02f),rd,.02f,6000,q)){Surf z;surf(q,s.p,rd,(h.t+q.t)*pxa*2,f,z,false);rc=(z.mat==WATER||z.mat==LAKE)?E.ah:fogc(approx(z,rd),q.t,z.p.z);}else rc=sky(rd,true)+max(0.f,dot(rd,norm(V(-.8f,.25f,.42f)))-.9f)*E.soft2*3;
   V body=V(.004f,.055f,.068f)*(lum(E.au)*3.f+.25f)+V(.003f,.040f,.045f)*g*lum(E.kc)*.6f*(.6f+.9f*w0);u.R=u.R+(body*(1-fr)+rc*fr)*T;u.n=V(0,0,1);return;}
 if(s.mat==GLASS){float c1=-dot(d,s.n);float fr=.04f+.96f*powf(1-cl(c1),5);V rd=norm(d+s.n*(2*c1));Hit q;V rc=isect(s.p+s.n*.002f,rd,.002f,3000,q)?[&]{Surf z;surf(q,s.p,rd,q.t*pxa*3,f,z,true);return approx(z,rd);}():sky(rd,false);float et=1/1.45f,k=1-et*et*(1-c1*c1);V td=norm(d*et+s.n*(et*c1-sqrtf(max(k,0.f))));V tc;V oo=s.p-s.n*.003f;Hit z1;V cur=td;bool got=false;for(int b=0;b<2&&!got;b++){if(!isect(oo,cur,.002f,3000,z1)){tc=sky(cur,false);got=true;break;}Surf z;surf(z1,oo,cur,z1.t*pxa*2,f,z,false);if(z.mat==GLASS){V nn=z.n;float c2=-dot(cur,nn);float e2=1.45f;float k2=1-e2*e2*(1-c2*c2);cur=k2<0?norm(cur+nn*(2*c2)):norm(cur*e2+nn*(e2*c2-sqrtf(k2)));oo=z.p+cur*.004f;tc=V();}else{tc=approx(z,cur)*1.3f;got=true;}}if(!got)tc=sky(cur,false);u.R=u.R+(tc*V(.92f,.96f,1.f)*(1-fr)+rc*fr)*T;return;}
 u.alb=s.alb*T;u.R=u.R+s.em*T;V op=s.p+s.ng*(.004f+h.t*.00003f);
 // key
 {V t=norm(cross(E.kd,V(0,0,1))),b=cross(E.kd,t);float a=6.2832f*R2(si,o1),q=sqrtf(R3(si,o2))*E.ks;V ld=norm(E.kd+t*(cosf(a)*q)+b*(sinf(a)*q));float nl=dot(s.n,ld);if((nl>0&&dot(s.ng,ld)>0)||s.trans>0){if(!occl(op,ld,.002f,900)){float w=s.trans>0?.45f+.55f*max(nl,0.f):nl;u.D=E.kc*(w*g);V hv=norm(ld-d);float nh=max(dot(hv,s.n),0.f);float al=max(s.rough*s.rough,.004f);float dn=nh*nh*(al*al-1)+1;float D=al*al/(3.1416f*dn*dn);float sp=min(D*.25f,14.f);u.R=u.R+E.kc*(s.f0+V(s.spec,s.spec,s.spec))*(sp*max(nl,0.f)*g*T);}}}
 // rim (every other sample)
 if(!(si&1)){float nl=dot(s.n,E.rd);if(nl>0&&dot(s.ng,E.rd)>0&&!occl(op,E.rd,.002f,900)){u.A=u.A+E.rc*(nl*2);V hv=norm(E.rd-d);float nh=max(dot(hv,s.n),0.f);float al=max(s.rough*s.rough,.01f);float dn=nh*nh*(al*al-1)+1;float D=al*al/(3.1416f*dn*dn);u.R=u.R+E.rc*(s.f0+V(s.spec,s.spec,s.spec))*(min(D*.25f,8.f)*nl*2*T);}}
 else if(nL>0){const float*L=&LT[(size_t)f*nL*8];float w[32],tot=0;for(int i=0;i<nL;i++){V v=V(L[i*8],L[i*8+1],L[i*8+2])-s.p;float d2=dot(v,v),rr=L[i*8+6];float at=d2<rr*rr?(1-d2/(rr*rr)):0;float c=dot(s.n,v);w[i]=(c>0&&at>0)?lum(V(L[i*8+3],L[i*8+4],L[i*8+5]))*at*at*c/sqrtf(d2)/(d2+1):0;tot+=w[i];}
  if(tot>1e-5f){float x=r.f()*tot;int k=0;while(k<nL-1&&x>w[k]){x-=w[k];k++;}V lp(L[k*8],L[k*8+1],L[k*8+2]);lp=lp+V(r.f()-.5f,r.f()-.5f,r.f()-.5f)*.5f;V v=lp-s.p;float ds=len(v);v=v*(1/ds);if(!occl(op,v,.004f,ds-.3f)){V c(L[k*8+3],L[k*8+4],L[k*8+5]);u.A=u.A+c*(1/max(lum(c),1e-5f)*tot*2);}}}
 // ambient / one bounce
 {V n=s.n;V t=norm(fabsf(n.z)<.9f?cross(n,V(0,0,1)):cross(n,V(1,0,0))),b=cross(n,t);float a=6.2832f*R2(si,o2+.37f),q=R3(si,o1+.61f);float sq=sqrtf(q);V ld=norm(t*(cosf(a)*sq)+b*(sinf(a)*sq)+n*sqrtf(max(0.f,1-q)));Hit z;if(isect(op,ld,.003f,26,z)){Surf zs;surf(z,op,ld,z.t*.15f,f,zs,true);V c=approx(zs,ld);float m=lum(c);if(m>2.2f)c=c*(2.2f/m);float fd=ss(8.f,26.f,z.t);u.A=u.A+mix(c,ambient(ld),fd);}else u.A=u.A+ambient(ld);}
 // reflection
 float ms=max(s.f0.x,s.spec*3);if(ms>.01f&&(s.f0.x>.05f||!(si&1))){float al=s.rough*s.rough;float a=6.2832f*R2(si,o1+.13f),q=R3(si,o2+.77f);float th=atanf(al*sqrtf(q/(1-q*.98f)));V n=s.n;V t=norm(fabsf(n.z)<.9f?cross(n,V(0,0,1)):cross(n,V(1,0,0))),b=cross(n,t);V hv=norm(n*cosf(th)+t*(sinf(th)*cosf(a))+b*(sinf(th)*sinf(a)));V rd=d-hv*(2*dot(d,hv));if(dot(rd,s.ng)<=0)rd=norm(rd+s.ng*(-1.02f*dot(rd,s.ng)+.01f));float fr=powf(1-cl(dot(hv,d*-1)),5);Hit z;V c;if(isect(op,rd,.004f,2000,z)){Surf zs;surf(z,op,rd,z.t*pxa*4+s.rough*z.t*.2f,f,zs,z.t>30);c=approx(zs,rd);c=fogc(c,z.t,zs.p.z);}else c=sky(rd,false);float m=lum(c);if(m>9)c=c*(9/m);V F=s.f0.x>.05f?s.f0+(V(1,1,1)-s.f0)*fr:V(1,1,1)*((s.spec+(1-s.spec)*fr*.55f)*2);u.S=c;u.F=F*T;}
}
struct Cam{V o,f,r,u;float th;};
static Cam cam(const float*v){Cam c;c.o=V(v[0],v[1],v[2]);c.f=norm(V(v[3],v[4],v[5])-c.o);V up(0,0,1);if(fabsf(c.f.z)>.9995f)up=V(0,1,0);c.r=norm(cross(c.f,up));c.u=cross(c.r,c.f);float a=v[7];V r=c.r*cosf(a)+c.u*sinf(a);c.u=c.u*cosf(a)-c.r*sinf(a);c.r=r;c.th=tanf(v[6]*.5f*3.14159265f/180);return c;}
static bool project(const Cam&c,V p,int W,int H,float&x,float&y,float&z){V d=p-c.o;z=dot(d,c.f);if(z<.05f)return false;x=(dot(d,c.r)/z/c.th*H*.5f)+W*.5f;y=H*.5f-dot(d,c.u)/z/c.th*H*.5f;return true;}
static void setEnv(const Fr&f){const float*v=f.v;auto g=[&](int i){return V(v[i],v[i+1],v[i+2]);};E.kd=norm(g(8));E.kc=g(11);E.ks=v[14];E.rd=norm(g(15));E.rc=g(18);E.au=g(21);E.ah=g(24);E.fog=v[27];E.fc=g(28);E.star=v[31];E.time=v[32];E.lit=v[33];E.pulse=v[34];E.city=v[35];E.kp=g(36);E.kr=v[39];E.dusk=v[40];E.wat=v[41];E.soft1=g(42);E.soft2=g(45);E.hz=v[48];}
static float gauss(float x){return expf(-x*x);}
template<class T> static void blurH(vector<T>&a,vector<T>&t,int w,int h,int r){vector<float> k(r+1);float s=0;for(int i=0;i<=r;i++){k[i]=gauss(i*1.7f/r);s+=i?2*k[i]:k[i];}for(auto&x:k)x/=s;
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){T c=a[y*w+x]*k[0];for(int i=1;i<=r;i++)c=c+(a[y*w+max(0,x-i)]+a[y*w+min(w-1,x+i)])*k[i];t[y*w+x]=c;}
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){T c=t[y*w+x]*k[0];for(int i=1;i<=r;i++)c=c+(t[max(0,y-i)*w+x]+t[min(h-1,y+i)*w+x])*k[i];a[y*w+x]=c;}}
static void atrous(vector<V>&I,vector<V>&T,const vector<V>&N,const vector<float>&Z,int W,int H,int step,float sn,float sl){static const float kw[3]={.375f,.25f,.0625f};
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;if(Z[i]>1e5f){T[i]=I[i];continue;}V n=N[i];float z=Z[i];V c=I[i];float lc=lum(c);V s=c*(kw[0]*kw[0]);float w=kw[0]*kw[0];for(int b=-2;b<=2;b++){int Y=y+b*step;if(Y<0||Y>=H)continue;for(int a=-2;a<=2;a++){if(!a&&!b)continue;int X=x+a*step;if(X<0||X>=W)continue;int j=Y*W+X;float dz=fabsf(Z[j]-z)/(z*.004f*step+.01f);if(dz>3)continue;float dn=dot(n,N[j]);if(dn<.7f)continue;float wn=dn;wn*=wn;wn*=wn;wn*=wn;if(sn>1){wn*=wn;wn*=wn;}float q=kw[abs(a)]*kw[abs(b)]*wn*(1.f/(1+dz*dz));if(sl>0){float dl=(lum(I[j])-lc)/(sl*(lc+.05f));q/=(1+dl*dl);}s=s+I[j]*q;w+=q;}}T[i]=s*(1/w);}
 I.swap(T);}
int main(int ac,char**av){ // rt bindir scene W H spp f0 f1 step out(-|prefix) [nopost]
 string dir=av[1],sc=av[2];int W=atoi(av[3]),H=atoi(av[4]),spp=atoi(av[5]),f0=atoi(av[6]),f1=atoi(av[7]),step=atoi(av[8]);string out=av[9];double T0=omp_get_wtime();
 dev=rtcNewDevice("threads=2");A.build(1024,4,6,.55f,1);B.build(1024,16,5,.62f,2);C_.build(1024,6,4,.5f,3);
 {FILE*f=fopen((dir+sc+".protos").c_str(),"rb");int np;if(!f||fread(&np,4,1,f)!=1)return 1;pr.resize(np);for(auto&p:pr){int nt,ha;if(fread(&nt,4,1,f)!=1||fread(&ha,4,1,f)!=1)return 1;p.p.resize(nt*3+1);p.n.resize(nt*3);p.m.resize(nt);size_t ok=fread(p.p.data(),36,nt,f)+fread(p.n.data(),36,nt,f)+fread(p.m.data(),1,nt,f);if(ha){p.a.resize(nt*3);ok+=fread(p.a.data(),12,nt,f);}(void)ok;
   RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,p.p.data(),0,12,nt*3);u32*ix=(u32*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,nt);for(int i=0;i<nt*3;i++)ix[i]=i;rtcCommitGeometry(g);p.sc=rtcNewScene(dev);rtcAttachGeometry(p.sc,g);rtcReleaseGeometry(g);rtcCommitScene(p.sc);}fclose(f);}
 in=rd<Inst>(dir+sc+".inst");F=rd<Fr>(dir+sc+".cam");nF=F.size();anim=rd<float>(dir+sc+".anim",false);nA=anim.size()/13/max(nF,1);LT=rd<float>(dir+sc+".light",false);nL=min(32,(int)(LT.size()/8/max(nF,1)));lamps=rd<float>(dir+sc+".lamps",false);pts=rd<float>(dir+sc+".pts",false);nP=pts.size()/7/max(nF,1);
 world=rtcNewScene(dev);rtcSetSceneFlags(world,RTC_SCENE_FLAG_DYNAMIC);rtcSetSceneBuildQuality(world,RTC_BUILD_QUALITY_MEDIUM);ig.resize(in.size());for(size_t i=0;i<in.size();i++){RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(g,pr[in[i].proto].sc);rtcSetGeometryMask(g,(in[i].fl&2)?2:3);rtcSetGeometryTransform(g,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,in[i].M);rtcCommitGeometry(g);rtcAttachGeometryByID(world,g,i);ig[i]=g;}
 fprintf(stderr,"%s: %zu protos %zu inst %d anim %d frames %d lamps %d pts load %.1fs\n",sc.c_str(),pr.size(),in.size(),nA,nF,(int)lamps.size()/8,nP,omp_get_wtime()-T0);
 int NP=W*H;float asp=(float)W/H;vector<V> alb(NP),D(NP),Am(NP),S(NP),Fr_(NP),R(NP),N(NP),T(NP),buf(NP);vector<float> Z(NP),coc(NP);vector<float> vx(NP),vy(NP);vector<u8> img(NP*3);
 for(int fi=f0;fi<min(f1,nF);fi+=step){double t0=omp_get_wtime();setEnv(F[fi]);const float*v=F[fi].v;for(size_t i=0;i<in.size();i++)if(in[i].anim>=0){rtcSetGeometryTransform(ig[i],0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,curM(in[i],fi));const float*M=curM(in[i],fi);float dt=fabsf(M[0])+fabsf(M[1])+fabsf(M[2]);if(dt<1e-3f)rtcDisableGeometry(ig[i]);else rtcEnableGeometry(ig[i]);rtcCommitGeometry(ig[i]);}rtcCommitScene(world);
  Cam c=cam(v),cp=cam(F[max(fi-1,0)].v),cn=cam(F[min(fi+1,nF-1)].v);float pxa=2*c.th/H;float shut=v[49];
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){Rng r(y*W+x+fi*7919);int i=y*W+x;auto ign=[&](float a,float b){float q=52.9829189f*fmodf(.06711056f*a+.00583715f*b,1.f);return q-floorf(q);};float fo=(fi%64)*5.588238f;float o1=ign(x+fo,y+fo),o2=ign(x+47+fo,y+17+fo);
   V al,d_,am,s_,ff,rr,nn;float z=0;float sw=0;int ns=0;float jx=r.f(),jy=r.f();for(int s=0;s<spp;s++){if(s==2){float zz=z*.5f;if(z>1.9e6f||v[51]*H*fabsf(zz-v[50])/zz>3.f||vx[i]*vx[i]+vy[i]*vy[i]>100.f)break;}ns++;float a=jx+s*.754877666f,b=jy+s*.569840296f;a-=floorf(a);b-=floorf(b);float sx=((x+a)/W*2-1)*c.th*asp,sy=(1-(y+b)/H*2)*c.th;V d=norm(c.f+c.r*sx+c.u*sy);Out o;shade(c.o,d,pxa,fi,s,spp,o1,o2,r,o);al=al+o.alb;d_=d_+o.D;am=am+o.A;float fw=lum(o.F);s_=s_+o.S*fw;ff=ff+o.F;sw+=fw;float mr=lum(o.R);if(mr>14)o.R=o.R*(14/mr);rr=rr+o.R;nn=nn+o.n;z+=min(o.z,1e6f);
     if(s==0){float ax,ay,az,bx,by,bz;V p0=o.wp,p1=o.wp;if(o.inst>=0&&in[o.inst].anim>=0){Inst&q=in[o.inst];const float*M=curM(q,fi);V e0(M[0],M[1],M[2]),e1(M[3],M[4],M[5]),e2(M[6],M[7],M[8]);V w=o.wp-V(M[9],M[10],M[11]);V l(dot(w,e0)/max(dot(e0,e0),1e-9f),dot(w,e1)/max(dot(e1,e1),1e-9f),dot(w,e2)/max(dot(e2,e2),1e-9f));p0=xf(curM(q,fi-1),l);p1=xf(curM(q,fi+1),l);}
      vx[i]=vy[i]=0;if(project(cp,p0,W,H,ax,ay,az)&&project(cn,p1,W,H,bx,by,bz)){vx[i]=(bx-ax)*.5f*shut;vy[i]=(by-ay)*.5f*shut;}}}
   float k=1.f/ns;alb[i]=al*k;D[i]=d_*k;Am[i]=am*k;S[i]=sw>1e-6f?s_*(1/sw):V();Fr_[i]=ff*k;R[i]=rr*k;N[i]=norm(nn);Z[i]=z*k;}
  double t1=omp_get_wtime();
  atrous(Am,T,N,Z,W,H,1,0,0);atrous(Am,T,N,Z,W,H,2,0,0);if(H>1000)atrous(Am,T,N,Z,W,H,4,0,0);atrous(D,T,N,Z,W,H,1,2,.8f);atrous(S,T,N,Z,W,H,1,2,.9f);
  #pragma omp parallel for
  for(int i=0;i<NP;i++)buf[i]=alb[i]*(D[i]+Am[i])+S[i]*Fr_[i]+R[i];
  double t2=omp_get_wtime();
  // ---- depth of field (post)
  float zf=v[50],ap=v[51]*H; // coc radius px = ap*|z-zf|/z  (ap = aperture as fraction of H)
  float mxr=H*.022f;
  if(ap>0){
   #pragma omp parallel for
   for(int i=0;i<NP;i++){coc[i]=min(mxr,ap*fabsf(Z[i]-zf)/Z[i]);}
   const int TS=16;int tw=(W+TS-1)/TS,thh=(H+TS-1)/TS;vector<float> tm(tw*thh,0.f),tn(tw*thh,0.f);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float&q=tm[(y/TS)*tw+x/TS];q=max(q,coc[y*W+x]);}int rr=(int)ceilf(mxr/TS);
   #pragma omp parallel for
   for(int y=0;y<thh;y++)for(int x=0;x<tw;x++){float m=0;for(int b=-rr;b<=rr;b++)for(int a=-rr;a<=rr;a++){int X=x+a,Y=y+b;if(X<0||Y<0||X>=tw||Y>=thh)continue;float q=tm[Y*tw+X];float ds=max(max(abs(a),abs(b))-1,0)*TS;if(q>ds)m=max(m,q);}tn[y*tw+x]=m;}
   #pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float mr=tn[(y/TS)*tw+x/TS];if(mr<.6f){T[i]=buf[i];continue;}V s=buf[i];float w=1;float zc=Z[i],cc=coc[i];int nt=mr<3?14:(mr<8?26:44);Rng r(i+fi*31);float a0=r.f()*6.2832f;for(int k=1;k<=nt;k++){float rd=mr*sqrtf((k-.3f)/nt);float a=a0+k*2.39996f;int X=x+(int)roundf(cosf(a)*rd),Y=y+(int)roundf(sinf(a)*rd);if(X<0||Y<0||X>=W||Y>=H)continue;int j=Y*W+X;float cs=coc[j];if(Z[j]>zc*1.01f)cs=min(cs,cc*1.6f);float q=cl(cs-rd+1.f);s=s+buf[j]*q;w+=q;}T[i]=s*(1/w);}
   buf.swap(T);}
  // ---- lamps as bokeh discs
  auto lampf=[&](V p,V col,float rad){float x,y,z;if(!project(c,p,W,H,x,y,z))return;if(x<-40||y<-40||x>W+40||y>H+40)return;int X=(int)x,Y=(int)y;float vis=0,vn=0;for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){int U=X+a,Q=Y+b;if(U<0||Q<0||U>=W||Q>=H)continue;vn+=1;V dv=norm(p-c.o);float dist=len(p-c.o);if(Z[Q*W+U]>dist*.992f-rad*2)vis+=1;}if(vn<1)return;vis/=vn;if(vis<=0)return;float rp=rad/z/c.th*H*.5f;float cr=ap>0?min(mxr*1.3f,ap*fabsf(z-zf)/z):0;float R0=max(max(rp,cr),.75f);float en=rp*rp/(R0*R0);if(rp<.75f)en=max(en,.12f*rp/.75f*(.5625f/(R0*R0)));float fg=expf(-z*E.fog*.7f);V q=col*(en*vis*fg);if(lum(q)<.002f)return;int r=(int)ceilf(R0+1);for(int b=-r;b<=r;b++)for(int a=-r;a<=r;a++){int U=X+a,Q=Y+b;if(U<0||Q<0||U>=W||Q>=H)continue;float dx=U+.5f-x,dy=Q+.5f-y;float ds=sqrtf(dx*dx+dy*dy);float w=cl(R0-ds+.5f);if(w<=0)continue;if(R0>3)w*=.75f+.35f*ss(.6f,1.f,ds/R0);buf[Q*W+U]=buf[Q*W+U]+q*w;}};
  for(size_t i=0;i+7<lamps.size();i+=8){float*l=&lamps[i];float on=ss(0,.35f,E.time-l[7]);if(on<=0)continue;float fl=.86f+.14f*sinf(E.time*(5+(i%7))+i);lampf(V(l[0],l[1],l[2]),V(l[3],l[4],l[5])*(on*fl*E.city),l[6]);}
  for(int i=0;i<nP;i++){float*l=&pts[((size_t)fi*nP+i)*7];if(l[6]>0)lampf(V(l[0],l[1],l[2]),V(l[3],l[4],l[5]),l[6]);}
  // ---- motion blur
  if(shut>0){const int TS=20;int tw=(W+TS-1)/TS,thh=(H+TS-1)/TS;vector<float> mx(tw*thh,0.f),my(tw*thh,0.f);for(int y=0;y<H;y++)for(int x=0;x<W;x++){int t=(y/TS)*tw+x/TS,i=y*W+x;if(vx[i]*vx[i]+vy[i]*vy[i]>mx[t]*mx[t]+my[t]*my[t]){mx[t]=vx[i];my[t]=vy[i];}}
   float lim=H*.07f;int rr=(int)ceilf(lim*.5f/TS)+1;vector<float> bxv(tw*thh,0.f),byv(tw*thh,0.f);
   #pragma omp parallel for
   for(int ty=0;ty<thh;ty++)for(int tx=0;tx<tw;tx++){float bm=0;int t0_=ty*tw+tx;for(int b=-rr;b<=rr;b++)for(int a=-rr;a<=rr;a++){int X=tx+a,Y=ty+b;if(X<0||Y<0||X>=tw||Y>=thh)continue;int t=Y*tw+X;float m=mx[t]*mx[t]+my[t]*my[t];if(m<=bm)continue;float reach=min(sqrtf(m),lim)*.5f+TS*.8f;float dd=max(max(abs(a),abs(b))-1,0)*TS;if(dd>reach)continue;bm=m;bxv[t0_]=mx[t];byv[t0_]=my[t];}}
   #pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;u32 hz=hsh(i*5+fi*131);int tx=min(tw-1,max(0,(int)((x+((hz&255)/255.f-.5f)*TS)/TS))),ty=min(thh-1,max(0,(int)((y+(((hz>>8)&255)/255.f-.5f)*TS)/TS)));float bx=bxv[ty*tw+tx],by=byv[ty*tw+tx],bm=bx*bx+by*by;
    bm=sqrtf(bm);if(bm<1.2f){T[i]=buf[i];continue;}float own=sqrtf(vx[i]*vx[i]+vy[i]*vy[i]);float ux=bx,uy=by;if(own>bm*.35f){ux=vx[i];uy=vy[i];}float um=sqrtf(ux*ux+uy*uy);if(um>lim){ux*=lim/um;uy*=lim/um;um=lim;}int nt=min(26,max(5,(int)(um*.6f)));V s=buf[i];float w=1;Rng r(i*3+fi);float j0=r.f()-.5f;for(int k=0;k<nt;k++){float q=(k+.5f+j0)/nt-.5f;int X=(int)(x+ux*q+.5f),Y=(int)(y+uy*q+.5f);if(X<0||Y<0||X>=W||Y>=H)continue;int j=Y*W+X;float ov=sqrtf(vx[j]*vx[j]+vy[j]*vy[j]);float dq=fabsf(q)*um;float wt=max(cl(ov*.5f-dq+1),cl(own*.5f-dq+1));if(Z[j]>Z[i]*1.02f&&own*.5f<dq)wt=0;s=s+buf[j]*wt;w+=wt;}T[i]=s*(1/w);}
   buf.swap(T);}
  // ---- bloom at quarter size
  int w4=W/4,h4=H/4;vector<V> q4(w4*h4),t4(w4*h4);
  #pragma omp parallel for
  for(int y=0;y<h4;y++)for(int x=0;x<w4;x++){V s;for(int b=0;b<4;b++)for(int a=0;a<4;a++){V p=buf[(y*4+b)*W+x*4+a];float m=lum(p);s=s+p*(ss(.35f,1.8f,m)*(m>12?12/m:1));}q4[y*w4+x]=s*(1/16.f);}
  vector<V> b1=q4,b2=q4;blurH(b1,t4,w4,h4,max(2,(int)(h4*.008f)));int w8=w4/4,h8=h4/4;vector<V> q8(w8*h8),t8(w8*h8);for(int y=0;y<h8;y++)for(int x=0;x<w8;x++){V s;for(int b=0;b<4;b++)for(int a=0;a<4;a++)s=s+q4[(y*4+b)*w4+x*4+a];q8[y*w8+x]=s*(1/16.f);}vector<V> b3=q8;blurH(b3,t8,w8,h8,max(2,(int)(h8*.035f)));vector<V> b4=q8;blurH(b4,t8,w8,h8,max(3,(int)(h8*.11f)));
  float bl=v[52],ex=v[53],sat=v[54],fade=v[55],vig=v[56];
  auto smp=[&](const vector<V>&q,int w,int h,float x,float y){x=cl(x-.5f,0,w-1.001f);y=cl(y-.5f,0,h-1.001f);int i=x,j=y;x-=i;y-=j;return (q[j*w+i]*(1-x)+q[j*w+i+1]*x)*(1-y)+(q[(j+1)*w+i]*(1-x)+q[(j+1)*w+i+1]*x)*y;};
  #pragma omp parallel for
  for(int y=0;y<H;y++){Rng r(y*777+fi*13+5);for(int x=0;x<W;x++){V p=buf[y*W+x];V g=smp(b1,w4,h4,(x+.5f)/4,(y+.5f)/4)*.40f+smp(b3,w8,h8,(x+.5f)/16,(y+.5f)/16)*.40f+smp(b4,w8,h8,(x+.5f)/16,(y+.5f)/16)*.35f;p=(p+g*bl)*ex;float dx=(x-.5f*W)/W,dy=(y-.5f*H)/H;p=p*(1-vig*(dx*dx*.9f+dy*dy*1.0f));float l=lum(p);p=V(l,l,l)+(p-V(l,l,l))*sat;p.x=max(p.x,0.f);p.y=max(p.y,0.f);p.z=max(p.z,0.f);float sh=expf(-l*7);p=p+V(-.0010f,.0010f,.0042f)*sh;{float m=max(p.x,max(p.y,p.z));p=mix(p,V(m,m,m)*.92f,ss(1.3f,6.f,m)*.35f);}
    auto tm=[](float v){v=max(v,0.f)*.62f;v=(v*(2.51f*v+.03f))/(v*(2.43f*v+.59f)+.14f);v=cl(v);return v<=.0031308f?12.92f*v:1.055f*powf(v,1/2.4f)-.055f;};float gn=(r.f()-.5f)*.010f;float q[3]={tm(p.x*fade)+gn,tm(p.y*fade)+gn,tm(p.z*fade)+gn};for(int k=0;k<3;k++)img[(y*W+x)*3+k]=(u8)(cl(q[k])*255+.5f);}}
  if(out=="-"){fwrite(img.data(),1,img.size(),stdout);fflush(stdout);}else{char nm[300];snprintf(nm,300,"%s%05d.ppm",out.c_str(),fi);FILE*f=fopen(nm,"wb");fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(img.data(),1,img.size(),f);fclose(f);}
  double t3=omp_get_wtime();if(out!="-"||fi%30==0)fprintf(stderr,"f%d trace %.2f filt %.2f post %.2f\n",fi,t1-t0,t2-t1,t3-t2);}
 return 0;}

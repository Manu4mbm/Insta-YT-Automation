// Amer Fort ray tracer (Embree 4, CPU)
#include <embree4/rtcore.h>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <cstring>
#include <algorithm>
#include <omp.h>
#include <chrono>
using namespace std; typedef uint32_t u32; typedef uint8_t u8;
struct V{float x,y,z;V(float a=0,float b=0,float c=0):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));} static inline V norm(V a){return a*(1.f/(len(a)+1e-20f));}
static inline V mix(V a,V b,float t){return a*(1-t)+b*t;} static inline float mixf(float a,float b,float t){return a*(1-t)+b*t;}
static inline float cl(float x,float a=0,float b=1){return x<a?a:(x>b?b:x);} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline u32 hsh(u32 x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
struct Rng{u32 s;Rng(u32 a):s(hsh(a)|1){} float f(){s^=s<<13;s^=s>>17;s^=s<<5;return (s>>8)*(1.f/16777216.f);}};
template<class T> vector<T> rd(const string&p){FILE*f=fopen(p.c_str(),"rb");if(!f){fprintf(stderr,"no %s\n",p.c_str());exit(1);}fseek(f,0,SEEK_END);size_t n=ftell(f);fseek(f,0,SEEK_SET);vector<T> v(n/sizeof(T));if(fread(v.data(),1,n,f)!=n)exit(1);fclose(f);return v;}
enum{OC,WM,DK,OW,RB,TR,GR,PV,WD,LW,DW,RS,FO,WA,TH,FR,GD,NI,ROCK=29,LEAF=30,TRUNK=31,PERS=32,BIRD=33};
// ---------- noise textures with mips
struct Tex{int n;vector<vector<float>> m;
 void build(int N,int base,int oct,float gain,u32 seed){n=N;vector<float> t(N*N,0.f);float amp=1,tot=0;for(int o=0;o<oct;o++){int f=base<<o;if(f>N/2)break;vector<float> g(f*f);Rng r(seed*977+o*131+7);for(auto&x:g)x=r.f()*2-1;
   #pragma omp parallel for
   for(int y=0;y<N;y++)for(int x=0;x<N;x++){float u=(float)x*f/N,v=(float)y*f/N;int i=u,j=v;u-=i;v-=j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);int i1=(i+1)%f,j1=(j+1)%f;t[y*N+x]+=amp*((g[j*f+i]*(1-u)+g[j*f+i1]*u)*(1-v)+(g[j1*f+i]*(1-u)+g[j1*f+i1]*u)*v);}
   tot+=amp;amp*=gain;}
  float mn=1e9,mx=-1e9;double s=0,s2=0;for(auto x:t){s+=x;s2+=x*x;}s/=t.size();float sd=sqrt(s2/t.size()-s*s);for(auto&x:t)x=cl(.5f+(x-s)/sd*.18f);
  m.push_back(t);while(N>4){int h=N/2;vector<float> q(h*h);auto&p=m.back();for(int y=0;y<h;y++)for(int x=0;x<h;x++)q[y*h+x]=.25f*(p[2*y*N+2*x]+p[2*y*N+2*x+1]+p[(2*y+1)*N+2*x]+p[(2*y+1)*N+2*x+1]);m.push_back(q);N=h;}}
 inline float at(float u,float v,float px)const{ // u,v in tiles, px = footprint in tiles
  float l=log2f(max(px*n,1e-6f));int L=l<0?0:(l>(int)m.size()-1?(int)m.size()-1:(int)l);int N=n>>L;const float*p=m[L].data();u=(u-floorf(u))*N-.5f;v=(v-floorf(v))*N-.5f;int i=(int)floorf(u),j=(int)floorf(v);float a=u-i,b=v-j;i&=N-1;j&=N-1;int i1=(i+1)&(N-1),j1=(j+1)&(N-1);
  return (p[j*N+i]*(1-a)+p[j*N+i1]*a)*(1-b)+(p[j1*N+i]*(1-a)+p[j1*N+i1]*a)*b;}};
static Tex A,B,C_; // A broad fbm, B fine grain, C mid blotch
// ---------- scene data
static vector<V> P,N; static vector<u32> T; static vector<u8> Mt,Er; static vector<float> G; static vector<u8> paint; static int ng,pn; static const float EXT=640;
static vector<float> ao; static vector<V> ngt;
static RTCDevice dev; static RTCScene scene,world; static unsigned gidStatic;
struct Mesh{vector<V> p,n;vector<u32> t;vector<u8> m;vector<float> a;RTCScene sc;};
static vector<Mesh> proto; static vector<unsigned> instId; static int nInst0;
struct IH{int proto;float tint;}; static vector<IH> ih;
static float gnd(float x,float y){float u=(x+EXT)/2,v=(y+EXT)/2;if(u<0||v<0||u>=ng-1||v>=ng-1)return 0;int i=u,j=v;u-=i;v-=j;const float*g=&G[j*ng+i];return (g[0]*(1-u)+g[1]*u)*(1-v)+(g[ng]*(1-u)+g[ng+1]*u)*v;}
// ---------- frame params
static const int K=44; struct Fr{float v[K];}; static vector<Fr> F;
struct Env{V sd,sc,ze,ho,gl;float cl;V cc;float star,amb,ngt,fog,ex;float gr[5];float time,fw,sat;V amU,amH;} E;
static bool growing=false;
static const float HG=52.f;
static inline float clipz(float x,float y,int e){float g=E.gr[e];if(g>=1)return 1e9f;if(g<=0)return -1e9f;float q=A.at(x*.011f,y*.011f,.002f);float b=B.at(floorf(x/2.2f)*.137f,floorf(y/2.2f)*.171f,.001f);float zb=38+0*gnd(x,y);if(e==4)zb=max(0.f,gnd(x,y)-2);if(e==3)zb=min(38.f,gnd(x,y)-2);float h=e==4?16:(e==3?mixf(20,34,cl(zb/38)):40);if(zb>45)h=26;float z=zb+g*(h+12)-(q*9+b*3);return floorf(z/.6f)*.6f;}
static void filt(const RTCFilterFunctionNArguments*a){if(a->N!=1)return;if(a->valid[0]!=-1)return;RTCHit*h=(RTCHit*)a->hit;if(h->instID[0]!=RTC_INVALID_GEOMETRY_ID)return;u32 pr=h->primID;int e=Er[pr];if(e==0)return;if(E.gr[e]>=1)return;RTCRay*r=(RTCRay*)a->ray;float x=r->org_x+r->dir_x*r->tfar,y=r->org_y+r->dir_y*r->tfar,z=r->org_z+r->dir_z*r->tfar;if(z>clipz(x,y,e))a->valid[0]=0;}
struct Hit{float t;u32 prim,geom,inst;float u,v;V ng;};
static inline bool isect(V o,V d,float tn,float tf,Hit&h,int mask=-1){RTCRayHit r;r.ray.org_x=o.x;r.ray.org_y=o.y;r.ray.org_z=o.z;r.ray.dir_x=d.x;r.ray.dir_y=d.y;r.ray.dir_z=d.z;r.ray.tnear=tn;r.ray.tfar=tf;r.ray.mask=mask;r.ray.flags=0;r.ray.time=0;r.hit.geomID=RTC_INVALID_GEOMETRY_ID;r.hit.instID[0]=RTC_INVALID_GEOMETRY_ID;
 RTCIntersectArguments a;rtcInitIntersectArguments(&a);if(growing){a.filter=filt;a.flags=RTC_RAY_QUERY_FLAG_INVOKE_ARGUMENT_FILTER;}else a.flags=RTC_RAY_QUERY_FLAG_COHERENT;rtcIntersect1(world,&r,&a);if(r.hit.geomID==RTC_INVALID_GEOMETRY_ID)return false;h.t=r.ray.tfar;h.prim=r.hit.primID;h.geom=r.hit.geomID;h.inst=r.hit.instID[0];h.u=r.hit.u;h.v=r.hit.v;h.ng=V(r.hit.Ng_x,r.hit.Ng_y,r.hit.Ng_z);return true;}
static inline bool occl(V o,V d,float tn,float tf,int mask=-1){RTCRay r;r.org_x=o.x;r.org_y=o.y;r.org_z=o.z;r.dir_x=d.x;r.dir_y=d.y;r.dir_z=d.z;r.tnear=tn;r.tfar=tf;r.mask=mask;r.flags=0;r.time=0;RTCOccludedArguments a;rtcInitOccludedArguments(&a);if(growing){a.filter=filt;a.flags=RTC_RAY_QUERY_FLAG_INVOKE_ARGUMENT_FILTER;}rtcOccluded1(world,&r,&a);return r.tfar<0;}
// ---------- sky
static V sky(V d,bool disc=true){float mu=d.z;V c=mix(E.ho,E.ze,powf(cl(mu),.44f));if(mu<0)c=E.ho*mixf(1,.55f,cl(-mu*4));
 float s=dot(d,E.sd),sp=max(s,0.f);float hz=expf(-max(mu,0.f)*5);c=c+E.gl*(.22f*powf(sp,3)*hz+.30f*powf(sp,14)+.55f*powf(sp,110)+1.2f*powf(sp,900));
 if(mu>0.015f&&E.cl>0){float k=1.f/(mu+.10f);float u=d.x*k*.10f+E.time*.0016f,v=d.y*k*.10f;float px=.0009f*k;float n=.62f*A.at(u,v*1.7f,px)+.38f*C_.at(u*2.3f+.3f,v*3.9f,px*2);float dn=ss(.60f-.16f*E.cl,.86f-.16f*E.cl,n)*ss(.015f,.12f,mu)*min(1.f,E.cl*1.2f);V cc=E.cc*(.75f+.5f*n)+E.gl*(.5f*powf(sp,5)+.5f*powf(sp,40));c=mix(c,cc,dn*.8f);}
 if(E.star>0&&mu>0){float a=atan2f(d.y,d.x)*420,b=mu*520;int i=floorf(a),j=floorf(b);u32 h=hsh(i*7919+j*104729);if((h&1023)<11){float fx=a-i-.5f,fy=b-j-.5f;float q=expf(-(fx*fx+fy*fy)*15);float mg=((h>>10)&255)/255.f;c=c+V(.9f,.95f,1.1f)*(E.star*q*(.05f+1.1f*mg*mg*mg)*ss(0.02f,.25f,mu));}}
 if(disc&&s>.99992f)c=c+E.sc*14.f; return c;}
struct FL{V p,c;}; static vector<FL> flash;
struct Surf{V p,n,ng;V alb;V em;float ao;V nl;float spec,trans;int mat;};
static inline V tangentOf(V n){float l=sqrtf(n.x*n.x+n.y*n.y);if(l<.2f)return V(1,0,0);return V(-n.y/l,n.x/l,0);}
static void surf(const Hit&h,V o,V d,float pxw,Surf&s){s.p=o+d*h.t;s.em=V();s.spec=0;s.trans=0;s.nl=V();float w=1-h.u-h.v;
 if(h.inst==RTC_INVALID_GEOMETRY_ID){if(h.geom!=gidStatic){s.mat=WA;s.n=s.ng=V(0,0,1);s.ao=1;s.alb=V(.02f,.03f,.02f);return;}
  const u32*t=&T[h.prim*3];s.mat=Mt[h.prim];s.n=norm(N[t[0]]*w+N[t[1]]*h.u+N[t[2]]*h.v);s.ao=ao[t[0]]*w+ao[t[1]]*h.u+ao[t[2]]*h.v;s.nl=ngt[t[0]]*w+ngt[t[1]]*h.u+ngt[t[2]]*h.v;s.ng=norm(h.ng);if(dot(s.ng,s.n)<0)s.ng=s.ng*-1;if(dot(s.n,d)>0&&dot(s.ng,d)>0){s.n=s.n*-1;s.ng=s.ng*-1;}
 }else{IH&q=ih[h.inst];Mesh&m=proto[q.proto];const u32*t=&m.t[h.prim*3];float M[12];rtcGetGeometryTransformFromScene(world,h.inst,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,M);V n=m.n[t[0]]*w+m.n[t[1]]*h.u+m.n[t[2]]*h.v;s.n=norm(V(M[0]*n.x+M[3]*n.y+M[6]*n.z,M[1]*n.x+M[4]*n.y+M[7]*n.z,M[2]*n.x+M[5]*n.y+M[8]*n.z));s.ng=s.n;s.ao=m.a[t[0]];s.mat=m.m[h.prim];float ti=q.tint;
  if(s.mat==LEAF){V a=mix(V(.085f,.125f,.035f),V(.19f,.17f,.055f),ti*(q.proto>=3?1.f:.35f));u32 z=hsh(h.prim/2);s.alb=a*(.7f+.6f*((z&255)/255.f));s.trans=.55f;}
  else if(s.mat==TRUNK)s.alb=V(.16f,.11f,.07f);else if(s.mat==ROCK){float q=B.at((s.p.x+s.p.z)*.6f,(s.p.y-s.p.z*.7f)*.6f,pxw*.6f);s.alb=mix(V(.26f,.20f,.15f),V(.43f,.35f,.27f),q)*(.8f+.4f*ti);}else if(s.mat==PERS){u32 z=hsh((u32)(ti*1e6f)+(h.prim<16*3?1:2)*77);float a=(z&255)/255.f;static const V pal[8]={V(.75f,.72f,.66f),V(.6f,.07f,.05f),V(.75f,.33f,.03f),V(.05f,.12f,.35f),V(.65f,.06f,.25f),V(.7f,.55f,.08f),V(.05f,.25f,.15f),V(.12f,.12f,.14f)};s.alb=pal[(int)(a*7.99f)];int rg=h.prim/16;if(rg>=5)s.alb=rg==5||rg==6?V(.30f,.17f,.10f):((z>>9)&3?V(.05f,.035f,.03f):pal[(z>>11)&7]);}
  else s.alb=V(.05f,.045f,.04f);
  float nk=E.ngt;if(nk>0&&s.mat!=BIRD){float gz=gnd(s.p.x,s.p.y);s.nl=V(.020f,.011f,.005f)*expf(-max(0.f,s.p.z-gz)*.22f);}
  if(dot(s.n,d)>0&&s.mat!=LEAF)s.n=s.n*-1;return;}
 // ---- materials (metres)
 V p=s.p;V tg=tangentOf(s.n);bool wall=fabsf(s.n.z)<.7f;float hh=wall?(p.x*tg.x+p.y*tg.y):p.x,vv=wall?p.z:p.y;float px=pxw;
 auto a=[&](float f,float ox=0){return A.at(hh*f+ox,vv*f+ox*.7f,px*f);};auto b=[&](float f,float ox=0){return B.at(hh*f+ox,vv*f+ox*.7f,px*f);};auto c=[&](float f,float ox=0){return C_.at(hh*f+ox,vv*f+ox*.7f,px*f);};
 float gz=gnd(p.x,p.y);float bump=0,bf=1;
 switch(s.mat){
 case OC:case OW:case RB:{bool old=s.mat==OW;V o1=old?V(.46f,.245f,.115f):V(.575f,.305f,.110f),o2=old?V(.54f,.325f,.175f):V(.65f,.375f,.155f),pk=V(.43f,.19f,.12f);
   float n1=a(.021f),n2=c(.09f,.3f),n3=b(.55f);V k=mix(o1,o2,ss(.3f,.7f,n1*.6f+n2*.4f));float pt=ss(old?.55f:.66f,old?.72f:.82f,c(.055f,.61f)*.7f+b(.12f,.2f)*.3f);k=mix(k,pk,pt*(old?.55f:.30f));
   if(wall){float st=A.at(hh*.16f,vv*.012f+.37f,px*.16f)*.65f+B.at(hh*.31f,vv*.02f,px*.31f)*.35f;float q=ss(.55f,.80f,st)*(old?.62f:.36f);k=mix(k,k*V(.38f,.36f,.36f),q);float gr=expf(-max(0.f,p.z-gz)*.38f);k=mix(k,V(.27f,.19f,.12f),gr*.55f*(.4f+n2));}
   else k=k*(.72f+.4f*n2);
   if(s.mat==RB){float u=hh/.62f,v=vv/.36f;int r=floorf(v);u+=(r&1)*.5f+B.at(r*.13f,.2f,0)*.8f;int i=floorf(u);float fu=u-i,fv=v-r;float e=min(min(fu,1-fu)*.62f,min(fv,1-fv)*.36f);u32 z=hsh(i*31+r*1777);k=mix(V(.30f,.22f,.15f),V(.42f,.33f,.23f),(z&255)/255.f);float fade=ss(.30f,.06f,px);k=k*mixf(1,ss(0,.05f,e)*.6f+.4f,fade);}
   s.alb=k*(.84f+.32f*n3);bump=.35f;bf=.55f;break;}
 case WM:{float n1=a(.05f),n3=b(.4f);s.alb=mix(V(.60f,.55f,.47f),V(.67f,.64f,.58f),n1)*(.88f+.2f*n3);float st=wall?ss(.6f,.85f,A.at(hh*.2f,vv*.02f,px*.2f)):0;s.alb=mix(s.alb,s.alb*V(.62f,.52f,.40f),st*.5f);s.spec=.04f;break;}
 case DK:s.alb=V(.20f,.165f,.13f)*(.7f+.6f*b(.4f));break;
 case TR:{float sl=1-s.n.z;float n1=a(.006f),n2=c(.03f),n3=b(.22f),n4=b(1.1f,.4f);V dry=mix(V(.32f,.215f,.115f),V(.40f,.29f,.165f),n2),soil=mix(V(.27f,.155f,.09f),V(.35f,.215f,.13f),n3),rock=mix(V(.25f,.205f,.165f),V(.42f,.36f,.30f),b(.35f,.9f)),scr=mix(V(.205f,.165f,.075f),V(.285f,.225f,.105f),n3);
   V k=mix(dry,soil,ss(.40f,.62f,n2*.5f+n3*.5f));k=mix(k,scr,ss(.42f,.66f,n1)*.75f);float rk=ss(.10f,.26f,sl+(n3-.5f)*.22f+(n2-.5f)*.12f);k=mix(k,rock,rk);bump=mixf(.6f,1.5f,rk);bf=.35f;
   if(fabsf(p.x)<EXT-1&&fabsf(p.y)<EXT-1){float u=(p.x+EXT)*2-.5f,v=(p.y+EXT)*2-.5f;int i=u,j=v;float fu=u-i,fv=v-j;auto S=[&](int c){const u8*q=&paint[0];auto g=[&](int x,int y){return q[(y*pn+x)*2+c]/255.f;};return (g(i,j)*(1-fu)+g(i+1,j)*fu)*(1-fv)+(g(i,j+1)*(1-fu)+g(i+1,j+1)*fu)*fv;};if(i>=0&&j>=0&&i<pn-1&&j<pn-1){float pa=S(0),la=S(1);k=mix(k,mix(V(.075f,.135f,.028f),V(.13f,.20f,.045f),n3)*(.75f+.5f*n4),la*.95f);k=mix(k,mix(V(.36f,.27f,.18f),V(.46f,.37f,.27f),n3),pa*.9f);bump*=1-.8f*max(pa,la);}}
   if(p.z<1.8f)k=mix(k,V(.15f,.115f,.07f),ss(1.8f,.1f,p.z)*.7f);
   s.alb=k*(.70f+.6f*n4);break;}
 case GR:s.alb=mix(V(.07f,.14f,.028f),V(.14f,.21f,.05f),b(.5f))*(.7f+.6f*b(1.7f));bump=.4f;break;
 case PV:{float n=b(.3f),n2=c(.05f);s.alb=mix(V(.42f,.31f,.20f),V(.56f,.45f,.31f),n2)*(.8f+.4f*n);float u=p.x*.548f+p.y*.837f,v=p.x*.837f-p.y*.548f;float fu=u/1.4f-floorf(u/1.4f),fv=v/1.4f-floorf(v/1.4f);float e=min(min(fu,1-fu),min(fv,1-fv))*1.4f;s.alb=s.alb*mixf(1.f,ss(0,.05f,e)*.35f+.65f,ss(.35f,.08f,px));break;}
 case WD:s.alb=V(.060f,.036f,.020f)*(.6f+.8f*a(.2f));break;
 case LW:{s.alb=V(.075f,.043f,.022f)*(.6f+.8f*a(.2f));u32 z=hsh((u32)(floorf(hh/2.2f)*31+floorf(p.z/3.1f)*977+30000));float r=(z&255)/255.f;s.em=mix(V(1.0f,.50f,.16f),V(1.0f,.66f,.30f),r)*(E.ngt*(.45f+.9f*r)*1.15f);break;}
 case DW:s.alb=V(.10f,.055f,.03f)*(.6f+.8f*b(.5f));break;
 case RS:s.alb=mix(V(.42f,.15f,.09f),V(.50f,.21f,.12f),b(.5f))*(.85f+.3f*a(.1f));break;
 case NI:{float n=c(.10f),n2=A.at(hh*.12f,vv*.02f,px*.12f);s.alb=mix(V(.50f,.27f,.11f),V(.34f,.13f,.07f),ss(.38f,.62f,n));s.alb=mix(s.alb,V(.20f,.13f,.09f),ss(.58f,.8f,n2)*.7f);break;}
 case FR:{V bs(.70f,.55f,.33f);float u=hh*1.1f,v=p.z*1.1f;float fu=u-floorf(u)-.5f,fv=v-floorf(v)-.5f;float r=sqrtf(fu*fu+fv*fv),an=atan2f(fv,fu);float pt=r-(.26f+.10f*cosf(an*6));V k=bs;float fa=ss(.4f,.1f,px);if(pt<0)k=mix(bs,mix(V(.50f,.12f,.08f),V(.10f,.26f,.24f),((int)floorf(u)+(int)floorf(v))&1),fa);else if(fabsf(fu)>.44f||fabsf(fv)>.44f)k=mix(bs,V(.52f,.20f,.10f),fa);if(fa<1)k=mix(V(.60f,.40f,.24f),k,fa);s.alb=k*(.85f+.3f*b(.5f));break;}
 case TH:{u32 z=hsh((u32)((int)(p.x/11)*131+(int)(p.y/11)*7177+99));float r=(z&255)/255.f;V k=r<.3f?V(.62f,.48f,.33f):r<.55f?V(.68f,.60f,.50f):r<.72f?V(.56f,.33f,.22f):r<.88f?V(.60f,.42f,.20f):V(.45f,.50f,.52f);s.alb=k*(.72f+.45f*a(.05f));break;}
 case GD:s.alb=V(.80f,.52f,.15f);s.spec=.5f;break;
 default:s.alb=V(.5f,.4f,.3f);}
 if(bump>0&&px*bf<.35f){float e=max(.05f,px);float k=bump*.055f/e*ss(.5f,.05f,px*bf*1.0f);float h0=b(bf),h1,h2;h1=B.at((hh+e)*bf,vv*bf,px*bf);h2=B.at(hh*bf,(vv+e)*bf,px*bf);V t2=wall?V(0,0,1):V(0,1,0);V t1=wall?tg:V(1,0,0);s.n=norm(s.n-t1*((h1-h0)*k)-t2*((h2-h0)*k));}
}
static inline V amb(const Surf&s){float u=.5f+.5f*s.n.z;V sk=mix(E.amH,E.amU,u);float a=s.ao;V al=s.alb;V m(powf(a,1-.55f*al.x),powf(a,1-.55f*al.y),powf(a,1-.55f*al.z));return sk*m;}
static V shade(const Surf&s,V d,Rng&r,float dist){if(s.mat==WA)return V();V L=V();float nl=dot(s.n,E.sd);float sun=max(max(E.sc.x,E.sc.y),E.sc.z);
 if(sun>1e-3f&&E.sd.z>-.02f){float geo=dot(s.ng,E.sd);if((nl>0&&geo>0)||s.trans>0){V sd=norm(E.sd+V(r.f()-.5f,r.f()-.5f,r.f()-.5f)*.014f);V o=s.p+s.ng*(.02f+dist*.00006f);if(s.trans>0)o=s.p+sd*.05f;if(!occl(o,sd,.001f,3000)){float w=s.trans>0?(max(nl,0.f)*.75f+.25f+.35f*powf(max(dot(d,E.sd),0.f),4)):nl;L=L+E.sc*w;if(s.spec>0){V h=norm(sd-d);L=L+E.sc*(s.spec*powf(max(dot(h,s.n),0.f),60)*8);}}}}
 L=L+amb(s);
 // warm sun bounce from ground/sunlit walls
 float bz=E.sd.z>0?1.f:0.f;L=L+E.sc*V(1.0f,.72f,.45f)*(bz*.085f*(1-.55f*s.n.z)*(.35f+.65f*s.ao)*s.ao);
 L=L+s.nl*E.ngt;
 for(auto&f:flash){V v=f.p-s.p;float d2=dot(v,v);float c=dot(s.n,v)/sqrtf(d2);L=L+f.c*(max(.15f+.85f*c,0.f)/d2);}
 return L*s.alb+s.em;}
static inline V fogc(V c,V d,float t,float z0,float z1){float hf=expf(-max(0.f,(z0+z1)*.5f)*.0045f);float f=1-expf(-t*E.fog*hf);float sp=max(dot(norm(V(d.x,d.y,0)),norm(V(E.sd.x,E.sd.y,0.0001f))),0.f);V fc=mix(E.ho,E.ze,.12f)*.92f+E.gl*(.07f*powf(sp,5));return mix(c,fc,cl(f));}
static V trace(V o,V d,float pxa,Rng&r,float&tO,bool&water,V&wp){Hit h;tO=1e9;water=false;if(!isect(o,d,.05f,9000,h))return sky(d);
 tO=h.t;Surf s;float ca=max(.12f,fabsf(dot(norm(h.ng),d)));surf(h,o,d,h.t*pxa/sqrtf(ca),s);
 if(s.mat==WA){water=true;wp=s.p;float px=h.t*pxa/max(.05f,-d.z);float ti=E.time;auto W=[&](float x,float y){return A.at(x*.022f+ti*.004f,y*.022f+ti*.0021f,px*.022f)*1.6f+B.at(x*.10f-ti*.011f,y*.10f+ti*.007f,px*.10f)*.38f+B.at(x*.37f+ti*.02f,y*.37f,px*.37f)*.10f;};float e=.25f;float w0=W(s.p.x,s.p.y),wx=W(s.p.x+e,s.p.y),wy=W(s.p.x,s.p.y+e);float k=.085f*(1.f/(1+h.t*.0016f));V n=norm(V(-(wx-w0)/e*k,-(wy-w0)/e*k*1.f,1));V rd=d-n*(2*dot(d,n));if(rd.z<.004f)rd.z=.004f;rd=norm(rd);float fr=.02f+.98f*powf(1-cl(-dot(d,n)),5);fr=cl(fr*1.0f+.10f);
  Hit q;V rc;if(isect(s.p+V(0,0,.02f),rd,.02f,6000,q)){Surf z;surf(q,s.p,rd,(h.t+q.t)*pxa*1.5f,z);rc=z.mat==WA?E.ho:shade(z,rd,r,q.t);rc=fogc(rc,rd,q.t,0,z.p.z);}else rc=sky(rd);
  V body=V(.020f,.030f,.018f)*(E.amU*1.1f+E.sc*(.35f*max(E.sd.z,0.f)));V c=mix(body,rc,fr);return fogc(c,d,h.t,o.z,0);}
 V c=shade(s,d,r,h.t);
 if(growing&&h.inst==RTC_INVALID_GEOMETRY_ID&&Er[h.prim]&&E.gr[Er[h.prim]]<1){float dz=clipz(s.p.x,s.p.y,Er[h.prim])-s.p.z;c=c+V(1.0f,.55f,.16f)*(3.2f*expf(-dz*1.1f)+.5f*expf(-dz*.22f));}
 return fogc(c,d,h.t,o.z,s.p.z);}
// ---------- vegetation
static void addTri(Mesh&m,V a,V b,V c,V na,V nb,V nc,u8 mt,float aoo){u32 i=m.p.size();m.p.push_back(a);m.p.push_back(b);m.p.push_back(c);m.n.push_back(na);m.n.push_back(nb);m.n.push_back(nc);m.a.push_back(aoo);m.a.push_back(aoo);m.a.push_back(aoo);m.t.push_back(i);m.t.push_back(i+1);m.t.push_back(i+2);m.m.push_back(mt);}
static void limb(Mesh&m,V a,V b,float r0,float r1){V d=norm(b-a);V t=fabsf(d.z)<.9f?norm(cross(d,V(0,0,1))):V(1,0,0);V q=cross(d,t);int n=6;for(int i=0;i<n;i++){float A0=i*6.2832f/n,A1=(i+1)*6.2832f/n;V n0=t*cosf(A0)+q*sinf(A0),n1=t*cosf(A1)+q*sinf(A1);addTri(m,a+n0*r0,a+n1*r0,b+n1*r1,n0,n1,n1,TRUNK,.6f);addTri(m,a+n0*r0,b+n1*r1,b+n0*r1,n0,n1,n0,TRUNK,.6f);}}
static Mesh mkTree(int seed,float H,float R,int nb,int nl,float ls){Mesh m;Rng r(seed);limb(m,V(0,0,-.6f),V(.15f,.1f,H*.42f),H*.032f,H*.022f);V top(.15f,.1f,H*.42f);vector<V> cs;vector<float> cr;for(int i=0;i<nb;i++){float a=r.f()*6.283f,e=r.f();float rr=R*sqrtf(r.f())*.78f;V c(cosf(a)*rr,sinf(a)*rr,H*.52f+(H*.40f)*(e)*(1-.55f*(rr/R)*(rr/R)));cs.push_back(c);cr.push_back(R*(.26f+.20f*r.f()));if(i<9)limb(m,top,c,H*.012f,H*.004f);}
 V ce(0,0,H*.62f);for(size_t i=0;i<cs.size();i++)for(int k=0;k<nl;k++){V v(r.f()*2-1,r.f()*2-1,r.f()*2-1);v=norm(v);float q=powf(r.f(),.33f);V p=cs[i]+V(v.x,v.y,v.z*.72f)*(cr[i]*q);V o=norm(V((p.x-ce.x)/R,(p.y-ce.y)/R,(p.z-ce.z)/(H*.38f)));V n=norm(v*.55f+o*.6f+V(0,0,.25f));float dp=len(V((p.x-ce.x)/R,(p.y-ce.y)/R,(p.z-ce.z)/(H*.40f)));float ao=cl(.22f+.78f*powf(cl(dp),1.6f))*(.62f+.38f*q);V t=norm(V(r.f()-.5f,r.f()-.5f,r.f()-.5f)),b=norm(cross(t,norm(V(r.f()-.5f,r.f()-.5f,r.f()-.5f))));float s=ls*(.6f+.8f*r.f());addTri(m,p-t*s,p+b*s*.62f,p+t*s,n,n,n,LEAF,ao);addTri(m,p-t*s,p+t*s,p-b*s*.62f,n,n,n,LEAF,ao);}return m;}
static Mesh mkShrub(int seed,float H,float R,int nl,float ls){Mesh m;Rng r(seed);for(int i=0;i<5;i++){float a=r.f()*6.28f;limb(m,V(0,0,-.2f),V(cosf(a)*R*.5f,sinf(a)*R*.5f,H*.7f),.035f,.012f);}for(int k=0;k<nl;k++){V v(r.f()*2-1,r.f()*2-1,r.f());v=norm(v);float q=powf(r.f(),.4f);float lump=.75f+.35f*sinf(v.x*5+seed)*cosf(v.y*6);V p(v.x*R*q*lump,v.y*R*q*lump,.12f+v.z*H*q*lump);V n=norm(v+V(0,0,.3f));V t=norm(V(r.f()-.5f,r.f()-.5f,r.f()-.5f)),b=norm(cross(t,norm(V(r.f()-.5f,r.f()-.5f,r.f()-.5f))));float s=ls*(.6f+.8f*r.f());float ao=.25f+.7f*q*cl(.4f+p.z/H);addTri(m,p-t*s,p+b*s*.6f,p+t*s,n,n,n,LEAF,ao);addTri(m,p-t*s,p+t*s,p-b*s*.6f,n,n,n,LEAF,ao);}return m;}
static Mesh mkRock(int seed){Mesh m;Rng r(seed);V ax[5];float am[5];for(int i=0;i<5;i++){ax[i]=norm(V(r.f()-.5f,r.f()-.5f,r.f()-.5f));am[i]=.55f+.4f*r.f();}auto f=[&](int i,int j){float a=j*6.2832f/12,b=-1.5708f+i*3.1416f/8;V d(cosf(a)*cosf(b),sinf(a)*cosf(b),sinf(b));float k=1;for(int q=0;q<5;q++){float c=dot(d,ax[q]);if(c>.05f)k=min(k,am[q]/c);}return V(d.x*k,d.y*k*.8f,d.z*k*.62f);};for(int i=0;i<8;i++)for(int j=0;j<12;j++){V a=f(i,j),b=f(i,j+1),c=f(i+1,j+1),d=f(i+1,j);auto T3=[&](V a,V b,V c){V n=cross(b-a,c-a);if(len(n)<1e-7f)return;n=norm(n);if(dot(n,a+b+c)<0)n=n*-1;addTri(m,a,b,c,n,n,n,ROCK,cl(.55f+.5f*(a.z+b.z+c.z)/3/.5f,.35f,1.f));};T3(a,b,c);T3(a,c,d);}return m;}
static Mesh mkPerson(){Mesh m;float pr[][2]={{.13f,0},{.19f,.35f},{.17f,.92f},{.20f,1.12f},{.235f,1.36f},{.075f,1.46f},{.06f,1.51f},{.105f,1.62f},{.095f,1.73f},{.01f,1.78f}};int n=8;for(int j=0;j<9;j++)for(int i=0;i<n;i++){float a=i*6.2832f/n,b=(i+1)*6.2832f/n;V p0(cosf(a)*pr[j][0],sinf(a)*pr[j][0]*.7f,pr[j][1]),p1(cosf(b)*pr[j][0],sinf(b)*pr[j][0]*.7f,pr[j][1]),p2(cosf(b)*pr[j+1][0],sinf(b)*pr[j+1][0]*.7f,pr[j+1][1]),p3(cosf(a)*pr[j+1][0],sinf(a)*pr[j+1][0]*.7f,pr[j+1][1]);V na(cosf(a),sinf(a),0),nb(cosf(b),sinf(b),0);addTri(m,p0,p1,p2,na,nb,nb,PERS,.8f);addTri(m,p0,p2,p3,na,nb,na,PERS,.8f);}return m;}
static Mesh mkBird(float z){Mesh m;V n(0,0,1);addTri(m,V(.18f,0,0),V(-.16f,0,0),V(-.05f,.55f,z),n,n,n,BIRD,1);addTri(m,V(.18f,0,0),V(-.16f,0,0),V(-.05f,-.55f,z),n,n,n,BIRD,1);addTri(m,V(.32f,0,0),V(-.35f,.05f,0),V(-.35f,-.05f,0),n,n,n,BIRD,1);return m;}
static void commitMesh(Mesh&m){RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);float*v=(float*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,m.p.size());memcpy(v,m.p.data(),m.p.size()*12);u32*i=(u32*)rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,m.t.size()/3);memcpy(i,m.t.data(),m.t.size()*4);rtcCommitGeometry(g);m.sc=rtcNewScene(dev);rtcAttachGeometry(m.sc,g);rtcReleaseGeometry(g);rtcSetSceneBuildQuality(m.sc,RTC_BUILD_QUALITY_MEDIUM);rtcCommitScene(m.sc);}
static void setX(RTCGeometry g,V p,float s,float rot,float tilt=0){float c=cosf(rot)*s,q=sinf(rot)*s;float M[12]={c,q,0,-q,c,0,0,0,s,p.x,p.y,p.z};rtcSetGeometryTransform(g,0,RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR,M);rtcCommitGeometry(g);}
static vector<RTCGeometry> pplG,birdG[3];static vector<float> pathv;struct PP{int a,n;float len;};static vector<PP> ppaths;struct Ppl{int path;float off,sp,side;};static vector<Ppl> ppl;static unsigned pplBase,birdBase;static const int NB=26;
static void addInst(int pr,V p,float s,float rot,float tint,RTCGeometry*out=nullptr,int mask=1){RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_INSTANCE);rtcSetGeometryInstancedScene(g,proto[pr].sc);rtcSetGeometryTimeStepCount(g,1);rtcSetGeometryMask(g,mask);setX(g,p,s,rot);unsigned id=rtcAttachGeometry(world,g);if(id>=ih.size())ih.resize(id+1);ih[id]={pr,tint};if(out)*out=g;rtcReleaseGeometry(g);}
static void dynamics(float t,bool people,bool birds){for(size_t i=0;i<ppl.size();i++){Ppl&q=ppl[i];PP&a=ppaths[q.path];float L=a.len;float x=fmodf(q.off+q.sp*t+L*100,L);const float*pv=&pathv[a.a*3];float acc=0;V p;float rot=0;for(int k=0;k<a.n-1;k++){V u(pv[k*3],pv[k*3+1],pv[k*3+2]),v(pv[k*3+3],pv[k*3+4],pv[k*3+5]);float l=len(v-u);if(acc+l>=x){float f=(x-acc)/(l+1e-6f);p=mix(u,v,f);V d=norm(v-u);p=p+V(-d.y,d.x,0)*q.side;rot=atan2f(d.y,d.x)+1.57f;break;}acc+=l;}p.z=gnd(p.x,p.y)+.03f+.04f*fabsf(sinf(t*5+i));if(!people)p.z=-60;setX(pplG[i],p,1,rot);}
 for(int i=0;i<NB;i++){Rng r(i+900);float R=38+60*r.f(),w=.13f+.05f*r.f(),ph=r.f()*6.28f;float a=ph+w*t*(i%5?1:-1);V c(-10+30*r.f(),30+20*r.f(),82+26*r.f());V p=c+V(cosf(a)*R,sinf(a)*R*.7f,3*sinf(a*2+i));float fl=sinf(t*9+i*1.7f);int s=fl>.35f?2:(fl<-.35f?0:1);for(int k=0;k<3;k++){V q=p;if(k!=s||!birds)q.z=-90;setX(birdG[k][i],q,1.5f,a+(i%5?1.57f:-1.57f));}}
 rtcCommitScene(world);}
static void setEnv(const Fr&f){const float*v=f.v;E.sd=norm(V(v[8],v[9],v[10]));E.sc=V(v[11],v[12],v[13]);E.ze=V(v[14],v[15],v[16]);E.ho=V(v[17],v[18],v[19]);E.gl=V(v[20],v[21],v[22]);E.cl=v[23];E.cc=V(v[24],v[25],v[26]);E.star=v[27];E.amb=v[28];E.ngt=v[29];E.fog=v[30];E.ex=v[31];E.gr[0]=1;for(int i=0;i<4;i++)E.gr[i+1]=v[32+i];E.time=v[38];E.fw=v[39];E.sat=v[40];growing=false;for(int i=1;i<5;i++)if(E.gr[i]<1)growing=true;E.amU=(E.ze*.72f+E.ho*.28f)*(E.amb*3.14159f*.60f);E.amH=(E.ho*.55f+E.ze*.45f)*(E.amb*3.14159f*.44f);}
// ---------- bake
static void bake(const string&dir){size_t n=P.size();ao.assign(n,1);ngt.assign(n,V());string fa=dir+"ao.bin",fn=dir+"night.bin";FILE*f=fopen(fa.c_str(),"rb");if(f){ao=rd<float>(fa);ngt=rd<V>(fn);fclose(f);if(ao.size()==n)return;ao.assign(n,1);ngt.assign(n,V());}
 auto L=rd<float>(dir+"lights.bin");int nl=L.size()/7;const float cs=16;const int gn=160;vector<vector<int>> cell(gn*gn);for(int i=0;i<nl;i++){float*l=&L[i*7];int a=(l[0]-l[6])/cs+gn/2,b=(l[0]+l[6])/cs+gn/2,c=(l[1]-l[6])/cs+gn/2,d=(l[1]+l[6])/cs+gn/2;for(int y=max(c,0);y<=min(d,gn-1);y++)for(int x=max(a,0);x<=min(b,gn-1);x++)cell[y*gn+x].push_back(i);}
 growing=false;double t0=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic,4096)
 for(size_t i=0;i<n;i++){V p=P[i],m=N[i];Rng r(i*7+3);V t=norm(fabsf(m.z)<.9f?cross(m,V(0,0,1)):cross(m,V(1,0,0))),b=cross(m,t);float rad=sqrtf(p.x*p.x+p.y*p.y);int ns=rad<330?72:(rad<700?28:10);V o=p+m*.06f;float s=0;float j0=r.f(),j1=r.f();for(int k=0;k<ns;k++){float u=(k+j0)/ns,v=k*.61803f+j1;v-=floorf(v);float q=sqrtf(u),a=v*6.2832f;V d=norm(t*(q*cosf(a))+b*(q*sinf(a))+m*sqrtf(1-u));Hit h;if(!isect(o,d,.01f,90,h))s+=1;else s+=.35f*cl(h.t/60);}ao[i]=s/ns;
  if(fabsf(p.x)<1200&&fabsf(p.y)<1200){int cx=p.x/cs+gn/2,cy=p.y/cs+gn/2;if(cx<0||cy<0||cx>=gn||cy>=gn)continue;V e;for(int li:cell[cy*gn+cx]){float*l=&L[li*7];V v=V(l[0],l[1],l[2])-p;float d2=dot(v,v);if(d2>l[6]*l[6])continue;float d=sqrtf(d2);float c=dot(m,v)/d;if(c<=0)continue;if(occl(o,v*(1/d),.02f,d-.05f))continue;float w=1-d2/(l[6]*l[6]);if(l[6]>50&&m.z>.55f)w*=.35f;e=e+V(l[3],l[4],l[5])*(c*w*w/(d2+1.2f));}ngt[i]=e*.32f;}}
 fprintf(stderr,"bake %.1fs\n",omp_get_wtime()-t0);f=fopen(fa.c_str(),"wb");fwrite(ao.data(),4,n,f);fclose(f);f=fopen(fn.c_str(),"wb");fwrite(ngt.data(),12,n,f);fclose(f);}
struct Cam{V o,f,r,u;float th;};
static Cam cam(const float*v){Cam c;c.o=V(v[0],v[1],v[2]);c.f=norm(V(v[3],v[4],v[5])-c.o);c.r=norm(cross(c.f,V(0,0,1)));c.u=cross(c.r,c.f);float a=v[7];V r=c.r*cosf(a)+c.u*sinf(a);c.u=c.u*cosf(a)-c.r*sinf(a);c.r=r;c.th=tanf(v[6]*.5f*3.14159265f/180);return c;}
static bool project(const Cam&c,V p,int W,int H,float&x,float&y,float&z){V d=p-c.o;z=dot(d,c.f);if(z<.5f)return false;x=(dot(d,c.r)/z/c.th*H*.5f)+W*.5f;y=H*.5f-dot(d,c.u)/z/c.th*H*.5f;return true;}
struct Burst{float t0;V p;V c,c2;float r;int n;int kind;};
int main(int ac,char**av){ // rt bindir params.bin W H spp f0 f1 step out(- raw rgb | prefix)
 string dir=av[1];int W=atoi(av[3]),H=atoi(av[4]),spp=atoi(av[5]),f0=atoi(av[6]),f1=atoi(av[7]),step=atoi(av[8]);string out=av[9];
 double T0=omp_get_wtime();dev=rtcNewDevice("threads=2");P=rd<V>(dir+"v.bin");N=rd<V>(dir+"n.bin");T=rd<u32>(dir+"t.bin");Mt=rd<u8>(dir+"m.bin");Er=rd<u8>(dir+"e.bin");paint=rd<u8>(dir+"paint.bin");pn=(int)sqrt(paint.size()/2);G=rd<float>(dir+"G.f32");ng=(int)sqrt(G.size());F=rd<Fr>(av[2]);
 A.build(1024,4,6,.55f,1);B.build(1024,16,5,.62f,2);C_.build(1024,6,4,.5f,3);
 world=rtcNewScene(dev);{RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);P.push_back(V());rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,P.data(),0,12,P.size()-1);rtcSetSharedGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,T.data(),0,12,T.size()/3);rtcSetGeometryEnableFilterFunctionFromArguments(g,true);rtcSetGeometryMask(g,1|2);rtcCommitGeometry(g);gidStatic=rtcAttachGeometry(world,g);P.pop_back();}
 static float wq[12]={-60,-680,0, 290,-680,0, 290,60,0, -60,60,0};static u32 wi[6]={0,1,2,0,2,3};{RTCGeometry g=rtcNewGeometry(dev,RTC_GEOMETRY_TYPE_TRIANGLE);memcpy(rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_VERTEX,0,RTC_FORMAT_FLOAT3,12,4),wq,48);memcpy(rtcSetNewGeometryBuffer(g,RTC_BUFFER_TYPE_INDEX,0,RTC_FORMAT_UINT3,12,2),wi,24);rtcSetGeometryMask(g,1|2);rtcCommitGeometry(g);rtcAttachGeometry(world,g);}
 ih.resize(2);rtcSetSceneBuildQuality(world,RTC_BUILD_QUALITY_MEDIUM);rtcCommitScene(world);fprintf(stderr,"bvh %.1fs\n",omp_get_wtime()-T0);for(int i=0;i<5;i++)E.gr[i]=1;bake(dir);
 if(out=="bake")return 0;
 proto.push_back(mkTree(11,9.5f,4.6f,34,120,.21f));proto.push_back(mkTree(23,8.0f,4.9f,30,125,.20f));proto.push_back(mkTree(37,11.f,4.2f,34,115,.22f));proto.push_back(mkShrub(5,1.9f,1.5f,420,.13f));proto.push_back(mkShrub(9,1.4f,1.8f,420,.13f));proto.push_back(mkPerson());proto.push_back(mkBird(-.22f));proto.push_back(mkBird(.05f));proto.push_back(mkBird(.32f));proto.push_back(mkRock(3));proto.push_back(mkRock(8));for(auto&m:proto)commitMesh(m);
 auto I=rd<float>(dir+"inst.bin");for(size_t i=0;i+6<I.size();i+=7)addInst((int)I[i+5],V(I[i],I[i+1],I[i+2]),I[i+3],I[i+4],I[i+6]);
 pathv=rd<float>(dir+"ppath.bin");auto pi=rd<int>(dir+"ppidx.bin");for(size_t i=0;i+1<pi.size();i+=2){PP a;a.a=pi[i];a.n=pi[i+1];a.len=0;for(int k=0;k<a.n-1;k++){float*q=&pathv[(a.a+k)*3];a.len+=len(V(q[3]-q[0],q[4]-q[1],q[5]-q[2]));}ppaths.push_back(a);}
 {Rng r(5);float tot=0;for(auto&a:ppaths)tot+=a.len;for(size_t k=0;k<ppaths.size();k++){int n=(int)(ppaths[k].len/6.5f);for(int i=0;i<n;i++){Ppl q;q.path=k;q.off=r.f()*ppaths[k].len;q.sp=(.6f+.6f*r.f())*(r.f()<.5f?1:-1);q.side=(r.f()-.5f)*1.6f;ppl.push_back(q);RTCGeometry g;addInst(5,V(0,0,-60),1,0,r.f(),&g);pplG.push_back(g);}}}
 for(int k=0;k<3;k++)for(int i=0;i<NB;i++){RTCGeometry g;addInst(6+k,V(0,0,-90),1,0,0,&g);birdG[k].push_back(g);}
 fprintf(stderr,"people %zu setup %.1fs\n",ppl.size(),omp_get_wtime()-T0);
 vector<Burst> bs;{FILE*f=fopen((dir+"fw.txt").c_str(),"r");if(f){Burst b;while(fscanf(f,"%f %f %f %f %f %f %f %f %f %f %f %d %d",&b.t0,&b.p.x,&b.p.y,&b.p.z,&b.c.x,&b.c.y,&b.c.z,&b.c2.x,&b.c2.y,&b.c2.z,&b.r,&b.n,&b.kind)==13)bs.push_back(b);fclose(f);}}
 auto Lt=rd<float>(dir+"lights.bin");
 vector<V> buf(W*H);vector<float> dep(W*H);vector<u8> wat(W*H),img(W*H*3);
 for(int fi=f0;fi<f1&&fi<(int)F.size();fi+=step){double t0=omp_get_wtime();Fr&fr=F[fi];Fr&fn=F[min(fi+1,(int)F.size()-1)];setEnv(fr);float bp=fr.v[36],rev=fr.v[37];bool cut=fr.v[42]>0;int spp=fr.v[43]>0?(int)fr.v[43]:atoi(av[5]);Cam c0=cam(fr.v),c1=cut?c0:cam(fn.v);dynamics(E.time,E.gr[3]>=1&&E.ngt<.6f,E.star<.3f);
  flash.clear();if(E.fw>=0)for(auto&b:bs){float a=E.fw-b.t0;if(a>=0&&a<2.2f&&b.kind!=9){float k=expf(-a*2.2f)*(b.r*b.r*3.4f);flash.push_back({b.p,b.c*k});}}
  bool full=bp>=1,none=bp<=0;int xs=none?0:(full?W:(int)(bp*W));bool right=fr.v[41]>0; // blueprint region
  auto inBP=[&](int x){if(none)return false;if(full)return true;return right?x>=W-xs:x<xs;};
  float asp=(float)W/H;float pxa=2*c0.th/H;
  #pragma omp parallel for schedule(dynamic,2) collapse(2)
  for(int by=0;by<H;by+=16)for(int bx=0;bx<W;bx+=16)for(int y=by;y<min(by+16,H);y++)for(int x=bx;x<min(bx+16,W);x++){int id=y*W+x;if(inBP(x)){buf[id]=V();dep[id]=1e9;wat[id]=0;continue;}Rng r(id*31+fi*77777+1);V s;float md=0;int wc=0;float jx=r.f(),jy=r.f();int nk=0;float lp=0,dp=0;bool more=false;for(int k=0;k<spp;k++){if(k>=2&&!more)break;float u=(k+.5f)*.7548777f+jx,v=(k+.5f)*.5698403f+jy;u-=floorf(u);v-=floorf(v);float tm=(k<2?(k*.5f+.5f*r.f()):r.f())*.38f;Cam c=c0;V o=mix(c0.o,c1.o,tm);V f=mix(c0.f,c1.f,tm),R=mix(c0.r,c1.r,tm),U=mix(c0.u,c1.u,tm);float sx=((x+u)/W*2-1)*c.th*asp,sy=(1-(y+v)/H*2)*c.th;V d=norm(f+R*sx+U*sy);float t;bool w;V wp;V q=trace(o,d,pxa,r,t,w,wp);float m=max(q.x,max(q.y,q.z));float lim=24.f/E.ex;if(m>lim)q=q*(lim/m);s=s+q;md+=min(t,20000.f);wc+=w;nk++;float lu=dot(q,V(.3f,.6f,.1f))*E.ex;lu=lu/(lu+.35f);float dd=min(t,20000.f);if(k>0&&(fabsf(lu-lp)>.035f||fabsf(dd-dp)>.03f*dd||w))more=true;lp=lu;dp=dd;}buf[id]=s*(1.f/nk);dep[id]=md/nk;wat[id]=wc*2>=nk;}
  // point sprites: lamps + fireworks
  vector<V> add(W*H);auto splat=[&](float x,float y,float r,V c,float z,int mode){ // mode0 depth-tested ; 1 water only
    int x0=max(0,(int)(x-r*3)),x1=min(W-1,(int)(x+r*3)),y0=max(0,(int)(y-r*3)),y1=min(H-1,(int)(y+r*3));for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){int id=j*W+i;if(inBP(i))continue;if(mode==0&&dep[id]<z)continue;if(mode==1&&!wat[id])continue;float dx=i+.5f-x,dy=j+.5f-y;add[id]=add[id]+c*expf(-(dx*dx+dy*dy)/(2*r*r));}};
  float sc=H/1920.f;
  if(E.ngt>.02f)for(size_t i=0;i+6<Lt.size();i+=7){if(Lt[i+6]>50)continue;V p(Lt[i],Lt[i+1],Lt[i+2]);float x,y,z;if(!project(c0,p,W,H,x,y,z))continue;if(x<-20||y<-20||x>W+20||y>H+20)continue;float e=E.ngt*min(1.f,(Lt[i+3])/30.f);float rr=max(.75f*sc,(H*.5f/c0.th)*.16f/z);splat(x,y,rr,V(1.f,.62f,.27f)*(e*3.0f),z-1.2f,0);}
  if(E.fw>=0)for(size_t bi=0;bi<bs.size();bi++){Burst&b=bs[bi];float a=E.fw-b.t0;if(a<-1.1f||a>3.4f)continue;
    if(a<0){for(int k=0;k<44;k++){float q=a-k*.009f;float h=1-powf(-q/1.1f,1.7f);if(q<-1.1f)break;V g(b.p.x+(b.p.x*0)+sinf(q*9)*.4f,b.p.y,8+(b.p.z-8)*h);float x,y,z;if(project(c0,g,W,H,x,y,z)){splat(x,y,1.5f*sc,V(1,.75f,.4f)*(.75f*(1-k/44.f)),z,0);} }continue;}
    Rng r(bi*991+17);for(int i=0;i<b.n;i++){float u=r.f()*2-1,ph=r.f()*6.2832f,q=sqrtf(1-u*u);float sp=b.r*(b.kind==1?1.f:.82f+.26f*r.f());V d(q*cosf(ph),q*sinf(ph),u);float life=(b.kind==2?3.0f:1.9f)*(.75f+.4f*r.f());float ps=r.f();if(b.kind==1&&(i%3)){} for(int k=0;k<(b.kind==2?16:9);k++){float tt=a-k*(b.kind==2?.05f:.03f);if(tt<0)break;if(tt>life)continue;float dr=2.1f;V p=b.p+d*(sp*(1-expf(-dr*tt)))+V(0,0,-(b.kind==2?3.4f:2.2f)*tt*tt);float fd=powf(1-tt/life,1.4f)*(1-k*(b.kind==2?.055f:.10f));if(b.kind==1&&tt>.9f)fd*=(sinf(tt*40+ps*50)>.2f?1.4f:.15f);V c=mix(mix(V(2.2f,2.0f,1.7f),b.c,ss(0,.22f,tt)),b.c2,ss(.7f,1.5f,tt))*(fd*2.1f);float x,y,z;if(project(c0,p,W,H,x,y,z)&&x>-9&&y>-9&&x<W+9&&y<H+9){float rr=max(1.0f*sc,(H*.5f/c0.th)*.34f/z);splat(x,y,rr,c,z,0);}
      if(k%3==0){V m(p.x,p.y,-p.z);if(project(c0,m,W,H,x,y,z)&&x>-9&&y>-9&&x<W+9&&y<H+30){float wob=sinf(y*.21f/sc+E.time*3)*3*sc;splat(x+wob,y,2.4f*sc,c*.5f,z,1);}}}}}
  #pragma omp parallel for
  for(int i=0;i<W*H;i++)buf[i]=buf[i]+add[i];
  // bloom
  {int w=W/4,h=H/4;vector<V> a(w*h),b(w*h),acc(w*h);float th=1.0f/E.ex;for(int y=0;y<h;y++)for(int x=0;x<w;x++){V s;for(int j=0;j<4;j++)for(int i=0;i<4;i++)s=s+buf[(y*4+j)*W+x*4+i];s=s*(1/16.f);float m=max(s.x,max(s.y,s.z));float k=max(0.f,m-th*.75f)/(m+1e-6f);a[y*w+x]=s*k;}
   float sg[3]={2.2f*sc,7*sc,22*sc},wt[3]={.30f,.22f,.16f};for(int l=0;l<3;l++){int R=max(1,(int)(sg[l]*2.6f));vector<float> k(2*R+1);float t=0;for(int i=-R;i<=R;i++){k[i+R]=expf(-i*i/(2*sg[l]*sg[l]));t+=k[i+R];}for(auto&q:k)q/=t;
    #pragma omp parallel for
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){V s;for(int i=-R;i<=R;i++)s=s+a[y*w+min(max(x+i,0),w-1)]*k[i+R];b[y*w+x]=s;}
    #pragma omp parallel for
    for(int x=0;x<w;x++)for(int y=0;y<h;y++){V s;for(int i=-R;i<=R;i++)s=s+b[min(max(y+i,0),h-1)*w+x]*k[i+R];acc[y*w+x]=acc[y*w+x]+s*wt[l];}}
   #pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){if(inBP(x))continue;float u=(x+.5f)/4-.5f,v=(y+.5f)/4-.5f;int i=max(0,min(w-2,(int)floorf(u))),j=max(0,min(h-2,(int)floorf(v)));u=cl(u-i);v=cl(v-j);V q=(acc[j*w+i]*(1-u)+acc[j*w+i+1]*u)*(1-v)+(acc[(j+1)*w+i]*(1-u)+acc[(j+1)*w+i+1]*u)*v;buf[y*W+x]=buf[y*W+x]+q;}}
  #pragma omp parallel for
  for(int y=0;y<H;y++){Rng r(y*777+fi*13+5);for(int x=0;x<W;x++){V c=buf[y*W+x]*E.ex;float dx=(x-.5f*W)/W,dy=(y-.5f*H)/H;c=c*(1-.55f*(dx*dx*.7f+dy*dy*.75f));float l=dot(c,V(.2126f,.7152f,.0722f));c=V(l,l,l)+(c-V(l,l,l))*E.sat;{float mx=max(c.x,max(c.y,c.z));float k=ss(1.1f,4.f,mx)*.30f;c=mix(c,V(mx,mx,mx)*.92f,k);}auto tm=[](float v){v=max(v,0.f)*.62f;v=(v*(2.51f*v+.03f))/(v*(2.43f*v+.59f)+.14f);v=cl(v);return v<=.0031308f?12.92f*v:1.055f*powf(v,1/2.4f)-.055f;};float g=(r.f()-.5f)*.007f;float q[3]={tm(c.x)+g,tm(c.y)+g,tm(c.z)+g};for(int k=0;k<3;k++)img[(y*W+x)*3+k]=(u8)(cl(q[k])*255+.5f);}}
  if(!none){int S2=2;int w=W*S2,h=H*S2;vector<float> z(w*h),wz(w*h);vector<V> nn(w*h);vector<u8> mm(w*h);vector<float> rv(w*h);
   #pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){int id=y*w+x;z[id]=1e6;mm[id]=255;rv[id]=0;nn[id]=V();wz[id]=0;if(!inBP(x/S2)&&!inBP(min(W-1,x/S2+1))&&!inBP(max(0,x/S2-1)))continue;float sx=((x+.5f)/w*2-1)*c0.th*asp,sy=(1-(y+.5f)/h*2)*c0.th;V d=norm(c0.f+c0.r*sx+c0.u*sy);Hit q;if(isect(c0.o,d,.05f,9000,q,2)){V p=c0.o+d*q.t;z[id]=q.t;wz[id]=p.z;if(q.geom==gidStatic){const u32*t=&T[q.prim*3];float ww=1-q.u-q.v;V n=norm(N[t[0]]*ww+N[t[1]]*q.u+N[t[2]]*q.v);nn[id]=n;int m=Mt[q.prim];mm[id]=m==TR?1:(m==WD||m==LW||m==NI||m==DW?3:2);}else mm[id]=4;float dd=sqrtf((p.x-20)*(p.x-20)+(p.y-30)*(p.y-30));rv[id]=cl(dd/520)*.55f+cl(p.z/80)*.25f+.2f*A.at(p.x*.01f,p.y*.01f,0);}}
   float lead=rev*1.35f;
   #pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){if(!inBP(x))continue;float ln=0,gl=0,fillv=0;for(int j=0;j<2;j++)for(int i=0;i<2;i++){int X=min(w-2,x*2+i),Y=min(h-2,y*2+j);int a=Y*w+X;float e=0;for(int k=0;k<2;k++){int b=k?a+w:a+1;if(mm[a]==255&&mm[b]==255)continue;float za=z[a],zb=z[b];float dz=fabsf(za-zb)/min(za,zb);bool str=mm[a]!=1&&mm[a]!=4||mm[b]!=1&&mm[b]!=4;if(str){if(mm[a]!=mm[b])e=max(e,.85f);if(dot(nn[a],nn[b])<.80f&&mm[a]!=255&&mm[b]!=255)e=max(e,.62f);if(dz>.012f)e=max(e,.95f);}else{if(dz>.05f)e=max(e,.8f);if(mm[a]!=mm[b])e=max(e,.9f);
       if(mm[a]==1&&mm[b]==1){int ca=floorf(wz[a]/5),cb=floorf(wz[b]/5);if(ca!=cb){float dens=fabsf(wz[a]-wz[b])/5;if(dens<.35f)e=max(e,(max(ca,cb)%5==0?.50f:.26f)*(1-dens*2));}}}}
      float q=(mm[a]==255)?0:rv[a];float on=ss(0,.05f,lead-q);float ld=on*expf(-max(0.f,lead-q)*14);float fade=mm[a]==255?1:expf(-z[a]/2600);ln+=e*on*fade;gl+=e*ld*fade;if(mm[a]==2||mm[a]==3)fillv+=on*(.10f+.10f*max(0.f,dot(nn[a],norm(V(.8f,-.5f,.5f)))));}
     ln*=.25f;gl*=.25f;fillv*=.25f;float vx=(x-.5f*W)/W,vy=(y-.5f*H)/H;float vg=1-.7f*(vx*vx+vy*vy);V bg=V(.030f,.085f,.30f)*vg;int gs=(int)(60*sc),gb=gs*5;if(x%gs==0||y%gs==0)bg=bg+V(.012f,.022f,.05f);if(x%gb==0||y%gb==0)bg=bg+V(.02f,.035f,.07f);bg=bg+V(.03f,.07f,.17f)*fillv*3.0f;V c=mix(bg,V(.80f,.90f,1.0f),cl(ln*1.25f))+V(.6f,.85f,1.f)*gl*.9f;auto g2=[](float v){v=cl(v);return v<=.0031308f?12.92f*v:1.055f*powf(v,1/2.4f)-.055f;};img[(y*W+x)*3]=g2(c.x)*255;img[(y*W+x)*3+1]=g2(c.y)*255;img[(y*W+x)*3+2]=g2(c.z)*255;}
   if(!full){int xb=right?W-xs:xs;int hw=max(1,(int)(3*sc));for(int y=0;y<H;y++)for(int x=max(0,xb-hw*10);x<min(W,xb+hw*10);x++){float d=fabsf(x-xb);float k=d<=hw?1.f:.5f*expf(-(d-hw)/(6*sc));for(int q=0;q<3;q++){u8&v=img[(y*W+x)*3+q];v=(u8)min(255.f,v+(255-v)*k);}}}}
  if(out=="-"){fwrite(img.data(),1,img.size(),stdout);fflush(stdout);}else{char nm[300];snprintf(nm,300,"%s%05d.ppm",out.c_str(),fi);FILE*f=fopen(nm,"wb");fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(img.data(),1,img.size(),f);fclose(f);}
  if(out!="-"||fi%30==0)fprintf(stderr,"f%d %.2fs\n",fi,omp_get_wtime()-t0);}
 return 0;}

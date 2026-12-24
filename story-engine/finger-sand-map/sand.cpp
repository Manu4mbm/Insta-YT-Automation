// sand-map renderer. g++ -Ofast -march=native -shared -fPIC -o src/sand.so src/sand.cpp
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;typedef unsigned char u8;
static const int W=1620,H=2880,N=1024;static vector<float> F,Z;
extern "C" void init(){auto rd=[](const char*p,vector<float>&v,size_t n){v.resize(n);FILE*f=fopen(p,"rb");if(!f||fread(v.data(),4,n,f)!=n){fprintf(stderr,"read %s\n",p);exit(1);}fclose(f);};rd("data/F.f32",F,(size_t)W*H*8);rd("data/N.f32",Z,(size_t)N*N*4);}
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static inline void fld(float x,float y,float*o,int n){x=min(max(x,0.f),W-1.01f);y=min(max(y,0.f),H-1.01f);int i=x,j=y;float a=x-i,b=y-j;const float*p=&F[((size_t)j*W+i)*8],*q=p+W*8;float w0=(1-a)*(1-b),w1=a*(1-b),w2=(1-a)*b,w3=a*b;for(int k=0;k<n;k++)o[k]=p[k]*w0+p[k+8]*w1+q[k]*w2+q[k+8]*w3;}
static inline float nz(float x,float y,int c){float fx=floorf(x),fy=floorf(y);int i=(int)fx&1023,j=(int)fy&1023,i1=(i+1)&1023,j1=(j+1)&1023;float a=x-fx,b=y-fy;const float*p=Z.data()+c;return (p[(j*N+i)*4]*(1-a)+p[(j*N+i1)*4]*a)*(1-b)+(p[(j1*N+i)*4]*(1-a)+p[(j1*N+i1)*4]*a)*b;}
struct P{float cx,cy,zoom,t,prog,rise,sea,riv,green,fx,fy,press;};
struct Q{float R,on,groove;};
static inline float height(const P&p,float X,float Y,const float*f,Q&q){
  float n2=nz(X*.9f,Y*.9f,2),n1=nz(X,Y,1);float h=nz(X*.35f+90,Y*.35f,2)*11+n2*2.4f+(n1-.5f)*1.5f+(nz(X*2.1f+7,Y*2.1f,1)-.5f)*.6f;
  float d=f[0];q.on=0;q.groove=0;if(d<36){float on=1-ss(p.prog-7,p.prog+1,f[1]);if(on>0){float k=nz(X*2.3f,Y*2.3f,2);float g=-7.6f*expf(-d*d/44)+(2.6f+3.6f*k)*expf(-(d-14.5f)*(d-14.5f)/27)+(n1-.42f)*3.8f*expf(-(d-17)*(d-17)/50);float fade=1-.75f*ss(0.f,1.f,p.rise);q.on=on;q.groove=on*fade;h+=g*q.groove;}}
  q.R=0;if(p.rise>0){float dl=nz(X*.6f,Y*.6f,3)*.45f+min(1.f,max(0.f,(Y-735)/1650))*.75f;float r=(p.rise*2.2f-dl)/.95f;r=r<0?0:r>1?1:r;q.R=r*r*(3-2*r);if(q.R>0){h+=(f[2]*7.6f*(1+.10f*sinf(r*9.4f)*(1-r))+5.2f*ss(-2.2f,2.6f,f[4]))*q.R;float s=q.R*(1-q.R)*4;if(s>.01f)h+=(nz(X*1.3f+p.t*30,Y*1.3f+p.t*46,1)-.5f)*3.2f*s*ss(-14.f,2.f,f[4]);}}
  return h;}
extern "C" void frame(const float*pp,int OW,int OH,u8*out){
  const P&p=*(const P*)pp;const float lx=-.585f,ly=-.60f,lz=.545f;float k=1.5f/p.zoom*(1080.f/OW);
  for(int y=0;y<OH;y++)for(int x=0;x<OW;x++){
    float X=p.cx+(x+.5f-OW*.5f)*k,Y=p.cy+(y+.5f-OH*.5f)*k,f[8],g[5];fld(X,Y,f,8);Q q,q1;const float e=1.25f;float h=height(p,X,Y,f,q);fld(X+e,Y,g,5);float hx=height(p,X+e,Y,g,q1);fld(X,Y+e,g,5);float hy=height(p,X,Y+e,g,q1);
    float gx=-(hx-h)/e,gy=-(hy-h)/e,in=1/sqrtf(gx*gx+gy*gy+1);float df=max(0.f,(gx*lx+gy*ly+lz)*in)/lz;
    float gr=nz(X*1.f+13,Y*1.f+5,0),lo=nz(X*.5f,Y*.5f,3);float a[3]={.475f,.670f,.840f};float v=.90f+.17f*(gr-.5f)+.16f*(lo-.5f);if(gr>.985f)v*=1.25f;else if(gr<.02f)v*=.74f;for(int c=0;c<3;c++)a[c]*=v;
    if(q.groove>0){float dk=1-.30f*q.groove*expf(-f[0]*f[0]/48);for(int c=0;c<3;c++)a[c]*=dk;}
    float I=ss(-1.6f,1.6f,f[4]);
    if(q.R>0){float s=ss(3.7f,5.4f,f[2]+(lo-.5f)*.9f)*q.R*I;float w[3]={.98f,.96f,.93f},m[3]={.36f,.62f,.90f};for(int c=0;c<3;c++){a[c]=a[c]*(1-.34f*q.R*I)+m[c]*v*.34f*q.R*I;a[c]=a[c]*(1-.18f*q.R*(1-I))+.60f*v*.18f*q.R*(1-I);a[c]=a[c]*(1-s)+w[c]*(.93f+.12f*(gr-.5f))*s;}}
    // rivers and the green they bring
    float rk=f[5],ro=0;if(p.riv>0&&I>.02f){ro=1-ss(p.riv*2700-120,p.riv*2700,f[6]);}
    if(p.green>0&&I>.01f){float dl=min(1.f,f[5]/150.f)*.62f+nz(X*1.7f,Y*1.7f,2)*.42f;float gg=ss(0.f,.34f,p.green*1.36f-dl)*I;float thar=1-ss(.0f,1.f,1.15f-hypotf((X-330)/150.f,(Y-1340)/190.f)+(lo-.5f)*.9f)*.88f;gg*=thar*(1-ss(2.2f,3.9f,f[2]));float c0[3]={.24f,.66f,.50f},c1[3]={.15f,.46f,.25f};float u=nz(X*1.1f+40,Y*1.1f,2)*.6f+nz(X*3.1f,Y*3.1f,2)*.4f;u=ss(.25f,.75f,u);for(int c=0;c<3;c++)a[c]=a[c]*(1-gg*.88f)+(c0[c]*u+c1[c]*(1-u))*(.86f+.34f*(gr-.5f))*gg*.88f;}
    float li=.30f+.70f*df;if(li>1.18f)li=1.18f+(li-1.18f)*.35f;float col[3];for(int c=0;c<3;c++)col[c]=a[c]*li;
    if(ro>0){float w=(1-ss(1.3f,2.7f,rk))*ro;if(w>0){float sp=.5f+.5f*sinf(f[6]*.16f-p.t*10);float r[3]={.86f+.12f*sp,.62f+.20f*sp,.16f+.25f*sp};for(int c=0;c<3;c++)col[c]=col[c]*(1-w)+r[c]*w;}float gl=expf(-rk*rk/22)*ro*.22f;col[0]+=gl*.8f;col[1]+=gl*.5f;}
    // the sea comes in from the south
    if(p.sea>0){float wn=(nz(X*.45f,Y*.10f+p.t*10,3)-.5f)*260+26*sinf(X*.011f+p.t*1.2f);float fr=3050-p.sea*3500+wn;float in_=Y-fr;float sl=f[3];float run=1.5f+2.2f*sinf(p.t*1.5f+nz(X*.6f,Y*.6f,3)*9);
      float cov=ss(0.f,10.f,in_)*ss(run+1.6f,run-1.6f,sl);
      float wet=ss(-30.f,30.f,in_)*ss(15.f,4.f,sl);if(wet>0&&cov<1){float m=1-.34f*wet*(1-.6f*(p.green>0?I*p.green:0));for(int c=0;c<3;c++)col[c]*=m;}
      if(cov>0){float dp=max(0.f,-sl);float a1=ss(0.f,34.f,dp),a2=ss(30.f,230.f,dp);float c0[3]={.70f,.80f,.46f},c1[3]={.68f,.62f,.13f},c2[3]={.50f,.33f,.055f};
        float n1=nz(X*1.1f+p.t*16,Y*1.1f+p.t*9,2),n2=nz(X*1.9f-p.t*20,Y*1.9f+p.t*13,2);float e2=3;float gx2=(nz((X+e2)*1.1f+p.t*16,Y*1.1f+p.t*9,2)-n1)+(nz((X+e2)*1.9f-p.t*20,Y*1.9f+p.t*13,2)-n2)*.6f,gy2=(nz(X*1.1f+p.t*16,(Y+e2)*1.1f+p.t*9,2)-n1)+(nz(X*1.9f-p.t*20,(Y+e2)*1.9f+p.t*13,2)-n2)*.6f;
        float r1=1-fabsf(2*n1-1),r2=1-fabsf(2*n2-1);float ca=powf(max(0.f,r1*r2),7.f)*(1-a2*.75f);float w[3];float sh=1+(gx2*lx+gy2*ly)*3.0f;for(int c=0;c<3;c++){w[c]=(c0[c]*(1-a1)+c1[c]*a1);w[c]=w[c]*(1-a2)+c2[c]*a2;w[c]*=sh;w[c]+=ca*.30f;}
        float sg=powf(max(0.f,min(1.f,.5f+(gx2*lx+gy2*ly)*7.0f)),34)*.9f;for(int c=0;c<3;c++)w[c]+=sg*.36f;
        float op=.42f+.58f*ss(0.f,16.f,dp);for(int c=0;c<3;c++)w[c]=col[c]*(1-op)*.92f+w[c]*op;
        float lace=nz(X*2.6f+p.t*5,Y*2.6f-p.t*4,2)*.6f+nz(X*6.f,Y*6.f+p.t*6,2)*.4f;
        float f1=ss(1.f,.0f,fabsf(-sl-(1.5f+2.0f-run*.6f))/3.2f)*ss(.34f,.60f,lace);float ph=dp-(26+9*sinf(p.t*.9f+nz(X*.4f,Y*.4f,3)*8));float f2=expf(-ph*ph/22)*ss(.46f,.70f,lace)*.62f*(1-ss(30.f,60.f,dp));
        float ft=ss(0.f,8.f,in_)*expf(-max(0.f,in_-8)/55)*ss(.30f,.56f,lace+expf(-in_/14)*.5f);float fo=min(1.f,f1*.9f+f2+ft);for(int c=0;c<3;c++){w[c]=w[c]*(1-fo)+(.97f-.01f*c)*fo;col[c]=col[c]*(1-cov)+w[c]*cov;}}}
    float vx=(x+.5f)/OW-.5f,vy=(y+.5f)/OH-.5f;float vg=1.06f-.42f*(vx*vx*.9f+vy*vy);u8*o=out+((size_t)y*OW+x)*3;for(int c=0;c<3;c++){float q_=col[c]*vg;q_=q_<0?0:q_>.82f?.82f+.18f*(1-expf(-(q_-.82f)/.18f)):q_;o[c]=(u8)(q_*255+.5f);}
  }}

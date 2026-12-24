// 3D sea-map renderer. g++ -Ofast -march=native -shared -fPIC -o src/sea.so src/sea.cpp
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;typedef unsigned char u8;
static const int TW=7680,TH=7168,NN=1024,HW=TW/2,HH=TH/2,CS=32;
static vector<u8> M[5];static int mw[5],mh[5];static vector<float> Z,NZ,CM;static vector<u8> D;static float ZM=0;static float*RD[2],*RSv[2];static u8*HL=0;
template<class T> static void rd(const char*p,vector<T>&v,size_t n){v.resize(n);FILE*f=fopen(p,"rb");if(!f||fread(v.data(),sizeof(T),n,f)!=n){fprintf(stderr,"read %s\n",p);exit(1);}fclose(f);}
extern "C" void init(float*rd0,float*rs0,float*rd1,float*rs1,u8*hl){
  rd("data/alb.u8",M[0],(size_t)TW*TH*4);rd("data/z.f32",Z,(size_t)TW*TH);rd("data/dist.u8",D,(size_t)TW*TH);rd("data/noise.f32",NZ,(size_t)NN*NN*3);mw[0]=TW;mh[0]=TH;
  for(int l=1;l<5;l++){mw[l]=mw[l-1]/2;mh[l]=mh[l-1]/2;M[l].resize((size_t)mw[l]*mh[l]*4);for(int y=0;y<mh[l];y++)for(int x=0;x<mw[l];x++)for(int c=0;c<4;c++){const u8*a=&M[l-1][((size_t)(2*y)*mw[l-1]+2*x)*4+c];M[l][((size_t)y*mw[l]+x)*4+c]=(a[0]+a[4]+a[mw[l-1]*4]+a[mw[l-1]*4+4]+2)>>2;}}
  CM.assign((TW/CS)*(TH/CS),0);for(int y=0;y<TH;y++)for(int x=0;x<TW;x++){float v=Z[(size_t)y*TW+x];ZM=max(ZM,v);
    int cx=x/CS,cy=y/CS;for(int j=max(0,(y-1)/CS);j<=min(TH/CS-1,(y+1)/CS);j++)for(int i=max(0,(x-1)/CS);i<=min(TW/CS-1,(x+1)/CS);i++){float&m=CM[j*(TW/CS)+i];if(v>m)m=v;}(void)cx;(void)cy;}
  RD[0]=rd0;RSv[0]=rs0;RD[1]=rd1;RSv[1]=rs1;HL=hl;}
static inline float zs(float x,float y){if(x<0||y<0||x>=TW-1.01f||y>=TH-1.01f)return 0;int i=x,j=y;float a=x-i,b=y-j;const float*p=&Z[(size_t)j*TW+i];return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[TW]*(1-a)+p[TW+1]*a)*b;}
static inline void bil(const float*A,int W,int H,float x,float y,float&o){x=min(max(x,0.f),W-1.01f);y=min(max(y,0.f),H-1.01f);int i=x,j=y;float a=x-i,b=y-j;const float*p=A+(size_t)j*W+i;o=(p[0]*(1-a)+p[1]*a)*(1-b)+(p[W]*(1-a)+p[W+1]*a)*b;}
static inline void alb(float x,float y,int l,float*o){float s=1.f/(1<<l);x=min(max((x+.5f)*s-.5f,0.f),mw[l]-1.01f);y=min(max((y+.5f)*s-.5f,0.f),mh[l]-1.01f);int i=x,j=y;float a=x-i,b=y-j;const u8*p=&M[l][((size_t)j*mw[l]+i)*4],*q=p+mw[l]*4;for(int c=0;c<4;c++)o[c]=((p[c]*(1-a)+p[c+4]*a)*(1-b)+(q[c]*(1-a)+q[c+4]*a)*b)*(1.f/255);}
static inline float nz(float x,float y,int c){x-=floorf(x/NN)*NN;y-=floorf(y/NN)*NN;int i=(int)x&1023,j=(int)y&1023,i1=(i+1)&1023,j1=(j+1)&1023;float a=x-floorf(x),b=y-floorf(y);const float*N=NZ.data();return (N[(j*NN+i)*3+c]*(1-a)+N[(j*NN+i1)*3+c]*a)*(1-b)+(N[(j1*NN+i)*3+c]*(1-a)+N[(j1*NN+i1)*3+c]*a)*b;}
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
struct P{float cx,cy,cz,fx,fy,fz,rx,ry,rz,ux,uy,uz,f,t,  sx,sy,sz, night,warm,cloud,cz0,fog, p0,p1,lw,hl,spec,wave,dash;};
extern "C" void frame(const float*pp,int W,int H,u8*out){
  const P&p=*(const P*)pp;float hor[3]={.86f-.28f*p.warm,.80f-.02f*p.warm,.70f+.28f*p.warm},zen[3]={.80f,.52f,.26f};
  if(p.night>0){for(int c=0;c<3;c++){float a[3]={.36f,.20f,.13f},b[3]={.16f,.07f,.04f};hor[c]=hor[c]*(1-p.night)+a[c]*p.night;zen[c]=zen[c]*(1-p.night)+b[c]*p.night;}}
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    float a=(x+.5f-W*.5f)/p.f,b=(H*.5f-y-.5f)/p.f,dx=p.fx+p.rx*a+p.ux*b,dy=p.fy+p.ry*a+p.uy*b,dz=p.fz+p.rz*a+p.uz*b,L=1/sqrtf(dx*dx+dy*dy+dz*dz);dx*=L;dy*=L;dz*=L;float c[3];
    float sdot=dx*p.sx+dy*p.sy+dz*p.sz;float sky[3];{float e=ss(-.02f,.45f,dz);float g=powf(max(0.f,sdot),18)*.55f+powf(max(0.f,sdot),400)*1.2f;for(int k=0;k<3;k++){float w[3]={.35f,.70f,1.f};sky[k]=hor[k]*(1-e)+zen[k]*e+g*w[k]*(1-p.night*.7f);}}
    float T=1e9;bool hit=false;float X=0,Y=0,z=0;
    if(dz<-1e-4f){float t1=-p.cz/dz,t=max(0.f,(ZM-p.cz)/dz);float hx=sqrtf(dx*dx+dy*dy)+1e-6f;
      if(t1<60000){float zp=0,tp=t;int it=0;
        while(t<t1&&it++<900){float px=p.cx+dx*t,py=p.cy+dy*t,pz=p.cz+dz*t;
          if(px<0||py<0||px>=TW||py>=TH){ t+=CS/hx;tp=t;continue;}
          int ci=px/CS,cj=py/CS;float mx=CM[cj*(TW/CS)+ci];
          // leave the cell if the ray stays above its highest point
          float ex=dx>0?((ci+1)*CS-px)/dx:dx<0?(ci*CS-px)/dx:1e9f,ey=dy>0?((cj+1)*CS-py)/dy:dy<0?(cj*CS-py)/dy:1e9f;float te=min(ex,ey)+.02f;
          if(pz+dz*te>mx){t+=te;tp=t;continue;}
          float h=zs(px,py);if(pz<=h){float lo=tp,hi=t;for(int k=0;k<5;k++){float m=(lo+hi)*.5f;if(p.cz+dz*m<=zs(p.cx+dx*m,p.cy+dy*m))hi=m;else lo=m;}t=hi;hit=true;break;}
          tp=t;t+=max(1.1f/hx,min(6.f/hx,(pz-h)*.55f/(-dz+.6f*hx)));}
        if(!hit){t=t1;}hit=true;T=t;X=p.cx+dx*t;Y=p.cy+dy*t;z=p.cz+dz*t;}}
    if(!hit){for(int k=0;k<3;k++)c[k]=sky[k];}
    else{
      float fp=T/p.f;float lv=log2f(max(1.f,fp*1.25f/sqrtf(max(.12f,-dz))));int l0=min(4,(int)lv),l1=min(4,l0+1);float fr=min(1.f,lv-l0);float A[4],B[4];alb(X,Y,l0,A);if(fr>.02f&&l1>l0){alb(X,Y,l1,B);for(int k=0;k<4;k++)A[k]+=(B[k]-A[k])*fr;}
      float land=A[3];float sea=1-land;float n1=0,n2=0,sp=0,fres=0;
      if(sea>.01f){float w=p.wave;float tt=p.t;float q=min(1.f,1.6f/fp);
        float e=1.5f;float ax=X*2.2f+tt*9,ay=Y*2.2f+tt*5,bx=X*4.7f-tt*13,by=Y*4.7f+tt*8,gx=X*.42f+tt*3.f,gy=Y*.42f-tt*2.f;
        float h0=nz(ax,ay,0),h1=nz(bx,by,1),h2=nz(gx,gy,0);n1=((nz(ax+e,ay,0)-h0)*3.2f+(nz(bx+e,by,1)-h1)*1.5f)*q+(nz(gx+e,gy,0)-h2)*4.f;n2=((nz(ax,ay+e,0)-h0)*3.2f+(nz(bx,by+e,1)-h1)*1.5f)*q+(nz(gx,gy+e,0)-h2)*4.f;n1*=w;n2*=w;
        float in=1/sqrtf(n1*n1+n2*n2+1);float nx=-n1*in,ny=-n2*in,nzv=in;float hxv=p.sx-dx,hyv=p.sy-dy,hzv=p.sz-dz,hl=1/sqrtf(hxv*hxv+hyv*hyv+hzv*hzv);float nh=max(0.f,(nx*hxv+ny*hyv+nzv*hzv)*hl);
        sp=(powf(nh,90)*.55f+powf(nh,700)*1.5f)*p.spec;float co=max(0.f,-(nx*dx+ny*dy+nzv*dz));fres=.03f+.75f*powf(1-co,4.f);float sh=1+(-n1*.55f-n2*.45f)*.9f;float cl=(1-ss(.25f,1.3f,fp))*sea;float am[3]={.13f,.10f,.03f};for(int k=0;k<3;k++)A[k]=A[k]*(1-sea)+A[k]*sh*sea+am[k]*cl*sh;
        int di=min(max((int)X,0),TW-1),dj=min(max((int)Y,0),TH-1);float d=D[(size_t)dj*TW+di]*.25f;if(d<34&&fp<2.2f){float fo=ss(.55f,.95f,.5f+.5f*sinf(d*.55f+tt*2.1f+nz(X*1.1f,Y*1.1f,1)*9))*expf(-d/8)*.42f*(1-ss(1.2f,2.2f,fp));for(int k=0;k<3;k++)A[k]+=fo*sea;}
      }
      // cloud shadow
      float cs=0;if(p.cloud>0){float u=(X+p.sx/p.sz*p.cz0)*.17f+p.t*1.3f,v=(Y+p.sy/p.sz*p.cz0)*.17f+p.t*.5f;float th=.56f+(1-p.cloud)*.34f;cs=ss(th,th+.18f,nz(u,v,2))*.30f;}
      float li=(1-cs);for(int k=0;k<3;k++){float w[3]={1-.20f*p.warm,1-.03f*p.warm,1+.13f*p.warm},g[3]={.55f,.82f,1.f};c[k]=A[k]*w[k]*li;c[k]=c[k]*(1-fres*sea*.8f)+sky[k]*fres*sea*.8f;c[k]+=sp*sea*g[k]*(1-cs*2);}
      if(p.night>0){float nt[3]={.62f,.36f,.24f};for(int k=0;k<3;k++)c[k]=c[k]*(1-p.night)+c[k]*nt[k]*p.night;}
      if(p.hl>0&&HL){int hi=min(max((int)(X*.5f),0),HW-1),hj=min(max((int)(Y*.5f),0),HH-1);float v=HL[(size_t)hj*HW+hi]/255.f;float st=.75f+.25f*sinf((X+Y)*.10f-p.t*5);float g[3]={.05f,.42f,.95f};float al=v*p.hl*(.50f*st);for(int k=0;k<3;k++)c[k]=c[k]*(1-al*.6f)+g[k]*al*1.1f;}
      for(int r=0;r<2;r++){float pr=r?p.p1:p.p0;if(pr<=0||!RD[r])continue;float dd,s;bil(RD[r],HW,HH,X*.5f,Y*.5f,dd);float w=p.lw*fp;if(dd<w*9){bil(RSv[r],HW,HH,X*.5f,Y*.5f,s);float on=1-ss(pr-3,pr,s);if(on>0){float core=1-ss(w*.55f,w,dd),gl=expf(-dd/(w*2.3f));float da=1;if(p.dash>0){float q=(s-p.t*p.dash)/(w*7);da=ss(.18f,.30f,fabsf(q-floorf(q)-.5f)*1.f+.12f);}
            float hd=expf(-max(0.f,pr-s)/(w*22));float g0[3]={.10f,.62f,1.f},g1[3]={.95f,.80f,.35f};const float*g=r?g1:g0;for(int k=0;k<3;k++){c[k]+=g[k]*gl*on*(.50f+.6f*hd);c[k]=c[k]*(1-core*on*da)+(g[k]*.55f+.55f)*core*on*da;}}}}
      float bd=min(min(X,TW-X),min(Y,TH-Y));float fo=1-expf(-powf(T/p.fog,2.2f));if(bd<700){bd+=(nz(X*.6f,Y*.6f,2)-.5f)*420;fo=max(fo,1-ss(20.f,330.f,bd));}for(int k=0;k<3;k++)c[k]=c[k]*(1-fo)+sky[k]*fo;
    }
    if(p.cloud>0&&dz<-1e-3f&&p.cz>p.cz0){float tc=(p.cz0-p.cz)/dz;if(tc<T){float u=(p.cx+dx*tc)*.17f+p.t*1.3f,v=(p.cy+dy*tc)*.17f+p.t*.5f;float dt=(nz(u*3.7f,v*3.7f,2)-.5f)*.17f+(nz(u*11.f,v*11.f,1)-.5f)*.07f;float d=nz(u,v,2)+dt;float th=.56f+(1-p.cloud)*.34f;float al=ss(th,th+.14f,d);if(al>0){float s=nz(u+p.sx*6,v+p.sy*6,2)+(nz(u*3.7f+p.sx*7,v*3.7f+p.sy*7,2)-.5f)*.17f;float li=.93f+1.15f*(d-s);li=min(1.12f,max(.62f,li));float near=ss(60.f,420.f,tc);float fo=1-expf(-powf(tc/p.fog,2.2f));al*=.93f*near;float g[3]={li*(1.02f-.16f*p.warm),li*(1.f-.03f*p.warm),li*1.02f};for(int k=0;k<3;k++){float q=g[k]*(1-p.night*.72f);q=q*(1-fo)+sky[k]*fo;c[k]=c[k]*(1-al)+q*al;}}}}
    u8*o=out+((size_t)y*W+x)*3;for(int k=0;k<3;k++){float v=c[k];v=v<0?0:v>.80f?.80f+.20f*(1-expf(-(v-.80f)/.20f)):v;o[k]=(u8)(v*255+.5f);}
  }}
